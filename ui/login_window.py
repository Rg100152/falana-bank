"""Login window."""
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout, QHBoxLayout,
    QCheckBox, QMessageBox,
)

from database.connection import get_session
from services.auth_service import authenticate


class LoginWindow(QWidget):
    login_success = Signal(object)

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Falana Bank - Sign In")
        self.setFixedSize(420, 320)
        self._build()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 40, 40, 40)
        from config import BASE_DIR
        from PySide6.QtGui import QPixmap
        logo_lbl = QLabel()
        logo_path = BASE_DIR / "assets" / "logo.jpg"
        if logo_path.exists():
            pix = QPixmap(str(logo_path)).scaled(80, 80)
            logo_lbl.setPixmap(pix)
        logo_lbl.setAlignment(Qt.AlignCenter)
        layout.addWidget(logo_lbl)
        title = QLabel("Falana Bank")
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: #1d4ed8;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        subtitle = QLabel("Staff sign in")
        subtitle.setAlignment(Qt.AlignCenter)
        layout.addWidget(subtitle)

        self.username = QLineEdit()
        self.username.setPlaceholderText("Username")
        layout.addWidget(self.username)

        pw_row = QHBoxLayout()
        self.password = QLineEdit()
        self.password.setPlaceholderText("Password")
        self.password.setEchoMode(QLineEdit.Password)
        pw_row.addWidget(self.password)
        self.show_pw = QCheckBox("Show")
        self.show_pw.toggled.connect(self._toggle_pw)
        pw_row.addWidget(self.show_pw)
        layout.addLayout(pw_row)

        self.error = QLabel("")
        self.error.setStyleSheet("color: red;")
        self.error.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.error)

        btn = QPushButton("Sign In")
        btn.clicked.connect(self._login)
        layout.addWidget(btn)

        hint = QLabel("Demo: admin/Admin123!, teller/Teller123!, manager/Manager123!")
        hint.setStyleSheet("font-size:10px;color:gray;")
        hint.setAlignment(Qt.AlignCenter)
        layout.addWidget(hint)

        self.username.returnPressed.connect(self._login)
        self.password.returnPressed.connect(self._login)

    def _toggle_pw(self, checked):
        self.password.setEchoMode(QLineEdit.Normal if checked else QLineEdit.Password)

    def _login(self):
        u = self.username.text().strip()
        p = self.password.text()
        if not u or not p:
            self.error.setText("Enter username and password.")
            return
        try:
            with get_session() as session:
                user = authenticate(session, u, p)
                if user is None:
                    self.error.setText("Invalid credentials.")
                    return
                # detach attributes
                session.expunge(user)
        except Exception:
            self.error.setText("Sign in failed.")
            return
        self.error.setText("")
        self.login_success.emit(user)
