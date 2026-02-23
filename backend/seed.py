"""Seed script — populates the database with sample data for development/demo."""

from app import create_app
from app.extensions import db
from app.models import Collection, Prompt, PromptVersion, Tag


def seed():
    """Insert sample collections, tags, and prompts."""
    app = create_app("development")

    with app.app_context():
        # Clear existing data
        db.drop_all()
        db.create_all()

        # --- Tags ---
        tag_marketing = Tag(name="marketing", color="#ef4444")
        tag_engineering = Tag(name="engineering", color="#3b82f6")
        tag_creative = Tag(name="creative", color="#8b5cf6")
        tag_email = Tag(name="email", color="#f59e0b")
        tag_code = Tag(name="code-gen", color="#10b981")

        db.session.add_all([tag_marketing, tag_engineering, tag_creative, tag_email, tag_code])
        db.session.flush()

        # --- Collections ---
        col_marketing = Collection(
            name="Marketing & Content",
            description="Prompts for marketing copy, blog posts, and social media",
        )
        col_engineering = Collection(
            name="Software Engineering",
            description="Prompts for code generation, debugging, and documentation",
        )
        col_email = Collection(
            name="Professional Emails",
            description="Templates for professional email communication",
        )

        db.session.add_all([col_marketing, col_engineering, col_email])
        db.session.flush()

        # --- Prompts ---
        prompts_data = [
            {
                "title": "Blog Post Generator",
                "description": "Generate a structured blog post on any topic",
                "template": "Write a {{tone}} blog post about {{topic}}.\n\nTarget audience: {{audience}}\nWord count: {{word_count}}\n\nInclude:\n- An engaging introduction\n- 3-5 key points\n- A call to action\n- SEO-friendly headings",
                "collection": col_marketing,
                "tags": [tag_marketing, tag_creative],
                "is_favorite": True,
            },
            {
                "title": "Code Review Feedback",
                "description": "Generate constructive code review comments",
                "template": "Review the following {{language}} code and provide feedback:\n\n```{{language}}\n{{code_snippet}}\n```\n\nFocus on:\n- Code correctness\n- Performance implications\n- Readability improvements\n- Potential edge cases\n\nProvide the feedback in a constructive, mentoring tone.",
                "collection": col_engineering,
                "tags": [tag_engineering, tag_code],
                "is_favorite": True,
            },
            {
                "title": "Professional Follow-up Email",
                "description": "Write a follow-up email after a meeting or event",
                "template": "Write a professional follow-up email.\n\nContext:\n- Recipient: {{recipient_name}}\n- Meeting/Event: {{event_name}}\n- Date: {{event_date}}\n- Key takeaways: {{takeaways}}\n- Next steps: {{next_steps}}\n\nTone: Professional but warm\nLength: 150-200 words",
                "collection": col_email,
                "tags": [tag_email],
                "is_favorite": False,
            },
            {
                "title": "API Documentation Writer",
                "description": "Generate clear API endpoint documentation",
                "template": "Write documentation for the following API endpoint:\n\nEndpoint: {{method}} {{endpoint_path}}\nDescription: {{description}}\nRequest body: {{request_body}}\nResponse format: {{response_format}}\n\nInclude:\n- Endpoint description\n- Request/response examples\n- Error codes\n- Authentication requirements",
                "collection": col_engineering,
                "tags": [tag_engineering, tag_code],
                "is_favorite": False,
            },
            {
                "title": "Social Media Campaign",
                "description": "Generate a multi-platform social media campaign",
                "template": "Create a social media campaign for {{product_name}}.\n\nBrand voice: {{brand_voice}}\nPlatforms: {{platforms}}\nCampaign goal: {{campaign_goal}}\nDuration: {{duration}}\n\nFor each platform, provide:\n- 3 post ideas with copy\n- Recommended hashtags\n- Best posting times\n- Engagement strategies",
                "collection": col_marketing,
                "tags": [tag_marketing, tag_creative],
                "is_favorite": False,
            },
        ]

        for pdata in prompts_data:
            prompt = Prompt(
                title=pdata["title"],
                description=pdata["description"],
                template=pdata["template"],
                collection=pdata["collection"],
                tags=pdata["tags"],
                is_favorite=pdata["is_favorite"],
                current_version=1,
            )
            db.session.add(prompt)
            db.session.flush()

            version = PromptVersion(
                prompt_id=prompt.id,
                version_number=1,
                template=prompt.template,
                change_note="Initial version",
            )
            db.session.add(version)

        db.session.commit()
        print("✓ Database seeded successfully!")
        print(f"  - {Tag.query.count()} tags")
        print(f"  - {Collection.query.count()} collections")
        print(f"  - {Prompt.query.count()} prompts")
        print(f"  - {PromptVersion.query.count()} versions")


if __name__ == "__main__":
    seed()
