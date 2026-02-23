"""Application factory — creates and configures the Flask application.

Uses the factory pattern for:
1. Clean testing (each test gets a fresh app instance)
2. Multiple configurations (dev, test, production)
3. Avoidance of circular imports
"""

import logging
import os

from flask import Flask
from config import config_by_name
from app.extensions import db, migrate, cors
from app.errors.handlers import register_error_handlers

logger = logging.getLogger(__name__)


def create_app(config_name: str | None = None) -> Flask:
    """Create and configure the Flask application.

    Args:
        config_name: One of 'development', 'testing', 'production'.
                     Defaults to FLASK_ENV or 'development'.

    Returns:
        Configured Flask application.
    """
    if config_name is None:
        config_name = os.getenv("FLASK_ENV", "development")

    flask_app = Flask(__name__)
    flask_app.config.from_object(config_by_name[config_name])

    # Configure logging
    _setup_logging(flask_app)

    # Initialize extensions
    db.init_app(flask_app)
    migrate.init_app(flask_app, db)
    cors.init_app(flask_app, resources={r"/api/*": {"origins": "*"}})

    # Register error handlers
    register_error_handlers(flask_app)

    # Register blueprints
    _register_blueprints(flask_app)

    # Ensure models are imported for migrations
    with flask_app.app_context():
        from app import models  # noqa: F401

    logger.info("PromptForge app created with config: %s", config_name)
    return flask_app


def _register_blueprints(flask_app: Flask) -> None:
    """Register all API blueprints."""
    from app.api import health_bp, prompts_bp, collections_bp, tags_bp

    flask_app.register_blueprint(health_bp)
    flask_app.register_blueprint(prompts_bp)
    flask_app.register_blueprint(collections_bp)
    flask_app.register_blueprint(tags_bp)


def _setup_logging(flask_app: Flask) -> None:
    """Configure structured logging."""
    log_level = flask_app.config.get("LOG_LEVEL", "INFO")
    logging.basicConfig(
        level=getattr(logging, log_level),
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
