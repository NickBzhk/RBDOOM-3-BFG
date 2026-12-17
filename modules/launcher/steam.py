# SPDX-License-Identifier: GPL-3.0-or-later
"""Optional client session. No Steam binaries are bundled."""
import ctypes as c
import logging
import os
import platform
from pathlib import Path
import subprocess
import sys

from steam_events import ENV_KEY, GameplayEvents, SteamStats

APP_ID = 208200


def client_files():
    home = Path.home()
    if sys.platform == "darwin":
        root = home / "Library/Application Support/Steam/Steam.AppBundle/Steam/Contents/MacOS"
        api = root / "Frameworks/Steam Helper.app/Contents/MacOS/libsteam_api.dylib"
        overlay = root / "gameoverlayrenderer.dylib"
        for file in (api, overlay):
            result = subprocess.run([
                "/usr/bin/codesign", "--verify", "--arch", platform.machine(),
                '-R=anchor apple generic and certificate leaf[subject.OU] = "MXGJJ98X76"', str(file)
            ], capture_output=True)
            if result.returncode:
                raise RuntimeError("Could not verify the Steam client libraries. Update Steam or turn off Steam features.")
        return api, {
            "DYLD_INSERT_LIBRARIES": str(overlay),
            "SteamGameId": str(APP_ID),
            "SteamOverlayGameId": str(APP_ID),
        }
    # On other systems use the user's explicitly configured Steamworks runtime.
    name = "steam_api64.dll" if os.name == "nt" else "libsteam_api.so"
    path = Path(os.getenv("RBDOOM_STEAM_API", ""))
    if not path.is_absolute() or path.name != name or not path.is_file():
        raise RuntimeError(f"Set RBDOOM_STEAM_API to the full path of a trusted {name} or turn off Steam features.")
    return path, {}


class Session:
    def __init__(self, *, gameplay=False):
        self.events = None
        path, self.environment = client_files()
        self.environment["SteamAppId"] = str(APP_ID)
        self.active = False
        try:
            self.lib = c.CDLL(str(path))
            ptr = c.c_void_p
            def api(name, result, *args):
                fn = getattr(self.lib, "SteamAPI_" + name)
                fn.argtypes, fn.restype = args, result
                return fn

            init = api("InitFlat", c.c_int, c.c_char_p)
            self.shutdown = api("Shutdown", None)
            self.pump = api("RunCallbacks", None)
            apps = api("SteamApps_v009", ptr)
            user = api("SteamUser_v024", ptr)
            utils = api("SteamUtils_v011", ptr)
            online = api("ISteamUser_BLoggedOn", c.c_bool, ptr)
            current = api("ISteamUtils_GetAppID", c.c_uint32, ptr)
            owns = api("ISteamApps_BIsSubscribedApp", c.c_bool, ptr, c.c_uint32)
        except (OSError, AttributeError) as exc:
            raise RuntimeError("Steam libraries are missing or incompatible. Turn off Steam features to play locally.") from exc

        previous = os.environ.get("SteamAppId")
        try:
            os.environ["SteamAppId"] = str(APP_ID)
            if init(c.create_string_buffer(1024)) != 0:
                raise RuntimeError("Open Steam and sign in, or turn off Steam features.")
            self.active = True
            a, u, context = apps(), user(), utils()
            if not (a and u and context and current(context) == APP_ID and online(u)):
                raise RuntimeError("Check that Steam is online and you are signed in.")
            if not owns(a, APP_ID):
                raise RuntimeError("Your Steam account does not have a DOOM 3 license. Turn off Steam features to play locally.")
            if gameplay:
                try:
                    get_id = api("ISteamUser_GetSteamID", c.c_uint64, ptr)
                    account = get_id(u)

                    def authorized():
                        return (account != 0 and online(u) and get_id(u) == account
                                and current(context) == APP_ID and owns(a, APP_ID))

                    self.events = GameplayEvents(SteamStats(api, APP_ID), authorized)
                    self.environment[ENV_KEY] = str(self.events.path)
                    self.pump = self.events.pump
                except (AttributeError, OSError, RuntimeError) as exc:
                    logging.warning("Steam achievements unavailable: %s", exc)
        except Exception:
            self.close()
            raise
        finally:
            if previous is None:
                os.environ.pop("SteamAppId", None)
            else:
                os.environ["SteamAppId"] = previous

    def close(self):
        if self.active:
            self.active = False
            try:
                if self.events:
                    self.events.close()
            finally:
                self.shutdown()
