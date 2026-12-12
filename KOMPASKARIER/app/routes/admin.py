import math
from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from sqlalchemy.exc import IntegrityError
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

@bp.get("/users")
@login_required
def list_users():
    if not admin_only():
        return jsonify({"error": "Akses khusus admin."}), 403
    rows = User.query.order_by(User.id).all()
    return jsonify([
        {
            "id": user.id,
            "identifier": user.identifier,
            "email": user.email,
            "role": user.role,
            "is_active": user.is_active,
        }
        for user in rows
    ])

@bp.patch("/users/<int:user_id>/toggle")
@login_required
def toggle_user(user_id):
    if not admin_only():
        return jsonify({"error": "Akses khusus admin."}), 403
    user = db.session.get(User, user_id)
    if not user:
        return jsonify({"error": "Akun tidak ditemukan."}), 404
    if user.id == current_user.id:
        return jsonify({"error": "Akun admin yang sedang digunakan tidak dapat dinonaktifkan."}), 422
    user.is_active = not user.is_active
    db.session.commit()
    return jsonify({"message": "Status akun diperbarui.", "is_active": user.is_active})

@bp.get("/competencies")
@login_required
def list_competencies():
    if not admin_only():
        return jsonify({"error": "Akses khusus admin."}), 403
    rows = Competency.query.order_by(Competency.code).all()
    return jsonify([
        {"id": c.id, "code": c.code, "name": c.name, "category": c.category, "description": c.description}
        for c in rows
    ])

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

@bp.get("/careers")
@login_required
def list_careers():
    if not admin_only():
        return jsonify({"error": "Akses khusus admin."}), 403
    rows = Career.query.order_by(Career.id).all()
    return jsonify([
        {"id": c.id, "name": c.name, "description": c.description, "is_active": c.is_active}
        for c in rows
    ])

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

@bp.get("/career-matrix")
@login_required
def list_career_matrix():
    if not admin_only():
        return jsonify({"error": "Akses khusus admin."}), 403
    query = (
        db.session.query(CareerCompetency, Career, Competency)
        .join(Career, CareerCompetency.career_id == Career.id)
        .join(Competency, CareerCompetency.competency_id == Competency.id)
    )
    career_id = request.args.get("career_id", type=int)
    if request.args.get("career_id") and career_id is None:
        return jsonify({"error": "ID profesi tidak valid."}), 422
    if career_id is not None:
        query = query.filter(CareerCompetency.career_id == career_id)
    rows = query.order_by(Career.id, Competency.code).all()
    return jsonify([
        {
            "career_id": m.career_id,
            "career_name": car.name,
            "competency_id": m.competency_id,
            "competency_code": comp.code,
            "competency_name": comp.name,
            "target_score": m.target_score,
            "weight": m.weight,
        }
        for m, car, comp in rows
    ])

@bp.post("/career-matrix/batch")
@login_required
def replace_career_matrix():
    if not admin_only():
        return jsonify({"error": "Akses khusus admin."}), 403
    data = request.get_json(silent=True) or {}
    try:
        career_id = int(data["career_id"])
        items = data["items"]
        if not isinstance(items, list) or not items:
            raise ValueError()
        if not db.session.get(Career, career_id):
            return jsonify({"error": "Profesi tidak ditemukan."}), 404

        normalized = []
        seen_competency_ids = set()
        for item in items:
            competency_id = int(item["competency_id"])
            target_score = float(item["target_score"])
            weight = float(item["weight"])
            if (
                competency_id in seen_competency_ids
                or not math.isfinite(target_score)
                or not math.isfinite(weight)
                or not 0 <= target_score <= 100
                or not 0 < weight <= 1
            ):
                raise ValueError()
            if not db.session.get(Competency, competency_id):
                return jsonify({"error": "Kompetensi tidak ditemukan."}), 404
            seen_competency_ids.add(competency_id)
            normalized.append((competency_id, target_score, weight))
        if abs(sum(weight for _, _, weight in normalized) - 1.0) > 1e-6:
            return jsonify({"error": "Jumlah bobot indikator profesi harus sama dengan 1,00."}), 422

        existing_rows = CareerCompetency.query.filter_by(career_id=career_id).all()
        existing_by_competency = {row.competency_id: row for row in existing_rows}
        for row in existing_rows:
            if row.competency_id not in seen_competency_ids:
                db.session.delete(row)
        for competency_id, target_score, weight in normalized:
            row = existing_by_competency.get(competency_id)
            if row:
                row.target_score = target_score
                row.weight = weight
            else:
                db.session.add(CareerCompetency(
                    career_id=career_id,
                    competency_id=competency_id,
                    target_score=target_score,
                    weight=weight,
                ))
        db.session.commit()
        return jsonify({"message": "Matriks profesi berhasil disimpan."})
    except (KeyError, TypeError, ValueError):
        db.session.rollback()
        return jsonify({"error": "Data matriks tidak valid."}), 422
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Matriks profesi gagal disimpan."}), 422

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
        row = db.session.get(CareerCompetency, (career_id, competency_id))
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

