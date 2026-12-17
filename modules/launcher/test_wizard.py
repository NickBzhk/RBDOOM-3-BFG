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
        self.enterContext(patch("hd_ui.SUPPORT", root / "support"))
        self.client = self.enterContext(patch("launcher.client_files"))
        self.enterContext(patch("launcher.QSettings", return_value=self.settings))
        self.enterContext(patch("launcher.BUNDLE", None))
        self.runtime = self.enterContext(patch("launcher.fork_engine.runtime", return_value=None))
        self.enterContext(patch("launcher.QMessageBox.question", side_effect=AssertionError("Unexpected install prompt")))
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
        self.assertEqual(w.next.isEnabled(), sys.platform == "darwin")
        self.scan.return_value = [self.engine]
        w.go(1)
        self.client.side_effect = RuntimeError()
        w.next.click()
        self.assertFalse(w.steam.isEnabled())
        self.assertTrue(w.next.isEnabled())

    def test_mac_without_an_installed_engine(self):
        self.scan.return_value = []
        with patch("launcher.sys.platform", "darwin"):
            wizard = Launcher()
            wizard.next.click()
            self.assertTrue(wizard.next.isEnabled())
            self.assertEqual(wizard.next.text(), "Install engine…")
            with patch.object(wizard, "setup") as install:
                wizard.next.click()
                install.assert_called_once_with("engine")
            self.assertEqual(wizard.stack.currentIndex(), 1)

    def test_setup_bundle_reopens_with_saved_choices(self):
        wizard = Launcher()
        wizard.go(1)
        wizard.save_settings()
        with patch("launcher.BUNDLE", Path("RBDOOM Setup.app")), patch.object(Launcher, "launch") as launch:
            setup = Launcher()
            setup.begin()
            self.assertTrue(setup.isVisible())
            self.assertEqual(setup.files.currentData(), str(self.base))
            setup.next.click()
            self.assertEqual(setup.engine, self.engine)
            launch.assert_not_called()
            setup.hide()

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

    def provider(self):
        from fork_engine import LIBRARIES
        app = self.base.parent / "RBDoom3BFG.app"
        binaries = app / "Contents/MacOS"
        binaries.mkdir(parents=True)
        (binaries / "RBDoom3BFG").symlink_to(self.engine)
        for name in LIBRARIES:
            (binaries / name).touch()
        resources = app / "Contents/Resources/base"
        resources.mkdir(parents=True)
        for name in ("_rbdoom_core.pk4", "_rbdoom_global_illumination_data.pk4"):
            (resources / name).touch()
        self.scan.return_value = [app]
        self.runtime.return_value = (self.engine, self.base)
        return app

    def test_achievement_hint_follows_engine_choice(self):
        self.provider()
        w = Launcher()
        w.go(1)
        w.go(2)
        self.assertIn("achievements", w.steam_status.text())
        w.go(1)
        w.engines.setCurrentIndex(1)
        w.go(2)
        self.assertNotIn("achievements", w.steam_status.text())

    def test_default_fork_and_original_persistence(self):
        provider = self.provider()
        w = Launcher()
        w.next.click()
        self.assertTrue(w.is_fork)
        self.assertTrue(w.engine_ready())
        self.assertEqual(w.engine, provider)
        self.assertEqual(w.engines.itemText(1), "Original RBDOOM")
        w.save_settings()
        self.assertTrue(Launcher().is_fork)
        w.engines.setCurrentIndex(1)
        w.go(0)
        w.next.click()
        self.assertFalse(w.is_fork)
        w.save_settings()
        restored = Launcher()
        restored.go(1)
        self.assertFalse(restored.is_fork)
        self.assertEqual(restored.engine, provider)

    def test_install_keeps_variant(self):
        from PySide6.QtWidgets import QMessageBox
        self.enterContext(patch("launcher.sys.platform", "darwin"))
        provider = self.provider()
        for index in (0, 1):
            self.scan.return_value = []
            w = Launcher()
            w.next.click()
            w.engines.setCurrentIndex(index)
            self.assertFalse(w.engine_ready())
            self.assertEqual(w.next.text(), "Install engine…")
            self.scan.return_value = [provider]
            with patch("launcher.QMessageBox.question", return_value=QMessageBox.Yes), patch("launcher.Setup") as setup:
                setup.return_value.run.return_value = True
                w.next.click()
            self.assertEqual(w.is_fork, index == 0)
            self.assertTrue(w.engine_ready())
            self.assertEqual(w.next.text(), "Continue")

    def test_missing_fork_does_not_start_original(self):
        self.provider()
        w = Launcher()
        w.go(1)
        w.save_settings()
        self.runtime.return_value = None
        with patch.object(Launcher, "launch") as launch:
            restored = Launcher()
            restored.begin()
            launch.assert_not_called()
            self.assertEqual(restored.stack.currentIndex(), 1)
            restored.hide()

    def test_steam_default_follows_selected_folder(self):
        from shutil import copytree
        steam = copytree(self.base, self.base.parent / "Steam/base")
        self.files.return_value = {self.base: "Local", steam: "Steam"}
        w = Launcher()
        self.assertFalse(w.steam.isChecked())
        w.files.setCurrentIndex(1)
        w.next.click()
        w.next.click()
        self.assertTrue(w.steam.isChecked())
        w.go(0)
        w.files.setCurrentIndex(0)
        self.assertFalse(w.steam.isChecked())
        w.files.setCurrentIndex(1)
        w.go(2)
        w.steam.click()
        w.go(0)
        w.go(2)
        self.assertFalse(w.steam.isChecked())
        w.save_settings()
        reopened = Launcher()
        reopened.go(1)
        reopened.go(2)
        self.assertFalse(reopened.steam.isChecked())

    def test_split_steam_depot_and_unavailable_client(self):
        with patch("launcher.available_languages", return_value=["English", "French"]):
            w = Launcher()
            w.files.setCurrentIndex(1)
            w.next.click()
            self.client.side_effect = RuntimeError()
            w.next.click()
            self.assertFalse(w.steam.isEnabled())
            self.assertFalse(w.steam.isChecked())
            self.client.side_effect = None
            w.go(2)
            self.assertTrue(w.steam.isChecked())

    def test_legacy_direct_launch_preserves_local_play_until_setup(self):
        self.files.return_value = {self.base: "Steam"}
        self.settings.setValue("base", str(self.base))
        self.settings.setValue("engine", str(self.engine))
        self.settings.setValue("setupComplete", True)
        self.settings.setValue("steam", False)
        w = Launcher()
        with patch.object(w, "launch") as launch:
            w.begin()
            launch.assert_called_once()
            self.assertFalse(w.steam.isChecked())
        w.go(2)
        self.assertTrue(w.steam.isChecked())

    def test_hd_archive_restore_and_disable(self):
        from zipfile import ZipFile
        archive = self.base.parent / "sample.zip"
        with ZipFile(archive, "w") as z:
            for path in ("textures/a/b.tga", "models/a.md5mesh", "materials/a.mtr"):
                z.writestr("mod_D3HDP_Lite/" + path, b"data")
        w = Launcher()
        w.go(1)
        w.go(2)
        self.assertFalse(w.use_hd)
        w.hd.check.click()
        self.assertFalse(w.next.isEnabled())
        with patch("hd_ui.QFileDialog.getOpenFileName", return_value=(str(archive), "")), \
                patch("hd_ui.QStandardPaths.writableLocation", return_value=str(self.base.parent)), \
                patch("hd_ui.QMessageBox.warning", side_effect=AssertionError("Unexpected warning")):
            w.hd.unpack()
        self.assertTrue(w.next.isEnabled())
        w.next.click()
        self.assertIn("HD textures", w.summary.text())
        w.save_settings()
        restored = Launcher()
        restored.go(1)
        restored.go(2)
        self.assertTrue(restored.use_hd)
        self.assertEqual(restored.hd.folder, w.hd.folder)
        (w.hd.folder / "materials/a.mtr").unlink()
        restored.next.click()
        self.assertEqual(restored.stack.currentIndex(), 2)
        self.assertFalse(restored.next.isEnabled())
        restored.hd.check.click()
        self.assertTrue(restored.next.isEnabled())
        restored.save_settings()
        self.assertFalse(Launcher().use_hd)

    def test_hd_sources_and_direct_launch(self):
        import hd_pack
        from PySide6.QtWidgets import QPushButton
        self.provider()
        mod = self.base.parent / hd_pack.MOD
        for name in ("textures/a/b.jpg", "materials/a.mtr", "models/a.md5mesh"):
            path = mod / name
            path.parent.mkdir(parents=True)
            path.write_bytes(b"fixture")
        with patch("hd_ui.SUPPORT", self.base.parent):
            w = Launcher()
            w.go(1)
            w.go(2)
            w.hd.check.click()
            with patch("hd_ui.QDesktopServices.openUrl", return_value=True) as browser:
                for button in w.hd.findChildren(QPushButton):
                    if "↗" in button.text():
                        button.click()
                self.assertEqual([call.args[0].toString() for call in browser.call_args_list],
                                 [hd_pack.NEXUS, hd_pack.MODDB])
            self.assertTrue(w.hd.sources.isHidden())
            w.hd.change.click()
            self.assertFalse(w.hd.sources.isHidden())
            self.assertEqual(w.hd.folder, mod)
            w.save_settings()
        with patch("launcher.QStandardPaths.writableLocation", return_value=str(self.base.parent)):
            direct = Launcher()
            with patch.object(direct.process, "start") as start:
                direct.begin()
                args = start.call_args.args[1]
                self.assertEqual(args[args.index("fs_game") + 1], hd_pack.MOD)
                self.assertEqual(Path(args[args.index("fs_basepath") + 1]).name, "HD Runtime")
                direct.hd.check.click()
                direct.launch()
                self.assertNotIn("fs_game", start.call_args.args[1])

    def test_hd_checkbox_fits_after_keyboard_toggle(self):
        from PySide6.QtTest import QTest
        w = Launcher()
        w.show()
        w.go(1)
        w.go(2)
        self.addCleanup(w.hide)
        box = w.hd.check
        box.setFocus()
        for enabled in (False, True, False):
            if box.isChecked() != enabled:
                QTest.keyClick(box, Qt.Key.Key_Space)
            QTest.qWait(30)
            self.assertEqual(box.isChecked(), enabled)
            self.assertTrue(w.hd.rect().contains(box.geometry()))
            self.assertEqual(w.hd.details.isVisible(), enabled)
            self.assertEqual(w.next.isEnabled(), not enabled)

    def test_custom_application_name(self):
        from setup_ui import DEFAULT_NAME, PLAY_ID
        import plistlib
        with patch("launcher.BUNDLE", Path("RBDOOM Setup.app")):
            setup = Launcher()
            setup.go(1)
            setup.go(3)
            self.assertEqual(setup.app_name.text(), DEFAULT_NAME)
            for name in ("   ", "../test", ".hidden", "bad:name", "game.app", "A" * 181):
                setup.app_name.setText(name)
                self.assertFalse(setup.next.isEnabled(), name)
            setup.app_name.setText("  DOOM 3 — HD  ")
            self.assertTrue(setup.next.isEnabled())
            with patch("launcher.Setup") as install:
                install.return_value.run.return_value = False
                setup.advance()
                self.assertEqual(install.call_args.args[-3:], ("DOOM 3 — HD", DEFAULT_NAME, str(self.engine)))
                self.assertFalse(self.settings.contains("appName"))
            setup.save_settings()
            self.assertEqual(Launcher().app_name.text(), "DOOM 3 — HD")
        bundle = self.base.parent / "DOOM 3 — HD.app"
        (bundle / "Contents").mkdir(parents=True)
        (bundle / "Contents/Info.plist").write_bytes(plistlib.dumps({"CFBundleIdentifier": PLAY_ID}))
        with patch("launcher.BUNDLE", bundle), patch.object(Launcher, "launch") as start:
            direct = Launcher()
            direct.begin()
            start.assert_called_once()

    def test_achievement_channel_requires_opted_in_fork(self):
        from steam_events import ENV_KEY
        self.provider()
        w = Launcher()
        w.go(1)
        w.go(2)
        with patch("launcher.QStandardPaths.writableLocation", return_value=str(self.base.parent)), \
                patch("launcher.Session") as session, patch.object(w.process, "start"), \
                patch.dict("os.environ", {ENV_KEY: "stale"}):
            w.steam.setChecked(False)
            w.launch()
            session.assert_not_called()
            self.assertFalse(w.process.processEnvironment().contains(ENV_KEY))
            w.steam.setChecked(True)
            session.return_value.environment = {ENV_KEY: "current"}
            w.launch()
            session.assert_called_once_with(gameplay=True)
            self.assertEqual(w.process.processEnvironment().value(ENV_KEY), "current")
            w.disconnect_steam()
            w.engines.setCurrentIndex(1)
            session.return_value.environment = {}
            w.launch()
            session.assert_called_with(gameplay=False)
            self.assertFalse(w.process.processEnvironment().contains(ENV_KEY))
            w.disconnect_steam()
