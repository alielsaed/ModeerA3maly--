from PySide6.QtWidgets import (
    QHBoxLayout, QHeaderView, QLineEdit, QPushButton,
    QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget,
)
from services.google_ads_service import GoogleAdsService


class GoogleAdsView(QWidget):
    def __init__(self, ads_service: GoogleAdsService):
        super().__init__()
        self.ads_service = ads_service
        self._build_ui()
        self.refresh()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(20, 20, 20, 20)
        root.setSpacing(12)
        bar = QHBoxLayout()
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("بحث بالنشاط التجاري أو معرف الحساب...")
        self.search_edit.textChanged.connect(self.refresh)
        btn_refresh = QPushButton("تحديث")
        btn_refresh.clicked.connect(self.refresh)
        bar.addWidget(self.search_edit)
        bar.addWidget(btn_refresh)
        root.addLayout(bar)

        self.table = QTableWidget(0, 7)
        self.table.setHorizontalHeaderLabels([
            "ID", "النشاط التجاري", "معرف الحساب", "الميزانية الشهرية", "أتعاب الإدارة", "التجديد القادم", "حالة الحساب"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        root.addWidget(self.table)

    def refresh(self):
        rows = self.ads_service.list_accounts(self.search_edit.text())
        self.table.setRowCount(len(rows))
        for i, g in enumerate(rows):
            self.table.setItem(i, 0, QTableWidgetItem(str(g["id"])))
            self.table.setItem(i, 1, QTableWidgetItem(g["business_name"]))
            self.table.setItem(i, 2, QTableWidgetItem(g.get("ads_account_id") or ""))
            self.table.setItem(i, 3, QTableWidgetItem(f"{g['monthly_budget']:,.2f}"))
            self.table.setItem(i, 4, QTableWidgetItem(f"{g['management_fee']:,.2f}"))
            self.table.setItem(i, 5, QTableWidgetItem(g.get("next_renewal_date") or ""))
            self.table.setItem(i, 6, QTableWidgetItem(g.get("account_status") or ""))
