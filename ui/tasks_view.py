from datetime import date
from PySide6.QtWidgets import (
    QCalendarWidget, QComboBox, QDialog, QDialogButtonBox, QFormLayout,
    QHBoxLayout, QHeaderView, QLineEdit, QMessageBox, QPushButton,
    QTabWidget, QTableWidget, QTableWidgetItem, QTextEdit, QVBoxLayout, QWidget,
)
from services.task_service import TaskService
from utils.date_helpers import format_date


class TaskDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("إضافة مهمة جديدة")
        self.setMinimumWidth(400)
        layout = QFormLayout(self)
        today_str = format_date(date.today())

        self.title_edit = QLineEdit()
        self.desc_edit = QTextEdit()
        self.desc_edit.setMaximumHeight(70)
        self.start_edit = QLineEdit(today_str)
        self.due_edit = QLineEdit(today_str)
        self.priority_combo = QComboBox()
        self.priority_combo.addItems(["عالية", "متوسطة", "منخفضة"])
        self.status_combo = QComboBox()
        self.status_combo.addItems(["جديدة", "قيد التنفيذ", "مكتملة", "مؤجلة"])

        layout.addRow("عنوان المهمة *:", self.title_edit)
        layout.addRow("الوصف:", self.desc_edit)
        layout.addRow("تاريخ البداية (YYYY-MM-DD):", self.start_edit)
        layout.addRow("تاريخ الاستحقاق (YYYY-MM-DD):", self.due_edit)
        layout.addRow("الأولوية:", self.priority_combo)
        layout.addRow("الحالة:", self.status_combo)

        buttons = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

    def get_data(self) -> dict:
        return {
            "title": self.title_edit.text().strip(),
            "description": self.desc_edit.toPlainText().strip(),
            "start_date": self.start_edit.text().strip(),
            "due_date": self.due_edit.text().strip(),
            "priority": self.priority_combo.currentText(),
            "status": self.status_combo.currentText(),
        }


class TasksView(QWidget):
    def __init__(self, task_service: TaskService):
        super().__init__()
        self.task_service = task_service
        self._build_ui()
        self.refresh()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(20, 20, 20, 20)

        tabs = QTabWidget()
        list_tab = QWidget()
        l_layout = QVBoxLayout(list_tab)

        bar = QHBoxLayout()
        self.view_combo = QComboBox()
        self.view_combo.addItems(["الكل", "مهام اليوم", "المهام القادمة", "المهام المتأخرة"])
        self.view_combo.currentTextChanged.connect(self.refresh)
        btn_add = QPushButton("إضافة مهمة")
        btn_done = QPushButton("تعيين مكتملة")
        btn_del = QPushButton("حذف")

        btn_add.clicked.connect(self._add_task)
        btn_done.clicked.connect(self._mark_done)
        btn_del.clicked.connect(self._delete_task)

        bar.addWidget(self.view_combo)
        bar.addWidget(btn_add)
        bar.addWidget(btn_done)
        bar.addWidget(btn_del)
        l_layout.addLayout(bar)

        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels(["ID", "العنوان", "الاستحقاق", "الأولوية", "الحالة", "العميل"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        l_layout.addWidget(self.table)

        cal_tab = QWidget()
        c_layout = QVBoxLayout(cal_tab)
        self.calendar = QCalendarWidget()
        c_layout.addWidget(self.calendar)

        tabs.addTab(list_tab, "قائمة المهام")
        tabs.addTab(cal_tab, "التقويم الشهري")
        root.addWidget(tabs)

    def refresh(self):
        rows = self.task_service.list_tasks(view_filter=self.view_combo.currentText())
        self.table.setRowCount(len(rows))
        for i, t in enumerate(rows):
            self.table.setItem(i, 0, QTableWidgetItem(str(t["id"])))
            self.table.setItem(i, 1, QTableWidgetItem(t["title"]))
            self.table.setItem(i, 2, QTableWidgetItem(t["due_date"]))
            self.table.setItem(i, 3, QTableWidgetItem(t["priority"]))
            self.table.setItem(i, 4, QTableWidgetItem(t["status"]))
            self.table.setItem(i, 5, QTableWidgetItem(t.get("client_name") or ""))

    def _add_task(self):
        dlg = TaskDialog(self)
        if dlg.exec() == QDialog.Accepted:
            data = dlg.get_data()
            if not data["title"]:
                QMessageBox.warning(self, "خطأ", "عنوان المهمة مطلوب.")
                return
            self.task_service.add_task(data)
            self.refresh()

    def _selected_id(self) -> int | None:
        row = self.table.currentRow()
        if row < 0:
            return None
        return int(self.table.item(row, 0).text())

    def _mark_done(self):
        tid = self._selected_id()
        if tid:
            self.task_service.update_task_status(tid, "مكتملة")
            self.refresh()

    def _delete_task(self):
        tid = self._selected_id()
        if tid and QMessageBox.question(self, "تأكيد", "حذف المهمة؟") == QMessageBox.Yes:
            self.task_service.delete_task(tid)
            self.refresh()
