from datetime import date
from pathlib import Path
from PySide6.QtWidgets import (
    QComboBox, QDialog, QDialogButtonBox, QDoubleSpinBox, QFileDialog,
    QFormLayout, QHBoxLayout, QHeaderView, QLineEdit, QMessageBox,
    QPushButton, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget,
)
from reports.pdf_invoice import generate_invoice_pdf
from services.invoice_service import InvoiceService
from services.settings_service import SettingsService
from utils.date_helpers import format_date


class InvoiceDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("إنشاء فاتورة جديدة")
        self.setMinimumWidth(400)
        layout = QFormLayout(self)

        self.client_edit = QLineEdit()
        self.desc_edit = QLineEdit()
        self.amount_spin = QDoubleSpinBox()
        self.amount_spin.setMaximum(10_000_000)
        self.date_edit = QLineEdit(format_date(date.today()))
        self.status_combo = QComboBox()
        self.status_combo.addItems(["مدفوعة", "غير مدفوعة"])

        layout.addRow("اسم العميل *:", self.client_edit)
        layout.addRow("وصف الخدمة *:", self.desc_edit)
        layout.addRow("المبلغ *:", self.amount_spin)
        layout.addRow("تاريخ الإصدار:", self.date_edit)
        layout.addRow("حالة الدفع:", self.status_combo)

        buttons = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

    def get_data(self) -> dict:
        return {
            "client_name": self.client_edit.text().strip(),
            "items": [{"description": self.desc_edit.text().strip(), "amount": self.amount_spin.value()}],
            "issue_date": self.date_edit.text().strip(),
            "payment_status": self.status_combo.currentText(),
        }


class InvoicesView(QWidget):
    def __init__(self, invoice_service: InvoiceService, settings_service: SettingsService):
        super().__init__()
        self.invoice_service = invoice_service
        self.settings_service = settings_service
        self._build_ui()
        self.refresh()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(20, 20, 20, 20)
        root.setSpacing(12)

        bar = QHBoxLayout()
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("بحث برقم الفاتورة أو اسم العميل...")
        self.search_edit.textChanged.connect(self.refresh)
        btn_add = QPushButton("إنشاء فاتورة")
        btn_pdf = QPushButton("تصدير PDF")
        btn_del = QPushButton("حذف")

        btn_add.clicked.connect(self._create_invoice)
        btn_pdf.clicked.connect(self._export_pdf)
        btn_del.clicked.connect(self._delete_invoice)

        bar.addWidget(self.search_edit)
        bar.addWidget(btn_add)
        bar.addWidget(btn_pdf)
        bar.addWidget(btn_del)
        root.addLayout(bar)

        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["ID", "رقم الفاتورة", "العميل", "التاريخ", "الإجمالي / الحالة"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        root.addWidget(self.table)

    def refresh(self):
        cur = self.settings_service.get("currency", "ج.م")
        rows = self.invoice_service.list_invoices(self.search_edit.text())
        self.table.setRowCount(len(rows))
        for i, inv in enumerate(rows):
            self.table.setItem(i, 0, QTableWidgetItem(str(inv["id"])))
            self.table.setItem(i, 1, QTableWidgetItem(inv["invoice_number"]))
            self.table.setItem(i, 2, QTableWidgetItem(inv["client_name_snapshot"]))
            self.table.setItem(i, 3, QTableWidgetItem(inv["issue_date"]))
            self.table.setItem(i, 4, QTableWidgetItem(f"{inv['total_amount']:,.2f} {cur} - {inv['payment_status']}"))

    def _create_invoice(self):
        dlg = InvoiceDialog(self)
        if dlg.exec() == QDialog.Accepted:
            data = dlg.get_data()
            if not data["client_name"] or not data["items"][0]["description"]:
                QMessageBox.warning(self, "خطأ", "يرجى إدخال اسم العميل ووصف الخدمة.")
                return
            self.invoice_service.create_invoice(**data)
            self.refresh()

    def _export_pdf(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.information(self, "تنبيه", "يرجى تحديد فاتورة لتصديرها.")
            return
        inv_id = int(self.table.item(row, 0).text())
        inv = self.invoice_service.get_invoice(inv_id)
        save_path, _ = QFileDialog.getSaveFileName(self, "حفظ الفاتورة PDF", f"{inv['invoice_number']}.pdf", "PDF Files (*.pdf)")
        if not save_path:
            return
        provider = self.settings_service.get_all()
        generate_invoice_pdf(inv, provider, Path(save_path), currency=provider.get("currency", "ج.م"))
        QMessageBox.information(self, "تم الحفظ", f"تم حفظ الفاتورة بنجاح في:\n{save_path}")

    def _delete_invoice(self):
        row = self.table.currentRow()
        if row < 0:
            return
        inv_id = int(self.table.item(row, 0).text())
        if QMessageBox.question(self, "تأكيد", "حذف الفاتورة؟") == QMessageBox.Yes:
            self.invoice_service.delete_invoice(inv_id)
            self.refresh()
