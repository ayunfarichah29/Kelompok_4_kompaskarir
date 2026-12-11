import math
from datetime import datetime, timezone

from ..extensions import db
from ..models import (
    AcademicRecord,
    AssessmentQuestion,
    AssessmentResponse,
    AssessmentSession,
    Career,
    CareerCompetency,
    Competency,
    CompetencyProfile,
    CompetencyScore,
    Course,
    CourseCompetency,
    RecommendationItem,
    RecommendationRun,
    ScoringConfiguration,
)


class DomainError(ValueError):
    """Error validasi domain untuk pemrosesan asesmen dan kompetensi."""


def _utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def _is_strict_int(value):
    return not isinstance(value, bool) and isinstance(value, int)


def _parse_strict_int(value, error_message):
    if isinstance(value, bool) or isinstance(value, float):
        raise DomainError(error_message)
    if isinstance(value, int):
        return value
    if isinstance(value, str) and value.strip().lstrip("-").isdigit():
        return int(value.strip())
    raise DomainError(error_message)


def _is_valid_number(value):
    return not isinstance(value, bool) and isinstance(value, (int, float)) and math.isfinite(float(value))


def adjust_likert_score(raw_score, is_reverse_scored=False):
    """Validasi skor Likert (1-5) dan terapkan reverse-scoring (6 - r) bila perlu."""
    if not _is_strict_int(raw_score) or raw_score < 1 or raw_score > 5:
        raise DomainError("Jawaban Likert harus berupa bilangan bulat 1 sampai 5.")
    return (6 - raw_score) if bool(is_reverse_scored) else raw_score


def normalize_likert(raw_scores, reverse_flags):
    """Hitung rata-rata skor Likert terkonversi lalu normalisasi ke skala 0-100."""
    if not raw_scores:
        raise DomainError("Jawaban asesmen belum tersedia.")
    if len(raw_scores) != len(reverse_flags):
        raise DomainError("Jumlah jawaban dan flag reverse-scoring harus sama.")
    adjusted = [adjust_likert_score(raw, reverse) for raw, reverse in zip(raw_scores, reverse_flags)]
    mean_score = sum(adjusted) / len(adjusted)
    return ((mean_score - 1) / 4) * 100


def calculate_composite(likert_score, academic_score, likert_weight=0.80, academic_weight=0.20):
    """Gabungkan sub-skor asesmen dan akademik menggunakan bobot terkonfigurasi (default 80:20)."""
    if not _is_valid_number(likert_weight) or not _is_valid_number(academic_weight):
        raise DomainError("Bobot scoring harus berupa angka yang valid.")
    if likert_weight < 0 or academic_weight < 0:
        raise DomainError("Bobot scoring tidak boleh bernilai negatif.")
    if abs((likert_weight + academic_weight) - 1.0) > 1e-9:
        raise DomainError("Total bobot scoring harus sama dengan 1,00.")
    for value in (likert_score, academic_score):
        if not _is_valid_number(value) or value < 0 or value > 100:
            raise DomainError("Sub-skor harus berada pada rentang 0 sampai 100.")
    return float(likert_weight) * float(likert_score) + float(academic_weight) * float(academic_score)


def weighted_academic_scores(records, course_maps, competency_labels=None):
    """Hitung sub-skor akademik per kompetensi sebagai rata-rata tertimbang relevansi mata kuliah."""
    for cid, score in records.items():
        if not _is_valid_number(score) or score < 0 or score > 100:
            raise DomainError(f"Nilai akademik untuk mata kuliah ID {cid} harus berada pada rentang 0 sampai 100.")

    output = {}
    for competency_id, mappings in course_maps.items():
        available = []
        for cid, weight in mappings:
            if not _is_valid_number(weight) or weight <= 0:
                raise DomainError("Bobot relevansi mata kuliah harus positif.")
            if cid in records:
                available.append((float(records[cid]), float(weight)))
        if not available:
            label = (
                competency_labels.get(competency_id, f"ID {competency_id}")
                if competency_labels
                else f"ID {competency_id}"
            )
            raise DomainError(f"Nilai akademik belum dipetakan untuk kompetensi {label}.")
        total_weight = sum(weight for _, weight in available)
        if total_weight <= 0:
            raise DomainError("Bobot relevansi mata kuliah harus positif.")
        output[competency_id] = sum(score * weight for score, weight in available) / total_weight
    return output


