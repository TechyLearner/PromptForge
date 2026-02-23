"""Global error handlers.

Registers handlers that convert exceptions into structured JSON
responses. All errors follow a consistent format:
{
    "error": "ErrorType",
    "message": "Human-readable description",
    "errors": { ... }  // optional field-level details
}
"""

import logging
from flask import jsonify
from marshmallow import ValidationError as MarshmallowValidationError
from .exceptions import AppError, ValidationError, NotFoundError

logger = logging.getLogger(__name__)


def register_error_handlers(app):
    """Register error handlers on the Flask app."""

    @app.errorhandler(AppError)
    def handle_app_error(error):
        """Handle all custom application errors."""
        response = {
            "error": type(error).__name__,
            "message": error.message,
        }
        if isinstance(error, ValidationError) and error.errors:
            response["errors"] = error.errors

        logger.warning(
            "Application error: %s (status=%d)",
            error.message,
            error.status_code,
        )
        return jsonify(response), error.status_code

    @app.errorhandler(MarshmallowValidationError)
    def handle_marshmallow_validation(error):
        """Handle Marshmallow schema validation errors."""
        logger.warning("Validation error: %s", error.messages)
        return jsonify({
            "error": "ValidationError",
            "message": "Input validation failed",
            "errors": error.messages,
        }), 400

    @app.errorhandler(404)
    def handle_not_found(error):
        """Handle generic 404 errors."""
        return jsonify({
            "error": "NotFound",
            "message": "The requested resource was not found",
        }), 404

    @app.errorhandler(405)
    def handle_method_not_allowed(error):
        """Handle method not allowed."""
        return jsonify({
            "error": "MethodNotAllowed",
            "message": "The HTTP method is not allowed for this endpoint",
        }), 405

    @app.errorhandler(500)
    def handle_internal_error(error):
        """Handle unexpected internal errors."""
        logger.error("Internal server error: %s", str(error), exc_info=True)
        return jsonify({
            "error": "InternalServerError",
            "message": "An unexpected error occurred",
        }), 500
