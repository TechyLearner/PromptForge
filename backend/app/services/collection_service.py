"""Collection service — business logic for collection CRUD."""

import logging
from app.extensions import db
from app.models import Collection
from app.errors.exceptions import NotFoundError

logger = logging.getLogger(__name__)


def get_all_collections():
    """Retrieve all collections, ordered by name."""
    return Collection.query.order_by(Collection.name).all()


def get_collection_by_id(collection_id: int) -> Collection:
    """Get a single collection by ID.

    Raises:
        NotFoundError: If no collection with the given ID exists.
    """
    collection = db.session.get(Collection, collection_id)
    if not collection:
        raise NotFoundError("Collection", collection_id)
    return collection


def create_collection(data: dict) -> Collection:
    """Create a new collection.

    Args:
        data: Validated collection data.

    Returns:
        The created Collection.
    """
    collection = Collection(
        name=data["name"],
        description=data.get("description", ""),
    )
    db.session.add(collection)
    db.session.commit()
    logger.info("Created collection '%s' (id=%d)", collection.name, collection.id)
    return collection


def update_collection(collection_id: int, data: dict) -> Collection:
    """Update an existing collection.

    Raises:
        NotFoundError: If the collection doesn't exist.
    """
    collection = get_collection_by_id(collection_id)

    if "name" in data:
        collection.name = data["name"]
    if "description" in data:
        collection.description = data["description"]

    db.session.commit()
    logger.info("Updated collection '%s' (id=%d)", collection.name, collection.id)
    return collection


def delete_collection(collection_id: int) -> None:
    """Delete a collection. Prompts in this collection will have collection_id set to NULL.

    Raises:
        NotFoundError: If the collection doesn't exist.
    """
    collection = get_collection_by_id(collection_id)
    db.session.delete(collection)
    db.session.commit()
    logger.info("Deleted collection '%s' (id=%d)", collection.name, collection_id)
