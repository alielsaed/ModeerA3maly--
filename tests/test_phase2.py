import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from database.db import DatabaseManager
from services.client_service import ClientService
from services.website_service import WebsiteService
from services.seo_service import SeoService
from services.google_ads_service import GoogleAdsService


class TestPhase2(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmpdir.name) / "test.db"
        self.db = DatabaseManager(self.db_path)

    def tearDown(self):
        self.tmpdir.cleanup()

    def test_client_crud_and_renewal_without_auto_payment(self):
        svc = ClientService(self.db)
        cid = svc.add_client({
            "name": "أحمد محمد",
            "phone": "01000000000",
            "service_type": "تطوير موقع",
            "monthly_fee": 1000,
            "start_date": "2026-10-01",
            "next_renewal_date": "2026-11-01",  # Expired
        })
        self.assertEqual(len(svc.list_clients(search="أحمد")), 1)

        # Renew expired subscription without recording payment
        new_date = svc.renew_subscription(cid, today=date(2026, 12, 19), record_payment=False)
        self.assertEqual(new_date, "2027-01-19")
        self.assertEqual(len(svc.get_payments(cid)), 0)

        # Renew active subscription WITH explicit payment confirmation
        new_date2 = svc.renew_subscription(cid, today=date(2026, 12, 19), record_payment=True)
        self.assertEqual(new_date2, "2027-02-19")
        self.assertEqual(len(svc.get_payments(cid)), 1)

    def test_website_renewal_history_and_alerts(self):
        svc = WebsiteService(self.db)
        wid = svc.add_website({
            "site_name": "موقع الشركة",
            "domain_expiry_date": "2026-12-29",
            "alert_days_before": 30,
        })
        alerts = svc.get_expiring_alerts(today=date(2026, 12, 19))
        self.assertEqual(len(alerts), 1)
        self.assertEqual(alerts[0]["days_remaining"], 10)

        svc.record_renewal(wid, "domain", "2027-12-29", cost=500, renewal_date="2026-12-19")
        history = svc.get_renewal_history(wid)
        self.assertEqual(len(history), 1)
        self.assertEqual(history[0]["old_expiry_date"], "2026-12-29")
        self.assertEqual(history[0]["new_expiry_date"], "2027-12-29")

    def test_seo_crud_and_renewal(self):
        svc = SeoService(self.db)
        pid = svc.add_project({
            "site_name": "متجر إلكتروني",
            "seo_service_type": "أرشفة شهرية",
            "monthly_fee": 2000,
            "start_date": "2026-12-01",
            "next_renewal_date": "2027-01-01",
        })
        new_renewal = svc.renew_project(pid, today=date(2026, 12, 19))
        self.assertEqual(new_renewal, "2027-02-01")
        svc.record_payment(pid, 2000, "2026-12-19")
        self.assertEqual(len(svc.get_payments(pid)), 1)

    def test_google_ads_independent_monthly_logs(self):
        svc = GoogleAdsService(self.db)
        aid = svc.add_account({
            "business_name": "عيادة أسنان",
            "ads_account_id": "123-456-7890",
            "monthly_budget": 10000,
            "management_fee": 1500,
            "start_date": "2026-11-01",
            "next_renewal_date": "2026-12-01",
        })
        svc.save_monthly_log(aid, "2026-11", 9500, 1500, "مدفوع", "أداء ممتاز")
        svc.save_monthly_log(aid, "2026-12", 4000, 1500, "غير مدفوع", "قيد التشغيل")
        logs = svc.get_monthly_logs(aid)
        self.assertEqual(len(logs), 2)
        self.assertEqual(logs[0]["month_label"], "2026-12")
        self.assertEqual(logs[1]["month_label"], "2026-11")


if __name__ == "__main__":
    unittest.main()
