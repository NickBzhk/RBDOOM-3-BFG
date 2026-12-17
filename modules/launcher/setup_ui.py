# SPDX-License-Identifier: GPL-3.0-or-later
"""Keep Steam login and game downloads inside the official Valve client."""
import os
from pathlib import Path
import signal
import sys

from PySide6.QtCore import QProcess, QTimer, QUrl
from PySide6.QtGui import QDesktopServices
from game_data import LANGUAGES, depot_roots, depot_state, retail_base, steam_roots
from PySide6.QtWidgets import QApplication, QComboBox, QDialog, QLabel, QProgressBar, QPushButton, QVBoxLayout

ROOT = Path(__file__).resolve().parent
FROZEN = getattr(sys, "frozen", False)
BUNDLE = Path(sys.executable).parents[2] if FROZEN and sys.platform == "darwin" else None


def command(task):
    if task == "download":
        folder = ROOT if FROZEN else ROOT.parents[1]
        return [str(folder / "Download DOOM 3.command")]
    return [str(ROOT / "install-mac.sh"), task, str(BUNDLE)]


class Setup(QDialog):
    def __init__(self, parent, task, title):
        super().__init__(parent)
        self.task = task
        self.setWindowTitle(title)
        self.setFixedWidth(400)
        self.cancelled = False
        self.failure = "Setup failed. Check your internet connection, disk space and folder permissions."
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
        self.job.start("/bin/bash", command(self.task))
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
            self.bar.hide()
            self.label.setText(self.failure)
            self.button.setText("Close")
            self.adjustSize()


DOWNLOAD = Path.home() / "Library/Application Support/RBDOOM Launcher"
GAME = DOWNLOAD / "Steam/DOOM 3 BFG Edition"
STATUS = DOWNLOAD / "download.status"


class SteamGuide(QDialog):
    def __init__(self, parent):
        super().__init__(parent)
        self.setWindowTitle("Get files from Steam")
        self.setFixedWidth(430)
        self.base = None
        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        intro = QLabel("Use the Steam account that owns DOOM 3 BFG Edition. Allow at least 8 GiB. Choose one download method.")
        intro.setWordWrap(True)
        layout.addWidget(intro)
        manual = QPushButton("Do it yourself in Steam…")
        manual.setDefault(True)
        manual.clicked.connect(self.manual)
        layout.addWidget(manual)
        explanation = QLabel("Use your existing Steam session. Open the Console tab and paste two commands yourself.")
        explanation.setWordWrap(True)
        layout.addWidget(explanation)
        layout.addSpacing(8)
        self.note = QLabel("For automatic download and file verification, use Valve’s tool in Terminal. It may ask you to sign in separately.")
        self.note.setWordWrap(True)
        layout.addWidget(self.note)
        self.action = QPushButton("Open Steam download in Terminal")
        self.action.clicked.connect(self.start)
        layout.addWidget(self.action)
        self.dismiss = QPushButton("Close")
        self.dismiss.clicked.connect(self.reject)
        layout.addWidget(self.dismiss)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.check)
        self.previous = None
        if (DOWNLOAD / "SteamCMD/running").exists():
            self.check()

    def manual(self):
        guide = ConsoleGuide(self, self.parent().language)
        if guide.exec() and guide.base:
            self.parent().language = guide.language.currentText()
            self.base = guide.base
            self.accept()
        guide.deleteLater()

    def start(self):
        if self.base:
            self.accept()
            return
        self.previous = STATUS.stat().st_mtime_ns if STATUS.exists() else None
        if QProcess.execute("/usr/bin/open", ["-a", "Terminal", command("download")[0]]) != 0:
            self.retry("Could not open Terminal. Check that Terminal is available and try again.")
            return
        self.note.setText("Follow the sign-in prompts in Terminal. If the window does not open, try again.")
        self.action.setText("Try again")
        self.timer.start(1000)

    def retry(self, message):
        self.timer.stop()
        self.note.setText(message)
        self.action.setText("Try again")
        self.action.setEnabled(True)

    def check(self):
        try:
            if STATUS.stat().st_mtime_ns == self.previous:
                return
            state = STATUS.read_text().strip()
        except OSError:
            return
        try:
            pid = int((DOWNLOAD / "SteamCMD/running").read_text())
            if pid <= 0:
                raise ValueError
            os.kill(pid, 0)
            active = True
        except (ValueError, OSError, OverflowError):
            active = False
        if state in ("preparing", "signin") and active:
            self.note.setText("Follow the prompts in Terminal to sign in to Steam. If asked, confirm with Steam Guard. Download and verification start automatically. Press Control-C in Terminal to stop. Closing this window does not stop the download.")
            self.action.setText("Waiting for Steam…")
            self.action.setEnabled(False)
            self.timer.start(1000)
        elif state == "ready" and retail_base(GAME):
            self.timer.stop()
            self.base = retail_base(GAME)
            self.note.setText("Steam finished verifying your game files.")
            self.action.setEnabled(True)
            self.action.setText("Use Steam files")
        elif state == "space":
            self.retry("Allow at least 8 GiB of free space for the game, then try again.")
        elif state == "cancelled":
            self.retry("Download cancelled. You can resume by signing in again.")
        elif state in ("signin_failed", "incomplete"):
            self.retry("Steam did not finish. Check the message in Terminal. If you are signed out, choose Try again and sign in to Steam in the new Terminal window. Check your connection and game license if you are already signed in.")
        else:
            self.retry("Could not prepare the Steam download. Check Terminal for details and try again.")


class ConsoleGuide(QDialog):
    def __init__(self, parent, language="English"):
        super().__init__(parent)
        self.setWindowTitle("Do it yourself in Steam")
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
        note("For each download below, copy the command, paste it in Steam Console and press Return.")
        step(2, "Download the game files")
        self.game_button = QPushButton()
        self.game_button.clicked.connect(lambda: self.copy(208202))
        layout.addWidget(self.game_button)
        step(3, "Choose your game language")
        self.language = QComboBox()
        self.language.addItems(list(LANGUAGES))
        self.language.setCurrentText(language)
        layout.addWidget(self.language)
        self.audio_button = QPushButton()
        self.audio_button.clicked.connect(lambda: self.copy(self.language_depot()))
        layout.addWidget(self.audio_button)
        self.feedback = note("Download the selected audio and text. Each language uses a separate save profile.")
        self.reset_timer = QTimer(self)
        self.reset_timer.setSingleShot(True)
        self.reset_timer.timeout.connect(self.reset_buttons)
        self.reset_buttons()
        self.bar = QProgressBar()
        self.count = note("Waiting for both packages…")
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
        self.feedback.setText("Copy the language command above to download the selected audio and text.")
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
        count = 0
        for steam in steam_roots():
            for root in depot_roots(steam):
                state = depot_state(root, self.language.currentText())
                count = max(count, sum(state))
                if all(state):
                    self.base = root / "depot_208202/base"
                    self.close_button.setText("Use Steam files")
                    self.timer.stop()
                    self.count.setText("Both packages found. Confirm completion in Steam.")
                    self.bar.setValue(2)
                    return
        self.count.setText(f"{count} of 2 packages found")
        self.bar.setValue(count)
