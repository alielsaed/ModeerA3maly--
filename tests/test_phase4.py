import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from database.db import DatabaseManager
from services.finance_service import FinanceService
from services.invoice_service import InvoiceService
from reports.pdf_invoice import generate_invoice_pdf


class TestPhase4(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmpdir.name) / "test.db"
        self.db = DatabaseManager(self.db_path)

    def tearDown(self):
        self.tmpdir.cleanup()

    def test_finance_report_calculations(self):
        svc = FinanceService(self.db)
        today = date(2026, 12, 19)
        svc.add_transaction({"tx_type": "income", "category": "SEO", "tx_date": "2026-12-19", "amount": 3000})
        svc.add_transaction({"tx_type": "income", "category": "مواقع", "tx_date": "2026-12-05", "amount": 2000})
        svc.add_transaction({"tx_type": "expense", "category": "استضافة", "tx_date": "2026-12-10", "amount": 800})

        rep = svc.get_financial_report(today=today)
        self.assertEqual(rep["daily_income"], 3000.0)
        self.assertEqual(rep["monthly_income"], 5000.0)
        self.assertEqual(rep["monthly_expenses"], 800.0)
        self.assertEqual(rep["monthly_net_profit"], 4200.0)

    def test_invoice_creation_and_pdf_export(self):
        svc = InvoiceService(self.db)
        inv_id = svc.create_invoice(
            client_name="شركة النور",
            items=[{"description": "إدارة حملة Google Ads", "amount": 1500}],
            issue_date="2026-12-19",
            payment_status="مدفوعة",
        )
        inv = svc.get_invoice(inv_id)
        self.assertEqual(inv["invoice_number"], "INV-2026-0001")
        self.assertEqual(inv["total_amount"], 1500.0)

        pdf_path = Path(self.tmpdir.name) / "test_invoice.pdf"
        generate_invoice_pdf(inv, {"business_name": "ModeerA3maly"}, pdf_path, currency="EGP")
        self.assertTrue(pdf_path.exists())
        self.assertGreater(pdf_path.stat().st_size, 500)


if __name__ == "__main__":
    unittest.main()
