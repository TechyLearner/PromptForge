"""Tests for the template engine — variable extraction, rendering, and validation."""

import pytest
from app.services.template_engine import extract_variables, render_template, validate_template
from app.errors.exceptions import ValidationError


class TestExtractVariables:
    """Tests for extract_variables function."""

    def test_extracts_simple_variables(self):
        result = extract_variables("Hello {{name}}, welcome to {{place}}!")
        assert result == ["name", "place"]

    def test_extracts_no_variables_from_plain_text(self):
        result = extract_variables("Hello world!")
        assert result == []

    def test_handles_empty_string(self):
        result = extract_variables("")
        assert result == []

    def test_deduplicates_variables(self):
        result = extract_variables("{{name}} and {{name}} again")
        assert result == ["name"]

    def test_handles_variables_with_spaces_inside_braces(self):
        result = extract_variables("Hello {{ name }}, welcome to {{ place }}!")
        assert result == ["name", "place"]

    def test_handles_underscored_variables(self):
        result = extract_variables("Dear {{first_name}} {{last_name}}")
        assert result == ["first_name", "last_name"]

    def test_returns_sorted_list(self):
        result = extract_variables("{{zebra}} and {{alpha}}")
        assert result == ["alpha", "zebra"]


class TestRenderTemplate:
    """Tests for render_template function."""

    def test_renders_simple_template(self):
        result = render_template("Hello {{name}}!", {"name": "Alice"})
        assert result == "Hello Alice!"

    def test_renders_multiple_variables(self):
        result = render_template(
            "{{greeting}} {{name}}, welcome to {{place}}!",
            {"greeting": "Hi", "name": "Bob", "place": "PromptForge"},
        )
        assert result == "Hi Bob, welcome to PromptForge!"

    def test_renders_duplicate_variables(self):
        result = render_template("{{x}} + {{x}} = 2{{x}}", {"x": "5"})
        assert result == "5 + 5 = 25"

    def test_raises_on_missing_variables(self):
        with pytest.raises(ValidationError) as exc_info:
            render_template("Hello {{name}} from {{place}}", {"name": "Alice"})
        assert "Missing required variables" in str(exc_info.value)
        assert "place" in exc_info.value.errors["missing_variables"]

    def test_renders_template_without_variables(self):
        result = render_template("Plain text, no variables.", {})
        assert result == "Plain text, no variables."


class TestValidateTemplate:
    """Tests for validate_template function."""

    def test_validates_correct_template(self):
        assert validate_template("Hello {{name}}!") is True

    def test_validates_plain_text(self):
        assert validate_template("No variables here!") is True

    def test_raises_on_mismatched_braces(self):
        with pytest.raises(ValidationError) as exc_info:
            validate_template("Hello {{name, missing close")
        assert "mismatched braces" in str(exc_info.value).lower()
