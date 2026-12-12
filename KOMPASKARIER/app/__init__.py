import click
from flask import Flask, jsonify, render_template, request
from flask_wtf.csrf import generate_csrf
from .extensions import db, migrate, login_manager, csrf
from .models import User
from .routes.auth import bp as auth_bp
from .routes.student import bp as student_bp
from .routes.admin import bp as admin_bp
from .routes.web import bp as web_bp
from config import Config

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    csrf.init_app(app)
    login_manager.login_view = None

    if app.config.get("AUTO_INIT_DB", False):
        with app.app_context():
            db.create_all()
            from database.seed import seed_all
            seed_all(include_demo_users=True)

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    # JSON API uses CSRF protection for cookie-authenticated mutations.
    # For local Postman smoke tests only, set WTF_CSRF_ENABLED=False in a test config.
    app.register_blueprint(auth_bp)
    app.register_blueprint(student_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(web_bp)

    @app.cli.command("init-db")
    def init_db_command():
        """Create all database tables from SQLAlchemy models."""
        db.create_all()
        click.echo("Semua tabel database KOMPASKARIER berhasil dibuat.")

    @app.cli.command("seed-db")
    @click.option("--without-demo-users", is_flag=True, help="Lewati pembuatan akun uji admin/student.")
    def seed_db_command(without_demo_users):
        """Seed master data kompetensi, mata kuliah, asesmen, karier, dan sumber belajar."""
        from database.seed import seed_all
        summary = seed_all(include_demo_users=not without_demo_users)
        click.echo(f"Data master berhasil di-seed: {summary}")

    @app.get("/api/csrf")
    def csrf_token():
        return jsonify({"csrf_token": generate_csrf()})

    @app.get("/health")
    def health():
        try:
            db.session.execute(db.text("SELECT 1"))
            return jsonify({"status": "ok", "database": "connected"})
        except Exception:
            return jsonify({"status": "error", "database": "not_connected"}), 503

    @app.errorhandler(404)
    def not_found(_error):
        if not request.path.startswith("/api/"):
            return render_template("errors/404.html"), 404
        return jsonify({"error": "Endpoint tidak ditemukan."}), 404

    @app.errorhandler(403)
    def forbidden(_):
        return render_template("errors/403.html"), 403

    return app
