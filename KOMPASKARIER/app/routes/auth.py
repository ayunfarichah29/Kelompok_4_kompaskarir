import re
from flask import Blueprint, request, jsonify
from flask_login import login_user, logout_user, current_user, login_required
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError
from ..extensions import db
from ..models import User, StudentProfile

bp = Blueprint("auth", __name__, url_prefix="/api/auth")

@bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}
    nim = data.get("nim")
    full_name = data.get("full_name")
    email = data.get("email")
    study_program = data.get("study_program")
    password = data.get("password")
    semester = data.get("semester")

    if not all(isinstance(value, str) for value in (nim, full_name, email, study_program, password)):
        return jsonify({"error": "Semua kolom pendaftaran wajib diisi."}), 422

    nim = nim.strip()
    full_name = full_name.strip()
    email = email.strip().lower()
    study_program = study_program.strip()
    if (
        not nim
        or len(nim) > 30
        or not full_name
        or len(full_name) > 150
        or not study_program
        or len(study_program) > 120
        or len(email) > 150
        or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email)
        or not 8 <= len(password) <= 128
    ):
        return jsonify({"error": "Data pendaftaran tidak valid. Kata sandi harus 8–128 karakter."}), 422
    if isinstance(semester, bool):
        return jsonify({"error": "Semester harus berupa angka antara 1 dan 14."}), 422
    try:
        semester = int(semester)
    except (TypeError, ValueError):
        return jsonify({"error": "Semester harus berupa angka antara 1 dan 14."}), 422
    if semester < 1 or semester > 14:
        return jsonify({"error": "Semester harus berupa angka antara 1 dan 14."}), 422

    existing_user = User.query.filter(
        or_(User.identifier == nim, User.email == email)
    ).first()
    if existing_user or StudentProfile.query.filter_by(nim=nim).first():
        return jsonify({"error": "NIM atau email sudah terdaftar."}), 409

    user = User(identifier=nim, email=email, role="STUDENT")
    user.set_password(password)
    db.session.add(user)
    try:
        db.session.flush()
        db.session.add(StudentProfile(
            user_id=user.id,
            nim=nim,
            full_name=full_name,
            study_program=study_program,
            semester=semester,
        ))
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "NIM atau email sudah terdaftar."}), 409

    login_user(user)
    return jsonify({
        "message": "Pendaftaran berhasil.",
        "user": {
            "id": user.id,
            "identifier": user.identifier,
            "email": user.email,
            "role": user.role,
        },
    }), 201

@bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    identifier = (data.get("identifier") or "").strip()
    password = data.get("password") or ""
    if not identifier or not password:
        return jsonify({"error": "Identifier dan kata sandi wajib diisi."}), 422
    user = User.query.filter_by(identifier=identifier).first()
    if not user or not user.is_active or not user.check_password(password):
        return jsonify({"error": "Identitas atau kata sandi tidak sesuai."}), 401
    login_user(user)
    return jsonify({"message": "Login berhasil.", "user": {
        "id": user.id, "identifier": user.identifier, "email": user.email, "role": user.role
    }})

@bp.post("/logout")
@login_required
def logout():
    logout_user()
    return jsonify({"message": "Logout berhasil."})

@bp.get("/me")
@login_required
def me():
    return jsonify({"id": current_user.id, "identifier": current_user.identifier,
                    "email": current_user.email, "role": current_user.role})
