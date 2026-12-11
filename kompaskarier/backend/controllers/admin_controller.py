"""UC10–UC13: kelola akun & peran, profesi, instrumen asesmen, katalog kegiatan."""
from fastapi import HTTPException

from controllers.auth_controller import public_user
from database.connection import get_conn


def list_users() -> list:
    with get_conn() as c:
        return [public_user(dict(r)) for r in c.execute("SELECT * FROM users ORDER BY id")]


def set_role(admin: dict, uid: int, role: str) -> dict:
    if uid == admin["id"]:
        raise HTTPException(400, "Tidak dapat mengubah peran sendiri")
    with get_conn() as c:
        c.execute("UPDATE users SET role=? WHERE id=?", (role, uid))
    return {"ok": True}


def delete_user(admin: dict, uid: int) -> dict:
    if uid == admin["id"]:
        raise HTTPException(400, "Tidak dapat menghapus akun sendiri")
    with get_conn() as c:
        c.execute("DELETE FROM users WHERE id=?", (uid,))
    return {"ok": True}


def save_profession(data, pid: int | None = None) -> dict:
    with get_conn() as c:
        if pid is None:
            pid = c.execute("INSERT INTO professions (name, description) VALUES (?,?)", (data.name, data.description)).lastrowid
        else:
            c.execute("UPDATE professions SET name=?, description=? WHERE id=?", (data.name, data.description, pid))
            c.execute("DELETE FROM profession_targets WHERE profession_id=?", (pid,))
        for skill, target in data.targets.items():
            c.execute("INSERT INTO profession_targets VALUES (?,?,?,?)", (pid, skill, target, data.weights.get(skill, 1)))
    return {"id": pid}


def delete_row(table: str, rid: int) -> dict:
    assert table in ("professions", "questions", "activities")
    with get_conn() as c:
        c.execute(f"DELETE FROM {table} WHERE id=?", (rid,))
    return {"ok": True}


def add_question(data) -> dict:
    with get_conn() as c:
        return {"id": c.execute("INSERT INTO questions (text, skill_code) VALUES (?,?)", (data.text, data.skill)).lastrowid}


def add_activity(data) -> dict:
    with get_conn() as c:
        return {"id": c.execute("INSERT INTO activities (title, type, skill_code) VALUES (?,?,?)", (data.title, data.type, data.skill)).lastrowid}
