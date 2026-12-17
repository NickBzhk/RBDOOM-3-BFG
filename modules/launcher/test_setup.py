# SPDX-License-Identifier: GPL-3.0-or-later
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
import unittest
from unittest.mock import patch

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication
from setup_ui import Setup, SteamGuide, ConsoleGuide


@unittest.skipUnless(sys.platform == "darwin", "macOS setup adapter")
class SetupTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.dialog = Setup(None, "engine", "Install engine")

    def test_guide(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            status = root / "download.status"
            with patch("setup_ui.DOWNLOAD", root), patch("setup_ui.STATUS", status):
                guide = SteamGuide(None)
                self.assertIsNone(guide.base)
                with patch("setup_ui.QProcess.execute", return_value=0) as start:
                    guide.start()
                    self.assertEqual(start.call_args.args[1][:2], ["-a", "Terminal"])
                (root / "SteamCMD").mkdir()
                (root / "SteamCMD/running").write_text(str(os.getpid()))
                status.write_text("signin")
                guide.check()
                self.assertFalse(guide.action.isEnabled())
                status.write_text("incomplete")
                guide.check()
                self.assertIn("sign in to Steam", guide.note.text())
                self.assertEqual(guide.action.text(), "Try again")
                self.assertTrue(guide.action.isEnabled())
                status.write_text("ready")
                with patch("setup_ui.retail_base", return_value=root):
                    guide.check()
                self.assertEqual(guide.base, root)
                QTimer.singleShot(10, guide.action.click)
                self.assertEqual(guide.exec(), 1)

    def test_console(self):
        with patch("setup_ui.steam_roots", return_value=[]):
            guide = ConsoleGuide(None)
            with patch("setup_ui.QDesktopServices.openUrl", return_value=True) as url:
                guide.open_console()
                self.assertEqual(url.call_args.args[0].toString(), "steam://open/console")
            with patch("setup_ui.QApplication.clipboard") as clipboard:
                for depot in (208202, 208203):
                    guide.copy(depot)
                    clipboard.return_value.setText.assert_called_with(f"download_depot 208200 {depot}")
                    self.assertIn("Copied", (guide.game_button if depot == 208202 else guide.audio_button).text())
                for index, name in enumerate(("English", "German", "French", "Italian", "Spanish", "Japanese")):
                    guide.language.setCurrentIndex(index)
                    self.assertEqual(guide.language.currentText(), name)
                    guide.audio_button.click()
                    clipboard.return_value.setText.assert_called_with(f"download_depot 208200 {208203 + index}")
                    self.assertIn("Copied", guide.audio_button.text())
                    self.assertNotIn("Copied", guide.game_button.text())
                guide.reset_timer.timeout.emit()
                self.assertNotIn("Copied", guide.audio_button.text())
            QTimer.singleShot(10, guide.close_button.click)
            self.assertEqual(guide.exec(), 1)
            self.assertIsNone(guide.base)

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