def validate_assessment_answers(answers, active_questions, require_complete=True):
    """Validasi payload jawaban asesmen terhadap daftar pertanyaan aktif."""
    if not isinstance(answers, list):
        raise DomainError("Format jawaban asesmen harus berupa daftar (list).")
    if require_complete and not answers:
        raise DomainError("Jawaban asesmen wajib dikirim.")

    answer_map = {}
    for item in answers:
        if not isinstance(item, dict) or "question_id" not in item or "score" not in item:
            raise DomainError("Setiap item jawaban wajib memiliki question_id dan score.")
        qid = _parse_strict_int(item["question_id"], "ID pertanyaan harus berupa bilangan bulat.")
        score = _parse_strict_int(item["score"], "Jawaban Likert harus berupa bilangan bulat 1 sampai 5.")
        if qid not in active_questions or score < 1 or score > 5:
            raise DomainError("Ada pertanyaan atau skor yang tidak valid.")
        if qid in answer_map:
            raise DomainError(f"Terdapat jawaban ganda untuk pertanyaan ID {qid}.")
        answer_map[qid] = score

    if require_complete and set(answer_map) != set(active_questions):
        raise DomainError("Semua pertanyaan asesmen aktif wajib dijawab.")
    return answer_map


def get_latest_course_scores(student_id):
    """Ambil nilai akademik semester terbaru untuk setiap mata kuliah mahasiswa."""
    records = {}
    rows = AcademicRecord.query.filter_by(student_id=student_id).all()
    for r in rows:
        if r.course_id not in records or (r.semester_taken, r.id) > (records[r.course_id][0], records[r.course_id][2]):
            records[r.course_id] = (r.semester_taken, float(r.numeric_score), r.id)
    return {cid: val[1] for cid, val in records.items()}


def get_academic_readiness(student_id):
    """Periksa apakah nilai akademik mahasiswa sudah mencakup seluruh indikator kompetensi."""
    course_scores = get_latest_course_scores(student_id)
    competencies = Competency.query.order_by(Competency.code).all()
    courses = {c.id: c for c in Course.query.all()}

    mappings_by_comp = {}
    for m in CourseCompetency.query.all():
        mappings_by_comp.setdefault(m.competency_id, []).append(m)

    missing_competencies = []
    covered_count = 0
    for comp in competencies:
        comp_maps = mappings_by_comp.get(comp.id, [])
        has_grade = any(m.course_id in course_scores for m in comp_maps)
        if has_grade:
            covered_count += 1
        else:
            suggested = []
            for m in comp_maps:
                course = courses.get(m.course_id)
                if course:
                    suggested.append({
                        "course_id": course.id,
                        "course_code": course.code,
                        "course_name": course.name,
                        "relevance_weight": float(m.relevance_weight),
                    })
            missing_competencies.append({
                "competency_id": comp.id,
                "competency_code": comp.code,
                "competency_name": comp.name,
                "suggested_courses": suggested,
            })

    return {
        "is_ready": len(competencies) > 0 and len(missing_competencies) == 0,
        "has_any_academic_record": len(course_scores) > 0,
        "recorded_courses_count": len(course_scores),
        "total_competencies": len(competencies),
        "covered_competencies": covered_count,
        "missing_competencies": missing_competencies,
    }


def _get_or_create_active_scoring_config():
    config = (
        ScoringConfiguration.query.filter_by(is_active=True)
        .order_by(ScoringConfiguration.version_no.desc())
        .first()
    )
    if not config:
        config = ScoringConfiguration(likert_weight=0.80, academic_weight=0.20, version_no=1, is_active=True)
        db.session.add(config)
        db.session.flush()
    return config


