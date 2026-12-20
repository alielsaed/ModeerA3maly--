import os
import sys
from pathlib import Path

APP_NAME = "ModeerA3maly"


def get_user_data_dir() -> Path:
    """Return persistent user data directory outside the application folder."""
    if sys.platform == "win32":
        base = os.environ.get("LOCALAPPDATA") or os.environ.get("APPDATA")
        data_dir = Path(base) / APP_NAME if base else Path.home() / APP_NAME
    else:
        data_dir = Path.home() / ".local" / "share" / APP_NAME
    data_dir.mkdir(parents=True, exist_ok=True)
    return data_dir


def get_db_path() -> Path:
    return get_user_data_dir() / "modeer_a3maly.db"


def get_backups_dir() -> Path:
    d = get_user_data_dir() / "backups"
    d.mkdir(parents=True, exist_ok=True)
    return d


def get_resource_path(relative_path: str) -> Path:
    """Resolve resource path both in dev mode and PyInstaller bundle."""
    base = getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent)
    return Path(base) / relative_path
