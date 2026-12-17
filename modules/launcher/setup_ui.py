# SPDX-License-Identifier: GPL-3.0-or-later
"""Keep Steam login and game downloads inside the Steam desktop client."""
import os
from pathlib import Path
import signal
import sys

from PySide6.QtCore import QProcess, QTimer
from game_data import depot_roots, depot_state, steam_roots
from PySide6.QtWidgets import QApplication, QDialog, QLabel, QProgressBar, QPushButton, QVBoxLayout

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


class SteamGuide(QDialog):
    def __init__(self, parent):
        super().__init__(parent)
        self.setWindowTitle("Get game files from Steam")
        self.setFixedWidth(430)
        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        self.base = None

        def note(text):
            label = QLabel(text)
            label.setWordWrap(True)
            layout.addWidget(label)
            return label

        note("Use your licensed copy of DOOM 3 BFG Edition. Allow 8 GiB for the English version. Sign in only in Steam.")
        launch = QPushButton("Open Steam Console")
        launch.clicked.connect(self.open_console)
        layout.addWidget(launch)
        note("Copy each command, paste it into the Console tab in Steam and press Return. Steam downloads the files.")
        for title, depot in (("Game files", 208202), ("English audio and text", 208203)):
            note(title)
            button = QPushButton(f"Copy   download_depot 208200 {depot}")
            button.clicked.connect(lambda checked=False, n=depot: self.copy(n))
            layout.addWidget(button)
        self.feedback = note("Closing this window leaves Steam downloads running.")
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
        self.timer.start(2500)
        self.check()

    def copy(self, depot):
        QApplication.clipboard().setText(f"download_depot 208200 {depot}")
        self.feedback.setText("Copied. Paste in Steam Console and press Return.")

    def open_console(self):
        script = command("download")[0]
        if not QProcess.startDetached("/bin/bash", [script])[0]:
            self.feedback.setText("Could not open Steam. Check that the Steam client is installed.")

    def check(self):
        count = 0
        for steam in steam_roots():
            for root in depot_roots(steam):
                state = depot_state(root)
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
