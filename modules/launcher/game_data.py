# SPDX-License-Identifier: GPL-3.0-or-later
"""Find retail BFG resources independently of the source port executable."""
import hashlib
import os
from pathlib import Path
import re
import shutil
import sys

import hd_pack

SUPPORT = Path.home() / "Library/Application Support/RBDOOM-3-BFG"
REQUIRED = ("_common.resources", "_ordered.resources", "_sound_pc.resources",
            "maps/mars_city1.resources")
FOLDERS = ("DOOM 3 BFG Edition", "DOOM 3 BFG", "DOOM 3")


LANGUAGES = {
    "English": (208203, "en"),
    "German": (208204, "gr"),
    "French": (208205, "fr"),
    "Italian": (208206, "it"),
    "Spanish": (208207, "sp"),
    "Japanese": (208208, "jp"),
}


def depot_roots(root):
    for folder in (root, root / "Steam.AppBundle/Steam/Contents/MacOS"):
        yield folder / "steamapps/content/app_208200"


def depot_state(root, language="English"):
    # Steam on Mac retains MO42 journals even after a successful download.
    # Accept the observed completed records only. This is a readiness hint,
    # not integrity verification. Recheck on each scan while Steam writes.
    def ready(number, files):
        base = root / f"depot_{number}/base"
        journal = root / f"state_208200_{number}.patch"
        try:
            if journal.exists():
                with journal.open("rb") as stream:
                    data = stream.read(1024 * 1024)
                if (len(data) < 72 or len(data) % 24 or data[:4] != b"MO42"
                        or data[-24:] != bytes(20) + b"\xff" * 4
                        or any(state != 4 for state in data[44:-24:24])):
                    return False
            return all((base / name).is_file() and (base / name).stat().st_size > 0 for name in files)
        except OSError:
            return False

    depot, code = LANGUAGES[language]
    return (ready(208202, REQUIRED), ready(depot, (
        f"_sound_pc_{code}.resources", f"strings/{language.lower()}.lang")))


def available_languages(base):
    if base.parent.name != "depot_208202":
        return []
    return [name for name in LANGUAGES if all(depot_state(base.parent.parent, name))]


def retail_base(folder):
    for base in (folder / "base", folder):
        try:
            if base.parent.name == "depot_208202" and not available_languages(base):
                continue
            if (base.parent / ".downloading").exists():
                continue
            if all((base / name).is_file() and (base / name).stat().st_size
                   for name in REQUIRED):
                return base.resolve()
        except OSError:
            continue
    return None


def steam_roots():
    home = Path.home()
    if sys.platform == "darwin":
        yield home / "Library/Application Support/Steam"
    elif os.name == "nt":
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam") as key:
                yield Path(winreg.QueryValueEx(key, "SteamPath")[0])
        except OSError:
            pass
        yield Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")) / "Steam"
    else:
        yield home / ".steam/steam"
        yield home / ".local/share/Steam"
        yield home / ".var/app/com.valvesoftware.Steam/.local/share/Steam"


def values(file, key):
    try:
        text = file.read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return
    for value in re.findall(r'"' + key + r'"\s*"([^"]+)"', text, flags=re.I):
        yield value.replace("\\\\", "\\")


def steam_folders(roots):
    seen = set()
    for root in roots:
        for downloads in depot_roots(root):
            yield downloads / "depot_208202"
        libraries = [root]
        for path in values(root / "steamapps/libraryfolders.vdf", r"(?:path|\d+)"):
            if Path(path).is_absolute():
                libraries.append(Path(path))
        for library in libraries:
            if library in seen:
                continue
            seen.add(library)
            apps = library / "steamapps"
            for name in values(apps / "appmanifest_208200.acf", "installdir"):
                if Path(name).name == name and name not in (".", ".."):
                    yield apps / "common" / name
            for name in FOLDERS:
                yield apps / "common" / name


def candidates(engine, saved="", roots=None):
    result = {}
    def add(path, source):
        base = retail_base(path)
        if base:
            # A saved path keeps its position but must retain its Steam origin.
            if source in ("Steam", "Steam download") or base not in result:
                result[base] = source

    if saved:
        add(Path(saved), "Selected")
    if sys.platform == "darwin" and roots is None:
        add(SUPPORT.parent / "RBDOOM Launcher/Steam/DOOM 3 BFG Edition", "Steam download")
    for folder in steam_folders(steam_roots() if roots is None else roots):
        add(folder, "Steam")
    if sys.platform == "darwin" and roots is None:
        add(SUPPORT, "Local")
    if engine:
        add(engine / "Contents/Resources" if engine.suffix == ".app" else engine.parent, "Game")
    return result


def prepare_profile(base, profiles, hd=False, language="English", *, isolated=False, visuals=None):
    """Keep saves outside store directories. Never copy or link a retail savegame."""
    if not visuals and not isolated and sys.platform == "darwin" and base == (SUPPORT / "base").resolve():
        return SUPPORT
    key = hashlib.sha256(os.fsencode(base)).hexdigest()[:16]
    if base.parent.name == "depot_208202":
        if language not in available_languages(base):
            raise FileNotFoundError(f"Missing {language} game files")
        if language != "English":
            key += "-" + language.lower()
    if visuals:
        key += "-hd-" + hashlib.sha256(os.fsencode(visuals)).hexdigest()[:16]
    profile = profiles / key
    target = profile / "base"
    target.mkdir(parents=True, exist_ok=True)

    def mount(src, dest):
        if dest.is_symlink() or dest.is_file():
            return
        try:
            if dest.is_dir():
                raise FileExistsError(dest)
            dest.symlink_to(src, target_is_directory=src.is_dir())
        except OSError:
            if os.name != "nt":
                raise
            # Windows without symlink privileges: hard-link files on the same
            # volume, otherwise copy once via a staging name.
            if src.is_dir():
                dest.mkdir(exist_ok=True)
                for item in src.rglob("*"):
                    relative = item.relative_to(src)
                    if item.is_file():
                        (dest / relative).parent.mkdir(parents=True, exist_ok=True)
                        mount(item, dest / relative)
            else:
                try:
                    dest.hardlink_to(src)
                except OSError:
                    temp = dest.with_suffix(dest.suffix + ".partial")
                    try:
                        shutil.copyfile(src, temp)
                        temp.replace(dest)
                    finally:
                        temp.unlink(missing_ok=True)

    for item in base.iterdir():
        if item.suffix.lower() in (".resources", ".crc") or item.name in (
                "maps", "sound", "strings", "video", "wads", "classicmusic", "default.cfg"):
            mount(item, target / item.name)
    if base.parent.name == "depot_208202":
        depot, code = LANGUAGES[language]
        localized = base.parent.parent / f"depot_{depot}/base"
        audio = f"_sound_pc_{code}.resources"
        mount(localized / audio, target / audio)
        mount(localized / "strings", target / "strings")
    if visuals:
        local = profile / hd_pack.MOD
        local.mkdir(exist_ok=True)
        for name in hd_pack.LAYERS:
            if (visuals / name).is_dir():
                mount(visuals / name, local / name)
    elif hd:
        mod = SUPPORT / "mod_D3HDP_Lite"
        local = profile / mod.name
        local.mkdir(exist_ok=True)
        for item in mod.iterdir():
            if item.is_dir() and item.name != "savegame":
                mount(item, local / item.name)
            elif item.name in ("autoexec.cfg", "D3BFGConfig.cfg") and not (local / item.name).exists():
                shutil.copyfile(item, local / item.name)
    return profile
