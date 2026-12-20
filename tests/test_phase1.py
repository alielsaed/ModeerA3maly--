import tempfile
import unittest
from datetime import date
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from database.db import DatabaseManager
from services.settings_service import SettingsService
from services.dashboard_service import DashboardService
from utils.security import hash_password, verify_password
from utils.date_helpers import add_months, calculate_next_renewal


class TestPhase1(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmpdir.name) / "test.db"
        self.db = DatabaseManager(self.db_path)

    def tearDown(self):
        self.tmpdir.cleanup()

    def test_settings_persistence(self):
        svc = SettingsService(self.db)
        self.assertEqual(svc.get("currency"), "ج.م")
        svc.set("currency", "ر.س")
        self.assertEqual(svc.get("currency"), "ر.س")

    def test_password_hashing(self):
        h = hash_password("MyStrongP@ss123")
        self.assertTrue(verify_password("MyStrongP@ss123", h))
        self.assertFalse(verify_password("WrongPassword", h))

    def test_add_months_edge_cases(self):
        # Jan 31 -> Feb 28 (non-leap) or Feb 29 (leap)
        self.assertEqual(add_months(date(2025, 1, 31), 1), date(2025, 2, 28))
        self.assertEqual(add_months(date(2024, 1, 31), 1), date(2024, 2, 29))
        self.assertEqual(add_months(date(2026, 12, 19), 1), date(2027, 1, 19))

    def test_renewal_rules(self):
        today = date(2026, 12, 19)
        # Expired -> starts from today
        self.assertEqual(calculate_next_renewal("2026-10-01", today=today), date(2027, 1, 19))
        # Still active -> extends from current renewal date
        self.assertEqual(calculate_next_renewal("2026-12-25", today=today), date(2027, 1, 25))

    def test_dashboard_summary(self):
        with self.db.connect() as conn:
            conn.execute(
                "INSERT INTO clients (name, start_date, next_renewal_date, subscription_status, payment_status) "
                "VALUES ('أحمد', '2026-12-01', '2027-01-01', 'نشط', 'مدفوع')"
            )
            conn.execute(
                "INSERT INTO financial_transactions (tx_type, tx_date, amount, description) "
                "VALUES ('income', '2026-12-19', 1500, 'اشتراك شهري')"
            )
            conn.execute(
                "INSERT INTO financial_transactions (tx_type, tx_date, amount, description) "
                "VALUES ('expense', '2026-12-19', 300, 'استضافة')"
            )
        summary = DashboardService(self.db).get_summary(today=date(2026, 12, 19))
        self.assertEqual(summary["total_clients"], 1)
        self.assertEqual(summary["active_clients"], 1)
        self.assertEqual(summary["monthly_income"], 1500.0)
        self.assertEqual(summary["monthly_expenses"], 300.0)
        self.assertEqual(summary["net_profit"], 1200.0)


if __name__ == "__main__":
    unittest.main()
