# SPDX-License-Identifier: GPL-3.0-or-later
"""Keep Steam login and game downloads inside the official Valve client."""
import os
from pathlib import Path
import signal
import plistlib
import sys

from PySide6.QtCore import QProcess, QTimer, QUrl, Qt
from PySide6.QtGui import QDesktopServices
from game_data import LANGUAGES, depot_roots, depot_state, steam_roots
from PySide6.QtWidgets import QApplication, QComboBox, QDialog, QLabel, QProgressBar, QPushButton, QVBoxLayout

ROOT = Path(__file__).resolve().parent
FROZEN = getattr(sys, "frozen", False)
BUNDLE = Path(sys.executable).parents[2] if FROZEN and sys.platform == "darwin" else None


DEFAULT_NAME = "DOOM 3 BFG"
PLAY_ID = "io.github.nickbzhk.rbdoom-play"


def installed_game(bundle):
    try:
        with (bundle / "Contents/Info.plist").open("rb") as f:
            return plistlib.load(f).get("CFBundleIdentifier") == PLAY_ID
    except (OSError, plistlib.InvalidFileException):
        return False


def valid_name(name):
    return (bool(name) and len(name.encode()) <= 180 and not name.startswith(".")
            and not name.lower().endswith(".app")
            and all(c.isprintable() and c not in "/:" for c in name))


def command(task, *args):
    return [str(ROOT / "install-mac.sh"), task, str(BUNDLE), *args]


class Setup(QDialog):
    def __init__(self, parent, task, title, *args):
        super().__init__(parent)
        self.task = task
        self.args = args
        self.setWindowTitle(title)
        self.setFixedWidth(400)
        self.cancelled = False
        self.failure = "Setup failed. Check your internet connection, disk space and folder permissions."
        if task == "launcher":
            self.failure = "Could not install the app. Check the name, free space and Applications permissions."
        layout = QVBoxLayout(self)
        self.label = QLabel(title)
        self.label.setWordWrap(True)
        layout.addWidget(self.label)
        self.bar = QProgressBar()
        self.bar.setRange(0, 0)
        layout.addWidget(self.bar)
        self.button = QPushButton("Cancel")
        self.button.clicked.connect(self.reject)
        layout.addWidget(self.button)
        self.job = QProcess(self)
        self.job.setUnixProcessParameters(QProcess.UnixProcessFlag.CreateNewSession)
        self.job.setStandardOutputFile(QProcess.nullDevice())
        self.job.setStandardErrorFile(QProcess.nullDevice())
        self.job.finished.connect(self.finished_job)
        self.job.errorOccurred.connect(self.error)

    def run(self):
        self.job.start("/bin/bash", command(self.task, *self.args))
        return self.exec() == QDialog.DialogCode.Accepted

    def error(self, error):
        if error == QProcess.ProcessError.FailedToStart:
            self.finished_job(1)

    def reject(self):
        if self.job.state() == QProcess.ProcessState.NotRunning:
            super().reject()
            return
        self.cancelled = True
        self.button.setEnabled(False)
        self.label.setText("Cancelling…")
        if self.job.processId() > 0:
            try:
                os.killpg(self.job.processId(), signal.SIGTERM)
            except ProcessLookupError:
                self.job.terminate()
        else:
            self.job.terminate()

    def finished_job(self, code, status=QProcess.ExitStatus.NormalExit):
        if self.cancelled:
            super().reject()
        elif code == 0 and status == QProcess.ExitStatus.NormalExit:
            self.accept()
        else:
            if code == 12:
                self.failure = "An app already uses this name. Choose a different name."
            self.bar.hide()
            self.label.setText(self.failure)
            self.button.setText("Close")
            self.adjustSize()


class ConsoleGuide(QDialog):
    def __init__(self, parent, language="English"):
        super().__init__(parent)
        self.setWindowTitle("Steam Download Guide")
        self.setFixedWidth(430)
        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        self.base = None

        def note(text):
            label = QLabel(text)
            label.setWordWrap(True)
            layout.addWidget(label)
            return label

        def step(number, text):
            label = note(f"{number}.  {text}")
            label.setStyleSheet("font-size:16px; font-weight:bold; color:white")

        step(1, "Open the Steam Console")
        launch = QPushButton("Open Steam Console")
        launch.clicked.connect(self.open_console)
        layout.addWidget(launch)
        note("Allow 8 GiB. Paste each command in Steam Console and press Return.")
        step(2, "Download the game files")
        self.game_button = QPushButton()
        self.game_button.clicked.connect(lambda: self.copy(208202))
        layout.addWidget(self.game_button)
        step(3, "Choose your game language")
        self.language = QComboBox()
        self.language.addItems(list(LANGUAGES))
        self.language.setCurrentText(language)
        self.language.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToContents)
        layout.addWidget(self.language, alignment=Qt.AlignmentFlag.AlignLeft)
        self.audio_button = QPushButton()
        self.audio_button.clicked.connect(lambda: self.copy(self.language_depot()))
        layout.addWidget(self.audio_button)
        self.feedback = note("Each language has its own saves.")
        self.reset_timer = QTimer(self)
        self.reset_timer.setSingleShot(True)
        self.reset_timer.timeout.connect(self.reset_buttons)
        self.reset_buttons()
        self.bar = QProgressBar()
        self.count = note("Waiting for both packages…")
        self.bar.setTextVisible(False)
        self.bar.setRange(0, 2)
        self.bar.setFormat("%v of 2 packages found")
        layout.addWidget(self.bar)
        self.close_button = QPushButton("Close")
        self.close_button.clicked.connect(self.accept)
        layout.addWidget(self.close_button)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.check)
        self.language.currentIndexChanged.connect(self.language_changed)
        self.check()

    def language_depot(self):
        return LANGUAGES[self.language.currentText()][0]

    def reset_buttons(self):
        for button, number in ((self.game_button, 208202), (self.audio_button, self.language_depot())):
            button.setText(f"Copy   download_depot 208200 {number}")
            button.setStyleSheet("")

    def language_changed(self):
        self.reset_timer.stop()
        self.reset_buttons()
        self.feedback.setText("Each language has its own saves.")
        self.check()

    def copy(self, depot):
        self.reset_buttons()
        button = self.game_button if depot == 208202 else self.audio_button
        QApplication.clipboard().setText(f"download_depot 208200 {depot}")
        button.setText(f"✓ Copied   download_depot 208200 {depot}")
        button.setStyleSheet("background:#185441; color:#d3ffe9; font-weight:bold")
        self.reset_timer.start(2200)
        self.feedback.setText("Paste in Steam Console and press Return.")

    def open_console(self):
        if not QDesktopServices.openUrl(QUrl("steam://open/console")):
            self.feedback.setText("Could not open Steam. Install the desktop client or open steam://open/console in your browser.")

    def check(self):
        self.base = None
        self.close_button.setText("Close")
        if not self.timer.isActive():
            self.timer.start(2500)
        best = (False, False)
        for steam in steam_roots():
            for root in depot_roots(steam):
                state = depot_state(root, self.language.currentText())
                if sum(state) > sum(best):
                    best = state
                if all(state):
                    self.base = root / "depot_208202/base"
                    self.close_button.setText("Use Steam files")
                    self.timer.stop()
                    self.count.setText("Game and language files found.")
                    self.close_button.setDefault(True)
                    self.bar.setValue(2)
                    return
        if best[0]:
            self.count.setText(f"Game found. Download {self.language.currentText()} in step 3.")
        elif best[1]:
            self.count.setText("Language found. Download the game in step 2.")
        else:
            self.count.setText("Waiting for both downloads…")
        self.bar.setValue(sum(best))
