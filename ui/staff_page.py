"""Staff management page (Administrator)."""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QTableWidget, QTableWidgetItem, QComboBox, QMessageBox, QInputDialog,
)

from database.connection import get_session
from services.auth_service import (
    create_user, set_active, set_locked, set_role, ROLES, change_password,
)
from services.permissions import has_permission


class StaffPage(QWidget):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self._build()
        self.refresh()

    def _build(self):
        layout = QVBoxLayout(self)
        title = QLabel("Staff")
        title.setStyleSheet("font-size:20px;font-weight:bold;")
        layout.addWidget(title)

        bar = QHBoxLayout()
        self.username = QLineEdit(); self.username.setPlaceholderText("Username")
        self.password = QLineEdit(); self.password.setPlaceholderText("Password")
        self.role = QComboBox(); self.role.addItems(ROLES)
        add_btn = QPushButton("Add Staff")
        add_btn.clicked.connect(self.add_staff)
        bar.addWidget(self.username); bar.addWidget(self.password); bar.addWidget(self.role); bar.addWidget(add_btn)
        layout.addLayout(bar)

        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["ID", "Username", "Role", "Active", "Locked"])
        layout.addWidget(self.table)

        actions = QHBoxLayout()
        for label, fn in [("Toggle Active", self.toggle_active), ("Toggle Lock", self.toggle_lock),
                          ("Change Role", self.change_role), ("Reset Password", self.reset_pw)]:
            b = QPushButton(label)
            b.clicked.connect(fn)
            actions.addWidget(b)
        layout.addLayout(actions)

    def refresh(self):
        with get_session() as session:
            from models.user import User
            from sqlalchemy import select
            users = list(session.execute(select(User)).scalars().all())
            self.table.setRowCount(0)
            for u in users:
                r = self.table.rowCount()
                self.table.insertRow(r)
                self.table.setItem(r, 0, QTableWidgetItem(str(u.id)))
                self.table.setItem(r, 1, QTableWidgetItem(u.username))
                self.table.setItem(r, 2, QTableWidgetItem(u.role))
                self.table.setItem(r, 3, QTableWidgetItem(str(u.is_active)))
                self.table.setItem(r, 4, QTableWidgetItem(str(u.is_locked)))

    def _selected_id(self):
        row = self.table.currentRow()
        if row < 0:
            return None
        return int(self.table.item(row, 0).text())

    def add_staff(self):
        if not has_permission(self.user, "manage_staff"):
            QMessageBox.warning(self, "Error", "Not permitted")
            return
        try:
            with get_session() as session:
                create_user(session, self.username.text().strip(), self.password.text(), self.role.currentText())
            self.refresh()
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    def toggle_active(self):
        uid = self._selected_id()
        if uid is None: return
        try:
            with get_session() as session:
                from models.user import User
                u = session.get(User, uid)
                set_active(session, uid, not u.is_active)
            self.refresh()
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    def toggle_lock(self):
        uid = self._selected_id()
        if uid is None: return
        try:
            with get_session() as session:
                from models.user import User
                u = session.get(User, uid)
                set_locked(session, uid, not u.is_locked)
            self.refresh()
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    def change_role(self):
        uid = self._selected_id()
        if uid is None: return
        role, ok = QInputDialog.getItem(self, "Role", "Select role", ROLES, 0, False)
        if not ok: return
        try:
            with get_session() as session:
                set_role(session, uid, role)
            self.refresh()
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    def reset_pw(self):
        uid = self._selected_id()
        if uid is None: return
        pw, ok = QInputDialog.getText(self, "Reset Password", "New password:", echo=QInputDialog.Password)
        if not ok or not pw: return
        try:
            with get_session() as session:
                change_password(session, uid, pw)
            QMessageBox.information(self, "Success", "Password reset.")
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))
