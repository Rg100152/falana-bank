"""Audit log page."""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QTableWidget, QTableWidgetItem,
)

from database.connection import get_session
from models.audit_log import AuditLog


class AuditPage(QWidget):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self._build()
        self.refresh()

    def _build(self):
        layout = QVBoxLayout(self)
        title = QLabel("Audit Log")
        title.setStyleSheet("font-size:20px;font-weight:bold;")
        layout.addWidget(title)
        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels(["ID", "User", "Action", "Record", "Record ID", "Date"])
        layout.addWidget(self.table)
        from PySide6.QtWidgets import QPushButton
        rbtn = QPushButton("Refresh")
        rbtn.clicked.connect(self.refresh)
        layout.addWidget(rbtn)

    def refresh(self):
        with get_session() as session:
            from models.user import User
            from sqlalchemy import select
            logs = list(session.execute(select(AuditLog).order_by(AuditLog.id.desc()).limit(500)).scalars().all())
            self.table.setRowCount(0)
            for l in logs:
                u = session.get(User, l.user_id) if l.user_id else None
                r = self.table.rowCount()
                self.table.insertRow(r)
                self.table.setItem(r, 0, QTableWidgetItem(str(l.id)))
                self.table.setItem(r, 1, QTableWidgetItem(u.username if u else ""))
                self.table.setItem(r, 2, QTableWidgetItem(l.action))
                self.table.setItem(r, 3, QTableWidgetItem(l.record_type or ""))
                self.table.setItem(r, 4, QTableWidgetItem(str(l.record_id or "")))
                self.table.setItem(r, 5, QTableWidgetItem(l.created_at.strftime("%Y-%m-%d %H:%M")))
