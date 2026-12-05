"""Falana Bank entry point."""
import sys
from pathlib import Path

# ensure project root on path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from PySide6.QtWidgets import QApplication
from database.connection import init_db, get_session
from services.auth_service import create_user, ROLES
from ui.login_window import LoginWindow
from ui.main_window import MainWindow


def seed_admin():
    with get_session() as session:
        from sqlalchemy import select
        from models.user import User
        if session.execute(select(User)).scalars().first() is None:
            create_user(session, "admin", "Admin123!", "Administrator")
            # also a teller and manager for demo
            create_user(session, "teller", "Teller123!", "Teller")
            create_user(session, "manager", "Manager123!", "Manager")


def main():
    init_db()
    seed_admin()
    app = QApplication(sys.argv)
    app.setApplicationName("Falana Bank")
    from PySide6.QtGui import QIcon, QPixmap
    from config import BASE_DIR
    icon_path = BASE_DIR / "assets" / "logo.jpg"
    if icon_path.exists():
        app.setWindowIcon(QIcon(str(icon_path)))
    # global stylesheet for a realistic banking look
    app.setStyleSheet("""
        QWidget { font-family: 'Segoe UI', 'Ubuntu', sans-serif; font-size: 13px; color: #1f2937; }
        QMainWindow { background: #f3f4f6; }
        QPushButton { background: #1d4ed8; color: white; border: none; border-radius: 6px; padding: 8px 14px; }
        QPushButton:hover { background: #1e40af; }
        QPushButton:pressed { background: #1e3a8a; }
        QLineEdit, QComboBox, QDateEdit { border: 1px solid #d1d5db; border-radius: 6px; padding: 6px; background: white; }
        QLineEdit:focus, QComboBox:focus, QDateEdit:focus { border: 1px solid #1d4ed8; }
        QTableWidget { background: white; border: 1px solid #e5e7eb; border-radius: 6px; gridline-color: #f3f4f6; }
        QHeaderView::section { background: #1f2937; color: white; padding: 6px; border: none; font-weight: bold; }
        QTabWidget::pane { border: 1px solid #e5e7eb; border-radius: 6px; }
        QTabBar::tab { background: #e5e7eb; padding: 8px 14px; border-radius: 4px 4px 0 0; }
        QTabBar::tab:selected { background: white; color: #1d4ed8; font-weight: bold; }
        QLabel { color: #1f2937; }
    """)
    login = LoginWindow()
    window_holder = {"w": None}

    def on_login(user):
        w = MainWindow(user)
        window_holder["w"] = w
        w.show()
        login.close()

    login.login_success.connect(on_login)
    login.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
