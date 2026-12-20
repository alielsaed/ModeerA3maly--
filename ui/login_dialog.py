from PySide6.QtWidgets import (
    QDialog, QFormLayout, QLabel, QLineEdit, QMessageBox, QPushButton, QVBoxLayout,
)
from services.settings_service import SettingsService
from utils.security import verify_password


class LoginDialog(QDialog):
    def __init__(self, settings_service: SettingsService, parent=None):
        super().__init__(parent)
        self.settings_service = settings_service
        self.setWindowTitle("تسجيل الدخول – مدير أعمالي")
        self.setMinimumWidth(360)
        self.setModal(True)

        layout = QVBoxLayout(self)
        title = QLabel("مرحبًا بك في مدير أعمالي")
        title.setStyleSheet("font-size: 16px; font-weight: bold; color: #0F172A;")
        layout.addWidget(title)

        form = QFormLayout()
        self.pass_edit = QLineEdit()
        self.pass_edit.setEchoMode(QLineEdit.Password)
        self.pass_edit.setPlaceholderText("أدخل كلمة المرور")
        self.pass_edit.returnPressed.connect(self._check_login)
        form.addRow("كلمة المرور:", self.pass_edit)
        layout.addLayout(form)

        btn_login = QPushButton("دخول")
        btn_login.clicked.connect(self._check_login)
        layout.addWidget(btn_login)

    def _check_login(self):
        stored = self.settings_service.get("password_hash", "")
        if not stored:
            self.accept()
            return
        if verify_password(self.pass_edit.text(), stored):
            self.accept()
        else:
            QMessageBox.warning(self, "خطأ", "كلمة المرور غير صحيحة.")
            self.pass_edit.clear()
