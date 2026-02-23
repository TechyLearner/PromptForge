"""Prompt service — business logic for prompt CRUD and versioning.

Encapsulates all prompt-related domain rules:
- Auto-creates a PromptVersion on every template change
- Extracts and returns variables from templates
- Handles tag association
"""

import logging
from app.extensions import db
from app.models import Prompt, PromptVersion, Tag
from app.errors.exceptions import NotFoundError, ValidationError
from app.services.template_engine import extract_variables, validate_template

logger = logging.getLogger(__name__)


def get_all_prompts(collection_id: int | None = None, search: str | None = None, tag_id: int | None = None):
    """Retrieve prompts with optional filters.

    Args:
        collection_id: Filter by collection.
        search: Search in title and description.
        tag_id: Filter by tag.

    Returns:
        List of Prompt objects.
    """
    query = Prompt.query

    if collection_id is not None:
        query = query.filter(Prompt.collection_id == collection_id)

    if search:
        search_term = f"%{search}%"
        query = query.filter(
            db.or_(
                Prompt.title.ilike(search_term),
                Prompt.description.ilike(search_term),
            )
        )

    if tag_id is not None:
        query = query.filter(Prompt.tags.any(Tag.id == tag_id))

    return query.order_by(Prompt.updated_at.desc()).all()


def get_prompt_by_id(prompt_id: int) -> Prompt:
    """Get a single prompt by ID.

    Raises:
        NotFoundError: If no prompt with the given ID exists.
    """
    prompt = db.session.get(Prompt, prompt_id)
    if not prompt:
        raise NotFoundError("Prompt", prompt_id)
    return prompt


def create_prompt(data: dict) -> Prompt:
    """Create a new prompt with its initial version.

    Args:
        data: Validated prompt data (title, template, etc.).

    Returns:
        The created Prompt with version 1.
    """
    validate_template(data["template"])

    # Resolve tags or auto-classify
    tag_ids = data.pop("tag_ids", [])
    if tag_ids:
        tags = _resolve_tags(tag_ids)
    else:
        tags = _auto_classify(data.get("title", ""), data.get("description", ""), data["template"])

    prompt = Prompt(
        title=data["title"],
        description=data.get("description", ""),
        template=data["template"],
        collection_id=data.get("collection_id"),
        is_favorite=data.get("is_favorite", False),
        current_version=1,
        tags=tags,
    )
    db.session.add(prompt)
    db.session.flush()  # Get the prompt ID

    # Create initial version
    version = PromptVersion(
        prompt_id=prompt.id,
        version_number=1,
        template=prompt.template,
        change_note="Initial version",
    )
    db.session.add(version)
    db.session.commit()

    logger.info("Created prompt '%s' (id=%d) with tags: %s", 
                prompt.title, prompt.id, [t.name for t in tags])
    return prompt


def update_prompt(prompt_id: int, data: dict) -> Prompt:
    """Update an existing prompt. Creates a new version if the template changes.

    Args:
        prompt_id: The ID of the prompt to update.
        data: Validated update data.

    Returns:
        The updated Prompt.

    Raises:
        NotFoundError: If the prompt doesn't exist.
    """
    prompt = get_prompt_by_id(prompt_id)
    template_changed = False

    # Update simple fields
    if "title" in data:
        prompt.title = data["title"]
    if "description" in data:
        prompt.description = data["description"]
    if "collection_id" in data:
        prompt.collection_id = data["collection_id"]
    if "is_favorite" in data:
        prompt.is_favorite = data["is_favorite"]

    # Handle tag updates
    if "tag_ids" in data:
        prompt.tags = _resolve_tags(data["tag_ids"])
    elif "template" in data or "title" in data:
        # Re-classify if template or title changed and no tags provided
        prompt.tags = _auto_classify(prompt.title, prompt.description, prompt.template)

    # Handle template change — creates a new version
    if "template" in data and data["template"] != prompt.template:
        validate_template(data["template"])
        template_changed = True
        prompt.template = data["template"]
        prompt.current_version += 1

        version = PromptVersion(
            prompt_id=prompt.id,
            version_number=prompt.current_version,
            template=prompt.template,
            change_note=data.get("change_note", ""),
        )
        db.session.add(version)

    db.session.commit()

    if template_changed:
        logger.info(
            "Updated prompt '%s' (id=%d) → version %d",
            prompt.title, prompt.id, prompt.current_version,
        )
    else:
        logger.info("Updated prompt '%s' (id=%d) metadata", prompt.title, prompt.id)

    return prompt


def delete_prompt(prompt_id: int) -> None:
    """Delete a prompt and all its versions.

    Raises:
        NotFoundError: If the prompt doesn't exist.
    """
    prompt = get_prompt_by_id(prompt_id)
    db.session.delete(prompt)
    db.session.commit()
    logger.info("Deleted prompt '%s' (id=%d)", prompt.title, prompt_id)


def get_prompt_versions(prompt_id: int):
    """Get all versions of a prompt, newest first.

    Raises:
        NotFoundError: If the prompt doesn't exist.
    """
    prompt = get_prompt_by_id(prompt_id)
    return prompt.versions.order_by(PromptVersion.version_number.desc()).all()


def get_prompt_variables(prompt: Prompt) -> list[str]:
    """Extract variables from a prompt's current template."""
    return extract_variables(prompt.template)


def _resolve_tags(tag_ids: list[int]) -> list[Tag]:
    """Look up Tag objects by IDs, raising if any don't exist."""
    if not tag_ids:
        return []

    tags = Tag.query.filter(Tag.id.in_(tag_ids)).all()
    found_ids = {t.id for t in tags}
    missing = set(tag_ids) - found_ids

    if missing:
        raise ValidationError(
            message="Some tags do not exist",
            errors={"tag_ids": [f"Tag {tid} not found" for tid in sorted(missing)]},
        )
    return tags


def _auto_classify(title: str, description: str, template: str) -> list[Tag]:
    """Simple heuristic-based automatic tag classification.
    
    In a production app, this could be an LLM call or a trained classifier.
    For this demo, we use keyword matching.
    """
    content = f"{title} {description} {template}".lower()
    
    # Keyword map: Tag name -> set of keywords
    keyword_map = {
        "marketing": {"marketing", "blog", "social", "ad", "copy", "sale"},
        "engineering": {"code", "debug", "refactor", "api", "architecture", "software"},
        "creative": {"story", "poem", "art", "creative", "fiction", "novel"},
        "email": {"email", "outreach", "follow-up", "subject", "recipient"},
        "code-gen": {"python", "javascript", "react", "html", "css", "function", "write code"},
    }
    
    auto_tags = []
    for tag_name, keywords in keyword_map.items():
        if any(kw in content for kw in keywords):
            tag = Tag.query.filter_by(name=tag_name).first()
            if tag:
                auto_tags.append(tag)
    
    return auto_tags
