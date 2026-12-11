import os
import sys

import pytest

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from app import create_app
from app.extensions import db
from app.models import (
    AssessmentQuestion,
    AssessmentResponse,
    AssessmentSession,
    Competency,
    CompetencyProfile,
    CompetencyScore,
    Course,
    RecommendationRun,
    StudentProfile,
    User,
)
from app.services.recommendation import calculate_match_score
from app.services.scoring import (
    DomainError,
    adjust_likert_score,
    calculate_composite,
    normalize_likert,
    weighted_academic_scores,
)
from database.seed import seed_all


class TestConfig:
    TESTING = True
    SECRET_KEY = "test-secret"
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    WTF_CSRF_ENABLED = False


@pytest.fixture
def app():
    app = create_app(TestConfig)
    with app.app_context():
        db.create_all()
        seed_all(include_demo_users=True)
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


def login(client, identifier, password):
    return client.post(
        "/api/auth/login",
        json={"identifier": identifier, "password": password},
    )


def seed_full_academic_records(client, score=80.0):
    with client.application.app_context():
        codes = ["MK001", "MK006", "MK011", "MK014", "MK016", "MK017", "MK020", "MK023", "MK024"]
        course_ids = [Course.query.filter_by(code=c).first().id for c in codes]
    for idx, cid in enumerate(course_ids, start=1):
        res = client.post(
            "/api/student/academic-records",
            json={"course_id": cid, "semester_taken": (idx % 5) + 1, "numeric_score": score},
        )
        assert res.status_code == 201


# ---------------------------------------------------------------------------
# 1. Unit Tests: Likert Conversion, Weighted Academic, Composite 80:20
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "raw,reverse,expected",
    [
        (1, False, 1),
        (3, False, 3),
        (5, False, 5),
        (1, True, 5),
        (2, True, 4),
        (3, True, 3),
        (4, True, 2),
        (5, True, 1),
    ],
)
def test_adjust_likert_score_all_scales(raw, reverse, expected):
    assert adjust_likert_score(raw, reverse) == expected


@pytest.mark.parametrize("bad_value", [0, 6, -1, 3.5, True, False, None, "4"])
def test_adjust_likert_score_rejects_invalid_values(bad_value):
    with pytest.raises(DomainError):
        adjust_likert_score(bad_value, False)


def test_normalize_likert_mixed_normal_and_reverse():
    # [4 (normal -> 4), 2 (reverse -> 4)] => mean 4.0 => ((4-1)/4)*100 = 75.0
    assert normalize_likert([4, 2], [False, True]) == pytest.approx(75.0)
    # [5 (normal -> 5), 2 (reverse -> 4)] => mean 4.5 => ((4.5-1)/4)*100 = 87.5
    assert normalize_likert([5, 2], [False, True]) == pytest.approx(87.5)
    # [1 (normal -> 1), 5 (reverse -> 1)] => mean 1.0 => 0.0
    assert normalize_likert([1, 5], [False, True]) == pytest.approx(0.0)


def test_normalize_likert_validation_errors():
    with pytest.raises(DomainError):
        normalize_likert([], [])
    with pytest.raises(DomainError):
        normalize_likert([4, 5], [False])
    with pytest.raises(DomainError):
        normalize_likert([True], [False])


def test_weighted_academic_scores_calculation_and_errors():
    records = {1: 80.0, 2: 90.0}
    course_maps = {
        10: [(1, 1.0), (2, 0.5), (999, 0.5)],  # 999 not taken -> ignored
    }
    res = weighted_academic_scores(records, course_maps)
    expected = (80.0 * 1.0 + 90.0 * 0.5) / 1.5
    assert res[10] == pytest.approx(expected)

    with pytest.raises(DomainError):
        weighted_academic_scores({1: 80.0}, {10: [(2, 1.0)]})

    with pytest.raises(DomainError):
        weighted_academic_scores({1: 105.0}, {10: [(1, 1.0)]})

    with pytest.raises(DomainError):
        weighted_academic_scores({1: 80.0}, {10: [(1, 0.0)]})


def test_calculate_composite_80_20_and_validation():
    assert calculate_composite(75.0, 85.0) == pytest.approx(77.0)
    assert calculate_composite(85.0, 90.0) == pytest.approx(86.0)
    assert calculate_composite(80.0, 80.0) == pytest.approx(80.0)
    assert calculate_composite(100.0, 50.0, likert_weight=0.70, academic_weight=0.30) == pytest.approx(85.0)

    with pytest.raises(DomainError):
        calculate_composite(80.0, 80.0, likert_weight=0.60, academic_weight=0.20)
    with pytest.raises(DomainError):
        calculate_composite(80.0, 80.0, likert_weight=1.50, academic_weight=-0.50)
    with pytest.raises(DomainError):
        calculate_composite(-1.0, 80.0)
    with pytest.raises(DomainError):
        calculate_composite(80.0, 101.0)
    with pytest.raises(DomainError):
        calculate_composite(True, 80.0)


