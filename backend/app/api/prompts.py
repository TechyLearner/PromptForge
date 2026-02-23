"""Prompt API endpoints.

Handles CRUD operations, version history, variable extraction, and template rendering.
All business logic is delegated to the prompt_service.
"""

from flask import Blueprint, request, jsonify
from app.services import prompt_service
from app.services.template_engine import extract_variables, render_template
from app.schemas import (
    PromptSchema,
    PromptDetailSchema,
    PromptCreateSchema,
    PromptUpdateSchema,
    PromptRenderSchema,
    PromptVersionSchema,
)

prompts_bp = Blueprint("prompts", __name__, url_prefix="/api/prompts")

prompt_schema = PromptSchema()
prompt_detail_schema = PromptDetailSchema()
prompts_schema = PromptSchema(many=True)
prompt_create_schema = PromptCreateSchema()
prompt_update_schema = PromptUpdateSchema()
prompt_render_schema = PromptRenderSchema()
version_schema = PromptVersionSchema(many=True)


def _enrich_prompt(prompt_data: dict, prompt) -> dict:
    """Add computed fields (variables) to prompt data."""
    prompt_data["variables"] = extract_variables(prompt.template)
    return prompt_data


@prompts_bp.route("", methods=["GET"])
def list_prompts():
    """List all prompts with optional filters.

    Query params:
        collection_id: Filter by collection
        search: Search in title/description
        tag_id: Filter by tag
    """
    collection_id = request.args.get("collection_id", type=int)
    search = request.args.get("search", type=str)
    tag_id = request.args.get("tag_id", type=int)

    prompts = prompt_service.get_all_prompts(
        collection_id=collection_id,
        search=search,
        tag_id=tag_id,
    )

    result = []
    for p in prompts:
        data = prompt_schema.dump(p)
        result.append(_enrich_prompt(data, p))

    return jsonify(result), 200


@prompts_bp.route("", methods=["POST"])
def create_prompt():
    """Create a new prompt with its initial version."""
    data = prompt_create_schema.load(request.get_json())
    prompt = prompt_service.create_prompt(data)

    result = prompt_detail_schema.dump(prompt)
    result = _enrich_prompt(result, prompt)
    return jsonify(result), 201


@prompts_bp.route("/<int:prompt_id>", methods=["GET"])
def get_prompt(prompt_id):
    """Get a single prompt with its version history."""
    prompt = prompt_service.get_prompt_by_id(prompt_id)

    result = prompt_detail_schema.dump(prompt)
    result = _enrich_prompt(result, prompt)
    return jsonify(result), 200


@prompts_bp.route("/<int:prompt_id>", methods=["PUT"])
def update_prompt(prompt_id):
    """Update a prompt. Template changes create a new version."""
    data = prompt_update_schema.load(request.get_json())
    prompt = prompt_service.update_prompt(prompt_id, data)

    result = prompt_detail_schema.dump(prompt)
    result = _enrich_prompt(result, prompt)
    return jsonify(result), 200


@prompts_bp.route("/<int:prompt_id>", methods=["DELETE"])
def delete_prompt(prompt_id):
    """Delete a prompt and all its versions."""
    prompt_service.delete_prompt(prompt_id)
    return "", 204


@prompts_bp.route("/<int:prompt_id>/versions", methods=["GET"])
def get_prompt_versions(prompt_id):
    """Get version history for a prompt."""
    versions = prompt_service.get_prompt_versions(prompt_id)
    return jsonify(version_schema.dump(versions)), 200


@prompts_bp.route("/<int:prompt_id>/render", methods=["POST"])
def render_prompt(prompt_id):
    """Render a prompt template with provided variable values.

    Request body: { "variables": { "name": "value", ... } }
    Response: { "rendered": "The rendered template string" }
    """
    data = prompt_render_schema.load(request.get_json())
    prompt = prompt_service.get_prompt_by_id(prompt_id)
    rendered = render_template(prompt.template, data["variables"])

    return jsonify({
        "rendered": rendered,
        "template": prompt.template,
        "variables_used": data["variables"],
    }), 200


@prompts_bp.route("/stats", methods=["GET"])
def get_stats():
    """Get aggregate statistics for the dashboard."""
    from app.models import Prompt, PromptVersion, Collection, Tag

    total_prompts = Prompt.query.count()
    total_versions = PromptVersion.query.count()
    total_collections = Collection.query.count()
    total_tags = Tag.query.count()
    favorites = Prompt.query.filter(Prompt.is_favorite.is_(True)).count()

    # Recent prompts
    recent = Prompt.query.order_by(Prompt.updated_at.desc()).limit(5).all()
    recent_data = []
    for p in recent:
        d = prompt_schema.dump(p)
        d = _enrich_prompt(d, p)
        recent_data.append(d)

    return jsonify({
        "total_prompts": total_prompts,
        "total_versions": total_versions,
        "total_collections": total_collections,
        "total_tags": total_tags,
        "favorites": favorites,
        "recent_prompts": recent_data,
    }), 200
