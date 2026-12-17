# SPDX-License-Identifier: GPL-3.0-or-later
import os
from pathlib import Path
import shutil
import sys

from PySide6.QtCore import QLockFile, QProcess, QProcessEnvironment, QSettings, QStandardPaths, Qt, QTimer
from PySide6.QtWidgets import (QApplication, QCheckBox, QComboBox, QHBoxLayout, QFileDialog, QLabel, QMessageBox,
                               QPushButton, QVBoxLayout, QWidget)

from steam import Session
from setup_ui import Setup, BUNDLE, ConsoleGuide
from game_data import available_languages, candidates, prepare_profile, retail_base


def executable(path):
    return path / "Contents/MacOS/RBDoom3BFG" if path.suffix == ".app" else path


def installed():
    if sys.platform == "darwin":
        support = Path.home() / "Library/Application Support/RBDOOM-3-BFG"
        hd = support / "HD Runtime/RBDoom3BFG HD Engine.app"
        if executable(hd).is_file() and (support / "mod_D3HDP_Lite").is_dir():
            yield hd
        for folder in (Path("/Applications"), Path.home() / "Applications"):
            standard = folder / "RBDoom3BFG.app"
            if executable(standard).is_file():
                yield standard
    folder = Path(sys.executable if getattr(sys, "frozen", False) else __file__).resolve().parent
    for name in ("RBDoom3BFG.exe", "RBDoom3BFG", "rbdoom3bfg"):
        if (folder / name).is_file():
            yield folder / name
        found = shutil.which(name)
        if found:
            yield Path(found)


