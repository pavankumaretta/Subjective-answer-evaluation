"""Application factory for the Subjective Answer Evaluation System."""

from __future__ import annotations

from typing import TYPE_CHECKING

from app.core.config import Settings
from app.core.logging import configure_logging

if TYPE_CHECKING:
    from flask import Flask


def create_app(settings: Settings | None = None) -> "Flask":
    """Create and configure the Flask application."""
    from flask import Flask
    from app.api.routes import api_bp

    app = Flask(__name__, template_folder="templates", static_folder="static")
    app_settings = settings or Settings.from_env()
    app.config["SETTINGS"] = app_settings

    configure_logging(app_settings.log_level)
    app.register_blueprint(api_bp)

    return app
