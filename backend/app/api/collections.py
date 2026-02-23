"""Collection API endpoints."""

from flask import Blueprint, request, jsonify
from app.services import collection_service
from app.schemas import CollectionSchema, CollectionCreateSchema

collections_bp = Blueprint("collections", __name__, url_prefix="/api/collections")

collection_schema = CollectionSchema()
collections_schema = CollectionSchema(many=True)
collection_create_schema = CollectionCreateSchema()


@collections_bp.route("", methods=["GET"])
def list_collections():
    """List all collections."""
    collections = collection_service.get_all_collections()
    return jsonify(collections_schema.dump(collections)), 200


@collections_bp.route("", methods=["POST"])
def create_collection():
    """Create a new collection."""
    data = collection_create_schema.load(request.get_json())
    collection = collection_service.create_collection(data)
    return jsonify(collection_schema.dump(collection)), 201


@collections_bp.route("/<int:collection_id>", methods=["GET"])
def get_collection(collection_id):
    """Get a single collection."""
    collection = collection_service.get_collection_by_id(collection_id)
    return jsonify(collection_schema.dump(collection)), 200


@collections_bp.route("/<int:collection_id>", methods=["PUT"])
def update_collection(collection_id):
    """Update a collection."""
    data = collection_create_schema.load(request.get_json())
    collection = collection_service.update_collection(collection_id, data)
    return jsonify(collection_schema.dump(collection)), 200


@collections_bp.route("/<int:collection_id>", methods=["DELETE"])
def delete_collection(collection_id):
    """Delete a collection."""
    collection_service.delete_collection(collection_id)
    return "", 204
