from datetime import date
from PySide6.QtWidgets import (
    QComboBox, QDialog, QDialogButtonBox, QDoubleSpinBox, QFormLayout,
    QHBoxLayout, QHeaderView, QLabel, QLineEdit, QMessageBox,
    QPushButton, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget,
)
from services.finance_service import FinanceService
from services.settings_service import SettingsService
from utils.date_helpers import format_date


class TransactionDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("إضافة عملية مالية")
        self.setMinimumWidth(380)
        layout = QFormLayout(self)

        self.type_combo = QComboBox()
        self.type_combo.addItems(["إيراد", "مصروف"])
        self.category_edit = QLineEdit()
        self.amount_spin = QDoubleSpinBox()
        self.amount_spin.setMaximum(10_000_000)
        self.date_edit = QLineEdit(format_date(date.today()))
        self.method_combo = QComboBox()
        self.method_combo.addItems(["نقدي", "تحويل بنكي", "إنستا باي", "فودافون كاش", "أخرى"])
        self.desc_edit = QLineEdit()

        layout.addRow("النوع:", self.type_combo)
        layout.addRow("التصنيف:", self.category_edit)
        layout.addRow("المبلغ:", self.amount_spin)
        layout.addRow("التاريخ (YYYY-MM-DD):", self.date_edit)
        layout.addRow("طريقة الدفع:", self.method_combo)
        layout.addRow("الوصف:", self.desc_edit)

        buttons = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

    def get_data(self) -> dict:
        return {
            "tx_type": "income" if self.type_combo.currentText() == "إيراد" else "expense",
            "category": self.category_edit.text().strip(),
            "amount": self.amount_spin.value(),
            "tx_date": self.date_edit.text().strip(),
            "payment_method": self.method_combo.currentText(),
            "description": self.desc_edit.text().strip(),
        }


class FinanceView(QWidget):
    def __init__(self, finance_service: FinanceService, settings_service: SettingsService):
        super().__init__()
        self.finance_service = finance_service
        self.settings_service = settings_service
        self._build_ui()
        self.refresh()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(20, 20, 20, 20)
        root.setSpacing(12)

        self.summary_lbl = QLabel()
        self.summary_lbl.setStyleSheet("font-size: 14px; font-weight: bold; color: #0F172A;")
        root.addWidget(self.summary_lbl)

        bar = QHBoxLayout()
        self.type_combo = QComboBox()
        self.type_combo.addItems(["الكل", "إيراد", "مصروف"])
        self.type_combo.currentTextChanged.connect(self.refresh)
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("بحث بالتصنيف أو الوصف...")
        self.search_edit.textChanged.connect(self.refresh)

        btn_add = QPushButton("تسجيل عملية")
        btn_del = QPushButton("حذف")
        btn_add.clicked.connect(self._add_tx)
        btn_del.clicked.connect(self._delete_tx)

        bar.addWidget(self.type_combo)
        bar.addWidget(self.search_edit)
        bar.addWidget(btn_add)
        bar.addWidget(btn_del)
        root.addLayout(bar)

        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels(["ID", "التاريخ", "النوع", "التصنيف", "المبلغ", "الوصف"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        root.addWidget(self.table)

    def refresh(self):
        cur = self.settings_service.get("currency", "ج.م")
        rep = self.finance_service.get_financial_report()
        self.summary_lbl.setText(
            f"إيراد الشهر: {rep['monthly_income']:,.2f} {cur}  |  "
            f"مصروف الشهر: {rep['monthly_expenses']:,.2f} {cur}  |  "
            f"صافي الربح: {rep['monthly_net_profit']:,.2f} {cur}  |  "
            f"غير محصل: {rep['unpaid_clients_total']:,.2f} {cur}"
        )
        rows = self.finance_service.list_transactions(
            tx_type=self.type_combo.currentText(),
            search=self.search_edit.text(),
        )
        self.table.setRowCount(len(rows))
        for i, r in enumerate(rows):
            self.table.setItem(i, 0, QTableWidgetItem(str(r["id"])))
            self.table.setItem(i, 1, QTableWidgetItem(r["tx_date"]))
            self.table.setItem(i, 2, QTableWidgetItem("إيراد" if r["tx_type"] == "income" else "مصروف"))
            self.table.setItem(i, 3, QTableWidgetItem(r["category"]))
            self.table.setItem(i, 4, QTableWidgetItem(f"{r['amount']:,.2f} {cur}"))
            self.table.setItem(i, 5, QTableWidgetItem(r["description"]))

    def _add_tx(self):
        dlg = TransactionDialog(self)
        if dlg.exec() == QDialog.Accepted:
            data = dlg.get_data()
            if data["amount"] <= 0:
                QMessageBox.warning(self, "خطأ", "يجب أن يكون المبلغ أكبر من صفر.")
                return
            self.finance_service.add_transaction(data)
            self.refresh()

    def _delete_tx(self):
        row = self.table.currentRow()
        if row < 0:
            return
        tx_id = int(self.table.item(row, 0).text())
        if QMessageBox.question(self, "تأكيد", "حذف العملية المالية؟") == QMessageBox.Yes:
            self.finance_service.delete_transaction(tx_id)
            self.refresh()
