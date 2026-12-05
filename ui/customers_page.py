"""Customers page."""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QTableWidget, QTableWidgetItem, QDialog, QFormLayout, QMessageBox,
)

from database.connection import get_session
from services.customer_service import (
    search_customers, create_customer, update_customer, deactivate_customer,
)


class CustomerDialog(QDialog):
    def __init__(self, parent=None, customer=None):
        super().__init__(parent)
        self.customer = customer
        self.setWindowTitle("Customer")
        form = QFormLayout(self)
        self.first = QLineEdit(customer.first_name if customer else "")
        self.last = QLineEdit(customer.last_name if customer else "")
        self.email = QLineEdit(customer.email or "" if customer else "")
        self.phone = QLineEdit(customer.phone or "" if customer else "")
        self.address = QLineEdit(customer.address or "" if customer else "")
        form.addRow("First name", self.first)
        form.addRow("Last name", self.last)
        form.addRow("Email", self.email)
        form.addRow("Phone", self.phone)
        form.addRow("Address", self.address)
        btns = QHBoxLayout()
        save = QPushButton("Save")
        save.clicked.connect(self.accept)
        cancel = QPushButton("Cancel")
        cancel.clicked.connect(self.reject)
        btns.addWidget(save)
        btns.addWidget(cancel)
        form.addRow(btns)

    def values(self):
        return {
            "first_name": self.first.text().strip(),
            "last_name": self.last.text().strip(),
            "email": self.email.text().strip() or None,
            "phone": self.phone.text().strip() or None,
            "address": self.address.text().strip() or None,
        }


class CustomersPage(QWidget):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self._build()
        self.refresh()

    def _build(self):
        layout = QVBoxLayout(self)
        title = QLabel("Customers")
        title.setStyleSheet("font-size:20px;font-weight:bold;")
        layout.addWidget(title)

        bar = QHBoxLayout()
        self.search = QLineEdit()
        self.search.setPlaceholderText("Search customers...")
        self.search.returnPressed.connect(self.refresh)
        bar.addWidget(self.search)
        add_btn = QPushButton("Add Customer")
        add_btn.clicked.connect(self.add_customer)
        bar.addWidget(add_btn)
        layout.addLayout(bar)

        self.table = QTableWidget(0, 7)
        self.table.setHorizontalHeaderLabels(["ID", "Number", "First", "Last", "Email", "Phone", "Status"])
        layout.addWidget(self.table)

        actions = QHBoxLayout()
        edit_btn = QPushButton("Edit")
        edit_btn.clicked.connect(self.edit_customer)
        deact_btn = QPushButton("Deactivate")
        deact_btn.clicked.connect(self.deactivate)
        va = QPushButton("View Accounts")
        va.clicked.connect(self.view_accounts)
        actions.addWidget(edit_btn)
        actions.addWidget(deact_btn)
        actions.addWidget(va)
        layout.addLayout(actions)

    def refresh(self):
        with get_session() as session:
            custs = search_customers(session, self.search.text())
            self.table.setRowCount(0)
            for c in custs:
                r = self.table.rowCount()
                self.table.insertRow(r)
                self.table.setItem(r, 0, QTableWidgetItem(str(c.id)))
                self.table.setItem(r, 1, QTableWidgetItem(c.customer_number))
                self.table.setItem(r, 2, QTableWidgetItem(c.first_name))
                self.table.setItem(r, 3, QTableWidgetItem(c.last_name))
                self.table.setItem(r, 4, QTableWidgetItem(c.email or ""))
                self.table.setItem(r, 5, QTableWidgetItem(c.phone or ""))
                self.table.setItem(r, 6, QTableWidgetItem(c.status))

    def _selected_id(self):
        row = self.table.currentRow()
        if row < 0:
            return None
        return int(self.table.item(row, 0).text())

    def add_customer(self):
        dlg = CustomerDialog(self)
        if dlg.exec():
            v = dlg.values()
            try:
                with get_session() as session:
                    create_customer(session, self.user, **v)
                self.refresh()
            except Exception as e:
                QMessageBox.warning(self, "Error", str(e))

    def edit_customer(self):
        cid = self._selected_id()
        if cid is None:
            return
        with get_session() as session:
            from services.customer_service import get_customer
            cust = get_customer(session, cid)
            session.expunge(cust)
        dlg = CustomerDialog(self, cust)
        if dlg.exec():
            v = dlg.values()
            try:
                with get_session() as session:
                    update_customer(session, self.user, cid, **v)
                self.refresh()
            except Exception as e:
                QMessageBox.warning(self, "Error", str(e))

    def deactivate(self):
        cid = self._selected_id()
        if cid is None:
            return
        if QMessageBox.question(self, "Confirm", "Deactivate customer?") != QMessageBox.Yes:
            return
        try:
            with get_session() as session:
                deactivate_customer(session, self.user, cid)
            self.refresh()
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    def view_accounts(self):
        row = self.table.currentRow()
        if row < 0:
            return
        cust_name = self.table.item(row, 2).text() + " " + self.table.item(row, 3).text()
        nav = getattr(self, "navigator", None)
        if nav:
            nav("Accounts")
        for w in self.window().findChildren(QLineEdit):
            if w.placeholderText() == "Search account number...":
                w.setText("")
        # best effort: leave accounts page to search manually
