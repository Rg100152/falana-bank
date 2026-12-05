"""Settings page."""
import shutil
from datetime import datetime
from pathlib import Path

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QPushButton, QMessageBox, QFileDialog,
)

from config import DATABASE_PATH, APP_VERSION, APP_NAME
from services.permissions import has_permission


class SettingsPage(QWidget):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self._build()

    def _build(self):
        layout = QVBoxLayout(self)
        title = QLabel("Settings")
        title.setStyleSheet("font-size:20px;font-weight:bold;")
        layout.addWidget(title)
        layout.addWidget(QLabel(f"{APP_NAME} v{APP_VERSION}"))
        layout.addWidget(QLabel(f"Database: {DATABASE_PATH}"))

        backup_btn = QPushButton("Backup Database")
        backup_btn.clicked.connect(self.backup)
        layout.addWidget(backup_btn)

        if not has_permission(self.user, "manage_settings"):
            backup_btn.setEnabled(False)

    def backup(self):
        dest, _ = QFileDialog.getSaveFileName(self, "Backup DB", f"falana_backup_{datetime.now().strftime('%Y%m%d%H%M%S')}.db", "DB (*.db)")
        if not dest:
            return
        try:
            shutil.copy2(DATABASE_PATH, dest)
            QMessageBox.information(self, "Success", "Backup created.")
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))
