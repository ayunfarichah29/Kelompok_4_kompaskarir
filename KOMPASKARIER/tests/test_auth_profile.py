import pytest

from app import create_app
from app.extensions import db
from app.models import User, StudentProfile


class TestConfig:
    TESTING = True
    WTF_CSRF_ENABLED = False
    SECRET_KEY = "test-secret"
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    SQLALCHEMY_TRACK_MODIFICATIONS = False


@pytest.fixture()
def app():
    app = create_app(TestConfig)
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def users(app):
    student = User(identifier="student1", email="student1@example.com", role="STUDENT")
    student.set_password("Password123")
    admin = User(identifier="admin1", email="admin1@example.com", role="ADMIN")
    admin.set_password("Password123")
    db.session.add_all([student, admin])
    db.session.commit()
    return student, admin


def test_login_success_and_me(client, users):
    response = client.post("/api/auth/login", json={
        "identifier": "student1",
        "password": "Password123",
    })
    assert response.status_code == 200
    assert response.get_json()["user"]["role"] == "STUDENT"
    assert client.get("/api/auth/me").status_code == 200


def test_login_rejects_wrong_password(client, users):
    response = client.post("/api/auth/login", json={
        "identifier": "student1",
        "password": "wrong",
    })
    assert response.status_code == 401


def test_login_rejects_empty_input(client):
    response = client.post("/api/auth/login", json={})
    assert response.status_code == 422


def test_student_registration_creates_account_and_profile(client, app):
    assert client.get("/register").status_code == 200
    response = client.post("/api/auth/register", json={
        "nim": "2306010099",
        "full_name": "Mahasiswa Baru",
        "email": "new.student@example.com",
        "study_program": "Sains Data",
        "semester": 3,
        "password": "PasswordBaru123!",
        "role": "ADMIN",
    })

    assert response.status_code == 201
    assert response.get_json()["user"]["role"] == "STUDENT"
    assert client.get("/api/auth/me").get_json()["identifier"] == "2306010099"
    assert client.get("/api/student/profile").get_json()["full_name"] == "Mahasiswa Baru"
    with app.app_context():
        assert User.query.filter_by(identifier="2306010099").count() == 1
        assert StudentProfile.query.filter_by(nim="2306010099").count() == 1


def test_student_registration_rejects_invalid_and_duplicate_data(client):
    payload = {
        "nim": "2306010099",
        "full_name": "Mahasiswa Baru",
        "email": "new.student@example.com",
        "study_program": "Sains Data",
        "semester": 3,
        "password": "PasswordBaru123!",
    }
    assert client.post("/api/auth/register", json={**payload, "semester": 0}).status_code == 422
    assert client.post("/api/auth/register", json=payload).status_code == 201
    duplicate = client.post("/api/auth/register", json=payload)
    assert duplicate.status_code == 409


def test_profile_crud_and_role_access(client, users):
    student, admin = users
    assert client.get("/api/student/profile").status_code == 401

    client.post("/api/auth/login", json={
        "identifier": "student1",
        "password": "Password123",
    })
    response = client.put("/api/student/profile", json={
        "nim": "123456",
        "full_name": "Ayun Farichah",
        "study_program": "Teknik Informatika",
        "semester": 5,
    })
    assert response.status_code == 200

    response = client.get("/api/student/profile")
    assert response.status_code == 200
    assert response.get_json()["nim"] == "123456"

    client.post("/api/auth/logout")
    client.post("/api/auth/login", json={
        "identifier": "admin1",
        "password": "Password123",
    })
    assert client.get("/api/student/profile").status_code == 403


def test_profile_rejects_invalid_semester(client, users):
    client.post("/api/auth/login", json={
        "identifier": "student1",
        "password": "Password123",
    })
    response = client.put("/api/student/profile", json={
        "nim": "123456",
        "full_name": "Ayun",
        "study_program": "Teknik Informatika",
        "semester": 0,
    })
    assert response.status_code == 422


def test_profile_rejects_duplicate_nim(client, users, app):
    student, _ = users
    with app.app_context():
        db.session.add(StudentProfile(
            user_id=student.id,
            nim="123456",
            full_name="Ayun",
            study_program="Teknik Informatika",
            semester=5,
        ))
        other = User(identifier="student2", email="student2@example.com", role="STUDENT")
        other.set_password("Password123")
        db.session.add(other)
        db.session.flush()
        db.session.add(StudentProfile(
            user_id=other.id,
            nim="654321",
            full_name="Mahasiswa Dua",
            study_program="Teknik Informatika",
            semester=5,
        ))
        db.session.commit()

    client.post("/api/auth/login", json={
        "identifier": "student1",
        "password": "Password123",
    })
    response = client.put("/api/student/profile", json={
        "nim": "654321",
        "full_name": "Ayun",
        "study_program": "Teknik Informatika",
        "semester": 5,
    })
    assert response.status_code == 409
