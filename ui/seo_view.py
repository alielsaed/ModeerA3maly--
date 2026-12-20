from PySide6.QtWidgets import (
    QHBoxLayout, QHeaderView, QLineEdit, QPushButton,
    QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget,
)
from services.seo_service import SeoService


class SeoView(QWidget):
    def __init__(self, seo_service: SeoService):
        super().__init__()
        self.seo_service = seo_service
        self._build_ui()
        self.refresh()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(20, 20, 20, 20)
        root.setSpacing(12)
        bar = QHBoxLayout()
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("بحث بالموقع أو الكلمات المفتاحية أو العميل...")
        self.search_edit.textChanged.connect(self.refresh)
        btn_refresh = QPushButton("تحديث")
        btn_refresh.clicked.connect(self.refresh)
        bar.addWidget(self.search_edit)
        bar.addWidget(btn_refresh)
        root.addLayout(bar)

        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels([
            "ID", "الموقع", "العميل", "نوع خدمة SEO", "التجديد القادم", "الحالة"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        root.addWidget(self.table)

    def refresh(self):
        rows = self.seo_service.list_projects(self.search_edit.text())
        self.table.setRowCount(len(rows))
        for i, s in enumerate(rows):
            self.table.setItem(i, 0, QTableWidgetItem(str(s["id"])))
            self.table.setItem(i, 1, QTableWidgetItem(s["site_name"]))
            self.table.setItem(i, 2, QTableWidgetItem(s.get("client_name") or ""))
            self.table.setItem(i, 3, QTableWidgetItem(s.get("seo_service_type") or ""))
            self.table.setItem(i, 4, QTableWidgetItem(s.get("next_renewal_date") or ""))
            self.table.setItem(i, 5, QTableWidgetItem(s.get("status") or ""))