def _build_competency_score_items(profile_id):
    rows = (
        db.session.query(CompetencyScore, Competency)
        .join(Competency, CompetencyScore.competency_id == Competency.id)
        .filter(CompetencyScore.profile_id == profile_id)
        .order_by(Competency.code)
        .all()
    )
    items = []
    for score_row, comp in rows:
        items.append({
            "competency_id": comp.id,
            "competency_code": comp.code,
            "competency_name": comp.name,
            "category": comp.category,
            "likert_score": round(float(score_row.likert_score), 2),
            "academic_score": round(float(score_row.academic_score), 2),
            "composite_score": round(float(score_row.composite_score), 2),
            "status": score_row.status,
        })
    return items


def _summarize_scores(score_items):
    if not score_items:
        return {
            "total_competencies": 0,
            "overall_average": 0.0,
            "hard_skill_average": 0.0,
            "soft_skill_average": 0.0,
        }
    hard = [x["composite_score"] for x in score_items if x["category"] == "HARD_SKILL"]
    soft = [x["composite_score"] for x in score_items if x["category"] == "SOFT_SKILL"]
    all_vals = [x["composite_score"] for x in score_items]
    return {
        "total_competencies": len(score_items),
        "overall_average": round(sum(all_vals) / len(all_vals), 2),
        "hard_skill_average": round(sum(hard) / len(hard), 2) if hard else 0.0,
        "soft_skill_average": round(sum(soft) / len(soft), 2) if soft else 0.0,
    }


def _persist_profile_and_recommendations(student_id, session, likert_scores, academic_scores, active_competencies):
    """Simpan snapshot CompetencyProfile, CompetencyScore, dan RecommendationRun Top-3."""
    from .recommendation import rank_careers

    config = _get_or_create_active_scoring_config()

    old_profiles = CompetencyProfile.query.filter_by(student_id=student_id, is_active=True).all()
    for old in old_profiles:
        old.is_active = False

    version = (
        db.session.query(db.func.max(CompetencyProfile.profile_version))
        .filter_by(student_id=student_id)
        .scalar()
        or 0
    ) + 1
    profile = CompetencyProfile(
        student_id=student_id,
        session_id=session.id,
        config_id=config.id,
        profile_version=version,
        is_active=True,
        generated_at=_utcnow(),
    )
    db.session.add(profile)
    db.session.flush()

    composite_scores = {}
    for comp in active_competencies:
        if comp.id not in likert_scores:
            raise DomainError(f"Kompetensi {comp.name} belum memiliki skor asesmen.")
        if comp.id not in academic_scores:
            raise DomainError(f"Belum ada pemetaan nilai akademik untuk kompetensi {comp.name}.")
        composite = calculate_composite(
            likert_scores[comp.id],
            academic_scores[comp.id],
            float(config.likert_weight),
            float(config.academic_weight),
        )
        composite_scores[comp.id] = composite
        db.session.add(
            CompetencyScore(
                profile_id=profile.id,
                competency_id=comp.id,
                likert_score=likert_scores[comp.id],
                academic_score=academic_scores[comp.id],
                composite_score=composite,
                status="CALCULATED",
            )
        )

    careers = Career.query.filter_by(is_active=True).all()
    careers_with_matrix = []
    for career in careers:
        matrix = CareerCompetency.query.filter_by(career_id=career.id).all()
        careers_with_matrix.append(
            (
                career,
                [
                    {"competency_id": x.competency_id, "target_score": x.target_score, "weight": x.weight}
                    for x in matrix
                ],
            )
        )
    ranked = rank_careers(composite_scores, careers_with_matrix)
    if len(ranked) < 3:
        raise DomainError("Data profesi aktif dan matriks kompetensinya harus cukup untuk menghasilkan tiga rekomendasi.")

    previous_runs = (
        RecommendationRun.query.join(CompetencyProfile, RecommendationRun.profile_id == CompetencyProfile.id)
        .filter(CompetencyProfile.student_id == student_id, RecommendationRun.is_latest == True)
        .all()
    )
    for previous_run in previous_runs:
        previous_run.is_latest = False

    run = RecommendationRun(profile_id=profile.id, is_latest=True, created_at=_utcnow())
    db.session.add(run)
    db.session.flush()
    for rank, item in enumerate(ranked, start=1):
        db.session.add(
            RecommendationItem(
                run_id=run.id,
                career_id=item["career"].id,
                rank=rank,
                match_score=item["match_score"],
                explanation_json=item["explanation"],
            )
        )

    score_items = _build_competency_score_items(profile.id)
    return {
        "profile_id": profile.id,
        "profile_version": profile.profile_version,
        "session_id": session.id,
        "recommendation_run_id": run.id,
        "weights": {
            "likert_weight": float(config.likert_weight),
            "academic_weight": float(config.academic_weight),
        },
        "competency_scores": score_items,
        "summary": _summarize_scores(score_items),
        "recommendations": [
            {"rank": i, "career": item["career"].name, "match_score": item["match_score"]}
            for i, item in enumerate(ranked, start=1)
        ],
    }


