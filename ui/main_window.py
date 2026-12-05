"""Main application window."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QPushButton,
    QLabel, QStackedWidget, QFrame, QMessageBox, QComboBox,
)

from ui.dashboard_page import DashboardPage
from ui.customers_page import CustomersPage
from ui.accounts_page import AccountsPage
from ui.transactions_page import TransactionsPage
from ui.reports_page import ReportsPage
from ui.staff_page import StaffPage
from ui.audit_page import AuditPage
from ui.settings_page import SettingsPage


class MainWindow(QMainWindow):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.setWindowTitle("Falana Bank")
        self.resize(1200, 760)
        self.page_index = {}
        self._build()

    def _build(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # sidebar
        sidebar = QFrame()
        sidebar.setFixedWidth(200)
        sidebar.setStyleSheet("background:#1f2937; color:white;")
        s_layout = QVBoxLayout(sidebar)
        s_layout.setContentsMargins(10, 20, 10, 20)
        from config import BASE_DIR
        from PySide6.QtGui import QPixmap
        logo = QLabel()
        logo_path = BASE_DIR / "assets" / "logo.jpg"
        if logo_path.exists():
            logo.setPixmap(QPixmap(str(logo_path)).scaled(48, 48))
        logo.setAlignment(Qt.AlignCenter)
        s_layout.addWidget(logo)
        brand = QLabel("Falana Bank")
        brand.setStyleSheet("font-size:18px;font-weight:bold;color:white;")
        brand.setAlignment(Qt.AlignCenter)
        s_layout.addWidget(brand)
        user_lbl = QLabel(f"{self.user.username}\n({self.user.role})")
        user_lbl.setStyleSheet("color:#cbd5e1;font-size:12px;")
        s_layout.addWidget(user_lbl)
        s_layout.addSpacing(10)

        self.stack = QStackedWidget()

        nav_items = [
            ("Dashboard", DashboardPage(self.user)),
            ("Customers", CustomersPage(self.user)),
            ("Accounts", AccountsPage(self.user)),
            ("Transactions", TransactionsPage(self.user)),
            ("Reports", ReportsPage(self.user)),
            ("Audit Log", AuditPage(self.user)),
            ("Settings", SettingsPage(self.user)),
        ]
        if self.user.role == "Administrator":
            nav_items.insert(5, ("Staff", StaffPage(self.user)))

        for name, page in nav_items:
            idx = self.stack.addWidget(page)
            self.page_index[name] = idx
            btn = QPushButton(name)
            btn.setStyleSheet("text-align:left;padding:8px;color:white;background:transparent;border:none;")
            btn.clicked.connect(lambda _, n=name: self.navigate(n))
            s_layout.addWidget(btn)

        s_layout.addStretch()
        signout = QPushButton("Sign Out")
        signout.setStyleSheet("color:white;background:#374151;")
        signout.clicked.connect(self._signout)
        s_layout.addWidget(signout)

        # main area with top bar
        main_col = QVBoxLayout()
        main_col.setContentsMargins(0, 0, 0, 0)
        top = QFrame()
        top.setStyleSheet("background:#f3f4f6;")
        top_layout = QHBoxLayout(top)
        self.title_label = QLabel("Dashboard")
        self.title_label.setStyleSheet("font-size:18px;font-weight:bold;")
        top_layout.addWidget(self.title_label)
        top_layout.addStretch()
        quick = QComboBox()
        quick.addItems(list(self.page_index.keys()))
        quick.currentTextChanged.connect(self.navigate)
        top_layout.addWidget(QLabel("Go to:"))
        top_layout.addWidget(quick)
        main_col.addWidget(top)
        main_col.addWidget(self.stack, 1)

        root.addWidget(sidebar)
        container = QWidget()
        container.setLayout(main_col)
        root.addWidget(container, 1)

        self.statusBar().showMessage("Ready")
        # link pages to this navigator
        for i in range(self.stack.count()):
            page = self.stack.widget(i)
            page.navigator = self.navigate

    def navigate(self, name):
        if name in self.page_index:
            self.stack.setCurrentIndex(self.page_index[name])
            self.title_label.setText(name)
            # update quick combo
            for w in self.findChildren(QComboBox):
                if w.currentText() != name:
                    # avoid recursion by blocking signals
                    w.blockSignals(True)
                    w.setCurrentText(name)
                    w.blockSignals(False)
            # refresh page if possible
            page = self.stack.currentWidget()
            if hasattr(page, "refresh"):
                try:
                    page.refresh()
                except Exception:
                    pass

    def _signout(self):
        self.close()
        from ui.login_window import LoginWindow
        login = LoginWindow()
        holder = {}

        def on_login(user):
            from ui.main_window import MainWindow
            w = MainWindow(user)
            holder["w"] = w
            w.show()
            login.close()

        login.login_success.connect(on_login)
        login.show()
        # keep reference
        self._login_window = login
