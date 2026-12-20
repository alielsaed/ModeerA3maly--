from datetime import date
from PySide6.QtWidgets import (
    QComboBox, QDialog, QDialogButtonBox, QDoubleSpinBox, QFormLayout,
    QHBoxLayout, QHeaderView, QLabel, QLineEdit, QMessageBox,
    QPushButton, QTableWidget, QTableWidgetItem, QTextEdit, QVBoxLayout, QWidget,
)
from services.client_service import ClientService
from services.settings_service import SettingsService
from utils.date_helpers import format_date, add_months


class ClientDialog(QDialog):
    def __init__(self, parent=None, client: dict | None = None):
        super().__init__(parent)
        self.setWindowTitle("تعديل عميل" if client else "إضافة عميل جديد")
        self.setMinimumWidth(420)
        layout = QFormLayout(self)

        today_str = format_date(date.today())
        next_month_str = format_date(add_months(date.today(), 1))

        self.name_edit = QLineEdit(client.get("name", "") if client else "")
        self.phone_edit = QLineEdit(client.get("phone", "") if client else "")
        self.email_edit = QLineEdit(client.get("email", "") if client else "")
        self.business_edit = QLineEdit(client.get("business_name", "") if client else "")
        self.service_edit = QLineEdit(client.get("service_type", "") if client else "")
        self.fee_spin = QDoubleSpinBox()
        self.fee_spin.setMaximum(1_000_000)
        self.fee_spin.setValue(float(client.get("monthly_fee", 0)) if client else 0.0)
        self.start_edit = QLineEdit(client.get("start_date", today_str) if client else today_str)
        self.renewal_edit = QLineEdit(client.get("next_renewal_date", next_month_str) if client else next_month_str)
        self.sub_status = QComboBox()
        self.sub_status.addItems(["نشط", "متوقف", "منتهي"])
        if client:
            self.sub_status.setCurrentText(client.get("subscription_status", "نشط"))
        self.pay_status = QComboBox()
        self.pay_status.addItems(["مدفوع", "غير مدفوع", "متأخر"])
        if client:
            self.pay_status.setCurrentText(client.get("payment_status", "غير مدفوع"))
        self.notes_edit = QTextEdit(client.get("notes", "") if client else "")
        self.notes_edit.setMaximumHeight(80)

        layout.addRow("اسم العميل *:", self.name_edit)
        layout.addRow("رقم الهاتف:", self.phone_edit)
        layout.addRow("البريد الإلكتروني:", self.email_edit)
        layout.addRow("النشاط التجاري:", self.business_edit)
        layout.addRow("نوع الخدمة:", self.service_edit)
        layout.addRow("الاشتراك الشهري:", self.fee_spin)
        layout.addRow("تاريخ البداية (YYYY-MM-DD):", self.start_edit)
        layout.addRow("التجديد القادم (YYYY-MM-DD):", self.renewal_edit)
        layout.addRow("حالة الاشتراك:", self.sub_status)
        layout.addRow("حالة الدفع:", self.pay_status)
        layout.addRow("ملاحظات:", self.notes_edit)

        buttons = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

    def get_data(self) -> dict:
        return {
            "name": self.name_edit.text().strip(),
            "phone": self.phone_edit.text().strip(),
            "email": self.email_edit.text().strip(),
            "business_name": self.business_edit.text().strip(),
            "service_type": self.service_edit.text().strip(),
            "monthly_fee": self.fee_spin.value(),
            "start_date": self.start_edit.text().strip(),
            "next_renewal_date": self.renewal_edit.text().strip(),
            "subscription_status": self.sub_status.currentText(),
            "payment_status": self.pay_status.currentText(),
            "notes": self.notes_edit.toPlainText().strip(),
        }


