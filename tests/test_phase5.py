import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from database.db import DatabaseManager
from services.backup_service import BackupService
from services.settings_service import SettingsService
from services.client_service import ClientService
from utils.security import hash_password, verify_password


class TestPhase5(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmpdir.name) / "test.db"
        self.backups_dir = Path(self.tmpdir.name) / "backups"
        self.db = DatabaseManager(self.db_path)

    def tearDown(self):
        self.tmpdir.cleanup()

    def test_backup_and_restore(self):
        clients = ClientService(self.db)
        bk = BackupService(self.db, backups_dir=self.backups_dir)

        cid = clients.add_client({
            "name": "عميل أصلي",
            "start_date": "2026-12-01",
            "next_renewal_date": "2027-01-01",
        })
        backup_file = bk.create_backup(prefix="manual")
        self.assertTrue(backup_file.exists())

        # Delete client after backup
        clients.delete_client(cid)
        self.assertEqual(len(clients.list_clients()), 0)

        # Restore backup
        bk.restore_backup(backup_file)
        self.assertEqual(len(clients.list_clients()), 1)
        self.assertEqual(clients.list_clients()[0]["name"], "عميل أصلي")

    def test_password_settings_flow(self):
        svc = SettingsService(self.db)
        hashed = hash_password("Secret2026")
        svc.set("password_hash", hashed)
        stored = svc.get("password_hash")
        self.assertTrue(verify_password("Secret2026", stored))
        self.assertFalse(verify_password("wrong", stored))


if __name__ == "__main__":
    unittest.main()
