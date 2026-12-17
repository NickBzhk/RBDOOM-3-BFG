# SPDX-License-Identifier: GPL-3.0-or-later
import sys
import unittest
from unittest.mock import patch

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication
from setup_ui import Setup, SteamGuide


@unittest.skipUnless(sys.platform == "darwin", "macOS setup adapter")
class SetupTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.dialog = Setup(None, "engine", "Install engine")

    def test_guide(self):
        guide = SteamGuide(None)
        self.assertIsNone(guide.base)
        with patch("setup_ui.QProcess.startDetached", return_value=(True, 1)) as start:
            guide.open_console()
            self.assertEqual(start.call_args.args[0], "/bin/bash")
        QTimer.singleShot(10, guide.close_button.click)
        QTimer.singleShot(500, guide.reject)
        self.assertEqual(guide.exec(), 1)

    def test_run(self):
        with patch("setup_ui.command", return_value=["-c", "exit 0"]):
            self.assertTrue(self.dialog.run())

    def test_cancel(self):
        with patch("setup_ui.command", return_value=["-c", "sleep 5"]):
            QTimer.singleShot(100, self.dialog.reject)
            self.assertFalse(self.dialog.run())
            self.assertTrue(self.dialog.cancelled)

    def test_failure(self):
        with patch("setup_ui.command", return_value=["-c", "exit 1"]):
            QTimer.singleShot(300, self.dialog.reject)
            self.assertFalse(self.dialog.run())
            self.assertIn("Setup failed", self.dialog.label.text())
