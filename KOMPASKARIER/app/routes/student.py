import math
from datetime import datetime
from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from sqlalchemy.exc import IntegrityError
from ..extensions import db
from ..models import (StudentProfile, Course, AcademicRecord, AssessmentSession,
    AssessmentQuestion, AssessmentResponse, ScoringConfiguration, CompetencyProfile,
    CompetencyScore, Competency, CourseCompetency, Career, CareerCompetency,
    RecommendationRun, RecommendationItem, CareerSelection, SkillGapResult,
    LearningResource, ResourceCompetency)
from ..services.scoring import normalize_likert, calculate_composite, weighted_academic_scores, DomainError
from ..services.recommendation import rank_careers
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
    rows = AssessmentQuestion.query.filter_by(is_active=True).all()
    return jsonify([{"id": q.id, "competency_id": q.competency_id, "question_code": q.question_code,
                     "statement": q.statement} for q in rows])

@bp.post("/assessment/submit")
@login_required
def submit_assessment():
    p = require_student()
    if not p:
        return jsonify({"error": "Lengkapi profil mahasiswa terlebih dahulu."}), 422
    data = request.get_json(silent=True) or {}
    answers = data.get("answers")
    if not isinstance(answers, list) or not answers:
        return jsonify({"error": "Jawaban asesmen wajib dikirim."}), 422
    try:
        # Academic input is required before final submission.
        if AcademicRecord.query.filter_by(student_id=p.id).count() == 0:
            return jsonify({"error": "Input nilai akademik terlebih dahulu."}), 422
        questions = {q.id: q for q in AssessmentQuestion.query.filter_by(is_active=True).all()}
        answer_map = {}
        for item in answers:
            qid, score = int(item["question_id"]), int(item["score"])
            if qid not in questions or score < 1 or score > 5:
                raise DomainError("Ada pertanyaan atau skor yang tidak valid.")
            answer_map[qid] = score
        if set(answer_map) != set(questions):
            raise DomainError("Semua pertanyaan asesmen aktif wajib dijawab.")

        session_no = (db.session.query(db.func.max(AssessmentSession.session_number))
                      .filter_by(student_id=p.id).scalar() or 0) + 1
        session = AssessmentSession(student_id=p.id, session_number=session_no,
                                    status="SUBMITTED", submitted_at=datetime.utcnow())
        db.session.add(session)
        db.session.flush()
        by_comp = {}
        for qid, raw in answer_map.items():
            q = questions[qid]
            adjusted = 6 - raw if q.is_reverse_scored else raw
            db.session.add(AssessmentResponse(session_id=session.id, question_id=qid,
                raw_score=raw, adjusted_score=adjusted))
            by_comp.setdefault(q.competency_id, []).append((raw, q.is_reverse_scored))

        active_competencies = Competency.query.all()
        likert_scores = {}
        for comp in active_competencies:
            items = by_comp.get(comp.id, [])
            if not items:
                raise DomainError(f"Kompetensi {comp.name} belum memiliki pertanyaan asesmen aktif.")
            likert_scores[comp.id] = normalize_likert([x[0] for x in items], [x[1] for x in items])

        records = {}
        for r in AcademicRecord.query.filter_by(student_id=p.id).all():
            # latest semester record per course is used
            if r.course_id not in records or r.semester_taken > records[r.course_id][0]:
                records[r.course_id] = (r.semester_taken, r.numeric_score)
        course_scores = {cid: val[1] for cid, val in records.items()}
        mappings = {}
        for m in CourseCompetency.query.all():
            mappings.setdefault(m.competency_id, []).append((m.course_id, m.relevance_weight))
        academic_scores = weighted_academic_scores(course_scores, mappings)

        config = ScoringConfiguration.query.filter_by(is_active=True).order_by(ScoringConfiguration.version_no.desc()).first()
        if not config:
            config = ScoringConfiguration(likert_weight=.80, academic_weight=.20, version_no=1, is_active=True)
            db.session.add(config)
            db.session.flush()

        old_profiles = CompetencyProfile.query.filter_by(student_id=p.id, is_active=True).all()
        for old in old_profiles:
            old.is_active = False
        version = (db.session.query(db.func.max(CompetencyProfile.profile_version))
                   .filter_by(student_id=p.id).scalar() or 0) + 1
        profile = CompetencyProfile(student_id=p.id, session_id=session.id, config_id=config.id,
                                    profile_version=version, is_active=True)
        db.session.add(profile)
        db.session.flush()
        composite_scores = {}
        for comp in active_competencies:
            if comp.id not in academic_scores:
                raise DomainError(f"Belum ada pemetaan nilai akademik untuk kompetensi {comp.name}.")
            composite = calculate_composite(likert_scores[comp.id], academic_scores[comp.id],
                                            config.likert_weight, config.academic_weight)
            composite_scores[comp.id] = composite
            db.session.add(CompetencyScore(profile_id=profile.id, competency_id=comp.id,
                likert_score=likert_scores[comp.id], academic_score=academic_scores[comp.id],
                composite_score=composite))

        careers = Career.query.filter_by(is_active=True).all()
        careers_with_matrix = []
        for career in careers:
            matrix = CareerCompetency.query.filter_by(career_id=career.id).all()
            careers_with_matrix.append((career, [
                {"competency_id": x.competency_id, "target_score": x.target_score, "weight": x.weight}
                for x in matrix
            ]))
        ranked = rank_careers(composite_scores, careers_with_matrix)
        if len(ranked) < 3:
            raise DomainError("Data profesi aktif dan matriks kompetensinya harus cukup untuk menghasilkan tiga rekomendasi.")
        previous_runs = (RecommendationRun.query.join(
            CompetencyProfile, RecommendationRun.profile_id == CompetencyProfile.id
        ).filter(CompetencyProfile.student_id == p.id, RecommendationRun.is_latest == True).all())
        for previous_run in previous_runs:
            previous_run.is_latest = False
        run = RecommendationRun(profile_id=profile.id, is_latest=True)
        db.session.add(run)
        db.session.flush()
        for rank, item in enumerate(ranked, start=1):
            db.session.add(RecommendationItem(run_id=run.id, career_id=item["career"].id,
                rank=rank, match_score=item["match_score"], explanation_json=item["explanation"]))
        db.session.commit()
        return jsonify({"message": "Asesmen diproses dan rekomendasi dibuat.",
            "profile_id": profile.id, "recommendation_run_id": run.id,
            "recommendations": [{"rank": i, "career": item["career"].name,
                "match_score": item["match_score"]} for i, item in enumerate(ranked, start=1)]}), 201
    except DomainError as exc:
        db.session.rollback()
        return jsonify({"error": str(exc)}), 422
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Proses asesmen gagal. Periksa log server untuk detail teknis."}), 500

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
        return jsonify({"recommendations": []})
    rows = RecommendationItem.query.filter_by(run_id=run.id).order_by(RecommendationItem.rank).all()
    output = []
    for row in rows:
        career = db.session.get(Career, row.career_id)
        output.append({"item_id": row.id, "career": career.name, "rank": row.rank,
                       "match_score": row.match_score, "explanation": row.explanation_json})
    return jsonify({"run_id": run.id, "recommendations": output})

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
        if not item or not run or not profile or profile.student_id != p.id or not run.is_latest:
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
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Pilihan profesi gagal diproses."}), 422

@bp.get("/skill-gap")
@login_required
def skill_gap():
    p = require_student()
    if not p:
        return jsonify({"error": "Akses khusus mahasiswa."}), 403
    selection = CareerSelection.query.filter_by(student_id=p.id).order_by(CareerSelection.selected_at.desc()).first()
    if not selection:
        return jsonify({"skill_gaps": [], "resources": []})
    gaps = SkillGapResult.query.filter_by(selection_id=selection.id).all()
    output = []
    resources = {}
    for gap in gaps:
        comp = db.session.get(Competency, gap.competency_id)
        output.append({"competency": comp.name, "current_score": gap.current_score,
                       "target_score": gap.target_score, "gap_value": gap.gap_value,
                       "priority_score": gap.priority_score, "status": gap.status})
        if gap.status == "NEEDS_IMPROVEMENT":
            links = ResourceCompetency.query.filter_by(competency_id=gap.competency_id).all()
            for link in links:
                res = LearningResource.query.filter_by(id=link.resource_id, is_active=True).first()
                if res:
                    resources[res.id] = {"title": res.title, "description": res.description,
                        "activity_type": res.activity_type, "provider": res.provider, "url": res.url}
    return jsonify({"skill_gaps": output, "resources": list(resources.values())})