class ClientsView(QWidget):
    def __init__(self, client_service: ClientService, settings_service: SettingsService):
        super().__init__()
        self.client_service = client_service
        self.settings_service = settings_service
        self._build_ui()
        self.refresh()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(20, 20, 20, 20)
        root.setSpacing(12)

        bar = QHBoxLayout()
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("بحث بالاسم أو الهاتف...")
        self.search_edit.textChanged.connect(self.refresh)
        self.status_combo = QComboBox()
        self.status_combo.addItems(["الكل", "نشط", "متوقف", "منتهي"])
        self.status_combo.currentTextChanged.connect(self.refresh)

        btn_add = QPushButton("إضافة عميل")
        btn_edit = QPushButton("تعديل")
        btn_del = QPushButton("حذف")
        btn_renew = QPushButton("تجديد الاشتراك")
        btn_pay = QPushButton("تسجيل دفعة")

        btn_add.clicked.connect(self._add_client)
        btn_edit.clicked.connect(self._edit_client)
        btn_del.clicked.connect(self._delete_client)
        btn_renew.clicked.connect(self._renew_client)
        btn_pay.clicked.connect(self._record_payment)

        bar.addWidget(self.search_edit)
        bar.addWidget(self.status_combo)
        bar.addWidget(btn_add)
        bar.addWidget(btn_edit)
        bar.addWidget(btn_del)
        bar.addWidget(btn_renew)
        bar.addWidget(btn_pay)
        root.addLayout(bar)

        self.table = QTableWidget(0, 8)
        self.table.setHorizontalHeaderLabels([
            "ID", "اسم العميل", "الهاتف", "الخدمة", "الاشتراك الشهري", "التجديد القادم", "حالة الاشتراك", "حالة الدفع"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        root.addWidget(self.table)

    def _selected_client_id(self) -> int | None:
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.information(self, "تنبيه", "يرجى تحديد عميل من الجدول أولاً.")
            return None
        return int(self.table.item(row, 0).text())

    def refresh(self):
        currency = self.settings_service.get("currency", "ج.م")
        rows = self.client_service.list_clients(
            search=self.search_edit.text(), status_filter=self.status_combo.currentText()
        )
        self.table.setRowCount(len(rows))
        for i, c in enumerate(rows):
            self.table.setItem(i, 0, QTableWidgetItem(str(c["id"])))
            self.table.setItem(i, 1, QTableWidgetItem(c["name"]))
            self.table.setItem(i, 2, QTableWidgetItem(c["phone"]))
            self.table.setItem(i, 3, QTableWidgetItem(c["service_type"]))
            self.table.setItem(i, 4, QTableWidgetItem(f"{c['monthly_fee']:,.2f} {currency}"))
            self.table.setItem(i, 5, QTableWidgetItem(c["next_renewal_date"]))
            self.table.setItem(i, 6, QTableWidgetItem(c["subscription_status"]))
            self.table.setItem(i, 7, QTableWidgetItem(c["payment_status"]))

    def _add_client(self):
        dlg = ClientDialog(self)
        if dlg.exec() == QDialog.Accepted:
            data = dlg.get_data()
            if not data["name"]:
                QMessageBox.warning(self, "خطأ", "اسم العميل مطلوب.")
                return
            self.client_service.add_client(data)
            self.refresh()

    def _edit_client(self):
        cid = self._selected_client_id()
        if not cid:
            return
        client = self.client_service.get_client(cid)
        dlg = ClientDialog(self, client)
        if dlg.exec() == QDialog.Accepted:
            data = dlg.get_data()
            if not data["name"]:
                QMessageBox.warning(self, "خطأ", "اسم العميل مطلوب.")
                return
            self.client_service.update_client(cid, data)
            self.refresh()

    def _delete_client(self):
        cid = self._selected_client_id()
        if not cid:
            return
        ans = QMessageBox.question(self, "تأكيد الحذف", "هل أنت متأكد من حذف هذا العميل؟")
        if ans == QMessageBox.Yes:
            self.client_service.delete_client(cid)
            self.refresh()

    def _renew_client(self):
        cid = self._selected_client_id()
        if not cid:
            return
        ans = QMessageBox.question(
            self,
            "تأكيد التجديد",
            "هل تريد تسجيل دفعة مالية تلقائيًا مع تجديد الاشتراك؟
(اختر لا لتمديد التاريخ فقط دون تسجيل دفعة)",
            QMessageBox.Yes | QMessageBox.No | QMessageBox.Cancel,
        )
        if ans == QMessageBox.Cancel:
            return
        new_date = self.client_service.renew_subscription(cid, record_payment=(ans == QMessageBox.Yes))
        QMessageBox.information(self, "تم التجديد", f"تم تمديد الاشتراك حتى: {new_date}")
        self.refresh()

    def _record_payment(self):
        cid = self._selected_client_id()
        if not cid:
            return
        client = self.client_service.get_client(cid)
        ans = QMessageBox.question(
            self,
            "تأكيد الدفعة",
            f"تسجيل دفعة بمبلغ {client['monthly_fee']:,.2f} للعميل {client['name']}؟",
        )
        if ans == QMessageBox.Yes:
            self.client_service.record_payment(cid, float(client["monthly_fee"]), format_date(date.today()))
            self.refresh()
