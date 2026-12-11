"""Membaca katalog (skill, mata kuliah, pertanyaan, profesi, kegiatan) dari database."""
from database.connection import get_conn


def skills() -> dict:
    with get_conn() as c:
        return {r["code"]: r["label"] for r in c.execute("SELECT * FROM skills")}


def courses() -> list:
    with get_conn() as c:
        return [{"id": r["code"], "name": r["name"], "skill": r["skill_code"]} for r in c.execute("SELECT * FROM courses")]


def questions() -> list:
    with get_conn() as c:
        return [{"id": r["id"], "text": r["text"], "skill": r["skill_code"]} for r in c.execute("SELECT * FROM questions WHERE is_active=1")]


def professions() -> list:
    with get_conn() as c:
        out = []
        for p in c.execute("SELECT * FROM professions"):
            t = c.execute("SELECT * FROM profession_targets WHERE profession_id=?", (p["id"],)).fetchall()
            out.append({"id": p["id"], "name": p["name"], "description": p["description"],
                        "targets": {r["skill_code"]: r["target"] for r in t},
                        "weights": {r["skill_code"]: r["weight"] for r in t}})
        return out


def activities() -> list:
    with get_conn() as c:
        return [{"id": r["id"], "title": r["title"], "type": r["type"], "skill": r["skill_code"]} for r in c.execute("SELECT * FROM activities")]
