import os
from pathlib import Path

from flask import Flask, render_template

from app.config import DevConfig, config_map
from app.extensions import db, migrate, login_manager, csrf, limiter
from app.cli import create_admin, seed_database


def create_app(config_name: str | None = None) -> Flask:
    """Application factory."""
    app = Flask(
        __name__,
        template_folder=str(Path(__file__).resolve().parent / "templates"),
        static_folder=str(Path(__file__).resolve().parent / "static"),
    )

    env_config = os.getenv("FLASK_ENV", config_name or "development")
    app.config.from_object(config_map.get(env_config, DevConfig))

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    csrf.init_app(app)
    limiter.init_app(app)

    from app.models.admin import AdminUser
    login_manager.user_loader(lambda user_id: db.session.get(AdminUser, int(user_id)))

    # Register blueprints
    from app.routes.public import public_bp
    from app.routes.admin import admin_bp
    app.register_blueprint(public_bp)
    app.register_blueprint(admin_bp, url_prefix="/admin")

    # Register CLI commands
    app.cli.add_command(create_admin)
    app.cli.add_command(seed_database)

    # Error handlers
    @app.errorhandler(404)
    def not_found(e):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def internal_error(e):
        return render_template("errors/500.html"), 500

    # Security headers
    @app.after_request
    def set_security_headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        is_prod = os.getenv("FLASK_ENV") == "production"
        if is_prod:
            response.headers["Strict-Transport-Security"] = "max-age=63072000; includeSubDomains"
        csp = [
            "default-src 'self'",
            "script-src 'self' https://cdn.jsdelivr.net https://unpkg.com 'unsafe-inline'",
            "style-src 'self' https://fonts.googleapis.com https://cdn.jsdelivr.net https://unpkg.com 'unsafe-inline'",
            "font-src 'self' https://fonts.gstatic.com https://cdn.jsdelivr.net https://unpkg.com",
            "img-src 'self' data: blob:",
        ]
        response.headers["Content-Security-Policy"] = "; ".join(csp)
        return response

    @app.context_processor
    def _static_helpers():
        """static_exists(path): True if a file exists under app/static (used for portrait/thumb fallbacks)."""
        import os

        def static_exists(path):
            if not path:
                return False
            full = os.path.normpath(os.path.join(app.static_folder, path))
            return full.startswith(os.path.normpath(app.static_folder)) and os.path.isfile(full)

        return {"static_exists": static_exists}

    return app
