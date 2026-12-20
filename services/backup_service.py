import shutil
import sqlite3
from datetime import datetime
from pathlib import Path
from database.db import DatabaseManager
from utils.paths import get_backups_dir


class BackupService:
    def __init__(self, db: DatabaseManager, backups_dir: Path | None = None):
        self.db = db
        self.backups_dir = Path(backups_dir) if backups_dir else get_backups_dir()
        self.backups_dir.mkdir(parents=True, exist_ok=True)

    def create_backup(self, prefix: str = "backup") -> Path:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        dest = self.backups_dir / f"{prefix}_{timestamp}.db"
        # Use SQLite online backup API for safe consistent copy
        with sqlite3.connect(str(self.db.db_path)) as src_conn:
            with sqlite3.connect(str(dest)) as dst_conn:
                src_conn.backup(dst_conn)
        return dest

    def list_backups(self) -> list[dict]:
        items = []
        for p in sorted(self.backups_dir.glob("*.db"), key=lambda x: x.stat().st_mtime, reverse=True):
            items.append({
                "name": p.name,
                "path": str(p),
                "size_kb": round(p.stat().st_size / 1024, 2),
                "modified": datetime.fromtimestamp(p.stat().st_mtime).strftime("%Y-%m-%d %H:%M:%S"),
            })
        return items

    def restore_backup(self, backup_path: str | Path):
        src = Path(backup_path)
        if not src.exists():
            raise FileNotFoundError("ملف النسخة الاحتياطية غير موجود")
        # Create a safety backup before overwriting
        self.create_backup(prefix="pre_restore")
        with sqlite3.connect(str(src)) as src_conn:
            with sqlite3.connect(str(self.db.db_path)) as dst_conn:
                src_conn.backup(dst_conn)
