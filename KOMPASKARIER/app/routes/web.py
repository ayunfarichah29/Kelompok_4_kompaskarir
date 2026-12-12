from flask import Blueprint, abort, redirect, render_template, url_for
from flask_login import current_user


bp = Blueprint("web", __name__)


def _render_for_role(role, template, active_page=None):
    if not current_user.is_authenticated:
        return redirect(url_for("web.login_page"))
    if current_user.role != role:
        abort(403)
    return render_template(template, active_page=active_page)


@bp.get("/")
def index():
    if not current_user.is_authenticated:
        return redirect(url_for("web.login_page"))
    if current_user.role == "ADMIN":
        return redirect(url_for("web.admin_dashboard"))
    return redirect(url_for("web.student_dashboard"))


@bp.get("/login")
def login_page():
    if current_user.is_authenticated:
        return redirect(url_for("web.index"))
    return render_template("auth/login.html")

@bp.get("/register")
def register_page():
    if current_user.is_authenticated:
        return redirect(url_for("web.index"))
    return render_template("auth/register.html")

@bp.get("/student/dashboard")
def student_dashboard():
    return _render_for_role("STUDENT", "student/dashboard.html", "dashboard")


@bp.get("/student/academic")
def student_academic():
    return _render_for_role("STUDENT", "student/academic.html", "academic")


@bp.get("/student/assessment")
def student_assessment():
    return _render_for_role("STUDENT", "student/assessment.html", "assessment")


@bp.get("/student/recommendations")
def student_recommendations():
    return _render_for_role("STUDENT", "student/recommendations.html", "recommendations")


@bp.get("/student/skill-gap")
def student_skill_gap():
    return _render_for_role("STUDENT", "student/skill_gap.html", "skill_gap")


@bp.get("/admin/dashboard")
def admin_dashboard():
    return _render_for_role("ADMIN", "admin/dashboard.html", "dashboard")
