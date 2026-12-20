from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QButtonGroup, QFrame, QHBoxLayout, QLabel, QMainWindow,
    QPushButton, QStackedWidget, QVBoxLayout, QWidget,
)
from database.db import DatabaseManager
from services.client_service import ClientService
from services.dashboard_service import DashboardService
from services.google_ads_service import GoogleAdsService
from services.seo_service import SeoService
from services.settings_service import SettingsService
from services.website_service import WebsiteService
from ui.clients_view import ClientsView
from ui.dashboard_view import DashboardView
from ui.google_ads_view import GoogleAdsView
from ui.seo_view import SeoView
from ui.websites_view import WebsitesView


class PlaceholderView(QWidget):
    def __init__(self, title: str, phase_note: str):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        lbl = QLabel(title)
        lbl.setStyleSheet("font-size: 20px; font-weight: bold; color: #0F172A;")
        note = QLabel(phase_note)
        note.setStyleSheet("font-size: 14px; color: #64748B;")
        layout.addWidget(lbl, alignment=Qt.AlignCenter)
        layout.addWidget(note, alignment=Qt.AlignCenter)


class MainWindow(QMainWindow):
    def __init__(self, db: DatabaseManager):
        super().__init__()
        self.db = db
        self.settings_service = SettingsService(db)
        self.dashboard_service = DashboardService(db)
        self.client_service = ClientService(db)
        self.website_service = WebsiteService(db)
        self.seo_service = SeoService(db)
        self.ads_service = GoogleAdsService(db)
        self.setWindowTitle("مدير أعمالي – My Business Manager")
        self.resize(1280, 780)
        self._build_ui()

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sb_layout = QVBoxLayout(sidebar)
        sb_layout.setContentsMargins(0, 0, 0, 0)
        sb_layout.setSpacing(2)

        title = QLabel("مدير أعمالي")
        title.setObjectName("SidebarTitle")
        subtitle = QLabel("My Business Manager")
        subtitle.setObjectName("SidebarSubtitle")
        sb_layout.addWidget(title)
        sb_layout.addWidget(subtitle)

        self.nav_group = QButtonGroup(self)
        self.nav_group.setExclusive(True)
        self.stack = QStackedWidget()

        pages = [
            ("لوحة التحكم", DashboardView(self.dashboard_service, self.settings_service)),
            ("العملاء والاشتراكات", ClientsView(self.client_service, self.settings_service)),
            ("المواقع والتجديدات", WebsitesView(self.website_service)),
            ("SEO والأرشفة", SeoView(self.seo_service)),
            ("Google Ads", GoogleAdsView(self.ads_service)),
            ("المهام والتقويم", PlaceholderView("إدارة المهام والتقويم", "سيتم تفعيله في المرحلة الثالثة")),
            ("الإدارة المالية", PlaceholderView("الإدارة المالية والتقارير", "سيتم تفعيله في المرحلة الرابعة")),
            ("الفواتير PDF", PlaceholderView("إدارة الفواتير PDF", "سيتم تفعيله في المرحلة الرابعة")),
            ("التنبيهات", PlaceholderView("التنبيهات والإشعارات", "سيتم تفعيله في المرحلة الثالثة")),
            ("الإعدادات", PlaceholderView("الإعدادات والنسخ الاحتياطي", "سيتم تفعيله في المرحلة الخامسة")),
        ]

        self.page_titles = []
        for idx, (label, widget) in enumerate(pages):
            btn = QPushButton(label)
            btn.setObjectName("NavBtn")
            btn.setCheckable(True)
            if idx == 0:
                btn.setChecked(True)
            btn.clicked.connect(lambda checked=False, i=idx: self.switch_page(i))
            self.nav_group.addButton(btn, idx)
            sb_layout.addWidget(btn)
            self.stack.addWidget(widget)
            self.page_titles.append(label)

        sb_layout.addStretch()

        content_container = QWidget()
        content_layout = QVBoxLayout(content_container)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        topbar = QFrame()
        topbar.setObjectName("TopBar")
        tb_layout = QHBoxLayout(topbar)
        self.page_title_lbl = QLabel("لوحة التحكم")
        self.page_title_lbl.setObjectName("PageTitle")
        tb_layout.addWidget(self.page_title_lbl)
        tb_layout.addStretch()

        content_layout.addWidget(topbar)
        content_layout.addWidget(self.stack)

        main_layout.addWidget(sidebar)
        main_layout.addWidget(content_container, stretch=1)

    def switch_page(self, index: int):
        self.stack.setCurrentIndex(index)
        self.page_title_lbl.setText(self.page_titles[index])
        current_widget = self.stack.currentWidget()
        if hasattr(current_widget, "refresh"):
            current_widget.refresh()
