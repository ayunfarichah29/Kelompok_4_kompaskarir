import math
from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from sqlalchemy.exc import IntegrityError
from ..extensions import db
from ..models import (StudentProfile, Course, AcademicRecord, CompetencyScore,
    AssessmentQuestion, Competency, Career, CareerCompetency,
    RecommendationRun, RecommendationItem, CareerSelection, SkillGapResult,
    LearningResource, ResourceCompetency, CompetencyProfile)
from ..services.scoring import (
    DomainError,
    generate_composite_profile,
    get_academic_readiness,
    get_active_competency_profile,
    get_assessment_draft,
    get_competency_history,
    recalculate_composite_profile,
    save_assessment_draft,
)
from ..services.skill_gap import calculate_skill_gaps

bp = Blueprint("student", __name__, url_prefix="/api/student")

def student_profile():
    return StudentProfile.query.filter_by(user_id=current_user.id).first()

def require_student():
    if current_user.role != "STUDENT":
        return None
    return student_profile()

@bp.get("/courses")
@login_required
def courses():
    if current_user.role != "STUDENT":
        return jsonify({"error": "Akses khusus mahasiswa."}), 403
    return jsonify([{"id": c.id, "code": c.code, "name": c.name, "credits": c.credits}
                    for c in Course.query.order_by(Course.name).all()])

@bp.route("/profile", methods=["GET", "PUT"])
@login_required
def profile():
    if current_user.role != "STUDENT":
        return jsonify({"error": "Akses khusus mahasiswa."}), 403
    p = student_profile()
    if request.method == "GET":
        if not p:
            return jsonify({"profile": None})
        return jsonify({"nim": p.nim, "full_name": p.full_name,
                        "study_program": p.study_program, "semester": p.semester})
    data = request.get_json(silent=True) or {}
    required = ["nim", "full_name", "study_program", "semester"]
    if any(data.get(k) in (None, "") for k in required):
        return jsonify({"error": "Semua kolom profil wajib diisi."}), 422
    try:
        semester = int(data["semester"])
        if semester < 1:
            raise ValueError()
        nim = data["nim"].strip()
        duplicate = StudentProfile.query.filter(
            StudentProfile.nim == nim,
            StudentProfile.user_id != current_user.id,
        ).first()
        if duplicate:
            return jsonify({"error": "NIM sudah digunakan oleh mahasiswa lain."}), 409
        if not p:
            p = StudentProfile(user_id=current_user.id, nim=nim,
                full_name=data["full_name"].strip(), study_program=data["study_program"].strip(),
                semester=semester)
            db.session.add(p)
        else:
            p.nim = nim
            p.full_name = data["full_name"].strip()
            p.study_program = data["study_program"].strip()
            p.semester = semester
        db.session.commit()
        return jsonify({"message": "Profil tersimpan."})
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "NIM sudah digunakan oleh mahasiswa lain."}), 409
    except Exception as exc:
        db.session.rollback()
        return jsonify({"error": "Profil gagal disimpan. Pastikan NIM tidak duplikat dan semester valid."}), 422

@bp.get("/academic-records")
@login_required
def get_academic_records():
    p = require_student()
    if not p:
        return jsonify({"error": "Profil mahasiswa belum tersedia atau akses ditolak."}), 403
    rows = (
        db.session.query(AcademicRecord, Course)
        .join(Course, AcademicRecord.course_id == Course.id)
        .filter(AcademicRecord.student_id == p.id)
        .order_by(AcademicRecord.semester_taken, Course.name)
        .all()
    )
    return jsonify([
        {
            "id": r.id,
            "course_id": r.course_id,
            "course_code": c.code,
            "course_name": c.name,
            "credits": c.credits,
            "semester_taken": r.semester_taken,
            "numeric_score": r.numeric_score,
        }
        for r, c in rows
    ])

def _validate_academic_payload(data, existing_record=None):
    course_id = int(data["course_id"]) if "course_id" in data else (existing_record.course_id if existing_record else None)
    semester = int(data["semester_taken"]) if "semester_taken" in data else (existing_record.semester_taken if existing_record else None)
    score = float(data["numeric_score"]) if "numeric_score" in data else (existing_record.numeric_score if existing_record else None)
    if course_id is None or semester is None or score is None:
        raise ValueError()
    if not math.isfinite(score) or score < 0 or score > 100 or semester < 1 or semester > 14:
        raise ValueError()
    if not db.session.get(Course, course_id):
        raise ValueError()
    return course_id, semester, score

