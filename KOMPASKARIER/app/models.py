from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from .extensions import db

class User(UserMixin, db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    identifier = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.Enum("STUDENT", "ADMIN", name="user_role"), nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class StudentProfile(db.Model):
    __tablename__ = "student_profiles"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), unique=True, nullable=False)
    nim = db.Column(db.String(30), unique=True, nullable=False)
    full_name = db.Column(db.String(150), nullable=False)
    study_program = db.Column(db.String(120), nullable=False)
    semester = db.Column(db.Integer, nullable=False)

class Course(db.Model):
    __tablename__ = "courses"
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(30), unique=True, nullable=False)
    name = db.Column(db.String(150), nullable=False)
    credits = db.Column(db.Integer, nullable=False, default=2)

class Competency(db.Model):
    __tablename__ = "competencies"
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(40), unique=True, nullable=False)
    name = db.Column(db.String(150), nullable=False)
    category = db.Column(db.Enum("HARD_SKILL", "SOFT_SKILL", name="competency_category"), nullable=False)
    description = db.Column(db.Text)

class CourseCompetency(db.Model):
    __tablename__ = "course_competencies"
    course_id = db.Column(db.Integer, db.ForeignKey("courses.id"), primary_key=True)
    competency_id = db.Column(db.Integer, db.ForeignKey("competencies.id"), primary_key=True)
    relevance_weight = db.Column(db.Float, nullable=False)

class AcademicRecord(db.Model):
    __tablename__ = "academic_records"
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("student_profiles.id"), nullable=False, index=True)
    course_id = db.Column(db.Integer, db.ForeignKey("courses.id"), nullable=False)
    semester_taken = db.Column(db.Integer, nullable=False)
    numeric_score = db.Column(db.Float, nullable=False)
    __table_args__ = (
        db.UniqueConstraint("student_id", "course_id", "semester_taken", name="uq_student_course_semester"),
        db.CheckConstraint("numeric_score >= 0 AND numeric_score <= 100", name="ck_academic_score_range"),
    )

class AssessmentSession(db.Model):
    __tablename__ = "assessment_sessions"
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("student_profiles.id"), nullable=False, index=True)
    session_number = db.Column(db.Integer, nullable=False)
    status = db.Column(db.Enum("DRAFT", "SUBMITTED", name="assessment_status"), default="DRAFT", nullable=False)
    submitted_at = db.Column(db.DateTime)
    __table_args__ = (db.UniqueConstraint("student_id", "session_number", name="uq_student_session_number"),)

class AssessmentQuestion(db.Model):
    __tablename__ = "assessment_questions"
    id = db.Column(db.Integer, primary_key=True)
    competency_id = db.Column(db.Integer, db.ForeignKey("competencies.id"), nullable=False)
    question_code = db.Column(db.String(50), nullable=False)
    version_no = db.Column(db.Integer, nullable=False, default=1)
    statement = db.Column(db.Text, nullable=False)
    is_reverse_scored = db.Column(db.Boolean, default=False, nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    __table_args__ = (db.UniqueConstraint("question_code", "version_no", name="uq_question_version"),)

class AssessmentResponse(db.Model):
    __tablename__ = "assessment_responses"
    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.Integer, db.ForeignKey("assessment_sessions.id"), nullable=False)
    question_id = db.Column(db.Integer, db.ForeignKey("assessment_questions.id"), nullable=False)
    raw_score = db.Column(db.Integer, nullable=False)
    adjusted_score = db.Column(db.Integer, nullable=False)
    __table_args__ = (
        db.UniqueConstraint("session_id", "question_id", name="uq_session_question"),
        db.CheckConstraint("raw_score >= 1 AND raw_score <= 5", name="ck_likert_range"),
    )

class ScoringConfiguration(db.Model):
    __tablename__ = "scoring_configurations"
    id = db.Column(db.Integer, primary_key=True)
    likert_weight = db.Column(db.Float, nullable=False, default=0.80)
    academic_weight = db.Column(db.Float, nullable=False, default=0.20)
    version_no = db.Column(db.Integer, unique=True, nullable=False, default=1)
    is_active = db.Column(db.Boolean, default=True, nullable=False)

