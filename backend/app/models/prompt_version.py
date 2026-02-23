"""PromptVersion model — immutable snapshot of a prompt at a point in time."""

from datetime import datetime, timezone
from app.extensions import db


class PromptVersion(db.Model):
    """An immutable snapshot of a prompt's template at a specific version.

    Versions are append-only — once created, they are never modified.
    This provides a complete audit trail of how a prompt evolved.
    """

    __tablename__ = "prompt_versions"

    id = db.Column(db.Integer, primary_key=True)
    prompt_id = db.Column(
        db.Integer,
        db.ForeignKey("prompts.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    version_number = db.Column(db.Integer, nullable=False)
    template = db.Column(db.Text, nullable=False)
    change_note = db.Column(db.String(200), nullable=True, default="")
    created_at = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))

    # Relationships
    prompt = db.relationship("Prompt", back_populates="versions")

    # Enforce unique version numbers per prompt
    __table_args__ = (
        db.UniqueConstraint("prompt_id", "version_number", name="uq_prompt_version"),
    )

    def __repr__(self):
        return f"<PromptVersion prompt={self.prompt_id} v{self.version_number}>"
