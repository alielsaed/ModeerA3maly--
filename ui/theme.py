APP_QSS = """
QMainWindow, QWidget {
    background-color: #F4F6F9;
    color: #1E293B;
    font-family: "Segoe UI", "Tahoma", "Arial";
    font-size: 13px;
}
#Sidebar {
    background-color: #0F172A;
    border: none;
    min-width: 230px;
    max-width: 230px;
}
#SidebarTitle {
    color: #FFFFFF;
    font-size: 18px;
    font-weight: bold;
    padding: 18px 14px 10px 14px;
}
#SidebarSubtitle {
    color: #94A3B8;
    font-size: 11px;
    padding: 0 14px 16px 14px;
}
QPushButton#NavBtn {
    background-color: transparent;
    color: #CBD5E1;
    border: none;
    text-align: right;
    padding: 12px 18px;
    border-radius: 8px;
    margin: 2px 10px;
    font-size: 13px;
}
QPushButton#NavBtn:hover {
    background-color: #1E293B;
    color: #FFFFFF;
}
QPushButton#NavBtn:checked {
    background-color: #0D9488;
    color: #FFFFFF;
    font-weight: bold;
}
#TopBar {
    background-color: #FFFFFF;
    border-bottom: 1px solid #E2E8F0;
    padding: 10px 20px;
}
#PageTitle {
    font-size: 20px;
    font-weight: bold;
    color: #0F172A;
}
QFrame#KpiCard {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 12px;
    padding: 14px;
}
QLabel#KpiTitle {
    color: #64748B;
    font-size: 12px;
}
QLabel#KpiValue {
    color: #0F172A;
    font-size: 22px;
    font-weight: bold;
}
QTableWidget {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 10px;
    gridline-color: #F1F5F9;
}
QHeaderView::section {
    background-color: #F8FAFC;
    color: #334155;
    padding: 8px;
    border: none;
    border-bottom: 1px solid #E2E8F0;
    font-weight: bold;
}
"""
