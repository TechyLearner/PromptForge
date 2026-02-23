"""Tag model — lightweight labels for organizing prompts."""

from app.extensions import db


# Association table for many-to-many Prompt <-> Tag relationship
prompt_tags = db.Table(
    "prompt_tags",
    db.Column("prompt_id", db.Integer, db.ForeignKey("prompts.id", ondelete="CASCADE"), primary_key=True),
    db.Column("tag_id", db.Integer, db.ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True),
)


class Tag(db.Model):
    """A label for categorizing and filtering prompts."""

    __tablename__ = "tags"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False, index=True)
    color = db.Column(db.String(7), nullable=False, default="#6366f1")  # hex color

    def __repr__(self):
        return f"<Tag {self.name}>"
