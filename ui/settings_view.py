from PySide6.QtWidgets import (
    QCheckBox, QComboBox, QFileDialog, QFormLayout, QGroupBox, QHBoxLayout,
    QLineEdit, QMessageBox, QPushButton, QScrollArea, QVBoxLayout, QWidget,
)
from services.backup_service import BackupService
from services.settings_service import SettingsService
from utils.security import hash_password, verify_password


class SettingsView(QWidget):
    def __init__(self, settings_service: SettingsService, backup_service: BackupService):
        super().__init__()
        self.settings_service = settings_service
        self.backup_service = backup_service
        self._build_ui()
        self.refresh()

    def _build_ui(self):
        outer = QVBoxLayout(self)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        container = QWidget()
        root = QVBoxLayout(container)
        root.setContentsMargins(20, 20, 20, 20)
        root.setSpacing(14)

        # Business Info
        biz_box = QGroupBox("بيانات النشاط التجاري والفواتير")
        biz_form = QFormLayout(biz_box)
        self.biz_name = QLineEdit()
        self.provider_name = QLineEdit()
        self.provider_phone = QLineEdit()
        self.provider_email = QLineEdit()
        self.currency_combo = QComboBox()
        self.currency_combo.addItems(["ج.م", "ر.س", "د.إ", "USD"])
        self.alert_days = QLineEdit()
        self.alert_days.setPlaceholderText("مثال: 30,15,7,1")
        self.invoice_footer = QLineEdit()

        biz_form.addRow("اسم النشاط التجاري:", self.biz_name)
        biz_form.addRow("اسم مقدم الخدمة:", self.provider_name)
        biz_form.addRow("رقم الهاتف:", self.provider_phone)
        biz_form.addRow("البريد الإلكتروني:", self.provider_email)
        biz_form.addRow("العملة الافتراضية:", self.currency_combo)
        biz_form.addRow("مدد التنبيه (أيام):", self.alert_days)
        biz_form.addRow("تذييل الفاتورة:", self.invoice_footer)
        root.addWidget(biz_box)

        # Automation Options
        auto_box = QGroupBox("خيارات التشغيل والنسخ الاحتياطي التلقائي")
        auto_layout = QVBoxLayout(auto_box)
        self.chk_auto_backup = QCheckBox("تفعيل النسخ الاحتياطي التلقائي عند إغلاق البرنامج")
        self.chk_autostart = QCheckBox("تشغيل البرنامج تلقائيًا مع بدء تشغيل Windows")
        auto_layout.addWidget(self.chk_auto_backup)
        auto_layout.addWidget(self.chk_autostart)
        root.addWidget(auto_box)

        btn_save = QPushButton("حفظ الإعدادات")
        btn_save.clicked.connect(self._save_settings)
        root.addWidget(btn_save)

        # Password Security
        pwd_box = QGroupBox("الأمان وكلمة المرور")
        pwd_form = QFormLayout(pwd_box)
        self.old_pwd = QLineEdit()
        self.old_pwd.setEchoMode(QLineEdit.Password)
        self.new_pwd = QLineEdit()
        self.new_pwd.setEchoMode(QLineEdit.Password)
        self.confirm_pwd = QLineEdit()
        self.confirm_pwd.setEchoMode(QLineEdit.Password)
        btn_pwd = QPushButton("تعيين / تغيير كلمة المرور")
        btn_pwd.clicked.connect(self._change_password)

        pwd_form.addRow("كلمة المرور الحالية (إن وجدت):", self.old_pwd)
        pwd_form.addRow("كلمة المرور الجديدة:", self.new_pwd)
        pwd_form.addRow("تأكيد كلمة المرور الجديدة:", self.confirm_pwd)
        pwd_form.addRow(btn_pwd)
        root.addWidget(pwd_box)

        # Backup & Restore
        bk_box = QGroupBox("النسخ الاحتياطي والاستعادة")
        bk_layout = QHBoxLayout(bk_box)
        btn_backup = QPushButton("إنشاء نسخة احتياطية الآن")
        btn_restore = QPushButton("استعادة نسخة احتياطية")
        btn_backup.clicked.connect(self._do_backup)
        btn_restore.clicked.connect(self._do_restore)
        bk_layout.addWidget(btn_backup)
        bk_layout.addWidget(btn_restore)
        root.addWidget(bk_box)

        root.addStretch()
        scroll.setWidget(container)
        outer.addWidget(scroll)

    def refresh(self):
        s = self.settings_service.get_all()
        self.biz_name.setText(s.get("business_name", "مدير أعمالي"))
        self.provider_name.setText(s.get("provider_name", ""))
        self.provider_phone.setText(s.get("provider_phone", ""))
        self.provider_email.setText(s.get("provider_email", ""))
        self.currency_combo.setCurrentText(s.get("currency", "ج.م"))
        self.alert_days.setText(s.get("alert_days", "30,15,7,1"))
        self.invoice_footer.setText(s.get("invoice_footer", ""))
        self.chk_auto_backup.setChecked(s.get("auto_backup_enabled", "1") == "1")
        self.chk_autostart.setChecked(s.get("autostart_windows", "0") == "1")

    def _save_settings(self):
        self.settings_service.set("business_name", self.biz_name.text().strip())
        self.settings_service.set("provider_name", self.provider_name.text().strip())
        self.settings_service.set("provider_phone", self.provider_phone.text().strip())
        self.settings_service.set("provider_email", self.provider_email.text().strip())
        self.settings_service.set("currency", self.currency_combo.currentText())
        self.settings_service.set("alert_days", self.alert_days.text().strip() or "30,15,7,1")
        self.settings_service.set("invoice_footer", self.invoice_footer.text().strip())
        self.settings_service.set("auto_backup_enabled", "1" if self.chk_auto_backup.isChecked() else "0")
        self.settings_service.set("autostart_windows", "1" if self.chk_autostart.isChecked() else "0")
        QMessageBox.information(self, "تم الحفظ", "تم حفظ الإعدادات بنجاح.")

    def _change_password(self):
        stored = self.settings_service.get("password_hash", "")
        if stored and not verify_password(self.old_pwd.text(), stored):
            QMessageBox.warning(self, "خطأ", "كلمة المرور الحالية غير صحيحة.")
            return
        new_p = self.new_pwd.text()
        if not new_p or len(new_p) < 4:
            QMessageBox.warning(self, "خطأ", "يجب أن تتكون كلمة المرور من 4 أحرف على الأقل.")
            return
        if new_p != self.confirm_pwd.text():
            QMessageBox.warning(self, "خطأ", "كلمتا المرور غير متطابقتين.")
            return
        self.settings_service.set("password_hash", hash_password(new_p))
        self.old_pwd.clear()
        self.new_pwd.clear()
        self.confirm_pwd.clear()
        QMessageBox.information(self, "تم", "تم تحديث كلمة المرور بنجاح.")

    def _do_backup(self):
        path = self.backup_service.create_backup()
        QMessageBox.information(self, "نجاح", f"تم إنشاء النسخة الاحتياطية في:\n{path}")

    def _do_restore(self):
        path, _ = QFileDialog.getOpenFileName(self, "اختر ملف النسخة الاحتياطية", str(self.backup_service.backups_dir), "SQLite DB (*.db)")
        if not path:
            return
        if QMessageBox.question(self, "تأكيد الاستعادة", "سيتم استبدال البيانات الحالية بالنسخة المختارة. هل تريد المتابعة؟") == QMessageBox.Yes:
            self.backup_service.restore_backup(path)
            QMessageBox.information(self, "تمت الاستعادة", "تمت استعادة النسخة الاحتياطية بنجاح. يُنصح بإعادة تشغيل البرنامج.")
