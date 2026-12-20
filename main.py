import sys
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication, QDialog, QMessageBox
from database.db import DatabaseManager
from services.settings_service import SettingsService
from ui.login_dialog import LoginDialog
from ui.main_window import MainWindow
from ui.theme import APP_QSS


def main():
    app = QApplication(sys.argv)
    app.setLayoutDirection(Qt.RightToLeft)
    app.setApplicationName("مدير أعمالي")
    app.setStyleSheet(APP_QSS)

    try:
        db = DatabaseManager()
    except Exception as exc:
        QMessageBox.critical(None, "خطأ في قاعدة البيانات", f"تعذر تهيئة قاعدة البيانات:\n{exc}")
        sys.exit(1)

    settings_svc = SettingsService(db)
    if settings_svc.get("password_hash", ""):
        login = LoginDialog(settings_svc)
        if login.exec() != QDialog.Accepted:
            sys.exit(0)

    window = MainWindow(db)
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
