from PySide6.QtWidgets import (
    QHBoxLayout, QHeaderView, QLineEdit, QPushButton,
    QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget,
)
from services.website_service import WebsiteService


class WebsitesView(QWidget):
    def __init__(self, website_service: WebsiteService):
        super().__init__()
        self.website_service = website_service
        self._build_ui()
        self.refresh()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(20, 20, 20, 20)
        root.setSpacing(12)
        bar = QHBoxLayout()
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("بحث باسم الموقع أو الرابط أو العميل...")
        self.search_edit.textChanged.connect(self.refresh)
        btn_refresh = QPushButton("تحديث")
        btn_refresh.clicked.connect(self.refresh)
        bar.addWidget(self.search_edit)
        bar.addWidget(btn_refresh)
        root.addLayout(bar)

        self.table = QTableWidget(0, 7)
        self.table.setHorizontalHeaderLabels([
            "ID", "الموقع", "العميل", "انتهاء الدومين", "انتهاء الاستضافة", "انتهاء SSL", "الحالة"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        root.addWidget(self.table)

    def refresh(self):
        rows = self.website_service.list_websites(self.search_edit.text())
        self.table.setRowCount(len(rows))
        for i, w in enumerate(rows):
            self.table.setItem(i, 0, QTableWidgetItem(str(w["id"])))
            self.table.setItem(i, 1, QTableWidgetItem(w["site_name"]))
            self.table.setItem(i, 2, QTableWidgetItem(w.get("client_name") or ""))
            self.table.setItem(i, 3, QTableWidgetItem(w.get("domain_expiry_date") or ""))
            self.table.setItem(i, 4, QTableWidgetItem(w.get("hosting_expiry_date") or ""))
            self.table.setItem(i, 5, QTableWidgetItem(w.get("ssl_expiry_date") or ""))
            self.table.setItem(i, 6, QTableWidgetItem(w.get("status") or ""))