class CompetencyProfile(db.Model):
    __tablename__ = "competency_profiles"
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("student_profiles.id"), nullable=False, index=True)
    session_id = db.Column(db.Integer, db.ForeignKey("assessment_sessions.id"), nullable=False)
    config_id = db.Column(db.Integer, db.ForeignKey("scoring_configurations.id"), nullable=False)
    profile_version = db.Column(db.Integer, nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    generated_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    __table_args__ = (
        db.UniqueConstraint("student_id", "profile_version", name="uq_student_profile_version"),
    )

class CompetencyScore(db.Model):
    __tablename__ = "competency_scores"
    id = db.Column(db.Integer, primary_key=True)
    profile_id = db.Column(db.Integer, db.ForeignKey("competency_profiles.id"), nullable=False)
    competency_id = db.Column(db.Integer, db.ForeignKey("competencies.id"), nullable=False)
    likert_score = db.Column(db.Float, nullable=False)
    academic_score = db.Column(db.Float, nullable=False)
    composite_score = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(40), nullable=False, default="CALCULATED")
    __table_args__ = (db.UniqueConstraint("profile_id", "competency_id", name="uq_profile_competency"),)

class Career(db.Model):
    __tablename__ = "careers"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), unique=True, nullable=False)
    description = db.Column(db.Text)
    is_active = db.Column(db.Boolean, default=True, nullable=False)

class CareerCompetency(db.Model):
    __tablename__ = "career_competencies"
    career_id = db.Column(db.Integer, db.ForeignKey("careers.id"), primary_key=True)
    competency_id = db.Column(db.Integer, db.ForeignKey("competencies.id"), primary_key=True)
    target_score = db.Column(db.Float, nullable=False)
    weight = db.Column(db.Float, nullable=False)
    __table_args__ = (
        db.CheckConstraint("target_score >= 0 AND target_score <= 100", name="ck_target_range"),
        db.CheckConstraint("weight > 0 AND weight <= 1", name="ck_career_weight_range"),
    )

class RecommendationRun(db.Model):
    __tablename__ = "recommendation_runs"
    id = db.Column(db.Integer, primary_key=True)
    profile_id = db.Column(db.Integer, db.ForeignKey("competency_profiles.id"), nullable=False)
    is_latest = db.Column(db.Boolean, default=True, nullable=False)
    algorithm_version = db.Column(db.String(30), nullable=False, default="weighted-content-v1")
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

class RecommendationItem(db.Model):
    __tablename__ = "recommendation_items"
    id = db.Column(db.Integer, primary_key=True)
    run_id = db.Column(db.Integer, db.ForeignKey("recommendation_runs.id"), nullable=False)
    career_id = db.Column(db.Integer, db.ForeignKey("careers.id"), nullable=False)
    rank = db.Column(db.Integer, nullable=False)
    match_score = db.Column(db.Float, nullable=False)
    explanation_json = db.Column(db.JSON)
    __table_args__ = (
        db.UniqueConstraint("run_id", "career_id", name="uq_run_career"),
        db.UniqueConstraint("run_id", "rank", name="uq_run_rank"),
    )

class CareerSelection(db.Model):
    __tablename__ = "career_selections"
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("student_profiles.id"), nullable=False)
    run_id = db.Column(db.Integer, db.ForeignKey("recommendation_runs.id"), nullable=False)
    item_id = db.Column(db.Integer, db.ForeignKey("recommendation_items.id"), nullable=False)
    selected_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

class SkillGapResult(db.Model):
    __tablename__ = "skill_gap_results"
    id = db.Column(db.Integer, primary_key=True)
    selection_id = db.Column(db.Integer, db.ForeignKey("career_selections.id"), nullable=False)
    competency_id = db.Column(db.Integer, db.ForeignKey("competencies.id"), nullable=False)
    current_score = db.Column(db.Float, nullable=False)
    target_score = db.Column(db.Float, nullable=False)
    gap_value = db.Column(db.Float, nullable=False)
    priority_score = db.Column(db.Float, nullable=False)
    status = db.Column(db.Enum("MEETS", "NEEDS_IMPROVEMENT", name="skill_gap_status"), nullable=False)
    __table_args__ = (db.UniqueConstraint("selection_id", "competency_id", name="uq_selection_competency"),)

class LearningResource(db.Model):
    __tablename__ = "learning_resources"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    activity_type = db.Column(db.String(60), nullable=False, default="KURSUS")
    provider = db.Column(db.String(150))
    url = db.Column(db.String(500))
    is_active = db.Column(db.Boolean, default=True, nullable=False)

class ResourceCompetency(db.Model):
    __tablename__ = "resource_competencies"
    resource_id = db.Column(db.Integer, db.ForeignKey("learning_resources.id"), primary_key=True)
    competency_id = db.Column(db.Integer, db.ForeignKey("competencies.id"), primary_key=True)
