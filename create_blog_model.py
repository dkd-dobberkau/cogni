"""Create a blog content model for Cogni."""

from datetime import datetime
from cogni import SemanticRepository, ContentModel, SemanticField

def create_blog_model():
    """Create and register a blog content model."""
    
    # Initialize repository
    repo = SemanticRepository("./semantic_cms_data")
    
    # Create blog content model
    blog_model = ContentModel(
        name="blog_posts",
        version="1.0",
        fields=[
            SemanticField(
                name="id",
                data_type="string",
                semantic_type="unique_identifier",
                privacy_level="internal",
                business_rules=["required", "unique"],
                validation_patterns=[],
                description="Unique blog post identifier"
            ),
            SemanticField(
                name="title",
                data_type="string",
                semantic_type="display_name",
                privacy_level="public",
                business_rules=["required", "min_length:5", "max_length:200"],
                validation_patterns=[],
                description="Blog post title"
            ),
            SemanticField(
                name="slug",
                data_type="string",
                semantic_type="url_identifier",
                privacy_level="public",
                business_rules=["required", "unique"],
                validation_patterns=[],
                description="URL-friendly slug for the blog post"
            ),
            SemanticField(
                name="content",
                data_type="string",
                semantic_type="user_generated_content",
                privacy_level="public",
                business_rules=["required", "min_length:100"],
                validation_patterns=[],
                description="Main blog post content in markdown"
            ),
            SemanticField(
                name="author_name",
                data_type="string",
                semantic_type="personal_identifier",
                privacy_level="public",
                business_rules=["required"],
                validation_patterns=[],
                description="Name of the blog post author"
            ),
            SemanticField(
                name="author_email",
                data_type="string",
                semantic_type="contact_information",
                privacy_level="sensitive",
                business_rules=["required"],
                validation_patterns=["email_format"],
                description="Author email address (not displayed publicly)"
            ),
            SemanticField(
                name="status",
                data_type="string",
                semantic_type="workflow_state",
                privacy_level="internal",
                business_rules=["required"],
                validation_patterns=[],
                description="Publication status: draft, published, archived"
            ),
            SemanticField(
                name="tags",
                data_type="string",
                semantic_type="categorical_data",
                privacy_level="public",
                business_rules=[],
                validation_patterns=[],
                description="Comma-separated tags for categorization"
            ),
            SemanticField(
                name="created_at",
                data_type="timestamp",
                semantic_type="temporal_marker",
                privacy_level="public",
                business_rules=["required"],
                validation_patterns=[],
                description="When the post was created"
            ),
            SemanticField(
                name="published_at",
                data_type="timestamp",
                semantic_type="temporal_marker",
                privacy_level="public",
                business_rules=[],
                validation_patterns=[],
                description="When the post was published (null for drafts)"
            )
        ],
        relationships={
            "comments": {
                "type": "one_to_many",
                "foreign_key": "post_id",
                "description": "Blog post comments"
            }
        },
        governance_rules={
            "retention_period": "5_years",
            "deletion_policy": "soft_delete",
            "public_fields": ["title", "slug", "content", "author_name", "status", "tags", "created_at", "published_at"],
            "moderation_required": True
        },
        created_at=datetime.now(),
        updated_at=datetime.now()
    )
    
    # Register the model
    schema = repo.register_content_model(blog_model)
    print(f"✅ Blog content model registered successfully!")
    print(f"📋 Model: {blog_model.name} v{blog_model.version}")
    print(f"🏷️  Fields: {len(blog_model.fields)}")
    print(f"🔗 Relationships: {list(blog_model.relationships.keys())}")
    
    # Show field details
    print(f"\n📝 Field Details:")
    for field in blog_model.fields:
        privacy_icon = {"public": "🌐", "internal": "🏢", "sensitive": "🔒", "restricted": "🚫"}.get(field.privacy_level, "❓")
        print(f"  {privacy_icon} {field.name} ({field.semantic_type}) - {field.description}")
    
    print(f"\n🛡️  Governance Rules:")
    for rule, value in blog_model.governance_rules.items():
        print(f"  • {rule}: {value}")
    
    repo.close()
    return blog_model

if __name__ == "__main__":
    create_blog_model()