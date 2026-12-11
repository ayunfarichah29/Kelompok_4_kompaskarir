"""Memuat config.json dan seed_data.json."""
import json
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
CONFIG = json.loads((BASE_DIR / "config" / "config.json").read_text(encoding="utf-8"))
SEED = json.loads((BASE_DIR / "config" / "seed_data.json").read_text(encoding="utf-8"))
DB_PATH = BASE_DIR / CONFIG["database_path"]
JWT_SECRET = os.environ.get(CONFIG["jwt_secret_env"], "ganti-secret-ini")