def test_manual_calculation_case_study_4_4_6():
    """Verifikasi contoh perhitungan manual pada Laporan Tahap 1-4 Sub-bab 4.4.6."""
    # Python: A=75 (Likert [4, 2] normal/reverse), N=85 (MK1=80 w=0.5, MK2=90 w=0.5)
    s_a_py = normalize_likert([4, 2], [False, True])
    s_n_py = weighted_academic_scores({1: 80.0, 2: 90.0}, {1: [(1, 0.5), (2, 0.5)]})[1]
    comp_py = calculate_composite(s_a_py, s_n_py, 0.80, 0.20)
    assert s_a_py == pytest.approx(75.0)
    assert s_n_py == pytest.approx(85.0)
    assert comp_py == pytest.approx(77.0)

    # SQL: A=85, N=90 -> 86.0; Statistika: A=80, N=80 -> 80.0
    comp_sql = calculate_composite(85.0, 90.0)
    comp_stat = calculate_composite(80.0, 80.0)
    assert comp_sql == pytest.approx(86.0)
    assert comp_stat == pytest.approx(80.0)

    match_score, _ = calculate_match_score(
        {1: comp_py, 2: comp_sql, 3: comp_stat},
        [
            {"competency_id": 1, "target_score": 80, "weight": 0.40},
            {"competency_id": 2, "target_score": 80, "weight": 0.35},
            {"competency_id": 3, "target_score": 75, "weight": 0.25},
        ],
    )
    assert match_score == pytest.approx(98.5)


# ---------------------------------------------------------------------------
# 2. Integration Tests: Draft, Readiness, Submit, Profile, History, Recalculate
# ---------------------------------------------------------------------------

def test_assessment_readiness_and_missing_academic_error(app, client):
    assert login(client, "TEST-KOMPAS-001", "UjiKompas2026!").status_code == 200

    # Initially no academic records -> readiness false
    status_res = client.get("/api/student/assessment/status")
    assert status_res.status_code == 200
    status_data = status_res.get_json()
    assert status_data["has_profile"] is True
    assert status_data["academic_readiness"]["is_ready"] is False
    assert status_data["academic_readiness"]["total_competencies"] == 16
    assert len(status_data["academic_readiness"]["missing_competencies"]) == 16

    # Add only MK001 (covers K01, K15, K16) -> still incomplete
    with app.app_context():
        mk001_id = Course.query.filter_by(code="MK001").first().id
    assert client.post(
        "/api/student/academic-records",
        json={"course_id": mk001_id, "semester_taken": 1, "numeric_score": 85},
    ).status_code == 201

    status_partial = client.get("/api/student/assessment/status").get_json()
    assert status_partial["academic_readiness"]["covered_competencies"] == 3
    assert len(status_partial["academic_readiness"]["missing_competencies"]) == 13

    # Submitting with incomplete academic coverage returns 422 with clear error
    questions = client.get("/api/student/assessment/questions").get_json()
    answers = [{"question_id": q["id"], "score": 4} for q in questions]
    submit_res = client.post("/api/student/assessment/submit", json={"answers": answers})
    assert submit_res.status_code == 422
    assert "Nilai akademik belum dipetakan" in submit_res.get_json()["error"]


