# SPDX-License-Identifier: GPL-3.0-or-later
import os
import unittest
from unittest.mock import patch

import steam


class SteamTests(unittest.TestCase):
    @patch("steam.sys.platform", "darwin")
    @patch("steam.subprocess.run")
    def test_overlay_identity_is_scoped_to_game(self, verify):
        verify.return_value.returncode = 0
        with patch.dict(os.environ, SteamGameId="other", SteamOverlayGameId="other"):
            _, env = steam.client_files()
            for key in ("SteamGameId", "SteamOverlayGameId"):
                self.assertEqual(env[key], str(steam.APP_ID))
                self.assertEqual(os.environ[key], "other")
            self.assertTrue(env["DYLD_INSERT_LIBRARIES"].endswith("/gameoverlayrenderer.dylib"))