def get_assessment_draft(student_id):
    """Ambil sesi draft asesmen aktif milik mahasiswa (maksimal satu DRAFT)."""
    active_questions = AssessmentQuestion.query.filter_by(is_active=True).order_by(AssessmentQuestion.question_code).all()
    active_ids = {q.id for q in active_questions}
    draft = (
        AssessmentSession.query.filter_by(student_id=student_id, status="DRAFT")
        .order_by(AssessmentSession.session_number.desc(), AssessmentSession.id.desc())
        .first()
    )
    if not draft:
        return {
            "session_id": None,
            "session_number": None,
            "status": None,
            "answered_count": 0,
            "total_questions": len(active_questions),
            "is_complete": False,
            "answers": [],
        }
    responses = (
        AssessmentResponse.query.filter_by(session_id=draft.id)
        .order_by(AssessmentResponse.question_id)
        .all()
    )
    valid_responses = [r for r in responses if r.question_id in active_ids]
    return {
        "session_id": draft.id,
        "session_number": draft.session_number,
        "status": draft.status,
        "answered_count": len(valid_responses),
        "total_questions": len(active_questions),
        "is_complete": len(active_ids) > 0 and len(valid_responses) == len(active_ids),
        "answers": [{"question_id": r.question_id, "score": r.raw_score} for r in valid_responses],
    }


def save_assessment_draft(student_id, answers):
    """Simpan atau perbarui maksimal satu sesi DRAFT asesmen untuk mahasiswa."""
    questions = {q.id: q for q in AssessmentQuestion.query.filter_by(is_active=True).all()}
    answer_map = validate_assessment_answers(answers, questions, require_complete=False)

    draft = (
        AssessmentSession.query.filter_by(student_id=student_id, status="DRAFT")
        .order_by(AssessmentSession.session_number.desc(), AssessmentSession.id.desc())
        .first()
    )
    if not draft:
        session_no = (
            db.session.query(db.func.max(AssessmentSession.session_number))
            .filter_by(student_id=student_id)
            .scalar()
            or 0
        ) + 1
        draft = AssessmentSession(student_id=student_id, session_number=session_no, status="DRAFT")
        db.session.add(draft)
        db.session.flush()
    else:
        AssessmentResponse.query.filter_by(session_id=draft.id).delete()

    for qid, raw in answer_map.items():
        q = questions[qid]
        adjusted = adjust_likert_score(raw, q.is_reverse_scored)
        db.session.add(
            AssessmentResponse(
                session_id=draft.id,
                question_id=qid,
                raw_score=raw,
                adjusted_score=adjusted,
            )
        )
    db.session.commit()
    return get_assessment_draft(student_id)


