from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent.parent
DB_PATH = BASE_DIR / "calendar.db"
DATABASE_URL = f"sqlite:///{DB_PATH}"

APP_NAME = "Планировщик задач"
VERSION = "1.0.0"
