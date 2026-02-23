"""Pytest fixtures for backend tests.

Provides a clean app instance and test client for each test function.
Uses in-memory SQLite for speed and isolation.
"""

import pytest
from app import create_app
from app.extensions import db as _db


@pytest.fixture(scope="function")
def app():
    """Create an application instance for testing."""
    app = create_app("testing")

    with app.app_context():
        _db.create_all()
        yield app
        _db.session.rollback()
        _db.drop_all()


@pytest.fixture(scope="function")
def db(app):
    """Provide the database session."""
    with app.app_context():
        yield _db


@pytest.fixture(scope="function")
def client(app):
    """Provide a Flask test client."""
    return app.test_client()


@pytest.fixture
def sample_tag(db):
    """Create a sample tag."""
    from app.models import Tag
    tag = Tag(name="test-tag", color="#ef4444")
    db.session.add(tag)
    db.session.commit()
    return tag


@pytest.fixture
def sample_collection(db):
    """Create a sample collection."""
    from app.models import Collection
    collection = Collection(name="Test Collection", description="A test collection")
    db.session.add(collection)
    db.session.commit()
    return collection


@pytest.fixture
def sample_prompt(db, sample_collection, sample_tag):
    """Create a sample prompt with a version, collection, and tag."""
    from app.models import Prompt, PromptVersion
    prompt = Prompt(
        title="Test Prompt",
        description="A test prompt",
        template="Hello {{name}}, welcome to {{place}}!",
        collection_id=sample_collection.id,
        tags=[sample_tag],
        current_version=1,
    )
    db.session.add(prompt)
    db.session.flush()

    version = PromptVersion(
        prompt_id=prompt.id,
        version_number=1,
        template=prompt.template,
        change_note="Initial version",
    )
    db.session.add(version)
    db.session.commit()
    return prompt
