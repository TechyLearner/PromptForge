"""Prompt model — the core entity representing a prompt template."""

from datetime import datetime, timezone
from app.extensions import db
from app.models.tag import prompt_tags


class Prompt(db.Model):
    """A prompt template with variable placeholders (e.g., {{topic}}).

    Each edit creates a new PromptVersion, preserving the full history.
    The `current_version` field tracks the latest version number.
    """

    __tablename__ = "prompts"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False, index=True)
    description = db.Column(db.Text, nullable=True, default="")
    template = db.Column(db.Text, nullable=False)
    current_version = db.Column(db.Integer, nullable=False, default=1)
    is_favorite = db.Column(db.Boolean, nullable=False, default=False)

    # Foreign keys
    collection_id = db.Column(
        db.Integer,
        db.ForeignKey("collections.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    # Timestamps
    created_at = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    # Relationships
    collection = db.relationship("Collection", back_populates="prompts")
    versions = db.relationship(
        "PromptVersion",
        back_populates="prompt",
        lazy="dynamic",
        order_by="PromptVersion.version_number.desc()",
        cascade="all, delete-orphan",
    )
    tags = db.relationship(
        "Tag",
        secondary=prompt_tags,
        lazy="selectin",
        backref=db.backref("prompts", lazy="dynamic"),
    )

    def __repr__(self):
        return f"<Prompt {self.title} v{self.current_version}>"
