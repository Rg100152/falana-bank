"""Reports page."""
import csv
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget,
    QTableWidgetItem, QDateEdit, QFileDialog, QMessageBox, QComboBox,
)
from PySide6.QtCore import QDate

from database.connection import get_session
from services.report_service import transaction_totals, account_summary, customer_summary
from services.permissions import has_permission


class ReportsPage(QWidget):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self._build()

    def _build(self):
        layout = QVBoxLayout(self)
        title = QLabel("Reports")
        title.setStyleSheet("font-size:20px;font-weight:bold;")
        layout.addWidget(title)

        self.report_type = QComboBox()
        self.report_type.addItems(["Transaction Totals", "Account Summary", "Customer Summary"])
        layout.addWidget(self.report_type)

        range_row = QHBoxLayout()
        self.start = QDateEdit(QDate.currentDate().addDays(-30))
        self.start.setCalendarPopup(True)
        self.end = QDateEdit(QDate.currentDate())
        self.end.setCalendarPopup(True)
        range_row.addWidget(QLabel("Start"))
        range_row.addWidget(self.start)
        range_row.addWidget(QLabel("End"))
        range_row.addWidget(self.end)
        gen = QPushButton("Generate")
        gen.clicked.connect(self.generate)
        range_row.addWidget(gen)
        exp = QPushButton("Export CSV")
        exp.clicked.connect(self.export_csv)
        range_row.addWidget(exp)
        layout.addLayout(range_row)

        self.table = QTableWidget(0, 6)
        layout.addWidget(self.table)
        self._last_rows = []
        self._last_headers = []

    def generate(self):
        with get_session() as session:
            rt = self.report_type.currentText()
            if rt == "Transaction Totals":
                start = self.start.date().toPython()
                end = self.end.date().toPython()
                from datetime import datetime, time
                s = datetime.combine(start, time.min)
                e = datetime.combine(end, time.max)
                totals = transaction_totals(session, s, e)
                self._last_headers = ["Metric", "Value"]
                self._last_rows = [["Count", totals["count"]], ["Deposits (cents)", totals["deposits"]],
                                   ["Withdrawals (cents)", totals["withdrawals"]], ["Transfers (cents)", totals["transfers"]]]
            elif rt == "Account Summary":
                rows = account_summary(session)
                self._last_headers = ["Account #", "Customer", "Type", "Status", "Balance", "Currency"]
                self._last_rows = [[r["account_number"], r["customer"], r["type"], r["status"], r["balance"]/100, r["currency"]] for r in rows]
            else:
                rows = customer_summary(session)
                self._last_headers = ["Customer #", "Name", "Status", "Accounts", "Balance"]
                self._last_rows = [[r["customer_number"], r["name"], r["status"], r["accounts"], r["balance"]/100] for r in rows]
        self._render()

    def _render(self):
        self.table.setColumnCount(len(self._last_headers))
        self.table.setHorizontalHeaderLabels(self._last_headers)
        self.table.setRowCount(0)
        for row in self._last_rows:
            r = self.table.rowCount()
            self.table.insertRow(r)
            for i, v in enumerate(row):
                self.table.setItem(r, i, QTableWidgetItem(str(v)))

    def export_csv(self):
        if not has_permission(self.user, "export_reports"):
            QMessageBox.warning(self, "Error", "Not permitted")
            return
        if not self._last_rows:
            QMessageBox.information(self, "Info", "Generate a report first.")
            return
        path, _ = QFileDialog.getSaveFileName(self, "Save CSV", "", "CSV Files (*.csv)")
        if not path:
            return
        try:
            with open(path, "w", newline="") as f:
                w = csv.writer(f)
                w.writerow(self._last_headers)
                w.writerows(self._last_rows)
            QMessageBox.information(self, "Success", "Exported.")
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))