@bp.post("/academic-records")
@login_required
def add_academic_record():
    p = require_student()
    if not p:
        return jsonify({"error": "Akses khusus mahasiswa."}), 403
    data = request.get_json(silent=True) or {}
    try:
        course_id, semester, score = _validate_academic_payload(data)
        duplicate = AcademicRecord.query.filter_by(
            student_id=p.id, course_id=course_id, semester_taken=semester
        ).first()
        if duplicate:
            return jsonify({"error": "Kombinasi mata kuliah dan semester sudah ada."}), 422
        row = AcademicRecord(student_id=p.id, course_id=course_id,
                             semester_taken=semester, numeric_score=score)
        db.session.add(row)
        db.session.commit()
        return jsonify({"message": "Nilai akademik tersimpan.", "id": row.id}), 201
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Data tidak valid, nilai harus 0–100 dan kombinasi mata kuliah-semester tidak boleh duplikat."}), 422

@bp.put("/academic-records/<int:record_id>")
@login_required
def update_academic_record(record_id):
    p = require_student()
    if not p:
        return jsonify({"error": "Akses khusus mahasiswa."}), 403
    row = db.session.get(AcademicRecord, record_id)
    if not row:
        return jsonify({"error": "Data nilai akademik tidak ditemukan."}), 404
    if row.student_id != p.id:
        return jsonify({"error": "Akses lintas kepemilikan data ditolak."}), 403
    data = request.get_json(silent=True) or {}
    try:
        course_id, semester, score = _validate_academic_payload(data, existing_record=row)
        duplicate = AcademicRecord.query.filter(
            AcademicRecord.student_id == p.id,
            AcademicRecord.course_id == course_id,
            AcademicRecord.semester_taken == semester,
            AcademicRecord.id != row.id,
        ).first()
        if duplicate:
            return jsonify({"error": "Kombinasi mata kuliah dan semester sudah ada."}), 422
        row.course_id = course_id
        row.semester_taken = semester
        row.numeric_score = score
        db.session.commit()
        return jsonify({
            "message": "Nilai akademik berhasil diperbarui.",
            "record": {
                "id": row.id,
                "course_id": row.course_id,
                "semester_taken": row.semester_taken,
                "numeric_score": row.numeric_score,
            },
        })
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Data tidak valid, nilai harus 0–100 dan semester valid."}), 422

@bp.delete("/academic-records/<int:record_id>")
@login_required
def delete_academic_record(record_id):
    p = require_student()
    if not p:
        return jsonify({"error": "Akses khusus mahasiswa."}), 403
    row = db.session.get(AcademicRecord, record_id)
    if not row:
        return jsonify({"error": "Data nilai akademik tidak ditemukan."}), 404
    if row.student_id != p.id:
        return jsonify({"error": "Akses lintas kepemilikan data ditolak."}), 403
    try:
        db.session.delete(row)
        db.session.commit()
        return jsonify({"message": "Nilai akademik berhasil dihapus.", "id": record_id})
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Nilai akademik gagal dihapus."}), 500

@bp.get("/assessment/questions")
@login_required
def assessment_questions():
    if current_user.role != "STUDENT":
        return jsonify({"error": "Akses khusus mahasiswa."}), 403
    rows = (
        db.session.query(AssessmentQuestion, Competency)
        .join(Competency, AssessmentQuestion.competency_id == Competency.id)
        .filter(AssessmentQuestion.is_active == True)
        .order_by(AssessmentQuestion.question_code)
        .all()
    )
    return jsonify([
        {
            "id": q.id,
            "competency_id": q.competency_id,
            "competency_code": c.code,
            "competency_name": c.name,
            "competency_category": c.category,
            "question_code": q.question_code,
            "version_no": q.version_no,
            "statement": q.statement,
        }
        for q, c in rows
    ])

@bp.get("/assessment/status")
@login_required
def assessment_status():
    if current_user.role != "STUDENT":
        return jsonify({"error": "Akses khusus mahasiswa."}), 403
    p = student_profile()
    if not p:
        return jsonify({
            "has_profile": False,
            "academic_readiness": None,
            "draft": None,
            "has_active_competency_profile": False,
        })
    active_profile = get_active_competency_profile(p.id)
    return jsonify({
        "has_profile": True,
        "academic_readiness": get_academic_readiness(p.id),
        "draft": get_assessment_draft(p.id),
        "has_active_competency_profile": active_profile["profile"] is not None,
    })

