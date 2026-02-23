"""Tag API endpoints."""

from flask import Blueprint, request, jsonify
from app.extensions import db
from app.models import Tag
from app.schemas import TagCreateSchema, TagSchema
from app.errors.exceptions import NotFoundError, ConflictError

tags_bp = Blueprint("tags", __name__, url_prefix="/api/tags")

tag_schema = TagSchema()
tags_schema = TagSchema(many=True)
tag_create_schema = TagCreateSchema()


@tags_bp.route("", methods=["GET"])
def list_tags():
    """List all tags."""
    tags = Tag.query.order_by(Tag.name).all()
    return jsonify(tags_schema.dump(tags)), 200


@tags_bp.route("", methods=["POST"])
def create_tag():
    """Create a new tag."""
    data = tag_create_schema.load(request.get_json())

    # Check for duplicate name
    existing = Tag.query.filter(Tag.name == data["name"]).first()
    if existing:
        raise ConflictError(f"Tag '{data['name']}' already exists")

    tag = Tag(name=data["name"], color=data.get("color", "#6366f1"))
    db.session.add(tag)
    db.session.commit()

    return jsonify(tag_schema.dump(tag)), 201


@tags_bp.route("/<int:tag_id>", methods=["DELETE"])
def delete_tag(tag_id):
    """Delete a tag."""
    tag = db.session.get(Tag, tag_id)
    if not tag:
        raise NotFoundError("Tag", tag_id)

    db.session.delete(tag)
    db.session.commit()
    return "", 204
