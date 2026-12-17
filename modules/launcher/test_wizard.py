# SPDX-License-Identifier: GPL-3.0-or-later
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from PySide6.QtCore import QSettings, Qt
from PySide6.QtWidgets import QApplication
from game_data import REQUIRED
from launcher import Launcher


class WizardTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.settings = QSettings(str(root / "wizard.ini"), QSettings.IniFormat)
        self.base = root / "base"
        for name in REQUIRED:
            path = self.base / name
            path.parent.mkdir(exist_ok=True, parents=True)
            path.write_bytes(b"fixture")
        self.engine = Path(sys.executable)
        self.scan = self.enterContext(patch("launcher.installed", return_value=[self.engine]))
        self.files = self.enterContext(patch("launcher.candidates", return_value={self.base: "Local"}))
        self.client = self.enterContext(patch("launcher.client_files"))
        self.enterContext(patch("launcher.QSettings", return_value=self.settings))
        self.enterContext(patch("launcher.BUNDLE", None))
        self.enterContext(patch("launcher.QApplication.queryKeyboardModifiers",
                                return_value=Qt.KeyboardModifier.NoModifier))

    def test_order_and_revalidation(self):
        w = Launcher()
        self.scan.assert_not_called()
        self.assertFalse(w.tabs[2].isEnabled())
        w.next.click()
        self.scan.assert_called_once()
        self.assertEqual(w.stack.currentIndex(), 1)
        self.client.assert_not_called()
        w.next.click()
        self.client.assert_called_once()
        w.next.click()
        self.assertEqual(w.stack.currentIndex(), 3)
        self.assertFalse(self.settings.contains("setupComplete"))
        (self.base / REQUIRED[0]).unlink()
        w.next.click()
        self.assertEqual(w.stack.currentIndex(), 0)
        self.assertFalse(w.next.isEnabled())

    def test_missing_components(self):
        self.files.return_value = {}
        w = Launcher()
        self.assertFalse(w.next.isEnabled())
        self.files.return_value = {self.base: "Local"}
        w.go(0)
        self.scan.return_value = []
        w.next.click()
        self.assertFalse(w.next.isEnabled())
        self.scan.return_value = [self.engine]
        w.go(1)
        self.client.side_effect = RuntimeError()
        w.next.click()
        self.assertFalse(w.steam.isEnabled())
        self.assertTrue(w.next.isEnabled())

    def test_direct_start_and_setup_override(self):
        w = Launcher()
        w.go(1)
        w.save_settings()
        with patch.object(Launcher, "launch") as launch:
            Launcher().begin()
            launch.assert_called_once()
            with patch.object(sys, "argv", ["setup", "--settings"]):
                setup = Launcher()
                setup.begin()
                self.assertTrue(setup.isVisible())
                setup.hide()
            self.settings.setValue("engine", "/missing")
            missing = Launcher()
            missing.begin()
            self.assertEqual(missing.stack.currentIndex(), 1)
            launch.assert_called_once()
            missing.hide()