@bp.route("/assessment/draft", methods=["GET", "PUT", "POST"])
@login_required
def assessment_draft():
    if current_user.role != "STUDENT":
        return jsonify({"error": "Akses khusus mahasiswa."}), 403
    p = student_profile()
    if not p:
        return jsonify({"error": "Lengkapi profil mahasiswa terlebih dahulu."}), 422
    if request.method == "GET":
        return jsonify(get_assessment_draft(p.id))
    data = request.get_json(silent=True) or {}
    if "answers" not in data:
        return jsonify({"error": "Daftar jawaban (answers) wajib disertakan."}), 422
    try:
        draft = save_assessment_draft(p.id, data["answers"])
        return jsonify({"message": "Draft asesmen tersimpan.", **draft})
    except DomainError as exc:
        db.session.rollback()
        return jsonify({"error": str(exc)}), 422
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Draft asesmen gagal disimpan."}), 500

@bp.post("/assessment/submit")
@login_required
def submit_assessment():
    if current_user.role != "STUDENT":
        return jsonify({"error": "Akses khusus mahasiswa."}), 403
    p = student_profile()
    if not p:
        return jsonify({"error": "Lengkapi profil mahasiswa terlebih dahulu."}), 422
    data = request.get_json(silent=True) or {}
    use_draft = bool(data.get("use_draft", False))
    answers = data.get("answers")
    if not use_draft and (not isinstance(answers, list) or not answers):
        return jsonify({"error": "Jawaban asesmen wajib dikirim."}), 422
    try:
        result = generate_composite_profile(p.id, answers=answers, use_draft=use_draft)
        return jsonify({"message": "Asesmen diproses dan rekomendasi dibuat.", **result}), 201
    except DomainError as exc:
        db.session.rollback()
        return jsonify({"error": str(exc)}), 422
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Proses asesmen gagal. Periksa log server untuk detail teknis."}), 500

@bp.get("/competency-profile")
@login_required
def competency_profile():
    if current_user.role != "STUDENT":
        return jsonify({"error": "Akses khusus mahasiswa."}), 403
    p = student_profile()
    if not p:
        return jsonify({"profile": None, "scores": [], "summary": {
            "total_competencies": 0, "overall_average": 0.0,
            "hard_skill_average": 0.0, "soft_skill_average": 0.0,
        }})
    return jsonify(get_active_competency_profile(p.id))

@bp.get("/dashboard-summary")
@login_required
def dashboard_summary():
    p = require_student()
    if not p:
        return jsonify({"error": "Akses khusus mahasiswa."}), 403

    profile_data = get_active_competency_profile(p.id)
    active_profile = None
    recommendations = []
    run = None
    if profile_data["profile"]:
        active_profile = {**profile_data["profile"], "scores": profile_data["scores"]}
        run = (
            RecommendationRun.query
            .filter_by(profile_id=profile_data["profile"]["id"], is_latest=True)
            .order_by(RecommendationRun.created_at.desc())
            .first()
        )
    if run:
        rows = RecommendationItem.query.filter_by(run_id=run.id).order_by(RecommendationItem.rank).all()
        recommendations = [
            {
                "rank": row.rank,
                "career": db.session.get(Career, row.career_id).name,
                "match_score": row.match_score,
            }
            for row in rows
        ]

    selection = None
    if run:
        selection = (
            CareerSelection.query.filter_by(student_id=p.id, run_id=run.id)
            .order_by(CareerSelection.selected_at.desc())
            .first()
        )
    selected_career = None
    if selection:
        item = db.session.get(RecommendationItem, selection.item_id)
        career = db.session.get(Career, item.career_id)
        selected_career = {
            "career_name": career.name,
            "needs_improvement_count": SkillGapResult.query.filter_by(
                selection_id=selection.id,
                status="NEEDS_IMPROVEMENT",
            ).count(),
            "meets_count": SkillGapResult.query.filter_by(
                selection_id=selection.id,
                status="MEETS",
            ).count(),
        }

    history = get_competency_history(p.id)
    for entry in history:
        entry["created_at"] = entry["generated_at"]
        entry["is_latest"] = entry["is_active"]
        entry["top_career"] = None
        entry["top_match_score"] = None
        entry["selected_career"] = None
        if not entry["recommendation_run_id"]:
            continue
        top_item = RecommendationItem.query.filter_by(
            run_id=entry["recommendation_run_id"],
            rank=1,
        ).first()
        if top_item:
            top_career = db.session.get(Career, top_item.career_id)
            entry["top_career"] = top_career.name
            entry["top_match_score"] = top_item.match_score
        old_selection = (
            CareerSelection.query.filter_by(
                student_id=p.id,
                run_id=entry["recommendation_run_id"],
            )
            .order_by(CareerSelection.selected_at.desc())
            .first()
        )
        if old_selection:
            selected_item = db.session.get(RecommendationItem, old_selection.item_id)
            selected_career_obj = db.session.get(Career, selected_item.career_id)
            entry["selected_career"] = selected_career_obj.name

    draft = get_assessment_draft(p.id)
    return jsonify({
        "profile": {
            "full_name": p.full_name,
            "nim": p.nim,
        },
        "academic_count": AcademicRecord.query.filter_by(student_id=p.id).count(),
        "has_draft": draft["status"] == "DRAFT",
        "active_profile": active_profile,
        "recommendations": recommendations,
        "selected_career": selected_career,
        "history": history,
    })

