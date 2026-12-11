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
    rows = (
        db.session.query(CareerCompetency, Career, Competency)
        .join(Career, CareerCompetency.career_id == Career.id)
        .join(Competency, CareerCompetency.competency_id == Competency.id)
        .order_by(Career.id, Competency.code)
        .all()
    )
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
    rows = AssessmentQuestion.query.order_by(AssessmentQuestion.question_code, AssessmentQuestion.version_no).all()
    return jsonify([
        {
            "id": q.id,
            "competency_id": q.competency_id,
            "question_code": q.question_code,
            "version_no": q.version_no,
            "statement": q.statement,
            "is_reverse_scored": q.is_reverse_scored,
            "is_active": q.is_active,
        }
        for q in rows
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

@bp.get("/learning-resources")
@login_required
def list_resources():
    if not admin_only():
        return jsonify({"error": "Akses khusus admin."}), 403
    rows = LearningResource.query.order_by(LearningResource.id).all()
    links = ResourceCompetency.query.all()
    comp_by_res = {}
    for link in links:
        comp_by_res.setdefault(link.resource_id, []).append(link.competency_id)
    return jsonify([
        {
            "id": r.id,
            "title": r.title,
            "description": r.description,
            "activity_type": r.activity_type,
            "provider": r.provider,
            "url": r.url,
            "is_active": r.is_active,
            "competency_ids": comp_by_res.get(r.id, []),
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
