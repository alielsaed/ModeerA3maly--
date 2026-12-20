from PySide6.QtWidgets import (
    QHBoxLayout, QHeaderView, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget,
)
from services.alert_service import AlertService


class AlertsView(QWidget):
    def __init__(self, alert_service: AlertService):
        super().__init__()
        self.alert_service = alert_service
        self._build_ui()
        self.refresh()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(20, 20, 20, 20)
        root.setSpacing(12)

        bar = QHBoxLayout()
        self.summary_lbl = QLabel("التنبيهات النشطة")
        self.summary_lbl.setStyleSheet("font-size: 15px; font-weight: bold;")
        btn_refresh = QPushButton("تحديث التنبيهات")
        btn_refresh.clicked.connect(self.refresh)
        bar.addWidget(self.summary_lbl)
        bar.addStretch()
        bar.addWidget(btn_refresh)
        root.addLayout(bar)

        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["النوع", "العنصر", "تاريخ الاستحقاق", "الأيام المتبقية"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        root.addWidget(self.table)

    def refresh(self):
        alerts = self.alert_service.collect_alerts()
        self.summary_lbl.setText(f"إجمالي التنبيهات النشطة: {len(alerts)}")
        self.table.setRowCount(len(alerts))
        for i, a in enumerate(alerts):
            rem = a["days_remaining"]
            rem_text = f"متأخر {abs(rem)} يوم" if rem < 0 else ("اليوم" if rem == 0 else f"بعد {rem} يوم")
            self.table.setItem(i, 0, QTableWidgetItem(a["type"]))
            self.table.setItem(i, 1, QTableWidgetItem(a["title"]))
            self.table.setItem(i, 2, QTableWidgetItem(a["due_date"]))
            self.table.setItem(i, 3, QTableWidgetItem(rem_text))
