"""Health check endpoint — observability."""

from flask import Blueprint, jsonify
from app.extensions import db

health_bp = Blueprint("health", __name__)


@health_bp.route("/health", methods=["GET"])
def health_check():
    """Return application health status.

    Checks database connectivity and returns a structured response.
    Used by monitoring tools and load balancers.
    """
    status = {"status": "healthy", "checks": {}}

    # Database connectivity check
    try:
        db.session.execute(db.text("SELECT 1"))
        status["checks"]["database"] = "connected"
    except Exception as e:
        status["status"] = "unhealthy"
        status["checks"]["database"] = f"error: {str(e)}"
        return jsonify(status), 503

    return jsonify(status), 200
