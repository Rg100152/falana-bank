"""Dashboard page."""
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTableWidget, QTableWidgetItem, QPushButton

from database.connection import get_session
from services.report_service import account_summary
from services.transaction_service import list_transactions
from models.transaction import Transaction


class DashboardPage(QWidget):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self._build()
        self.refresh()

    def _build(self):
        layout = QVBoxLayout(self)
        title = QLabel("Dashboard")
        title.setStyleSheet("font-size:20px;font-weight:bold;")
        layout.addWidget(title)

        cards = QHBoxLayout()
        self.customers_card = QLabel("Customers: 0")
        self.accounts_card = QLabel("Accounts: 0")
        self.txns_card = QLabel("Transactions: 0")
        for c in (self.customers_card, self.accounts_card, self.txns_card):
            c.setStyleSheet("padding:12px;border:1px solid #ddd;border-radius:8px;font-size:14px;")
            cards.addWidget(c)
        layout.addLayout(cards)

        layout.addWidget(QLabel("Recent Transactions"))
        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels(["Ref", "Type", "Amount", "From", "To", "Date"])
        layout.addWidget(self.table)

        btn = QPushButton("Refresh")
        btn.clicked.connect(self.refresh)
        layout.addWidget(btn)

        qa = QHBoxLayout()
        for label, target in [("Add Customer", "Customers"), ("Open Account", "Accounts"),
                              ("Deposit", "Transactions"), ("Withdraw", "Transactions"),
                              ("Transfer", "Transactions"), ("Reports", "Reports")]:
            b = QPushButton(label)
            b.clicked.connect(lambda _, t=target: getattr(self, "navigator", lambda x: None)(t))
            qa.addWidget(b)
        layout.addLayout(qa)

    def refresh(self):
        with get_session() as session:
            from models.customer import Customer
            from models.account import Account
            ccount = session.query(Customer).count()
            acount = session.query(Account).count()
            tcount = session.query(Transaction).count()
            self.customers_card.setText(f"Customers: {ccount}")
            self.accounts_card.setText(f"Accounts: {acount}")
            self.txns_card.setText(f"Transactions: {tcount}")
            txns = list_transactions(session, limit=20)
            self.table.setRowCount(0)
            for t in txns:
                r = self.table.rowCount()
                self.table.insertRow(r)
                self.table.setItem(r, 0, QTableWidgetItem(t.reference))
                self.table.setItem(r, 1, QTableWidgetItem(t.transaction_type))
                self.table.setItem(r, 2, QTableWidgetItem(f"{t.amount/100:.2f}"))
                self.table.setItem(r, 3, QTableWidgetItem(str(t.from_account_id or "")))
                self.table.setItem(r, 4, QTableWidgetItem(str(t.to_account_id or "")))
                self.table.setItem(r, 5, QTableWidgetItem(t.created_at.strftime("%Y-%m-%d %H:%M")))
