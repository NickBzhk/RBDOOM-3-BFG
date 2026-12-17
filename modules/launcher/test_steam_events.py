# SPDX-License-Identifier: GPL-3.0-or-later
"""No Steam client, account or SDK is used in these tests."""
import ctypes as c
import struct
import unittest
from unittest.mock import Mock, call, patch

from steam_events import GameplayEvents, SteamStats, STATS_STORED


class EventTests(unittest.TestCase):
    def setUp(self):
        self.stats = Mock()
        self.stats.stored.return_value = None
        self.stats.unlocked.return_value = False
        self.stats.unlock.return_value = self.stats.save.return_value = True
        self.authorized = Mock(return_value=True)
        self.events = GameplayEvents(self.stats, self.authorized)
        self.addCleanup(self.events.directory.cleanup)

    def earn(self, *ids):
        flags = bytearray(66)
        for i in ids:
            flags[i] = 1
        self.events.path.write_bytes(flags)
        self.events.pump()

    def test_only_game_ids_and_confirmed_batch(self):
        self.events.pump()
        self.stats.unlock.assert_not_called()
        self.earn(0, 14, 52, 65)
        self.events.pump()
        self.assertEqual(self.stats.unlock.call_args_list, [call(b"ach_14"), call(b"ach_52"), call(b"ach_65")])
        self.stats.save.assert_called_once()
        self.assertFalse(self.events.done)
        self.stats.stored.return_value = self.stats.unlocked.return_value = True
        self.events.pump()
        self.assertEqual(self.events.done, {b"ach_14", b"ach_52", b"ach_65"})
        self.events.close()
        self.assertFalse(self.events.path.exists())
        self.stats.save.assert_called_once()

    def test_existing_or_unreadable_achievement(self):
        self.stats.unlocked.side_effect = [True, None]
        self.earn(1, 2)
        self.stats.unlock.assert_not_called()
        self.stats.save.assert_not_called()

    def test_account_change_stops_forwarding(self):
        self.authorized.return_value = False
        with self.assertLogs(level="WARNING"):
            self.earn(13)
        self.authorized.return_value = True
        self.events.pump()
        self.stats.unlock.assert_not_called()

    @patch("steam_events.time.monotonic")
    def test_retry_failed_store_and_callback(self, now):
        now.return_value = 5
        self.stats.save.side_effect = [False, True, True]
        self.earn(13)
        self.events.pump()
        self.stats.save.assert_called_once()
        now.return_value = 16
        self.events.pump()
        self.stats.stored.return_value = False
        with self.assertLogs(level="WARNING"):
            self.events.pump()
        self.assertFalse(self.events.done)
        now.return_value = 27
        self.events.pump()
        self.stats.stored.return_value = self.stats.unlocked.return_value = True
        self.events.pump()
        self.assertEqual(self.events.done, {b"ach_13"})
        self.assertEqual(self.stats.save.call_count, 3)

    def test_final_event_is_flushed_at_exit(self):
        self.events.path.write_bytes(bytes(64) + bytes([1, 0]))
        self.stats.stored.side_effect = [None, True]
        self.stats.unlocked.side_effect = [False, True]
        self.events.close()
        self.stats.unlock.assert_called_once_with(b"ach_64")
        self.assertEqual(self.events.done, {b"ach_64"})

    def test_dispatch_checks_app_and_result_and_releases_callbacks(self):
        functions = {}
        def api(name, *_):
            functions[name] = Mock()
            return functions[name]
        stats = SteamStats(api, 208200)
        for app, code, expected in [(480, 1, None), (208200, 2, False), (208200, 1, True)]:
            payload = c.create_string_buffer(struct.pack("=Qi", app, code))
            def receive(pipe, msg):
                msg._obj.kind = STATS_STORED
                msg._obj.data = c.addressof(payload)
                msg._obj.size = 12
                stats.next.side_effect = None
                stats.next.return_value = False
                return True
            stats.next.side_effect = receive
            self.assertIs(stats.stored(), expected)
        self.assertEqual(stats.release.call_count, 3)
