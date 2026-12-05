"""Application configuration."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)
_db = os.environ.get("FALANA_DB_PATH")
DATABASE_PATH = Path(_db) if _db else DATA_DIR / "falana_bank.db"
DATABASE_URL = f"sqlite:///{DATABASE_PATH}"

# Security
INACTIVITY_TIMEOUT_MINUTES = 15
BCRYPT_ROUNDS = 12

# Money
DEFAULT_CURRENCY = "USD"

# App
APP_NAME = "Falana Bank"
APP_VERSION = "1.0.0"
