import sqlite3
from pathlib import Path
from contextlib import contextmanager
from utils.paths import get_db_path, get_resource_path


class DatabaseManager:
    def __init__(self, db_path: Path | None = None):
        self.db_path = Path(db_path) if db_path else get_db_path()
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.initialize()

    @contextmanager
    def connect(self):
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.execute("PRAGMA journal_mode = WAL;")
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def initialize(self):
        schema_path = get_resource_path("database/schema.sql")
        schema_sql = schema_path.read_text(encoding="utf-8")
        with self.connect() as conn:
            conn.executescript(schema_sql)
            # Ensure default settings exist (never overwrite user values)
            defaults = {
                "business_name": "مدير أعمالي",
                "provider_name": "",
                "provider_phone": "",
                "provider_email": "",
                "currency": "ج.م",
                "alert_days": "30,15,7,1",
                "auto_backup_enabled": "1",
                "autostart_windows": "0",
                "password_hash": "",
                "invoice_footer": "شكرًا لتعاملكم معنا",
            }
            for k, v in defaults.items():
                conn.execute(
                    "INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)", (k, v)
                )
