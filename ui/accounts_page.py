"""Accounts page."""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QTableWidget, QTableWidgetItem, QDialog, QFormLayout, QComboBox,
    QMessageBox,
)

from database.connection import get_session
from services.account_service import (
    search_accounts, open_account, update_status, ACCOUNT_TYPES,
)
from services.customer_service import search_customers


class OpenAccountDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Open Account")
        form = QFormLayout(self)
        self.cust_search = QLineEdit()
        self.cust_search.setPlaceholderText("Customer name or number")
        form.addRow("Customer", self.cust_search)
        self.type = QComboBox()
        self.type.addItems(ACCOUNT_TYPES)
        form.addRow("Type", self.type)
        self.currency = QLineEdit("USD")
        form.addRow("Currency", self.currency)
        self.initial = QLineEdit("0.00")
        form.addRow("Initial balance", self.initial)
        btns = QHBoxLayout()
        ok = QPushButton("Open")
        ok.clicked.connect(self.accept)
        cancel = QPushButton("Cancel")
        cancel.clicked.connect(self.reject)
        btns.addWidget(ok)
        btns.addWidget(cancel)
        form.addRow(btns)

    def values(self):
        return {
            "search": self.cust_search.text().strip(),
            "account_type": self.type.currentText(),
            "currency": self.currency.text().strip() or "USD",
            "initial": self.initial.text().strip(),
        }


class AccountsPage(QWidget):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self._build()
        self.refresh()

    def _build(self):
        layout = QVBoxLayout(self)
        title = QLabel("Accounts")
        title.setStyleSheet("font-size:20px;font-weight:bold;")
        layout.addWidget(title)

        bar = QHBoxLayout()
        self.search = QLineEdit()
        self.search.setPlaceholderText("Search account number...")
        self.search.returnPressed.connect(self.refresh)
        bar.addWidget(self.search)
        status_filter = QComboBox()
        status_filter.addItems(["", "active", "frozen", "closed", "pending"])
        status_filter.currentTextChanged.connect(lambda _: self.refresh())
        self.status_filter = status_filter
        bar.addWidget(status_filter)
        open_btn = QPushButton("Open Account")
        open_btn.clicked.connect(self.open_account)
        bar.addWidget(open_btn)
        layout.addLayout(bar)

        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels(["ID", "Account #", "Customer", "Type", "Balance", "Status"])
        layout.addWidget(self.table)

        actions = QHBoxLayout()
        for label, status in [("Freeze", "frozen"), ("Unfreeze", "active"), ("Close", "closed")]:
            b = QPushButton(label)
            b.clicked.connect(lambda _, s=status: self.set_status(s))
            actions.addWidget(b)
        vt = QPushButton("View Transactions")
        vt.clicked.connect(self.view_transactions)
        actions.addWidget(vt)
        layout.addLayout(actions)

    def refresh(self):
        with get_session() as session:
            from models.customer import Customer
            accs = search_accounts(session, self.search.text(), self.status_filter.currentText() or None)
            self.table.setRowCount(0)
            for a in accs:
                cust = session.get(Customer, a.customer_id)
                r = self.table.rowCount()
                self.table.insertRow(r)
                self.table.setItem(r, 0, QTableWidgetItem(str(a.id)))
                self.table.setItem(r, 1, QTableWidgetItem(a.account_number))
                self.table.setItem(r, 2, QTableWidgetItem(f"{cust.first_name} {cust.last_name}" if cust else ""))
                self.table.setItem(r, 3, QTableWidgetItem(a.account_type))
                self.table.setItem(r, 4, QTableWidgetItem(f"{a.balance/100:.2f}"))
                self.table.setItem(r, 5, QTableWidgetItem(a.status))

    def _selected_id(self):
        row = self.table.currentRow()
        if row < 0:
            return None
        return int(self.table.item(row, 0).text())

    def open_account(self):
        dlg = OpenAccountDialog(self)
        if not dlg.exec():
            return
        v = dlg.values()
        # find customer
        try:
            with get_session() as session:
                custs = search_customers(session, v["search"])
                if not custs:
                    raise ValueError("Customer not found")
                cust = custs[0]
                initial_cents = int(round(float(v["initial"]) * 100))
                open_account(session, self.user, cust.id, v["account_type"], v["currency"], initial_cents)
            self.refresh()
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    def set_status(self, status):
        aid = self._selected_id()
        if aid is None:
            return
        try:
            with get_session() as session:
                update_status(session, self.user, aid, status)
            self.refresh()
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    def view_transactions(self):
        row = self.table.currentRow()
        if row < 0:
            return
        acc_no = self.table.item(row, 1).text()
        nav = getattr(self, "navigator", None)
        if nav:
            nav("Transactions")
        # set filter on transactions page
        for w in self.window().findChildren(QLineEdit):
            if w.placeholderText() == "Account number (optional)":
                w.setText(acc_no)
        for page in [self.window().stack.widget(i) for i in range(self.window().stack.count())]:
            if page.__class__.__name__ == "TransactionsPage":
                page.refresh_history()
