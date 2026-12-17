# SPDX-License-Identifier: GPL-3.0-or-later
"""Forward game-earned IDs for one launcher session. Never replay a previous file."""
import ctypes as c
import logging
from pathlib import Path
import struct
from tempfile import TemporaryDirectory
import time

ENV_KEY = "RBDOOM_GAMEPLAY_EVENTS"
STATS_STORED = 1102


class Callback(c.Structure):
    _fields_ = [("user", c.c_int), ("kind", c.c_int), ("data", c.c_void_p), ("size", c.c_int)]


class SteamStats:
    def __init__(self, api, app_id):
        ptr = c.c_void_p
        self.app_id = app_id
        self.interface = api("SteamUserStats_v013", ptr)()
        self.pipe = api("GetHSteamPipe", c.c_int)()
        if not self.interface or not self.pipe:
            raise RuntimeError("Steam statistics unavailable")
        self.get = api("ISteamUserStats_GetAchievement", c.c_bool, ptr, c.c_char_p, c.POINTER(c.c_bool))
        self.set = api("ISteamUserStats_SetAchievement", c.c_bool, ptr, c.c_char_p)
        self.store = api("ISteamUserStats_StoreStats", c.c_bool, ptr)
        self.frame = api("ManualDispatch_RunFrame", None, c.c_int)
        self.next = api("ManualDispatch_GetNextCallback", c.c_bool, c.c_int, c.POINTER(Callback))
        self.release = api("ManualDispatch_FreeLastCallback", None, c.c_int)
        api("ManualDispatch_Init", None)()

    def stored(self):
        self.frame(self.pipe)
        msg = Callback()
        result = None
        while self.next(self.pipe, c.byref(msg)):
            try:
                if msg.kind == STATS_STORED and msg.data and msg.size >= 12:
                    game, code = struct.unpack("=Qi", c.string_at(msg.data, 12))
                    if game == self.app_id:
                        result = code == 1
            finally:
                self.release(self.pipe)
        return result

    def unlock(self, key):
        return self.set(self.interface, key)

    def save(self):
        return self.store(self.interface)

    def unlocked(self, key):
        value = c.c_bool()
        if self.get(self.interface, key, c.byref(value)):
            return value.value
        return None


class GameplayEvents:
    def __init__(self, stats, authorized):
        self.stats = stats
        self.authorized = authorized
        self.directory = TemporaryDirectory(prefix="rbdoom-events-")
        self.path = Path(self.directory.name) / "earned"
        self.path.write_bytes(bytes(66))
        self.done = set()
        self.pending = set()
        self.recheck = False
        self.in_flight = set()
        self.deadline = self.retry = 0
        self.disabled = False

    def pump(self):
        result = self.stats.stored()
        if self.disabled:
            return
        now = time.monotonic()
        if not self.authorized():
            self.disabled = True
            logging.warning("Steam session changed. Achievement forwarding stopped.")
            return
        if self.in_flight:
            if result is None and now < self.deadline:
                return
            if result:
                for key in self.in_flight:
                    if self.stats.unlocked(key):
                        self.done.add(key)
                        self.pending.discard(key)
            if self.pending:
                self.recheck = True
                # A failed store can either retain or discard the local change.
                # Keep the keys pending even if the local cache now says unlocked.
                self.retry = now + 10
                logging.warning("Steam did not confirm all achievements. Retrying in this session.")
            self.in_flight.clear()
        if now < self.retry:
            return
        try:
            with self.path.open("rb") as stream:
                flags = stream.read(67)
        except OSError:
            self.disabled = True
            logging.warning("Achievement event file unavailable.")
            return
        if len(flags) != 66:
            return
        for i in range(1, 66):
            if flags[i] != 1:
                continue
            key = f"ach_{i}".encode("ascii")
            if key in self.done or key in self.pending:
                continue
            state = self.stats.unlocked(key)
            if state:
                self.done.add(key)
            elif state is False and self.stats.unlock(key):
                self.pending.add(key)
            else:
                self.retry = now + 10
        if self.pending:
            if self.recheck:
                for key in self.pending:
                    state = self.stats.unlocked(key)
                    if state is None or (not state and not self.stats.unlock(key)):
                        self.retry = now + 10
                        return
                self.recheck = False
            if self.stats.save():
                self.in_flight = self.pending.copy()
                self.deadline = now + 30
            else:
                self.recheck = True
                self.retry = now + 10

    def close(self):
        try:
            self.pump()
            end = time.monotonic() + 1
            while self.in_flight and not self.disabled and time.monotonic() < end:
                time.sleep(0.02)
                self.pump()
        finally:
            self.directory.cleanup()