def test_assessment_draft_save_reload_and_submit_via_draft(app, client):
    assert login(client, "TEST-KOMPAS-001", "UjiKompas2026!").status_code == 200
    seed_full_academic_records(client, score=80.0)

    questions = client.get("/api/student/assessment/questions").get_json()
    assert len(questions) == 32
    assert "competency_code" in questions[0]
    assert "competency_name" in questions[0]
    assert "competency_category" in questions[0]

    # Empty draft initially
    empty_draft = client.get("/api/student/assessment/draft").get_json()
    assert empty_draft["status"] is None
    assert empty_draft["answered_count"] == 0
    assert empty_draft["total_questions"] == 32

    # Save partial draft (first 10 answers)
    partial_answers = [{"question_id": q["id"], "score": 4} for q in questions[:10]]
    save_res = client.put("/api/student/assessment/draft", json={"answers": partial_answers})
    assert save_res.status_code == 200
    save_data = save_res.get_json()
    assert save_data["status"] == "DRAFT"
    assert save_data["answered_count"] == 10
    assert save_data["is_complete"] is False

    # Updating draft keeps max 1 DRAFT session per student
    updated_answers = [{"question_id": q["id"], "score": 5} for q in questions]
    save_res2 = client.post("/api/student/assessment/draft", json={"answers": updated_answers})
    assert save_res2.status_code == 200
    assert save_res2.get_json()["answered_count"] == 32
    assert save_res2.get_json()["is_complete"] is True

    with app.app_context():
        assert AssessmentSession.query.filter_by(status="DRAFT").count() == 1

    # Invalid draft payloads rejected with 422
    assert client.put("/api/student/assessment/draft", json={}).status_code == 422
    assert client.put(
        "/api/student/assessment/draft",
        json={"answers": [{"question_id": questions[0]["id"], "score": 6}]},
    ).status_code == 422
    assert client.put(
        "/api/student/assessment/draft",
        json={"answers": [{"question_id": questions[0]["id"], "score": 3.5}]},
    ).status_code == 422
    assert client.put(
        "/api/student/assessment/draft",
        json={"answers": [{"question_id": questions[0]["id"], "score": True}]},
    ).status_code == 422

    # Submit using saved draft -> promotes DRAFT to SUBMITTED
    submit_res = client.post("/api/student/assessment/submit", json={"use_draft": True})
    assert submit_res.status_code == 201
    submit_data = submit_res.get_json()
    assert submit_data["profile_version"] == 1
    assert len(submit_data["competency_scores"]) == 16
    assert len(submit_data["recommendations"]) == 3

    with app.app_context():
        assert AssessmentSession.query.filter_by(status="DRAFT").count() == 0
        assert AssessmentSession.query.filter_by(status="SUBMITTED").count() == 1


def test_full_16_competencies_manual_vs_program_and_recalculate(app, client):
    """Bandingkan perhitungan manual lengkap 16 kompetensi dengan output program."""
    assert login(client, "TEST-KOMPAS-001", "UjiKompas2026!").status_code == 200

    # Masukkan nilai akademik termasuk mata kuliah yang diambil ulang di semester lebih tinggi
    with app.app_context():
        mk_map = {c.code: c.id for c in Course.query.all()}

    # MK001 diambil dua kali: sem 1 (60.0) dan sem 3 (90.0) -> sem 3 harus dipakai
    assert client.post(
        "/api/student/academic-records",
        json={"course_id": mk_map["MK001"], "semester_taken": 1, "numeric_score": 60.0},
    ).status_code == 201
    mk001_sem3 = client.post(
        "/api/student/academic-records",
        json={"course_id": mk_map["MK001"], "semester_taken": 3, "numeric_score": 90.0},
    )
    assert mk001_sem3.status_code == 201
    mk001_sem3_id = mk001_sem3.get_json()["id"]

    # MK010=80, MK006=76, MK011=84, MK014=88, MK016=72, MK017=92, MK020=78, MK023=82, MK024=86
    other_grades = [
        ("MK006", 2, 76.0),
        ("MK010", 3, 80.0),
        ("MK011", 2, 84.0),
        ("MK014", 4, 88.0),
        ("MK016", 4, 72.0),
        ("MK017", 4, 92.0),
        ("MK020", 4, 78.0),
        ("MK023", 3, 82.0),
        ("MK024", 5, 86.0),
    ]
    for code, sem, score in other_grades:
        assert client.post(
            "/api/student/academic-records",
            json={"course_id": mk_map[code], "semester_taken": sem, "numeric_score": score},
        ).status_code == 201

    # Isi asesmen: normal=4, reverse=2 -> kedua item menjadi skor 4 -> Likert = 75.0 untuk semua kompetensi
    # Kecuali K01 (Python): normal=5, reverse=1 -> skor [5, 5] -> Likert = 100.0
    questions = client.get("/api/student/assessment/questions").get_json()
    answers = []
    with app.app_context():
        q_objs = {q.id: q for q in AssessmentQuestion.query.all()}
        k01_id = Competency.query.filter_by(code="K01").first().id

    for q in questions:
        q_obj = q_objs[q["id"]]
        if q_obj.competency_id == k01_id:
            raw = 1 if q_obj.is_reverse_scored else 5
        else:
            raw = 2 if q_obj.is_reverse_scored else 4
        answers.append({"question_id": q["id"], "score": raw})

    submit_res = client.post("/api/student/assessment/submit", json={"answers": answers})
    assert submit_res.status_code == 201

    profile_res = client.get("/api/student/competency-profile")
    assert profile_res.status_code == 200
    profile_data = profile_res.get_json()
    by_code = {item["competency_code"]: item for item in profile_data["scores"]}

    # Perhitungan manual K01:
    # MK001 (90.0, w=1.0) + MK010 (80.0, w=0.5) + MK017 (92.0, w=0.5) + MK020 (78.0, w=0.5) + MK024 (86.0, w=0.5)
    # Academic K01 = (90*1.0 + 80*0.5 + 92*0.5 + 78*0.5 + 86*0.5) / (1.0 + 0.5 + 0.5 + 0.5 + 0.5)
    #              = (90 + 40 + 46 + 39 + 43) / 3.0 = 258 / 3.0 = 86.0
    # Likert K01 = 100.0; Composite K01 = 0.80 * 100.0 + 0.20 * 86.0 = 80.0 + 17.2 = 97.2
    assert by_code["K01"]["likert_score"] == pytest.approx(100.0)
    assert by_code["K01"]["academic_score"] == pytest.approx(86.0)
    assert by_code["K01"]["composite_score"] == pytest.approx(97.2)

    # Perhitungan manual K06 (Visualisasi Data):
    # MK014 (88.0, w=1.0) + MK024 (86.0, w=0.75)
    # Academic K06 = (88*1.0 + 86*0.75) / 1.75 = 152.5 / 1.75 = 87.142857... -> 87.14
    # Likert K06 = 75.0; Composite K06 = 0.80 * 75.0 + 0.20 * 87.142857 = 60.0 + 17.428571 = 77.43
    assert by_code["K06"]["likert_score"] == pytest.approx(75.0)
    assert by_code["K06"]["academic_score"] == pytest.approx(87.14)
    assert by_code["K06"]["composite_score"] == pytest.approx(77.43)

    # Update MK001 sem 3 dari 90.0 -> 95.0, lalu recalculate tanpa isi ulang asesmen
    assert client.put(
        f"/api/student/academic-records/{mk001_sem3_id}",
        json={"numeric_score": 95.0},
    ).status_code == 200

    recalc_res = client.post("/api/student/competency-profile/recalculate")
    assert recalc_res.status_code == 201
    recalc_data = recalc_res.get_json()
    assert recalc_data["profile_version"] == 2

    recalc_by_code = {item["competency_code"]: item for item in recalc_data["competency_scores"]}
    # Academic K01 baru = (95 + 40 + 46 + 39 + 43) / 3.0 = 263 / 3.0 = 87.67
    # Composite K01 baru = 0.80*100 + 0.20*(263/3) = 80 + 17.5333 = 97.53
    assert recalc_by_code["K01"]["academic_score"] == pytest.approx(87.67)
    assert recalc_by_code["K01"]["composite_score"] == pytest.approx(97.53)

    # Riwayat menyimpan 2 versi (v2 aktif, v1 historis)
    history = client.get("/api/student/competency-profile/history").get_json()["history"]
    assert len(history) == 2
    assert history[0]["profile_version"] == 2
    assert history[0]["is_active"] is True
    assert history[1]["profile_version"] == 1
    assert history[1]["is_active"] is False


