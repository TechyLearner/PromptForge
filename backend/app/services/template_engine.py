"""Template engine — parses prompt templates and extracts/renders variables.

Template syntax: {{variable_name}}
Variable names must be alphanumeric with underscores (e.g., {{topic}}, {{user_name}}).
"""

import re
from app.errors.exceptions import ValidationError

# Matches {{variable_name}} — captures the variable name
VARIABLE_PATTERN = re.compile(r"\{\{\s*([a-zA-Z_][a-zA-Z0-9_]*)\s*\}\}")


def extract_variables(template: str) -> list[str]:
    """Extract unique variable names from a template string.

    Args:
        template: The template string containing {{variable}} placeholders.

    Returns:
        Sorted list of unique variable names found in the template.

    Example:
        >>> extract_variables("Hello {{name}}, welcome to {{place}}!")
        ['name', 'place']
    """
    if not template:
        return []
    matches = VARIABLE_PATTERN.findall(template)
    # Deduplicate while preserving discovery order, then sort for consistency
    seen = set()
    unique = []
    for var in matches:
        if var not in seen:
            seen.add(var)
            unique.append(var)
    return sorted(unique)


def render_template(template: str, variables: dict[str, str]) -> str:
    """Render a template by replacing {{variable}} placeholders with values.

    Args:
        template: The template string with placeholders.
        variables: Dictionary mapping variable names to their values.

    Returns:
        The rendered string with all placeholders replaced.

    Raises:
        ValidationError: If required variables are missing from the input.

    Example:
        >>> render_template("Hello {{name}}!", {"name": "Alice"})
        'Hello Alice!'
    """
    required_vars = set(extract_variables(template))
    provided_vars = set(variables.keys())
    missing = required_vars - provided_vars

    if missing:
        raise ValidationError(
            message="Missing required variables",
            errors={"missing_variables": sorted(missing)},
        )

    def replacer(match):
        var_name = match.group(1).strip()
        return variables.get(var_name, match.group(0))

    return VARIABLE_PATTERN.sub(replacer, template)


def validate_template(template: str) -> bool:
    """Validate that a template has well-formed variable placeholders.

    Checks for common syntax errors like unclosed braces.

    Args:
        template: The template string to validate.

    Returns:
        True if the template is valid.

    Raises:
        ValidationError: If the template contains malformed placeholders.
    """
    # Check for unclosed {{ without }}
    open_count = template.count("{{")
    close_count = template.count("}}")

    if open_count != close_count:
        raise ValidationError(
            message="Template has mismatched braces",
            errors={"template": f"Found {open_count} opening '{{{{' and {close_count} closing '}}}}' braces"},
        )

    return True