@bp.get("/competency-profile/history")
@login_required
def competency_profile_history():
    if current_user.role != "STUDENT":
        return jsonify({"error": "Akses khusus mahasiswa."}), 403
    p = student_profile()
    if not p:
        return jsonify({"history": []})
    return jsonify({"history": get_competency_history(p.id)})

@bp.post("/competency-profile/recalculate")
@login_required
def recalculate_competency_profile():
    if current_user.role != "STUDENT":
        return jsonify({"error": "Akses khusus mahasiswa."}), 403
    p = student_profile()
    if not p:
        return jsonify({"error": "Lengkapi profil mahasiswa terlebih dahulu."}), 422
    try:
        result = recalculate_composite_profile(p.id)
        return jsonify({"message": "Profil kompetensi dan rekomendasi berhasil dihitung ulang.", **result}), 201
    except DomainError as exc:
        db.session.rollback()
        return jsonify({"error": str(exc)}), 422
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Perhitungan ulang profil kompetensi gagal."}), 500

@bp.get("/recommendations")
@login_required
def recommendations():
    p = require_student()
    if not p:
        return jsonify({"error": "Akses khusus mahasiswa."}), 403
    run = (RecommendationRun.query.join(CompetencyProfile)
           .filter(CompetencyProfile.student_id == p.id, RecommendationRun.is_latest == True)
           .order_by(RecommendationRun.created_at.desc()).first())
    if not run:
        return jsonify({"run_id": None, "composite_scores": [], "recommendations": []})
    rows = RecommendationItem.query.filter_by(run_id=run.id).order_by(RecommendationItem.rank).all()
    score_rows = (
        db.session.query(CompetencyScore, Competency)
        .join(Competency, CompetencyScore.competency_id == Competency.id)
        .filter(CompetencyScore.profile_id == run.profile_id)
        .order_by(Competency.code)
        .all()
    )
    selected = (
        CareerSelection.query.filter_by(student_id=p.id, run_id=run.id)
        .order_by(CareerSelection.selected_at.desc())
        .first()
    )
    output = []
    for row in rows:
        career = db.session.get(Career, row.career_id)
        explanation = []
        for item in row.explanation_json or []:
            competency = db.session.get(Competency, item["competency_id"])
            explanation.append({
                **item,
                "competency_name": competency.name,
                "category": competency.category,
            })
        output.append({
            "item_id": row.id,
            "career": career.name,
            "career_description": career.description,
            "rank": row.rank,
            "match_score": row.match_score,
            "explanation": explanation,
            "is_selected": bool(selected and selected.item_id == row.id),
        })
    composite_scores = [
        {
            "competency_name": competency.name,
            "likert_score": score.likert_score,
            "academic_score": score.academic_score,
            "composite_score": score.composite_score,
        }
        for score, competency in score_rows
    ]
    return jsonify({
        "run_id": run.id,
        "composite_scores": composite_scores,
        "recommendations": output,
    })

