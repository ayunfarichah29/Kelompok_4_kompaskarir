from fastapi import HTTPException

from database.connection import get_conn
from services.auth_service import create_token, hash_password, verify_password

PUBLIC = ("id", "name", "email", "role", "nim", "semester", "university", "bio", "created_at")


def public_user(row: dict) -> dict:
    return {k: row[k] for k in PUBLIC}


def register(data) -> dict:
    with get_conn() as c:
        if c.execute("SELECT 1 FROM users WHERE lower(email)=lower(?)", (data.email,)).fetchone():
            raise HTTPException(409, "Email sudah terdaftar")
        cur = c.execute("INSERT INTO users (name,email,password_hash) VALUES (?,?,?)", (data.name, data.email.lower(), hash_password(data.password)))
        row = dict(c.execute("SELECT * FROM users WHERE id=?", (cur.lastrowid,)).fetchone())
    return {"token": create_token(row["id"], row["role"]), "user": public_user(row)}


def login(data) -> dict:
    with get_conn() as c:
        row = c.execute("SELECT * FROM users WHERE lower(email)=lower(?)", (data.email,)).fetchone()
    if not row or not verify_password(data.password, row["password_hash"]):
        raise HTTPException(401, "Email atau kata sandi salah")
    return {"token": create_token(row["id"], row["role"]), "user": public_user(dict(row))}