def test_assessment_rbac_and_transaction_rollback(app, client, monkeypatch):
    # Unauthenticated -> 401
    assert client.get("/api/student/assessment/questions").status_code == 401
    assert client.get("/api/student/assessment/draft").status_code == 401
    assert client.get("/api/student/competency-profile").status_code == 401

    # Admin forbidden -> 403
    assert login(client, "admin", "AdminKompas2026!").status_code == 200
    assert client.get("/api/student/assessment/questions").status_code == 403
    assert client.get("/api/student/assessment/status").status_code == 403
    assert client.get("/api/student/assessment/draft").status_code == 403
    assert client.post("/api/student/assessment/submit", json={"answers": []}).status_code == 403
    assert client.get("/api/student/competency-profile").status_code == 403
    assert client.get("/api/student/competency-profile/history").status_code == 403
    assert client.post("/api/student/competency-profile/recalculate").status_code == 403
    client.post("/api/auth/logout")

    # Student transaction rollback test (NFR005)
    assert login(client, "TEST-KOMPAS-001", "UjiKompas2026!").status_code == 200
    seed_full_academic_records(client, score=80.0)
    questions = client.get("/api/student/assessment/questions").get_json()
    answers = [{"question_id": q["id"], "score": 4} for q in questions]

    import app.services.recommendation as rec_mod

    def fail_rank_careers(*args, **kwargs):
        raise RuntimeError("Simulated failure during recommendation step")

    monkeypatch.setattr(rec_mod, "rank_careers", fail_rank_careers)

    res = client.post("/api/student/assessment/submit", json={"answers": answers})
    assert res.status_code == 500

    # Pastikan rollback berjalan: tidak ada data tersimpan parsial
    with app.app_context():
        assert AssessmentSession.query.count() == 0
        assert AssessmentResponse.query.count() == 0
        assert CompetencyProfile.query.count() == 0
        assert CompetencyScore.query.count() == 0
        assert RecommendationRun.query.count() == 0
