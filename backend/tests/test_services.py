"""Tests for prompt service — business logic and versioning."""

import pytest
from app.services import prompt_service
from app.services.template_engine import extract_variables
from app.errors.exceptions import NotFoundError, ValidationError


class TestGetAllPrompts:
    def test_returns_all_prompts(self, db, sample_prompt):
        results = prompt_service.get_all_prompts()
        assert len(results) == 1

    def test_filters_by_collection(self, db, sample_prompt, sample_collection):
        results = prompt_service.get_all_prompts(collection_id=sample_collection.id)
        assert len(results) == 1

        results = prompt_service.get_all_prompts(collection_id=9999)
        assert len(results) == 0

    def test_search_by_title(self, db, sample_prompt):
        results = prompt_service.get_all_prompts(search="Test")
        assert len(results) == 1

        results = prompt_service.get_all_prompts(search="nonexistent")
        assert len(results) == 0


class TestCreatePrompt:
    def test_creates_prompt_with_version(self, db, sample_tag):
        data = {
            "title": "New Prompt",
            "description": "A new one",
            "template": "Hello {{world}}",
            "tag_ids": [sample_tag.id],
        }
        prompt = prompt_service.create_prompt(data)
        assert prompt.id is not None
        assert prompt.current_version == 1
        assert prompt.versions.count() == 1

    def test_rejects_invalid_tag_ids(self, db):
        data = {
            "title": "Bad Tags",
            "template": "Hello",
            "tag_ids": [9999],
        }
        with pytest.raises(ValidationError):
            prompt_service.create_prompt(data)


class TestUpdatePrompt:
    def test_updates_metadata_without_new_version(self, db, sample_prompt):
        prompt = prompt_service.update_prompt(sample_prompt.id, {"title": "Updated Title"})
        assert prompt.title == "Updated Title"
        assert prompt.current_version == 1  # No version bump for metadata

    def test_creates_new_version_on_template_change(self, db, sample_prompt):
        new_template = "Updated: {{name}} at {{place}} on {{date}}"
        prompt = prompt_service.update_prompt(
            sample_prompt.id,
            {"template": new_template, "change_note": "Added date variable"},
        )
        assert prompt.current_version == 2
        assert prompt.template == new_template
        assert prompt.versions.count() == 2

    def test_no_version_bump_for_same_template(self, db, sample_prompt):
        prompt = prompt_service.update_prompt(
            sample_prompt.id,
            {"template": sample_prompt.template},  # Same template
        )
        assert prompt.current_version == 1

    def test_raises_not_found(self, db):
        with pytest.raises(NotFoundError):
            prompt_service.update_prompt(9999, {"title": "X"})


class TestDeletePrompt:
    def test_deletes_prompt(self, db, sample_prompt):
        prompt_id = sample_prompt.id
        prompt_service.delete_prompt(prompt_id)

        with pytest.raises(NotFoundError):
            prompt_service.get_prompt_by_id(prompt_id)

    def test_raises_not_found(self, db):
        with pytest.raises(NotFoundError):
            prompt_service.delete_prompt(9999)


class TestGetPromptVersions:
    def test_returns_versions(self, db, sample_prompt):
        versions = prompt_service.get_prompt_versions(sample_prompt.id)
        assert len(versions) == 1

    def test_raises_not_found(self, db):
        with pytest.raises(NotFoundError):
            prompt_service.get_prompt_versions(9999)