def generate_composite_profile(student_id, answers=None, use_draft=False):
    """Proses submit asesmen mandiri (80%) + nilai akademik (20%) menjadi snapshot profil dan Top-3 rekomendasi."""
    course_scores = get_latest_course_scores(student_id)
    if not course_scores:
        raise DomainError("Input nilai akademik terlebih dahulu.")

    questions = {q.id: q for q in AssessmentQuestion.query.filter_by(is_active=True).all()}
    if not questions:
        raise DomainError("Pertanyaan asesmen aktif belum tersedia.")

    draft = (
        AssessmentSession.query.filter_by(student_id=student_id, status="DRAFT")
        .order_by(AssessmentSession.session_number.desc(), AssessmentSession.id.desc())
        .first()
    )

    if use_draft and answers is None:
        if not draft:
            raise DomainError("Belum ada draft asesmen yang tersimpan.")
        draft_answers = [
            {"question_id": r.question_id, "score": r.raw_score}
            for r in AssessmentResponse.query.filter_by(session_id=draft.id).all()
            if r.question_id in questions
        ]
        answer_map = validate_assessment_answers(draft_answers, questions, require_complete=True)
    else:
        answer_map = validate_assessment_answers(answers, questions, require_complete=True)

    if draft:
        session = draft
        session.status = "SUBMITTED"
        session.submitted_at = _utcnow()
        AssessmentResponse.query.filter_by(session_id=session.id).delete()
        db.session.flush()
    else:
        session_no = (
            db.session.query(db.func.max(AssessmentSession.session_number))
            .filter_by(student_id=student_id)
            .scalar()
            or 0
        ) + 1
        session = AssessmentSession(
            student_id=student_id,
            session_number=session_no,
            status="SUBMITTED",
            submitted_at=_utcnow(),
        )
        db.session.add(session)
        db.session.flush()

    by_comp = {}
    for qid, raw in answer_map.items():
        q = questions[qid]
        adjusted = adjust_likert_score(raw, q.is_reverse_scored)
        db.session.add(
            AssessmentResponse(
                session_id=session.id,
                question_id=qid,
                raw_score=raw,
                adjusted_score=adjusted,
            )
        )
        by_comp.setdefault(q.competency_id, []).append((raw, q.is_reverse_scored))

    active_competencies = Competency.query.order_by(Competency.code).all()
    if not active_competencies:
        raise DomainError("Data kompetensi belum tersedia.")

    likert_scores = {}
    for comp in active_competencies:
        items = by_comp.get(comp.id, [])
        if not items:
            raise DomainError(f"Kompetensi {comp.name} belum memiliki pertanyaan asesmen aktif.")
        likert_scores[comp.id] = normalize_likert([x[0] for x in items], [x[1] for x in items])

    mappings = {comp.id: [] for comp in active_competencies}
    for m in CourseCompetency.query.all():
        mappings.setdefault(m.competency_id, []).append((m.course_id, m.relevance_weight))
    comp_labels = {comp.id: f"{comp.code} - {comp.name}" for comp in active_competencies}
    academic_scores = weighted_academic_scores(course_scores, mappings, competency_labels=comp_labels)

    result = _persist_profile_and_recommendations(
        student_id=student_id,
        session=session,
        likert_scores=likert_scores,
        academic_scores=academic_scores,
        active_competencies=active_competencies,
    )
    db.session.commit()
    return result


