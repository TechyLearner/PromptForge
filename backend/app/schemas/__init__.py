"""Marshmallow schemas for request validation and response serialization.

Each schema enforces field constraints (required, max length, allowed values)
and provides clean serialization for API responses.
"""

from marshmallow import Schema, fields, validate, post_load


# --- Tag Schemas ---

class TagSchema(Schema):
    """Schema for Tag serialization."""
    id = fields.Int(dump_only=True)
    name = fields.Str(required=True, validate=validate.Length(min=1, max=50))
    color = fields.Str(validate=validate.Regexp(r"^#[0-9a-fA-F]{6}$", error="Must be a valid hex color (e.g., #6366f1)"))


class TagCreateSchema(Schema):
    """Schema for creating a new tag."""
    name = fields.Str(required=True, validate=validate.Length(min=1, max=50))
    color = fields.Str(
        load_default="#6366f1",
        validate=validate.Regexp(r"^#[0-9a-fA-F]{6}$", error="Must be a valid hex color"),
    )


# --- Collection Schemas ---

class CollectionSchema(Schema):
    """Schema for Collection serialization."""
    id = fields.Int(dump_only=True)
    name = fields.Str(required=True, validate=validate.Length(min=1, max=100))
    description = fields.Str(load_default="")
    prompt_count = fields.Int(dump_only=True)
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)


class CollectionCreateSchema(Schema):
    """Schema for creating/updating a collection."""
    name = fields.Str(required=True, validate=validate.Length(min=1, max=100))
    description = fields.Str(load_default="")


# --- PromptVersion Schemas ---

class PromptVersionSchema(Schema):
    """Schema for PromptVersion serialization."""
    id = fields.Int(dump_only=True)
    version_number = fields.Int(dump_only=True)
    template = fields.Str(dump_only=True)
    change_note = fields.Str(dump_only=True)
    created_at = fields.DateTime(dump_only=True)


# --- Prompt Schemas ---

class PromptSchema(Schema):
    """Schema for Prompt serialization (list view)."""
    id = fields.Int(dump_only=True)
    title = fields.Str()
    description = fields.Str()
    template = fields.Str()
    current_version = fields.Int(dump_only=True)
    is_favorite = fields.Bool()
    collection_id = fields.Int(allow_none=True)
    tags = fields.Nested(TagSchema, many=True, dump_only=True)
    variables = fields.List(fields.Str(), dump_only=True)
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)


class PromptDetailSchema(PromptSchema):
    """Schema for Prompt serialization (detail view with versions)."""
    versions = fields.Nested(PromptVersionSchema, many=True, dump_only=True)


class PromptCreateSchema(Schema):
    """Schema for creating a new prompt."""
    title = fields.Str(required=True, validate=validate.Length(min=1, max=150))
    description = fields.Str(load_default="")
    template = fields.Str(required=True, validate=validate.Length(min=1))
    collection_id = fields.Int(allow_none=True, load_default=None)
    tag_ids = fields.List(fields.Int(), load_default=[])
    is_favorite = fields.Bool(load_default=False)


class PromptUpdateSchema(Schema):
    """Schema for updating an existing prompt."""
    title = fields.Str(validate=validate.Length(min=1, max=150))
    description = fields.Str()
    template = fields.Str(validate=validate.Length(min=1))
    collection_id = fields.Int(allow_none=True)
    tag_ids = fields.List(fields.Int())
    is_favorite = fields.Bool()
    change_note = fields.Str(validate=validate.Length(max=200), load_default="")


class PromptRenderSchema(Schema):
    """Schema for rendering a prompt template with variable values."""
    variables = fields.Dict(
        keys=fields.Str(),
        values=fields.Str(),
        required=True,
    )
