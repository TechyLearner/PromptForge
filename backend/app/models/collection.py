"""Collection model — groups related prompts together."""

from datetime import datetime, timezone
from app.extensions import db


class Collection(db.Model):
    """A named group of related prompts (e.g., 'Marketing', 'Engineering')."""

    __tablename__ = "collections"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, index=True)
    description = db.Column(db.Text, nullable=True, default="")
    created_at = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    # Relationships
    prompts = db.relationship("Prompt", back_populates="collection", lazy="dynamic")

    def __repr__(self):
        return f"<Collection {self.name}>"

    @property
    def prompt_count(self):
        """Number of prompts in this collection."""
        return self.prompts.count()