class Launcher(QWidget):
    def __init__(self):
        super().__init__()
        self.settings = QSettings()
        custom = self.settings.value("engine", "")
        self.language = self.settings.value("language", "English")
        self.saved = self.settings.value("base", "")
        self.session = None
        self.process = QProcess(self)
        self.process.setProcessChannelMode(QProcess.ProcessChannelMode.ForwardedChannels)
        self.process.finished.connect(self.finished)
        self.process.errorOccurred.connect(self.failed)
        self.process.started.connect(self.started)
        self.timer = QTimer(self)
        self.timer.setInterval(100)
        self.timer.timeout.connect(self.callbacks)

        self.setWindowTitle("RBDOOM Launcher")
        self.setFixedWidth(460)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 26, 30, 26)
        layout.setSpacing(9)
        layout.addWidget(QLabel("DOOM 3", objectName="title"))
        def picker(title, callback):
            layout.addWidget(QLabel(title))
            row = QHBoxLayout()
            box = QComboBox()
            box.setMinimumWidth(100)
            row.addWidget(box, 1)
            button = QPushButton("Browse…")
            button.clicked.connect(callback)
            row.addWidget(button)
            layout.addLayout(row)
            return box

        self.engines = picker("Engine", self.choose)
        for path in dict.fromkeys(([Path(custom)] if custom else []) + list(installed())):
            self.engines.addItem(path.name, str(path))
            self.engines.setItemData(self.engines.count()-1, str(path), Qt.ItemDataRole.ToolTipRole)
        self.files = picker("Game files", self.browse)
        self.path = QLabel()
        self.path.setTextFormat(Qt.TextFormat.PlainText)
        self.path.setWordWrap(True)
        layout.addWidget(self.path)
        hint = QLabel("Choose the DOOM 3 BFG Edition folder or its base folder. Look for _common.resources and maps/mars_city1.resources inside base.")
        hint.setWordWrap(True)
        layout.addWidget(hint)
        scan = QPushButton("Search again")
        scan.clicked.connect(lambda: self.refresh(self.files.currentData()))
        actions = QHBoxLayout()
        actions.addWidget(scan)
        if sys.platform == "darwin":
            download = QPushButton("Get files from Steam…")
            download.clicked.connect(self.steam_guide)
            actions.addWidget(download)
        layout.addLayout(actions)
        if sys.platform == "darwin":
            options = QHBoxLayout()
            self.engine_install = QPushButton("Install engine…")
            self.engine_install.clicked.connect(lambda: self.setup("engine"))
            self.engine_install.setVisible(not any(path.name == "RBDoom3BFG.app" for path in installed()))
            options.addWidget(self.engine_install)
            self.app_install = QPushButton("Install to Applications…")
            self.app_install.clicked.connect(lambda: self.setup("launcher"))
            self.app_install.setVisible(bool(BUNDLE and BUNDLE.parent not in (Path("/Applications"), Path.home() / "Applications")))
            options.addWidget(self.app_install)
            layout.addLayout(options)
        self.files.currentIndexChanged.connect(self.show_path)
        self.engines.currentIndexChanged.connect(lambda: self.refresh(self.files.currentData()))
        self.refresh(self.saved)
        layout.addSpacing(14)
        self.steam = QCheckBox("Use Steam features")
        self.steam.setChecked(self.settings.value("steam", False, bool))
        layout.addWidget(self.steam)
        layout.addWidget(QLabel("In-game status, playtime and supported overlays"))
        layout.addSpacing(10)
        self.skip = QCheckBox("Don’t show this launcher again")
        self.skip.setChecked(self.settings.value("skip", False, bool))
        layout.addWidget(self.skip)
        key = "Option" if sys.platform == "darwin" else "Alt"
        layout.addWidget(QLabel(f"Hold {key} at launch to show this window again."))
        layout.addSpacing(15)
        play = QPushButton("Play", objectName="play")
        play.setDefault(True)
        play.clicked.connect(self.launch)
        layout.addWidget(play)
        self.setStyleSheet("""
            QWidget {background:#191c21;color:#f2f4f7;font-size:15px}
            QLabel {color:#abb5c1;font-size:13px}
            QLabel#title {font-size:32px;font-weight:800;color:white}
            QCheckBox {spacing:10px}
            QPushButton {background:#2a3039;border-radius:6px;padding:10px;text-align:left}
            QPushButton:hover {background:#39404c}
            QPushButton#play {background:#eb652f;color:#140e0a;font-weight:bold;
                              font-size:17px;text-align:center;padding:13px}
            QPushButton#play:hover {background:#ff834e}
            QPushButton:focus {border:1px solid white}
        """)

    @property
    def engine(self):
        value = self.engines.currentData()
        return Path(value) if value else None

    def show_path(self):
        self.path.setText(self.files.currentData() or "No game files selected. Browse to your copy or search again.")

    def refresh(self, selected):
        self.files.clear()
        for base, source in candidates(self.engine, selected).items():
            languages = available_languages(base)
            languages.sort(key=lambda name: name != self.language)
            for language in languages or [None]:
                name = f"Steam — {language}" if language else f"{source} — {base.parent.name}"
                self.files.addItem(name, str(base))
                index = self.files.count() - 1
                self.files.setItemData(index, language, Qt.ItemDataRole.UserRole + 1)
                self.files.setItemData(index, str(base), Qt.ItemDataRole.ToolTipRole)
        if selected and self.files.findData(selected) < 0:
            self.files.setCurrentIndex(-1)
        self.show_path()

    def browse(self):
        name = QFileDialog.getExistingDirectory(self, "Choose DOOM 3 BFG Edition or base", str(Path.home()))
        if name:
            base = retail_base(Path(name))
            if base:
                self.refresh(str(base))
            else:
                QMessageBox.warning(self, "Missing game files", "Choose the installed DOOM 3 BFG Edition folder or its base folder after the download finishes. Check for _common.resources, _ordered.resources, _sound_pc.resources and maps/mars_city1.resources.")

    def choose(self):
        name, _ = QFileDialog.getOpenFileName(self, "Choose RBDoom3BFG", str(self.engine.parent if self.engine else Path.home()))
        if name:
            if self.engines.findData(name) < 0:
                self.engines.addItem(Path(name).name, name)
            self.engines.setCurrentIndex(self.engines.findData(name))

    def steam_guide(self):
        guide = ConsoleGuide(self, self.language)
        if guide.exec() and guide.base:
            self.language = guide.language.currentText()
            self.refresh(str(guide.base))
        guide.deleteLater()

    def setup(self, task):
        prompts = {
            "engine": ("Install engine", "Download and install RBDoom3BFG from Mac Source Ports in Applications? The disk image is about 1.5 GB."),
            "launcher": ("Install to Applications", "Copy this launcher to Applications? This replaces any previous version of RBDOOM Launcher there."),
        }
        title, message = prompts[task]
        if QMessageBox.question(self, title, message, QMessageBox.Yes | QMessageBox.No, QMessageBox.No) != QMessageBox.Yes:
            return
        dialog = Setup(self, task, title)
        success = dialog.run()
        dialog.deleteLater()
        if success and task == "engine":
            for path in installed():
                if path.name == "RBDoom3BFG.app":
                    if self.engines.findData(str(path)) < 0:
                        self.engines.addItem(path.name, str(path))
                    self.engines.setCurrentIndex(self.engines.findData(str(path)))
                    self.engine_install.hide()
                    break
        elif success:
            self.app_install.hide()
            QMessageBox.information(self, title, "RBDOOM Launcher is now available in Applications.")
        self.adjustSize()

    def begin(self):
        override = QApplication.queryKeyboardModifiers() & Qt.KeyboardModifier.AltModifier
        language = self.files.currentData(Qt.ItemDataRole.UserRole + 1)
        if (self.saved and self.files.currentData() and language in (None, self.language)
                and self.skip.isChecked() and not override and "--settings" not in sys.argv):
            self.launch()
        else:
            self.show()

    def launch(self):
        if self.process.state() != QProcess.ProcessState.NotRunning:
            return
        if not self.engine or not executable(self.engine).is_file():
            self.problem("Choose an installed RBDoom3BFG executable first.")
            return
        data = self.files.currentData()
        if not data or not retail_base(Path(data)):
            self.problem("Select a complete DOOM 3 BFG Edition installation under Game files.")
            return
        root = Path(QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppLocalDataLocation))
        try:
            language = self.files.currentData(Qt.ItemDataRole.UserRole + 1)
            profile = prepare_profile(Path(data), root / "Profiles",
                                      self.engine.name == "RBDoom3BFG HD Engine.app",
                                      language or "English")
        except OSError as exc:
            self.problem(f"Could not prepare the game folder. {exc}")
            return
        binary = executable(self.engine)
        env = QProcessEnvironment.systemEnvironment()
        # Do not pass PyInstaller's private library search path to the engine.
        if sys.platform.startswith("linux") and getattr(sys, "frozen", False):
            env.remove("LD_LIBRARY_PATH")
            if "LD_LIBRARY_PATH_ORIG" in os.environ:
                env.insert("LD_LIBRARY_PATH", os.environ["LD_LIBRARY_PATH_ORIG"])
        args = []
        if self.engine.name == "RBDoom3BFG HD Engine.app":
            runtime = self.engine.parent
            env.insert("ALSOFT_CONF", str(runtime / "alsoft.conf"))
            args = ["+set", "fs_basepath", str(runtime), "+set", "fs_game", "mod_D3HDP_Lite",
                    "+set", "g_aimReticleOnZoom", "1"]
        args += ["+set", "fs_savepath", str(profile)]
        if language:
            args += ["+set", "sys_lang", language.lower()]
        if self.steam.isChecked():
            try:
                self.session = Session()
            except (RuntimeError, OSError) as exc:
                self.problem(str(exc))
                return
            for key, value in self.session.environment.items():
                env.insert(key, value)
            self.timer.start()
        self.process.setProcessEnvironment(env)
        self.process.setWorkingDirectory(str(binary.parent))
        self.process.start(str(binary), args)

    def started(self):
        language = self.files.currentData(Qt.ItemDataRole.UserRole + 1)
        if language:
            self.settings.setValue("language", language)
        self.settings.setValue("base", self.files.currentData())
        self.settings.setValue("engine", str(self.engine))
        self.settings.setValue("steam", self.steam.isChecked())
        self.settings.setValue("skip", self.skip.isChecked())
        self.settings.sync()
        self.hide()

    def callbacks(self):
        if self.session:
            self.session.pump()

    def disconnect_steam(self):
        self.timer.stop()
        if self.session:
            self.session.close()
            self.session = None

    def failed(self, error):
        if error == QProcess.ProcessError.FailedToStart:
            self.problem("Could not start the game. Check the selected file and its permissions.")

    def finished(self, code, status):
        self.disconnect_steam()
        if code or status == QProcess.ExitStatus.CrashExit:
            self.problem("The game stopped unexpectedly. Check the game files or try without Steam.")
        else:
            QApplication.quit()

    def problem(self, message):
        self.disconnect_steam()
        self.show()
        QMessageBox.warning(self, "Could not launch DOOM 3", message)

    def closeEvent(self, event):
        if self.process.state() == QProcess.ProcessState.NotRunning:
            QApplication.quit()
        else:
            event.ignore()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setOrganizationName("NickBzhk")
    app.setApplicationName("RBDOOM Launcher")
    app.setQuitOnLastWindowClosed(False)
    root = Path(QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppLocalDataLocation))
    root.mkdir(parents=True, exist_ok=True)
    lock = QLockFile(str(root / "launcher.lock"))
    if not lock.tryLock(0):
        QMessageBox.information(None, "RBDOOM Launcher", "The launcher or game is already running.")
        sys.exit(1)
    window = Launcher()
    app.aboutToQuit.connect(window.disconnect_steam)
    app.aboutToQuit.connect(lock.unlock)
    QTimer.singleShot(0, window.begin)
    sys.exit(app.exec())
