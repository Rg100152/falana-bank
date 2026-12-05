"""Transactions page."""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QTableWidget, QTableWidgetItem, QComboBox, QTabWidget, QMessageBox,
    QDateEdit,
)
from PySide6.QtCore import QDate

from database.connection import get_session
from services.transaction_service import (
    deposit, withdraw, transfer, list_transactions, _cents,
)
from services.account_service import get_account_by_number


class TransactionsPage(QWidget):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self._build()
        self.refresh_history()

    def _build(self):
        layout = QVBoxLayout(self)
        title = QLabel("Transactions")
        title.setStyleSheet("font-size:20px;font-weight:bold;")
        layout.addWidget(title)

        tabs = QTabWidget()
        tabs.addTab(self._deposit_tab(), "Deposit")
        tabs.addTab(self._withdraw_tab(), "Withdrawal")
        tabs.addTab(self._transfer_tab(), "Transfer")
        layout.addWidget(tabs)

        layout.addWidget(QLabel("History"))
        filt = QHBoxLayout()
        self.hist_account = QLineEdit()
        self.hist_account.setPlaceholderText("Account number (optional)")
        filt.addWidget(self.hist_account)
        self.hist_type = QComboBox()
        self.hist_type.addItems(["", "deposit", "withdrawal", "transfer"])
        filt.addWidget(self.hist_type)
        btn = QPushButton("Filter")
        btn.clicked.connect(self.refresh_history)
        filt.addWidget(btn)
        layout.addLayout(filt)

        self.table = QTableWidget(0, 7)
        self.table.setHorizontalHeaderLabels(["Ref", "Type", "Amount", "From", "To", "Status", "Date"])
        layout.addWidget(self.table)

    def _deposit_tab(self):
        w = QWidget()
        f = QHBoxLayout(w)
        self.dep_acc = QLineEdit(); self.dep_acc.setPlaceholderText("Account number")
        self.dep_amt = QLineEdit(); self.dep_amt.setPlaceholderText("Amount")
        self.dep_desc = QLineEdit(); self.dep_desc.setPlaceholderText("Description")
        btn = QPushButton("Deposit")
        btn.clicked.connect(self.do_deposit)
        f.addWidget(self.dep_acc); f.addWidget(self.dep_amt); f.addWidget(self.dep_desc); f.addWidget(btn)
        return w

    def _withdraw_tab(self):
        w = QWidget()
        f = QHBoxLayout(w)
        self.wd_acc = QLineEdit(); self.wd_acc.setPlaceholderText("Account number")
        self.wd_amt = QLineEdit(); self.wd_amt.setPlaceholderText("Amount")
        self.wd_desc = QLineEdit(); self.wd_desc.setPlaceholderText("Description")
        btn = QPushButton("Withdraw")
        btn.clicked.connect(self.do_withdraw)
        f.addWidget(self.wd_acc); f.addWidget(self.wd_amt); f.addWidget(self.wd_desc); f.addWidget(btn)
        return w

    def _transfer_tab(self):
        w = QWidget()
        f = QHBoxLayout(w)
        self.tr_from = QLineEdit(); self.tr_from.setPlaceholderText("From account")
        self.tr_to = QLineEdit(); self.tr_to.setPlaceholderText("To account")
        self.tr_amt = QLineEdit(); self.tr_amt.setPlaceholderText("Amount")
        self.tr_desc = QLineEdit(); self.tr_desc.setPlaceholderText("Description")
        btn = QPushButton("Transfer")
        btn.clicked.connect(self.do_transfer)
        f.addWidget(self.tr_from); f.addWidget(self.tr_to); f.addWidget(self.tr_amt); f.addWidget(self.tr_desc); f.addWidget(btn)
        return w

    def _resolve(self, session, number):
        acc = get_account_by_number(session, number.strip())
        if acc is None:
            raise ValueError("Account not found")
        return acc

    def do_deposit(self):
        try:
            with get_session() as session:
                acc = self._resolve(session, self.dep_acc.text())
                amt = int(round(float(self.dep_amt.text()) * 100))
                deposit(session, self.user, acc.id, amt, self.dep_desc.text().strip() or None)
            QMessageBox.information(self, "Success", "Deposit recorded.")
            self.refresh_history()
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    def do_withdraw(self):
        try:
            with get_session() as session:
                acc = self._resolve(session, self.wd_acc.text())
                amt = int(round(float(self.wd_amt.text()) * 100))
                withdraw(session, self.user, acc.id, amt, self.wd_desc.text().strip() or None)
            QMessageBox.information(self, "Success", "Withdrawal recorded.")
            self.refresh_history()
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    def do_transfer(self):
        try:
            with get_session() as session:
                src = self._resolve(session, self.tr_from.text())
                dst = self._resolve(session, self.tr_to.text())
                amt = int(round(float(self.tr_amt.text()) * 100))
                transfer(session, self.user, src.id, dst.id, amt, self.tr_desc.text().strip() or None)
            QMessageBox.information(self, "Success", "Transfer completed.")
            self.refresh_history()
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    def refresh_history(self):
        with get_session() as session:
            aid = None
            if self.hist_account.text().strip():
                acc = get_account_by_number(session, self.hist_account.text().strip())
                if acc:
                    aid = acc.id
            txns = list_transactions(session, account_id=aid, txn_type=self.hist_type.currentText() or None)
            self.table.setRowCount(0)
            for t in txns:
                r = self.table.rowCount()
                self.table.insertRow(r)
                self.table.setItem(r, 0, QTableWidgetItem(t.reference))
                self.table.setItem(r, 1, QTableWidgetItem(t.transaction_type))
                self.table.setItem(r, 2, QTableWidgetItem(f"{t.amount/100:.2f}"))
                self.table.setItem(r, 3, QTableWidgetItem(str(t.from_account_id or "")))
                self.table.setItem(r, 4, QTableWidgetItem(str(t.to_account_id or "")))
                self.table.setItem(r, 5, QTableWidgetItem(t.status))
                self.table.setItem(r, 6, QTableWidgetItem(t.created_at.strftime("%Y-%m-%d %H:%M")))