def recalculate_composite_profile(student_id):
    """Hitung ulang snapshot profil komposit memakai sesi SUBMITTED terakhir dan nilai akademik terbaru."""
    latest_session = (
        AssessmentSession.query.filter_by(student_id=student_id, status="SUBMITTED")
        .order_by(AssessmentSession.session_number.desc(), AssessmentSession.id.desc())
        .first()
    )
    if not latest_session:
        raise DomainError("Belum ada sesi asesmen yang dikirim (SUBMITTED).")

    course_scores = get_latest_course_scores(student_id)
    if not course_scores:
        raise DomainError("Input nilai akademik terlebih dahulu.")

    responses = AssessmentResponse.query.filter_by(session_id=latest_session.id).all()
    if not responses:
        raise DomainError("Jawaban asesmen pada sesi terakhir tidak ditemukan.")

    question_ids = [r.question_id for r in responses]
    questions = {
        q.id: q for q in AssessmentQuestion.query.filter(AssessmentQuestion.id.in_(question_ids)).all()
    }

    by_comp = {}
    for resp in responses:
        q = questions.get(resp.question_id)
        if not q:
            raise DomainError(f"Pertanyaan ID {resp.question_id} pada sesi historis tidak ditemukan.")
        by_comp.setdefault(q.competency_id, []).append((resp.raw_score, q.is_reverse_scored))

    active_competencies = Competency.query.order_by(Competency.code).all()
    likert_scores = {}
    for comp in active_competencies:
        items = by_comp.get(comp.id, [])
        if not items:
            raise DomainError(f"Kompetensi {comp.name} belum tercakup pada sesi asesmen terakhir.")
        likert_scores[comp.id] = normalize_likert([x[0] for x in items], [x[1] for x in items])

    mappings = {comp.id: [] for comp in active_competencies}
    for m in CourseCompetency.query.all():
        mappings.setdefault(m.competency_id, []).append((m.course_id, m.relevance_weight))
    comp_labels = {comp.id: f"{comp.code} - {comp.name}" for comp in active_competencies}
    academic_scores = weighted_academic_scores(course_scores, mappings, competency_labels=comp_labels)

    result = _persist_profile_and_recommendations(
        student_id=student_id,
        session=latest_session,
        likert_scores=likert_scores,
        academic_scores=academic_scores,
        active_competencies=active_competencies,
    )
    db.session.commit()
    return result


def get_active_competency_profile(student_id):
    """Ambil snapshot profil kompetensi aktif mahasiswa beserta rincian skor 80:20."""
    profile = (
        CompetencyProfile.query.filter_by(student_id=student_id, is_active=True)
        .order_by(CompetencyProfile.profile_version.desc())
        .first()
    )
    if not profile:
        return {"profile": None, "scores": [], "summary": _summarize_scores([])}

    config = db.session.get(ScoringConfiguration, profile.config_id)
    score_items = _build_competency_score_items(profile.id)
    return {
        "profile": {
            "id": profile.id,
            "session_id": profile.session_id,
            "profile_version": profile.profile_version,
            "generated_at": profile.generated_at.isoformat() if profile.generated_at else None,
            "weights": {
                "likert_weight": float(config.likert_weight) if config else 0.80,
                "academic_weight": float(config.academic_weight) if config else 0.20,
                "version_no": config.version_no if config else 1,
            },
        },
        "scores": score_items,
        "summary": _summarize_scores(score_items),
    }


def get_competency_history(student_id):
    """Ambil riwayat snapshot profil kompetensi mahasiswa untuk dashboard & pelacakan progres."""
    profiles = (
        CompetencyProfile.query.filter_by(student_id=student_id)
        .order_by(CompetencyProfile.profile_version.desc())
        .all()
    )
    history = []
    for profile in profiles:
        session = db.session.get(AssessmentSession, profile.session_id)
        run = (
            RecommendationRun.query.filter_by(profile_id=profile.id)
            .order_by(RecommendationRun.created_at.desc())
            .first()
        )
        score_items = _build_competency_score_items(profile.id)
        history.append({
            "profile_id": profile.id,
            "profile_version": profile.profile_version,
            "is_active": profile.is_active,
            "session_id": profile.session_id,
            "session_number": session.session_number if session else None,
            "generated_at": profile.generated_at.isoformat() if profile.generated_at else None,
            "recommendation_run_id": run.id if run else None,
            "summary": _summarize_scores(score_items),
        })
    return history
