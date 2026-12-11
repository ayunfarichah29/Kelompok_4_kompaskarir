import os
import sys

import pytest

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from app import create_app
from app.extensions import db
from app.models import Career, CareerCompetency, Course, StudentProfile, User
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


def test_seed_master_data_and_idempotency(app):
    with app.app_context():
        summary = seed_all(include_demo_users=True)
        assert summary == {
            "competencies": 16,
            "courses": 25,
            "course_competencies": 76,
            "assessment_questions": 32,
            "careers": 5,
            "career_competencies": 40,
            "learning_resources": 16,
            "resource_competencies": 16,
            "scoring_configurations": 1,
        }
        # Verify each of the 5 careers has matrix weights summing to 1.00
        for career in Career.query.all():
            weights = [m.weight for m in CareerCompetency.query.filter_by(career_id=career.id).all()]
            assert abs(sum(weights) - 1.0) < 1e-6


def test_academic_records_full_crud_and_idor(app, client):
    # Create a second student to test IDOR protection
    with app.app_context():
        other_user = User(identifier="OTHER-002", email="other@kompaskarier.test", role="STUDENT")
        other_user.set_password("OtherPass123!")
        db.session.add(other_user)
        db.session.flush()
        db.session.add(
            StudentProfile(
                user_id=other_user.id,
                nim="OTHER-002",
                full_name="Mahasiswa Lain",
                study_program="Sains Data",
                semester=4,
            )
        )
        db.session.commit()
        mk001_id = Course.query.filter_by(code="MK001").first().id
        mk002_id = Course.query.filter_by(code="MK002").first().id

    res = login(client, "TEST-KOMPAS-001", "UjiKompas2026!")
    assert res.status_code == 200

    # Courses list
    courses_res = client.get("/api/student/courses")
    assert courses_res.status_code == 200
    assert len(courses_res.get_json()) == 25

    # Create
    create_res = client.post(
        "/api/student/academic-records",
        json={"course_id": mk001_id, "semester_taken": 1, "numeric_score": 85.5},
    )
    assert create_res.status_code == 201
    record_id = create_res.get_json()["id"]

    # Reject duplicate & out-of-range
    dup_res = client.post(
        "/api/student/academic-records",
        json={"course_id": mk001_id, "semester_taken": 1, "numeric_score": 90},
    )
    assert dup_res.status_code == 422

    bad_score = client.post(
        "/api/student/academic-records",
        json={"course_id": mk002_id, "semester_taken": 2, "numeric_score": 105},
    )
    assert bad_score.status_code == 422

    # Read enriched
    list_res = client.get("/api/student/academic-records")
    assert list_res.status_code == 200
    records = list_res.get_json()
    assert len(records) == 1
    assert records[0]["course_code"] == "MK001"
    assert records[0]["numeric_score"] == 85.5

    # Update
    upd_res = client.put(
        f"/api/student/academic-records/{record_id}",
        json={"semester_taken": 2, "numeric_score": 91.0},
    )
    assert upd_res.status_code == 200
    assert upd_res.get_json()["record"]["semester_taken"] == 2
    assert upd_res.get_json()["record"]["numeric_score"] == 91.0

    # IDOR: another student cannot update or delete record_id
    client.post("/api/auth/logout")
    assert login(client, "OTHER-002", "OtherPass123!").status_code == 200
    assert client.put(f"/api/student/academic-records/{record_id}", json={"numeric_score": 50}).status_code == 403
    assert client.delete(f"/api/student/academic-records/{record_id}").status_code == 403

    # Original student deletes record
    client.post("/api/auth/logout")
    assert login(client, "TEST-KOMPAS-001", "UjiKompas2026!").status_code == 200
    del_res = client.delete(f"/api/student/academic-records/{record_id}")
    assert del_res.status_code == 200
    assert client.delete(f"/api/student/academic-records/{record_id}").status_code == 404
    assert client.get("/api/student/academic-records").get_json() == []


def test_admin_master_read_endpoints_and_rbac(client):
    # Student is forbidden
    assert login(client, "TEST-KOMPAS-001", "UjiKompas2026!").status_code == 200
    assert client.get("/api/admin/competencies").status_code == 403
    client.post("/api/auth/logout")

    # Admin can inspect seeded master data
    assert login(client, "admin", "AdminKompas2026!").status_code == 200
    assert len(client.get("/api/admin/competencies").get_json()) == 16
    assert len(client.get("/api/admin/courses").get_json()) == 25
    assert len(client.get("/api/admin/course-mappings").get_json()) == 76
    assert len(client.get("/api/admin/careers").get_json()) == 5
    assert len(client.get("/api/admin/career-matrix").get_json()) == 40
    assert len(client.get("/api/admin/assessment-questions").get_json()) == 32
    resources = client.get("/api/admin/learning-resources").get_json()
    assert len(resources) == 16
    assert resources[0]["activity_type"] == "KURSUS"


def test_end_to_end_seeded_recommendation_and_skill_gap(app, client):
    with app.app_context():
        # Set of courses covering all 16 competencies
        codes = ["MK001", "MK006", "MK011", "MK014", "MK016", "MK017", "MK020", "MK023", "MK024"]
        course_ids = [Course.query.filter_by(code=c).first().id for c in codes]

    assert login(client, "TEST-KOMPAS-001", "UjiKompas2026!").status_code == 200
    for idx, cid in enumerate(course_ids, start=1):
        res = client.post(
            "/api/student/academic-records",
            json={"course_id": cid, "semester_taken": (idx % 5) + 1, "numeric_score": 82.0},
        )
        assert res.status_code == 201

    questions = client.get("/api/student/assessment/questions").get_json()
    assert len(questions) == 32
    answers = [{"question_id": q["id"], "score": 3} for q in questions]

    submit_res = client.post("/api/student/assessment/submit", json={"answers": answers})
    assert submit_res.status_code == 201
    recs = submit_res.get_json()["recommendations"]
    assert len(recs) == 3

    rec_list = client.get("/api/student/recommendations").get_json()["recommendations"]
    assert len(rec_list) == 3

    sel_res = client.post(
        "/api/student/career-selection",
        json={"recommendation_item_id": rec_list[0]["item_id"]},
    )
    assert sel_res.status_code == 201

    gap_res = client.get("/api/student/skill-gap")
    assert gap_res.status_code == 200
    gap_data = gap_res.get_json()
    assert len(gap_data["skill_gaps"]) > 0
    assert len(gap_data["resources"]) > 0
    assert "activity_type" in gap_data["resources"][0]
