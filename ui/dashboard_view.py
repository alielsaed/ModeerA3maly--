from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame, QGridLayout, QHBoxLayout, QHeaderView, QLabel,
    QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget,
)
from services.dashboard_service import DashboardService
from services.settings_service import SettingsService


class KpiCard(QFrame):
    def __init__(self, title: str, value: str = "0"):
        super().__init__()
        self.setObjectName("KpiCard")
        layout = QVBoxLayout(self)
        self.title_lbl = QLabel(title)
        self.title_lbl.setObjectName("KpiTitle")
        self.value_lbl = QLabel(value)
        self.value_lbl.setObjectName("KpiValue")
        layout.addWidget(self.title_lbl)
        layout.addWidget(self.value_lbl)

    def set_value(self, value: str):
        self.value_lbl.setText(value)


class DashboardView(QWidget):
    def __init__(self, dashboard_service: DashboardService, settings_service: SettingsService):
        super().__init__()
        self.dashboard_service = dashboard_service
        self.settings_service = settings_service
        self._build_ui()
        self.refresh()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setSpacing(16)
        root.setContentsMargins(20, 20, 20, 20)

        grid = QGridLayout()
        grid.setSpacing(12)
        self.cards = {
            "total_clients": KpiCard("إجمالي العملاء"),
            "active_clients": KpiCard("العملاء النشطون"),
            "overdue_clients": KpiCard("المتأخرون في السداد"),
            "monthly_income": KpiCard("الإيرادات الشهرية"),
            "yearly_income": KpiCard("الإيرادات السنوية"),
            "monthly_expenses": KpiCard("المصروفات الشهرية"),
            "net_profit": KpiCard("صافي الأرباح"),
            "sites_due": KpiCard("مواقع قريبة التجديد"),
            "seo_due": KpiCard("اشتراكات SEO قريبة التجديد"),
            "today_tasks": KpiCard("مهام اليوم"),
            "overdue_tasks": KpiCard("مهام متأخرة"),
        }
        positions = [
            ("total_clients", 0, 0), ("active_clients", 0, 1), ("overdue_clients", 0, 2), ("today_tasks", 0, 3),
            ("monthly_income", 1, 0), ("yearly_income", 1, 1), ("monthly_expenses", 1, 2), ("net_profit", 1, 3),
            ("sites_due", 2, 0), ("seo_due", 2, 1), ("overdue_tasks", 2, 2),
        ]
        for key, r, c in positions:
            grid.addWidget(self.cards[key], r, c)
        root.addLayout(grid)

        sec_lbl = QLabel("آخر العمليات المالية")
        sec_lbl.setStyleSheet("font-size: 15px; font-weight: bold; color: #0F172A;")
        root.addWidget(sec_lbl)

        self.tx_table = QTableWidget(0, 5)
        self.tx_table.setHorizontalHeaderLabels(["التاريخ", "النوع", "التصنيف", "المبلغ", "الوصف"])
        self.tx_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tx_table.setEditTriggers(QTableWidget.NoEditTriggers)
        root.addWidget(self.tx_table)

    def refresh(self):
        currency = self.settings_service.get("currency", "ج.م")
        data = self.dashboard_service.get_summary()
        self.cards["total_clients"].set_value(str(data["total_clients"]))
        self.cards["active_clients"].set_value(str(data["active_clients"]))
        self.cards["overdue_clients"].set_value(str(data["overdue_clients"]))
        self.cards["monthly_income"].set_value(f"{data['monthly_income']:,.2f} {currency}")
        self.cards["yearly_income"].set_value(f"{data['yearly_income']:,.2f} {currency}")
        self.cards["monthly_expenses"].set_value(f"{data['monthly_expenses']:,.2f} {currency}")
        self.cards["net_profit"].set_value(f"{data['net_profit']:,.2f} {currency}")
        self.cards["sites_due"].set_value(str(data["sites_due"]))
        self.cards["seo_due"].set_value(str(data["seo_due"]))
        self.cards["today_tasks"].set_value(str(data["today_tasks"]))
        self.cards["overdue_tasks"].set_value(str(data["overdue_tasks"]))

        rows = data["recent_transactions"]
        self.tx_table.setRowCount(len(rows))
        for i, row in enumerate(rows):
            tx_type = "إيراد" if row["tx_type"] == "income" else "مصروف"
            self.tx_table.setItem(i, 0, QTableWidgetItem(row["tx_date"]))
            self.tx_table.setItem(i, 1, QTableWidgetItem(tx_type))
            self.tx_table.setItem(i, 2, QTableWidgetItem(row["category"]))
            self.tx_table.setItem(i, 3, QTableWidgetItem(f"{row['amount']:,.2f} {currency}"))
            self.tx_table.setItem(i, 4, QTableWidgetItem(row["description"]))
