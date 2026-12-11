from flask import Blueprint, request, jsonify
from flask_login import login_user, logout_user, current_user, login_required
from ..models import User

bp = Blueprint("auth", __name__, url_prefix="/api/auth")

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
