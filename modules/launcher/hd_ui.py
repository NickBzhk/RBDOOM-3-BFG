# SPDX-License-Identifier: GPL-3.0-or-later
from pathlib import Path
from zipfile import BadZipFile

from PySide6.QtCore import QThread, QUrl, Signal, Qt, QStandardPaths
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (QCheckBox, QFileDialog, QHBoxLayout, QLabel, QMessageBox,
                               QProgressDialog, QPushButton, QVBoxLayout, QWidget)
import hd_pack
from game_data import SUPPORT


class ImportJob(QThread):
    progress = Signal(int)

    def __init__(self, archive, library):
        super().__init__()
        self.archive = archive
        self.library = library
        self.result = self.error = None
        self.mb = 0

    def report(self, size):
        mb = size // 1024**2
        if mb != self.mb:
            self.mb = mb
            self.progress.emit(mb)

    def run(self):
        try:
            self.result = hd_pack.unpack(self.archive, self.library, self.isInterruptionRequested, self.report)
        except BadZipFile:
            self.error = "Choose a complete D3HDP BFG Lite ZIP or select the extracted folder."
        except Exception as exc:
            self.error = str(exc)


class HDOptions(QWidget):
    changed = Signal()

    def __init__(self, settings):
        super().__init__()
        self.path = settings.value("hdFolder", "")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        self.check = QCheckBox("Use HD textures")
        # Cocoa normally lets the indicator extend beyond the layout rectangle.
        # This nested panel clips anything outside its own bounds.
        self.check.setAttribute(Qt.WidgetAttribute.WA_LayoutUsesWidgetRect)
        layout.addWidget(self.check)
        self.details = QWidget()
        body = QVBoxLayout(self.details)
        body.setContentsMargins(29, 0, 0, 0)
        line = QHBoxLayout()
        self.status = QLabel()
        self.status.setWordWrap(True)
        self.status.setTextFormat(Qt.TextFormat.PlainText)
        line.addWidget(self.status, 1)
        self.change = QPushButton("Change…")
        self.change.setCheckable(True)
        self.change.toggled.connect(self.show_sources)
        line.addWidget(self.change)
        body.addLayout(line)
        self.sources = QWidget()
        choices = QVBoxLayout(self.sources)
        choices.setContentsMargins(0, 0, 0, 0)
        links = QHBoxLayout()
        links.addWidget(QLabel("Download from"))
        for title, url in (("Nexus Mods ↗", hd_pack.NEXUS), ("ModDB ↗", hd_pack.MODDB)):
            link = QPushButton(title)
            link.setStyleSheet("""
                QPushButton {background: transparent; padding: 5px; color: #ffab80; font-size: 14px}
                QPushButton:hover {text-decoration: underline}
            """)
            link.clicked.connect(lambda checked=False, target=url: self.download(target))
            links.addWidget(link)
        links.addStretch()
        choices.addLayout(links)
        row = QHBoxLayout()
        for title, action in (("Import ZIP…", self.unpack), ("Choose folder…", self.browse)):
            button = QPushButton(title)
            button.clicked.connect(action)
            row.addWidget(button)
        row.addStretch()
        choices.addLayout(row)
        body.addWidget(self.sources)
        layout.addWidget(self.details)
        self.check.setChecked(settings.value("hdEnabled", False, bool))
        self.check.toggled.connect(self.toggle)
        self.refresh()

    def toggle(self, enabled):
        if enabled and not self.path:
            local = hd_pack.locate(SUPPORT)
            if local:
                self.path = str(local)
        self.refresh()

    def show_sources(self, expanded):
        self.sources.setVisible(expanded or not self.folder)
        self.change.setText("Done" if expanded else "Change…")
        self.changed.emit()

    def refresh(self):
        self.details.setVisible(self.check.isChecked())
        self.folder = hd_pack.locate(self.path) if self.check.isChecked() else None
        self.change.setVisible(bool(self.folder))
        if self.folder:
            text = "D3HDP BFG Lite · Separate saves"
        elif self.path:
            text = "HD files missing. Choose the folder again or turn off HD textures."
        else:
            text = "Select D3HDP BFG Lite to continue."
        self.status.setText(text)
        self.status.setToolTip(self.path)
        if self.change.isChecked():
            self.change.setChecked(False)
        else:
            self.show_sources(False)

    def download(self, url):
        if not QDesktopServices.openUrl(QUrl(url)):
            QMessageBox.warning(self, "Open download page", url)

    def browse(self):
        selected = QFileDialog.getExistingDirectory(self, "Choose mod_D3HDP_Lite")
        if selected:
            pack = hd_pack.locate(selected)
            if pack:
                self.path = str(pack)
                self.refresh()
            else:
                QMessageBox.warning(self, "HD files missing", "Choose mod_D3HDP_Lite with textures, materials and models.")

    def unpack(self):
        filename, _ = QFileDialog.getOpenFileName(self, "Choose D3HDP BFG Lite", "",
                                                  "ZIP archives (*.zip)")
        if not filename:
            return
        library = Path(QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppLocalDataLocation)) / "HDPacks"
        job = ImportJob(Path(filename), library)
        dialog = QProgressDialog("Importing HD textures…", "Cancel", 0, 0, self)
        dialog.setWindowTitle("D3HDP BFG Lite")
        dialog.setMinimumDuration(0)
        dialog.canceled.connect(job.requestInterruption)
        job.progress.connect(lambda mb: dialog.setLabelText(f"Importing HD textures… {mb} MB"))
        job.finished.connect(dialog.accept)
        job.start()
        dialog.exec()
        job.requestInterruption()
        job.wait()
        dialog.deleteLater()
        if job.error is not None:
            QMessageBox.warning(self, "Could not import HD textures", job.error)
        elif job.result:
            self.path = str(job.result)
            self.refresh()
