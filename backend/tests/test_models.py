"""Tests for database models — creation, relationships, constraints."""

from app.models import Prompt, PromptVersion, Collection, Tag


class TestTagModel:
    def test_create_tag(self, db):
        tag = Tag(name="test", color="#ff0000")
        db.session.add(tag)
        db.session.commit()
        assert tag.id is not None
        assert tag.name == "test"
        assert tag.color == "#ff0000"

    def test_tag_default_color(self, db):
        tag = Tag(name="default-color")
        db.session.add(tag)
        db.session.commit()
        assert tag.color == "#6366f1"

    def test_tag_name_unique(self, db):
        import sqlalchemy
        tag1 = Tag(name="unique")
        tag2 = Tag(name="unique")
        db.session.add(tag1)
        db.session.commit()
        db.session.add(tag2)
        try:
            db.session.commit()
            assert False, "Should have raised IntegrityError"
        except sqlalchemy.exc.IntegrityError:
            db.session.rollback()


class TestCollectionModel:
    def test_create_collection(self, db):
        col = Collection(name="My Collection", description="Desc")
        db.session.add(col)
        db.session.commit()
        assert col.id is not None
        assert col.created_at is not None

    def test_collection_prompt_count(self, db, sample_collection, sample_prompt):
        assert sample_collection.prompt_count == 1


class TestPromptModel:
    def test_create_prompt(self, db, sample_prompt):
        assert sample_prompt.id is not None
        assert sample_prompt.current_version == 1
        assert sample_prompt.title == "Test Prompt"

    def test_prompt_tag_relationship(self, db, sample_prompt):
        assert len(sample_prompt.tags) == 1
        assert sample_prompt.tags[0].name == "test-tag"

    def test_prompt_collection_relationship(self, db, sample_prompt, sample_collection):
        assert sample_prompt.collection_id == sample_collection.id
        assert sample_prompt.collection.name == "Test Collection"


class TestPromptVersionModel:
    def test_version_created_with_prompt(self, db, sample_prompt):
        versions = PromptVersion.query.filter_by(prompt_id=sample_prompt.id).all()
        assert len(versions) == 1
        assert versions[0].version_number == 1
        assert versions[0].template == sample_prompt.template

    def test_version_is_linked_to_prompt(self, db, sample_prompt):
        version = PromptVersion.query.filter_by(prompt_id=sample_prompt.id).first()
        assert version.prompt.id == sample_prompt.id
