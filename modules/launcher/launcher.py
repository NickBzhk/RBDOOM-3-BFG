# SPDX-License-Identifier: GPL-3.0-or-later
import os
from pathlib import Path
import shutil
import sys

from PySide6.QtCore import QLockFile, QProcess, QProcessEnvironment, QSettings, QStandardPaths, Qt, QTimer
from PySide6.QtWidgets import (QApplication, QCheckBox, QComboBox, QHBoxLayout, QFileDialog, QLabel, QLineEdit, QMessageBox,
                               QPushButton, QStackedWidget, QVBoxLayout, QWidget)

import fork_engine
import hd_pack
from hd_ui import HDOptions
from steam import Session, client_files
from steam_events import ENV_KEY
from setup_ui import Setup, BUNDLE, ConsoleGuide, DEFAULT_NAME, installed_game, valid_name
from game_data import available_languages, candidates, prepare_profile, retail_base


def executable(path):
    return path / "Contents/MacOS/RBDoom3BFG" if path.suffix == ".app" else path


def valid_engine(path):
    return bool(path and executable(path).is_file() and os.access(executable(path), os.X_OK))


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
        self.custom = self.settings.value("engine", "")
        self.install_needed = bool(BUNDLE and not installed_game(BUNDLE))
        self.previous_name = self.settings.value("appName", DEFAULT_NAME)
        self.fork = fork_engine.runtime(BUNDLE)
        self.provider = None
        self.saved_kind = self.settings.value("engineKind", "")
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

        self.setWindowTitle("DOOM 3 BFG Setup")
        self.setFixedWidth(520)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(14)
        self.stage = QLabel(objectName="stage")
        layout.addWidget(self.stage)
        self.steps = QHBoxLayout()
        self.steps.setSpacing(6)
        layout.addLayout(self.steps)
        self.stack = QStackedWidget()
        layout.addWidget(self.stack)
        self.tabs = []

        def page(title, heading):
            index = len(self.tabs)
            tab = QPushButton(title, objectName="tab")
            tab.clicked.connect(lambda checked=False: self.go(index))
            self.tabs.append(tab)
            self.steps.addWidget(tab)
            widget = QWidget()
            self.stack.addWidget(widget)
            column = QVBoxLayout(widget)
            column.setContentsMargins(0, 6, 0, 4)
            column.setSpacing(12)
            column.setAlignment(Qt.AlignmentFlag.AlignTop)
            column.addWidget(QLabel(heading, objectName="title"))
            return column

        def note(column, text=""):
            label = QLabel(text)
            label.setTextFormat(Qt.TextFormat.PlainText)
            label.setWordWrap(True)
            column.addWidget(label)
            return label

        def picker(column, callback):
            row = QHBoxLayout()
            box = QComboBox()
            box.setMinimumWidth(100)
            row.addWidget(box, 1)
            button = QPushButton("Browse…")
            button.clicked.connect(callback)
            row.addWidget(button)
            column.addLayout(row)
            return box

        files = page("1  Files", "Find your game files")
        note(files, "Select a copy or browse to DOOM 3 BFG Edition or its base folder.")
        self.files = picker(files, self.browse)
        self.files.setPlaceholderText("Choose game files")
        self.path = note(files)
        actions = QHBoxLayout()
        scan = QPushButton("Search again")
        scan.clicked.connect(lambda: self.refresh(self.files.currentData()))
        actions.addWidget(scan)
        if sys.platform == "darwin":
            download = QPushButton("Get files from Steam…")
            download.clicked.connect(self.steam_guide)
            actions.addWidget(download)
        files.addLayout(actions)

        engine = page("2  Engine", "Choose the game engine")
        self.engine_hint = note(engine)
        self.engines = picker(engine, self.choose)
        self.engines.setPlaceholderText("Choose an engine")
        if self.custom and valid_engine(Path(self.custom)):
            saved = Path(self.custom)
            if self.fork and (self.saved_kind == "fork" or
                              (not self.saved_kind and saved.name == "RBDoom3BFG.app")):
                self.provider = saved
                self.engines.addItem("RBDOOM Fork (recommended)", "@fork")
            else:
                self.engines.addItem(saved.name, self.custom)
            self.engines.setCurrentIndex(0)
        self.engine_path = note(engine)
        rescan = QPushButton("Search again")
        rescan.clicked.connect(lambda: self.go(1))
        engine.addWidget(rescan)
        if sys.platform == "darwin":
            self.engine_install = QPushButton("Install engine…")
            self.engine_install.clicked.connect(lambda: self.setup("engine"))
            self.engine_install.hide()
            engine.addWidget(self.engine_install)

        options = page("3  Options", "Launch options")
        self.steam = QCheckBox("Use Steam features")
        self.steam.setAttribute(Qt.WidgetAttribute.WA_LayoutUsesWidgetRect)
        self.steam_choices = {}
        if self.saved and self.settings.value("steamExplicit", False, bool):
            self.steam_choices[self.saved] = self.settings.value("steam", False, bool)
        self.steam.clicked.connect(self.remember_steam_choice)
        options.addWidget(self.steam)
        self.steam_status = note(options)
        self.steam_status.setContentsMargins(29, 0, 0, 6)
        self.hd = HDOptions(self.settings)
        options.addWidget(self.hd)
        self.hd.changed.connect(self.update_steps)
        self.hd.changed.connect(lambda: QTimer.singleShot(0, self.adjustSize))
        review = page("4  Finish", "Review your setup")
        self.summary = note(review)
        self.summary.setStyleSheet("font-size:15px; color:white")
        if self.install_needed:
            name_label = note(review, "App name in Applications")
            self.app_name = QLineEdit(self.previous_name)
            self.app_name.setAccessibleName(name_label.text())
            name_label.setBuddy(self.app_name)
            self.app_name.setStyleSheet("background:#292f38; padding:8px; border-radius:5px")
            review.addWidget(self.app_name)
            self.name_hint = note(review)
            self.app_name.textChanged.connect(self.update_steps)
        else:
            note(review, "Save these settings to start the game directly next time.")
        footer = QHBoxLayout()
        self.back = QPushButton("Back")
        self.back.clicked.connect(lambda: self.go(self.stack.currentIndex() - 1))
        footer.addWidget(self.back)
        footer.addStretch()
        self.next = QPushButton(objectName="play")
        self.next.setDefault(True)
        self.next.setMinimumWidth(155)
        self.next.clicked.connect(self.advance)
        footer.addWidget(self.next)
        layout.addLayout(footer)
        self.setStyleSheet("""
            QWidget {background:#191c21;color:#f2f4f7;font-size:15px}
            QLabel {color:#c2cbd6;font-size:14px}
            QLabel#title {font-size:25px;font-weight:700;color:white}
            QLabel#stage {font-size:13px;font-weight:bold;color:#ff925e}
            QCheckBox {spacing:10px}
            QPushButton {background:#2a3039;border-radius:6px;padding:10px;text-align:left}
            QPushButton:hover {background:#39404c}
            QPushButton#tab {font-size:13px;text-align:center;padding:9px 3px}
            QPushButton#tab:checked {background:#61331f;color:#ffc4a1;font-weight:bold}
            QPushButton#play {background:#eb652f;color:#140e0a;font-weight:bold;
                              font-size:16px;text-align:center;padding:12px}
            QPushButton#play:hover {background:#ff834e}
            QPushButton:disabled, QPushButton#play:disabled {background:#242830;color:#87929f}
            QPushButton:focus {border:1px solid white}
        """)
        for tab in self.tabs:
            tab.setCheckable(True)
        self.files.currentIndexChanged.connect(self.show_path)
        self.engines.currentIndexChanged.connect(self.update_steps)
        self.unlocked = 0
        self.go(0)

    def valid_files(self):
        data = self.files.currentData()
        if not data or not retail_base(Path(data)):
            return False
        language = self.files.currentData(Qt.ItemDataRole.UserRole + 1)
        return not language or language in available_languages(Path(data))

    def update_steps(self):
        index = self.stack.currentIndex()
        valid = self.valid_files()
        ready = self.engine_ready()
        self.engines.setToolTip(str(self.engine or ""))
        install = index == 1 and sys.platform == "darwin" and not ready
        if self.is_fork:
            hint = "Uses our engine and shaders with Mac Source Ports resources."
        elif self.engine and self.engine.name == "RBDoom3BFG.app":
            hint = "Runs the original Mac Source Ports engine."
        else:
            hint = "Choose an installed engine or browse to one."
        self.engine_hint.setText(hint)
        if ready:
            component = "Resources" if self.is_fork else "Engine"
            status = f"{component} found in {self.engine.parent.name}."
        elif self.is_fork and self.provider:
            status = "Missing resources. Browse to a complete RBDoom3BFG.app."
        else:
            status = "Install Mac Source Ports to continue." if install else "No engine found."
        self.engine_path.setText(status)
        if sys.platform == "darwin":
            self.engine_install.setVisible(ready and self.provider is None)
        self.stage.setText(f"RBDOOM    /    STEP {index + 1} OF 4")
        self.back.setVisible(index > 0)
        finish = "Install to Applications" if self.install_needed else "Save settings"
        self.next.setText("Install engine…" if install else finish if index == 3 else "Continue")
        self.hd.setVisible(not self.legacy_hd)
        self.next.setEnabled(valid and (index == 0 or ready or install) and (index < 2 or self.hd_ready))
        for i, tab in enumerate(self.tabs):
            tab.setChecked(index == i)
            tab.setEnabled(i == 0 or (i <= self.unlocked and valid and (i == 1 or ready)) and (i < 3 or self.hd_ready))
        if index == 3:
            if self.install_needed:
                name = self.app_name.text().strip()
                if not valid_name(name):
                    self.next.setEnabled(False)
                    hint = "Enter a short name without /, : or the .app extension."
                elif name != self.previous_name:
                    hint = f"Replaces {self.previous_name}. Your saves stay in place."
                else:
                    hint = "Open this app to play. Run Setup again to make changes."
                self.name_hint.setText(hint)
            steam = "Steam enabled" if self.steam.isChecked() else "Local play"
            graphics = "HD textures" if self.use_hd or self.legacy_hd else "Original textures"
            self.summary.setText(f"Game files    {self.files.currentText()}\n\nEngine    {self.engines.currentText()}\n\n{graphics}    ·    {steam}")

    @property
    def is_fork(self):
        return self.engines.currentData() == "@fork"

    def engine_ready(self):
        if not valid_engine(self.engine):
            return False
        return not self.is_fork or bool(self.fork and fork_engine.compatible(self.engine))

    def scan_engines(self, preferred=None):
        current = preferred or self.engines.currentData()
        paths = list(installed())
        paths.sort(key=lambda path: path.name == "RBDoom3BFG HD Engine.app")
        if self.engine:
            paths.insert(0, self.engine)
        if preferred and preferred != "@fork":
            paths.insert(0, Path(preferred))
        paths = [p for p in dict.fromkeys(paths) if valid_engine(p)]
        self.provider = next((p for p in paths if fork_engine.compatible(p)), None)
        self.engines.blockSignals(True)
        self.engines.clear()
        if self.fork:
            self.engines.addItem("RBDOOM Fork (recommended)", "@fork")
        for path in paths:
            label = "Original RBDOOM" if path.name == "RBDoom3BFG.app" else path.name
            self.engines.addItem(label, str(path))
            self.engines.setItemData(self.engines.count()-1, str(path), Qt.ItemDataRole.ToolTipRole)
        if self.fork and not any(p.name == "RBDoom3BFG.app" for p in paths):
            self.engines.addItem("Original RBDOOM", "@original")
        if current == "@original" and self.provider:
            current = str(self.provider)
        if self.engines.count():
            self.engines.setCurrentIndex(max(0, self.engines.findData(current)))
        self.engines.blockSignals(False)

    @property
    def legacy_hd(self):
        return bool(self.engine and self.engine.name == "RBDoom3BFG HD Engine.app")

    @property
    def use_hd(self):
        return not self.legacy_hd and self.hd.check.isChecked()

    @property
    def hd_ready(self):
        return not self.use_hd or self.hd.folder is not None

    def go(self, index):
        if index > 0 and not self.valid_files():
            index = 0
        elif index > 1 and not self.engine_ready():
            index = 1
        if index >= 2:
            self.hd.refresh()
            if not self.hd_ready:
                index = 2
        if index == 0:
            self.refresh(self.files.currentData() or self.saved)
        elif index == 1:
            self.scan_engines()
        elif index in (2, 3):
            try:
                client_files()
                self.steam_status.setText(
                    "Unlock achievements, track playtime and show your in-game status."
                    if self.is_fork else "Track playtime and show your in-game status."
                )
                self.steam.setEnabled(True)
                self.apply_steam_choice()
            except (RuntimeError, OSError):
                self.steam_status.setText("Steam unavailable. Continue to play locally.")
                self.steam.setChecked(False)
                self.steam.setEnabled(False)
        self.unlocked = max(self.unlocked, index)
        self.stack.setCurrentIndex(index)
        self.update_steps()
        if index < 3 and self.next.isEnabled():
            self.next.setFocus()
        elif index == 3:
            self.back.setFocus()

    def advance(self):
        index = self.stack.currentIndex()
        if not self.valid_files():
            self.go(0)
            self.show_path()
        elif index == 1 and sys.platform == "darwin" and not self.engine_ready():
            self.setup("engine")
        elif index > 0 and not self.engine_ready():
            self.go(1)
        elif index == 3:
            self.hd.refresh()
            if not self.hd_ready:
                self.go(2)
                return
            if self.install_needed:
                name = self.app_name.text().strip()
                if not valid_name(name):
                    return
                dialog = Setup(self, "launcher", "Installing game…", name, self.previous_name,
                               str(self.engine))
                success = dialog.run()
                dialog.deleteLater()
                if not success:
                    return
            self.save_settings()
            if self.settings.status() != QSettings.Status.NoError:
                self.problem("Could not save your settings. Check folder permissions and try again.")
                return
            label = self.settings.value("appName", DEFAULT_NAME)
            message = (f"Open {label} in Applications to play. Run RBDOOM Setup again to change settings."
                       if BUNDLE else "Open the app again to play.")
            QMessageBox.information(self, "Setup complete", message)
            self.close()
        else:
            self.go(index + 1)

    @property
    def engine(self):
        value = self.engines.currentData()
        if value == "@fork":
            return self.provider
        return Path(value) if value and value != "@original" else None

    def remember_steam_choice(self, checked):
        self.steam_choices[self.files.currentData()] = checked

    def apply_steam_choice(self):
        base = self.files.currentData()
        default = bool(self.files.currentData(Qt.ItemDataRole.UserRole + 2))
        self.steam.setChecked(self.steam_choices.get(base, default))

    def show_path(self):
        self.apply_steam_choice()
        language = self.files.currentData(Qt.ItemDataRole.UserRole + 1)
        if language:
            self.language = language
        self.files.setToolTip(self.files.currentData() or "")
        if self.valid_files():
            self.path.setText("Game files found." if language else f"Found in {self.files.currentData()}")
        elif self.files.count():
            self.path.setText("Previous folder unavailable. Select another copy.")
        else:
            self.path.setText("Look for _common.resources and maps/mars_city1.resources inside base.")
        self.update_steps()

    def refresh(self, selected):
        self.files.blockSignals(True)
        self.files.clear()
        for base, source in candidates(self.engine, selected).items():
            languages = available_languages(base)
            languages.sort(key=lambda name: name != self.language)
            for language in languages or [None]:
                name = f"Steam — {language}" if language else f"{source} — {base.parent.name}"
                self.files.addItem(name, str(base))
                index = self.files.count() - 1
                self.files.setItemData(index, language, Qt.ItemDataRole.UserRole + 1)
                from_steam = bool(language) or source in ("Steam", "Steam download")
                self.files.setItemData(index, from_steam, Qt.ItemDataRole.UserRole + 2)
                self.files.setItemData(index, str(base), Qt.ItemDataRole.ToolTipRole)
        if self.files.count():
            self.files.setCurrentIndex(self.files.findData(selected) if selected else 0)
        self.files.setPlaceholderText("Select a copy" if self.files.count() else "No game files found")
        self.files.blockSignals(False)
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
            if not valid_engine(Path(name)):
                QMessageBox.warning(self, "Invalid engine", "Select an executable RBDoom3BFG application.")
                return
            keep_fork = self.is_fork and fork_engine.compatible(Path(name))
            self.scan_engines(name)
            if keep_fork:
                self.engines.setCurrentIndex(self.engines.findData("@fork"))
            self.update_steps()

    def steam_guide(self):
        guide = ConsoleGuide(self, self.language)
        if guide.exec() and guide.base:
            self.language = guide.language.currentText()
            self.refresh(str(guide.base))
            self.next.setFocus()
        guide.deleteLater()

    def setup(self, task):
        prompts = {
            "engine": ("Install engine", "Download and install RBDoom3BFG from Mac Source Ports in Applications? The disk image is about 1.5 GB."),
        }
        title, message = prompts[task]
        if QMessageBox.question(self, title, message, QMessageBox.Yes | QMessageBox.No, QMessageBox.No) != QMessageBox.Yes:
            return
        dialog = Setup(self, task, title)
        success = dialog.run()
        dialog.deleteLater()
        if success:
            keep_fork = self.is_fork
            self.scan_engines()
            if not keep_fork and self.provider:
                self.engines.setCurrentIndex(self.engines.findData(str(self.provider)))
            self.update_steps()
            if not self.provider:
                QMessageBox.warning(self, "Missing resources",
                                    "Select a complete Mac Source Ports installation with Browse…")
        self.adjustSize()

    def begin(self):
        override = QApplication.queryKeyboardModifiers() & Qt.KeyboardModifier.AltModifier
        configured = self.settings.value("setupComplete", False, bool)
        matched = (self.valid_files() and self.saved == self.files.currentData()
                   and self.files.currentData(Qt.ItemDataRole.UserRole + 1) in
                   (None, self.settings.value("language", "English")))
        engine_ok = (self.engine_ready() and str(self.engine) == self.custom
                     and (self.saved_kind != "fork" or self.is_fork))
        if configured and matched and engine_ok:
            self.unlocked = 3
            self.update_steps()
        if configured and matched and not engine_ok and not self.install_needed:
            self.go(1)
        if (configured and matched and engine_ok and not self.install_needed
                and not override and "--settings" not in sys.argv):
            # Direct play honors the last completed setup, including older installs.
            self.steam.setChecked(self.settings.value("steam", False, bool))
            self.launch()
        else:
            self.show()

    def launch(self):
        if self.process.state() != QProcess.ProcessState.NotRunning:
            return
        if not self.engine_ready():
            self.go(1)
            self.problem("Choose an installed RBDoom3BFG executable first.")
            return
        data = self.files.currentData()
        if not self.valid_files():
            self.go(0)
            self.problem("Select a complete DOOM 3 BFG Edition installation under Game files.")
            return
        self.hd.refresh()
        if not self.hd_ready:
            self.go(2)
            self.show()
            return
        root = Path(QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppLocalDataLocation))
        try:
            language = self.files.currentData(Qt.ItemDataRole.UserRole + 1)
            profiles = root / ("ForkProfiles" if self.is_fork else "Profiles")
            profile = prepare_profile(Path(data), profiles,
                                      self.legacy_hd,
                                      language or "English", isolated=self.is_fork,
                                      visuals=self.hd.folder if self.use_hd else None)
        except OSError as exc:
            self.problem(f"Could not prepare the game folder. {exc}")
            return
        binary = executable(self.engine)
        env = QProcessEnvironment.systemEnvironment()
        env.remove(ENV_KEY)
        # Do not pass PyInstaller's private library search path to the engine.
        if sys.platform.startswith("linux") and getattr(sys, "frozen", False):
            env.remove("LD_LIBRARY_PATH")
            if "LD_LIBRARY_PATH_ORIG" in os.environ:
                env.insert("LD_LIBRARY_PATH", os.environ["LD_LIBRARY_PATH_ORIG"])
        args = []
        if self.is_fork:
            binary, shaders = self.fork
            try:
                args = fork_engine.configure(self.engine, shaders, profile, env)
            except OSError as exc:
                self.problem(f"Could not connect the fork shaders. {exc}")
                return
        elif self.engine.name == "RBDoom3BFG HD Engine.app":
            runtime = self.engine.parent
            env.insert("ALSOFT_CONF", str(runtime / "alsoft.conf"))
            args = ["+set", "fs_basepath", str(runtime), "+set", "fs_game", "mod_D3HDP_Lite",
                    "+set", "g_aimReticleOnZoom", "1"]
        if self.use_hd:
            try:
                runtime = hd_pack.runtime(profile, self.engine)
            except OSError as exc:
                self.go(2)
                self.problem(f"Could not prepare HD textures. {exc}")
                return
            args = ["+set", "fs_basepath", str(runtime), "+set", "fs_game", hd_pack.MOD,
                    "+set", "com_productionMode", "0"]
        args += ["+set", "fs_savepath", str(profile)]
        if language:
            args += ["+set", "sys_lang", language.lower()]
        if self.steam.isChecked():
            try:
                self.session = Session(gameplay=self.is_fork)
            except (RuntimeError, OSError) as exc:
                self.go(2)
                self.problem(str(exc))
                return
            for key, value in self.session.environment.items():
                env.insert(key, value)
            self.timer.start()
        self.process.setProcessEnvironment(env)
        self.process.setWorkingDirectory(str(binary.parent))
        self.process.start(str(binary), args)

    def save_settings(self):
        if self.install_needed:
            self.settings.setValue("appName", self.app_name.text().strip())
        self.settings.setValue("setupComplete", True)
        language = self.files.currentData(Qt.ItemDataRole.UserRole + 1)
        if language:
            self.settings.setValue("language", language)
        self.settings.setValue("base", self.files.currentData())
        self.settings.setValue("engine", str(self.engine))
        self.settings.setValue("engineKind", "fork" if self.is_fork else "installed")
        self.settings.setValue("hdEnabled", self.use_hd)
        self.settings.setValue("hdFolder", self.hd.path)
        self.settings.setValue("steam", self.steam.isChecked())
        self.settings.setValue("steamExplicit", self.steam.isEnabled() and
                               self.files.currentData() in self.steam_choices)
        self.settings.remove("skip")
        self.settings.sync()

    def started(self):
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
            self.go(1)
            self.problem("Could not start the game. Check the selected file and its permissions.")

    def finished(self, code, status):
        self.disconnect_steam()
        if code or status == QProcess.ExitStatus.CrashExit:
            self.go(0)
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