@bp.post("/career-selection")
@login_required
def select_career():
    p = require_student()
    if not p:
        return jsonify({"error": "Akses khusus mahasiswa."}), 403
    data = request.get_json(silent=True) or {}
    try:
        item_id = int(data["recommendation_item_id"])
        item = db.session.get(RecommendationItem, item_id)
        run = db.session.get(RecommendationRun, item.run_id) if item else None
        profile = db.session.get(CompetencyProfile, run.profile_id) if run else None
        career = db.session.get(Career, item.career_id) if item else None
        if (
            not item
            or item.rank not in (1, 2, 3)
            or not run
            or not profile
            or profile.student_id != p.id
            or not run.is_latest
            or not career
            or not career.is_active
        ):
            return jsonify({"error": "Pilihan harus berasal dari tiga rekomendasi aktif milik akun ini."}), 403
        selection = CareerSelection(student_id=p.id, run_id=run.id, item_id=item.id)
        db.session.add(selection)
        db.session.flush()
        matrix = CareerCompetency.query.filter_by(career_id=item.career_id).all()
        scores = {s.competency_id: s.composite_score for s in CompetencyScore.query.filter_by(profile_id=profile.id).all()}
        gaps = calculate_skill_gaps(scores, [
            {"competency_id": m.competency_id, "target_score": m.target_score, "weight": m.weight}
            for m in matrix
        ])
        for gap in gaps:
            db.session.add(SkillGapResult(selection_id=selection.id, **gap))
        db.session.commit()
        return jsonify({"message": "Profesi berhasil dipilih.", "selection_id": selection.id,
                        "skill_gaps": gaps}), 201
    except DomainError as exc:
        db.session.rollback()
        return jsonify({"error": str(exc)}), 422
    except (KeyError, TypeError, ValueError):
        db.session.rollback()
        return jsonify({"error": "ID rekomendasi tidak valid."}), 422
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Pilihan profesi gagal disimpan."}), 409

@bp.get("/skill-gap")
@login_required
def skill_gap():
    p = require_student()
    if not p:
        return jsonify({"error": "Akses khusus mahasiswa."}), 403
    selection = (
        CareerSelection.query.join(RecommendationRun, CareerSelection.run_id == RecommendationRun.id)
        .filter(CareerSelection.student_id == p.id, RecommendationRun.is_latest.is_(True))
        .order_by(CareerSelection.selected_at.desc())
        .first()
    )
    if not selection:
        return jsonify({"selected_career": None, "skill_gaps": [], "resources": []})
    item = db.session.get(RecommendationItem, selection.item_id)
    career = db.session.get(Career, item.career_id)
    gaps = (
        db.session.query(SkillGapResult, Competency)
        .join(Competency, SkillGapResult.competency_id == Competency.id)
        .filter(SkillGapResult.selection_id == selection.id)
        .order_by(SkillGapResult.priority_score.desc(), Competency.code)
        .all()
    )
    career_matrix = {
        row.competency_id: row
        for row in CareerCompetency.query.filter_by(career_id=career.id).all()
    }
    output = []
    needing_competencies = []
    for gap, comp in gaps:
        matrix_row = career_matrix[gap.competency_id]
        output.append({
            "competency": comp.name,
            "category": comp.category,
            "weight": matrix_row.weight,
            "current_score": gap.current_score,
            "target_score": gap.target_score,
            "gap_value": gap.gap_value,
            "priority_score": gap.priority_score,
            "status": gap.status,
        })
        if gap.status == "NEEDS_IMPROVEMENT":
            needing_competencies.append(gap.competency_id)

    resources = {}
    if needing_competencies:
        resource_rows = (
            db.session.query(LearningResource, Competency)
            .join(ResourceCompetency, ResourceCompetency.resource_id == LearningResource.id)
            .join(Competency, Competency.id == ResourceCompetency.competency_id)
            .filter(
                LearningResource.is_active.is_(True),
                ResourceCompetency.competency_id.in_(needing_competencies),
            )
            .order_by(LearningResource.title, Competency.name)
            .all()
        )
        for resource, competency in resource_rows:
            entry = resources.setdefault(resource.id, {
                "title": resource.title,
                "description": resource.description,
                "activity_type": resource.activity_type,
                "provider": resource.provider,
                "url": resource.url,
                "target_competencies": [],
            })
            entry["target_competencies"].append(competency.name)

    return jsonify({
        "selected_career": {
            "career_name": career.name,
            "match_score": item.match_score,
        },
        "skill_gaps": output,
        "resources": list(resources.values()),
    })
