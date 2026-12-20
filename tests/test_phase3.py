import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from database.db import DatabaseManager
from services.task_service import TaskService
from services.alert_service import AlertService
from services.client_service import ClientService


class TestPhase3(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmpdir.name) / "test.db"
        self.db = DatabaseManager(self.db_path)

    def tearDown(self):
        self.tmpdir.cleanup()

    def test_tasks_filtering_and_status_update(self):
        svc = TaskService(self.db)
        today = date(2026, 12, 19)
        t1 = svc.add_task({"title": "مهمة متأخرة", "start_date": "2026-12-10", "due_date": "2026-12-15"})
        t2 = svc.add_task({"title": "مهمة اليوم", "start_date": "2026-12-19", "due_date": "2026-12-19"})
        t3 = svc.add_task({"title": "مهمة قادمة", "start_date": "2026-12-19", "due_date": "2026-12-25"})

        self.assertEqual(len(svc.list_tasks("المهام المتأخرة", today=today)), 1)
        self.assertEqual(len(svc.list_tasks("مهام اليوم", today=today)), 1)
        self.assertEqual(len(svc.list_tasks("المهام القادمة", today=today)), 1)

        svc.update_task_status(t1, "مكتملة")
        self.assertEqual(len(svc.list_tasks("المهام المتأخرة", today=today)), 0)

    def test_alert_service_collects_all_sources(self):
        today = date(2026, 12, 19)
        ClientService(self.db).add_client({
            "name": "عميل تجديد قريب",
            "start_date": "2026-11-26",
            "next_renewal_date": "2026-12-26",  # 7 days remaining
        })
        TaskService(self.db).add_task({
            "title": "تعديل موقع",
            "start_date": "2026-12-10",
            "due_date": "2026-12-17",  # 2 days overdue
        })
        alerts = AlertService(self.db).collect_alerts(today=today)
        types = [a["type"] for a in alerts]
        self.assertIn("مهمة متأخرة", types)
        self.assertIn("اشتراك عميل", types)
        self.assertEqual(alerts[0]["days_remaining"], -2)


if __name__ == "__main__":
    unittest.main()
