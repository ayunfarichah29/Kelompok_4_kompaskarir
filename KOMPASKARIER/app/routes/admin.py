from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from ..extensions import db
from ..models import User, Competency, Career, CareerCompetency, AssessmentQuestion, LearningResource, ResourceCompetency, Course, CourseCompetency

bp = Blueprint("admin", __name__, url_prefix="/api/admin")

def admin_only():
    return current_user.is_authenticated and current_user.role == "ADMIN"

@bp.post("/users")
@login_required
def create_user():
    if not admin_only():
        return jsonify({"error": "Akses khusus admin."}), 403
    data = request.get_json(silent=True) or {}
    try:
        role = data["role"]
        if role not in ("STUDENT", "ADMIN"):
            raise ValueError()
        user = User(identifier=data["identifier"].strip(), email=data["email"].strip(), role=role)
        user.set_password(data["password"])
        db.session.add(user)
        db.session.commit()
        return jsonify({"message": "Akun dibuat.", "user_id": user.id}), 201
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Data akun tidak valid atau identifier/email sudah digunakan."}), 422

@bp.post("/competencies")
@login_required
def create_competency():
    if not admin_only():
        return jsonify({"error": "Akses khusus admin."}), 403
    data = request.get_json(silent=True) or {}
    try:
        row = Competency(code=data["code"], name=data["name"], category=data["category"],
                         description=data.get("description"))
        db.session.add(row); db.session.commit()
        return jsonify({"message": "Kompetensi dibuat.", "id": row.id}), 201
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Kompetensi tidak valid atau kode sudah digunakan."}), 422

@bp.post("/careers")
@login_required
def create_career():
    if not admin_only():
        return jsonify({"error": "Akses khusus admin."}), 403
    data = request.get_json(silent=True) or {}
    try:
        row = Career(name=data["name"], description=data.get("description"))
        db.session.add(row); db.session.commit()
        return jsonify({"message": "Profesi dibuat.", "id": row.id}), 201
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Nama profesi tidak valid atau sudah ada."}), 422

@bp.post("/career-matrix")
@login_required
def set_career_matrix_item():
    if not admin_only():
        return jsonify({"error": "Akses khusus admin."}), 403
    data = request.get_json(silent=True) or {}
    try:
        career_id, competency_id = int(data["career_id"]), int(data["competency_id"])
        target, weight = float(data["target_score"]), float(data["weight"])
        if not 0 <= target <= 100 or not 0 < weight <= 1:
            raise ValueError()
        row = CareerCompetency.query.get((career_id, competency_id))
        if row:
            row.target_score, row.weight = target, weight
        else:
            db.session.add(CareerCompetency(career_id=career_id, competency_id=competency_id,
                                            target_score=target, weight=weight))
        db.session.commit()
        return jsonify({"message": "Indikator profesi tersimpan. Pastikan total bobot profesi tepat 1,00."})
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Matriks tidak valid."}), 422

@bp.post("/assessment-questions")
@login_required
def create_question():
    if not admin_only():
        return jsonify({"error": "Akses khusus admin."}), 403
    data = request.get_json(silent=True) or {}
    try:
        row = AssessmentQuestion(competency_id=int(data["competency_id"]),
            question_code=data["question_code"], version_no=int(data.get("version_no", 1)),
            statement=data["statement"], is_reverse_scored=bool(data.get("is_reverse_scored", False)))
        db.session.add(row); db.session.commit()
        return jsonify({"message": "Pertanyaan dibuat.", "id": row.id}), 201
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Pertanyaan tidak valid."}), 422

@bp.post("/learning-resources")
@login_required
def create_resource():
    if not admin_only():
        return jsonify({"error": "Akses khusus admin."}), 403
    data = request.get_json(silent=True) or {}
    try:
        row = LearningResource(title=data["title"], description=data.get("description"),
            activity_type=data.get("activity_type"), provider=data.get("provider"), url=data.get("url"))
        db.session.add(row); db.session.flush()
        for cid in data.get("competency_ids", []):
            db.session.add(ResourceCompetency(resource_id=row.id, competency_id=int(cid)))
        db.session.commit()
        return jsonify({"message": "Kegiatan pengembangan dibuat.", "id": row.id}), 201
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Data kegiatan tidak valid."}), 422


@bp.post("/courses")
@login_required
def create_course():
    if not admin_only():
        return jsonify({"error": "Akses khusus admin."}), 403
    data = request.get_json(silent=True) or {}
    try:
        row = Course(code=data["code"].strip(), name=data["name"].strip(),
                     credits=int(data.get("credits", 2)))
        if row.credits < 1:
            raise ValueError()
        db.session.add(row)
        db.session.commit()
        return jsonify({"message": "Mata kuliah dibuat.", "id": row.id}), 201
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Data mata kuliah tidak valid atau kode sudah digunakan."}), 422

@bp.post("/course-mappings")
@login_required
def create_course_mapping():
    if not admin_only():
        return jsonify({"error": "Akses khusus admin."}), 403
    data = request.get_json(silent=True) or {}
    try:
        course_id = int(data["course_id"])
        competency_id = int(data["competency_id"])
        weight = float(data["relevance_weight"])
        if weight <= 0 or weight > 1:
            raise ValueError()
        row = CourseCompetency(course_id=course_id, competency_id=competency_id,
                               relevance_weight=weight)
        db.session.add(row)
        db.session.commit()
        return jsonify({"message": "Pemetaan mata kuliah-kompetensi dibuat."}), 201
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Pemetaan tidak valid atau sudah tersedia."}), 422