@bp.get("/assessment-questions")
@login_required
def list_questions():
    if not admin_only():
        return jsonify({"error": "Akses khusus admin."}), 403
    rows = (
        db.session.query(AssessmentQuestion, Competency)
        .join(Competency, AssessmentQuestion.competency_id == Competency.id)
        .order_by(AssessmentQuestion.question_code, AssessmentQuestion.version_no)
        .all()
    )
    return jsonify([
        {
            "id": q.id,
            "competency_id": q.competency_id,
            "competency_name": competency.name,
            "question_code": q.question_code,
            "version_no": q.version_no,
            "statement": q.statement,
            "is_reverse_scored": q.is_reverse_scored,
            "is_active": q.is_active,
        }
        for q, competency in rows
    ])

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

@bp.patch("/assessment-questions/<int:question_id>/toggle")
@login_required
def toggle_question(question_id):
    if not admin_only():
        return jsonify({"error": "Akses khusus admin."}), 403
    question = db.session.get(AssessmentQuestion, question_id)
    if not question:
        return jsonify({"error": "Pertanyaan tidak ditemukan."}), 404
    question.is_active = not question.is_active
    db.session.commit()
    return jsonify({"message": "Status pertanyaan diperbarui.", "is_active": question.is_active})

@bp.get("/learning-resources")
@login_required
def list_resources():
    if not admin_only():
        return jsonify({"error": "Akses khusus admin."}), 403
    rows = LearningResource.query.order_by(LearningResource.id).all()
    links = (
        db.session.query(ResourceCompetency, Competency)
        .join(Competency, ResourceCompetency.competency_id == Competency.id)
        .all()
    )
    comp_by_res = {}
    for link, competency in links:
        comp_by_res.setdefault(link.resource_id, []).append({
            "id": competency.id,
            "name": competency.name,
        })
    return jsonify([
        {
            "id": r.id,
            "title": r.title,
            "description": r.description,
            "activity_type": r.activity_type,
            "provider": r.provider,
            "url": r.url,
            "is_active": r.is_active,
            "competency_ids": [competency["id"] for competency in comp_by_res.get(r.id, [])],
            "competencies": comp_by_res.get(r.id, []),
        }
        for r in rows
    ])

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

@bp.patch("/learning-resources/<int:resource_id>/toggle")
@login_required
def toggle_resource(resource_id):
    if not admin_only():
        return jsonify({"error": "Akses khusus admin."}), 403
    resource = db.session.get(LearningResource, resource_id)
    if not resource:
        return jsonify({"error": "Kegiatan tidak ditemukan."}), 404
    resource.is_active = not resource.is_active
    db.session.commit()
    return jsonify({"message": "Status kegiatan diperbarui.", "is_active": resource.is_active})


@bp.get("/courses")
@login_required
def list_courses():
    if not admin_only():
        return jsonify({"error": "Akses khusus admin."}), 403
    rows = Course.query.order_by(Course.code).all()
    return jsonify([{"id": c.id, "code": c.code, "name": c.name, "credits": c.credits} for c in rows])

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

@bp.get("/course-mappings")
@login_required
def list_course_mappings():
    if not admin_only():
        return jsonify({"error": "Akses khusus admin."}), 403
    rows = (
        db.session.query(CourseCompetency, Course, Competency)
        .join(Course, CourseCompetency.course_id == Course.id)
        .join(Competency, CourseCompetency.competency_id == Competency.id)
        .order_by(Course.code, Competency.code)
        .all()
    )
    return jsonify([
        {
            "course_id": m.course_id,
            "course_code": course.code,
            "course_name": course.name,
            "competency_id": m.competency_id,
            "competency_code": comp.code,
            "competency_name": comp.name,
            "relevance_weight": m.relevance_weight,
        }
        for m, course, comp in rows
    ])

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
