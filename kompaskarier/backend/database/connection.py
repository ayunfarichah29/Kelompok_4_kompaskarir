"""Koneksi SQLite dan inisialisasi skema + seed dari JSON."""
import sqlite3
from pathlib import Path

import bcrypt

from config.settings import DB_PATH, SEED

SCHEMA = Path(__file__).with_name("schema.sql")


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db() -> None:
    conn = get_conn()
    conn.executescript(SCHEMA.read_text(encoding="utf-8"))
    if conn.execute("SELECT COUNT(*) FROM skills").fetchone()[0] == 0:
        for code, label in SEED["skills"].items():
            conn.execute("INSERT INTO skills VALUES (?,?)", (code, label))
        for c in SEED["courses"]:
            conn.execute("INSERT INTO courses VALUES (?,?,?)", (c["id"], c["name"], c["skill"]))
        for q in SEED["questions"]:
            conn.execute("INSERT INTO questions (text, skill_code) VALUES (?,?)", (q["text"], q["skill"]))
        for p in SEED["professions"]:
            cur = conn.execute("INSERT INTO professions (name, description) VALUES (?,?)", (p["name"], p["description"]))
            for skill, target in p["targets"].items():
                conn.execute("INSERT INTO profession_targets VALUES (?,?,?,?)", (cur.lastrowid, skill, target, p["weights"].get(skill, 1)))
        for a in SEED["activities"]:
            conn.execute("INSERT INTO activities (title, type, skill_code) VALUES (?,?,?)", (a["title"], a["type"], a["skill"]))
        pw = bcrypt.hashpw(b"admin123", bcrypt.gensalt()).decode()
        conn.execute("INSERT INTO users (name, email, password_hash, role) VALUES (?,?,?, 'ADMIN')", ("Admin Sistem", "admin@kompaskarier.id", pw))
    conn.commit()
    conn.close()
