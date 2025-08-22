"""Complete demonstration of the blog system."""

from datetime import datetime
from cogni import (
    SemanticRepository, 
    MLPolicyEngine, 
    MCPInterface, 
    AnalyticsEngine,
    ContentModel, 
    SemanticField
)

async def demo_blog_system():
    """Demonstrate the complete blog system functionality."""
    
    print("🚀 Cogni Blog System Demo")
    print("=" * 50)
    
    # Initialize components
    repo = SemanticRepository("./demo_blog_data")
    policy_engine = MLPolicyEngine(repo)
    mcp_interface = MCPInterface(repo, policy_engine)
    analytics_engine = AnalyticsEngine(repo, policy_engine)
    
    # 1. Create Blog Content Model
    print("\n1. 📋 Creating Blog Content Model...")
    
    blog_model = ContentModel(
        name="blog_posts",
        version="1.0",
        fields=[
            SemanticField(
                name="id", data_type="string", semantic_type="unique_identifier",
                privacy_level="internal", business_rules=["required", "unique"],
                description="Unique blog post identifier"
            ),
            SemanticField(
                name="title", data_type="string", semantic_type="display_name",
                privacy_level="public", business_rules=["required"],
                description="Blog post title"
            ),
            SemanticField(
                name="content", data_type="string", semantic_type="user_generated_content",
                privacy_level="public", business_rules=["required"],
                description="Blog post content"
            ),
            SemanticField(
                name="author_name", data_type="string", semantic_type="personal_identifier",
                privacy_level="public", business_rules=["required"],
                description="Author name"
            ),
            SemanticField(
                name="author_email", data_type="string", semantic_type="contact_information",
                privacy_level="sensitive", business_rules=["required"],
                validation_patterns=["email_format"], description="Author email (private)"
            ),
            SemanticField(
                name="status", data_type="string", semantic_type="workflow_state",
                privacy_level="internal", business_rules=["required"],
                description="Publication status"
            ),
            SemanticField(
                name="tags", data_type="string", semantic_type="categorical_data",
                privacy_level="public", business_rules=[],
                description="Post tags"
            )
        ],
        relationships={"comments": {"type": "one_to_many", "foreign_key": "post_id"}},
        governance_rules={"retention_period": "5_years", "moderation_required": True},
        created_at=datetime.now(), updated_at=datetime.now()
    )
    
    repo.register_content_model(blog_model)
    print(f"   ✅ Blog model registered with {len(blog_model.fields)} fields")
    
    # 2. Add Sample Blog Posts
    print("\n2. ✍️  Adding Sample Blog Posts...")
    
    sample_posts = [
        {
            "id": "post-001", "title": "Welcome to Cogni Blog",
            "content": "This is our first post using Cogni's semantic CMS. Cogni understands the meaning and structure of content, enabling intelligent governance and AI automation.",
            "author_name": "Sarah Chen", "author_email": "sarah@cogni.dev",
            "status": "published", "tags": "welcome,introduction,ai"
        },
        {
            "id": "post-002", "title": "Understanding Semantic Metadata",
            "content": "Semantic metadata is what makes Cogni special. Each field knows its meaning, privacy level, and business rules. This enables intelligent content governance.",
            "author_name": "Alex Rodriguez", "author_email": "alex@cogni.dev",
            "status": "published", "tags": "semantic,metadata,technical"
        },
        {
            "id": "post-003", "title": "Building AI-Powered Content Workflows",
            "content": "With Cogni's MCP interface, AI agents can understand and work with your content intelligently. This opens up new possibilities for automation.",
            "author_name": "Jamie Park", "author_email": "jamie@cogni.dev",
            "status": "draft", "tags": "ai,workflow,automation"
        }
    ]
    
    repo.write_data("blog_posts", sample_posts)
    print(f"   ✅ Added {len(sample_posts)} blog posts")
    
    # 3. Query Blog Data
    print("\n3. 🔍 Querying Blog Data...")
    
    # All posts
    all_posts = repo.query("SELECT title, author_name, status FROM blog_posts ORDER BY title")
    print(f"   📋 All Posts:")
    for _, post in all_posts.iterrows():
        status_icon = "🟢" if post['status'] == 'published' else "🟡"
        print(f"      {status_icon} {post['title']} by {post['author_name']} ({post['status']})")
    
    # Published only
    published = repo.query("SELECT COUNT(*) as count FROM blog_posts WHERE status = 'published'")
    print(f"   📊 Published posts: {published.iloc[0]['count']}")
    
    # 4. Test MCP Capabilities
    print("\n4. 🤖 Testing MCP AI Agent Interface...")
    
    # Discover content models
    models = await mcp_interface.execute_capability("discover_content_models", {}, "ai_agent")
    print(f"   🔍 AI agent discovered {len(models['content_models'])} content models")
    
    # Get semantic metadata
    metadata = await mcp_interface.execute_capability(
        "get_semantic_metadata", {"content_model": "blog_posts"}, "ai_agent"
    )
    privacy_levels = metadata["semantic_analysis"]["fields_by_privacy_level"]
    print(f"   🏷️  Field privacy distribution: {dict(privacy_levels)}")
    
    # Query suggestions
    suggestions = await mcp_interface.execute_capability(
        "suggest_query", {"intent": "show published blog posts", "content_model": "blog_posts"}, "ai_agent"
    )
    print(f"   💡 AI suggested {len(suggestions['suggestions'])} queries for 'show published posts'")
    
    # 5. Policy Governance
    print("\n5. 🛡️  Testing Policy Governance...")
    
    from cogni.models.policy_models import OperationContext
    
    # Test write operation
    write_context = OperationContext(
        user_id="blogger", operation="write", resource="blog_posts",
        data={"records": 1}
    )
    write_decision = await policy_engine.evaluate_operation(write_context)
    print(f"   ✅ Write operation allowed: {write_decision.allowed} (confidence: {write_decision.confidence})")
    
    # Test bulk write (should be limited)
    bulk_context = OperationContext(
        user_id="blogger", operation="write", resource="blog_posts",
        data={"records": 2000}  # Over limit
    )
    bulk_decision = await policy_engine.evaluate_operation(bulk_context)
    print(f"   🚫 Bulk write (2000 posts) allowed: {bulk_decision.allowed}")
    print(f"      Reason: {bulk_decision.explanation}")
    
    # 6. Analytics Insights
    print("\n6. 📊 Analytics Insights...")
    
    await analytics_engine.collect_metrics()
    dashboard = analytics_engine.get_dashboard_data()
    
    repo_stats = dashboard.get("repository_stats", {})
    policy_insights = dashboard.get("policy_insights", {})
    
    print(f"   📈 Repository: {repo_stats.get('content_models', 0)} models, {repo_stats.get('total_records', 0)} records")
    print(f"   🔒 Policy decisions: {policy_insights.get('total_decisions', 0)} total, {policy_insights.get('approval_rate', 0):.0%} approved")
    
    # 7. Semantic Intelligence Demo
    print("\n7. 🧠 Semantic Intelligence Demo...")
    
    # Show how Cogni understands the content structure
    model_info = repo.get_schema_metadata("blog_posts")
    
    sensitive_fields = [f['name'] for f in model_info['fields'] if 'sensitive' in f.get('privacy_level', '')]
    public_fields = [f['name'] for f in model_info['fields'] if 'public' in f.get('privacy_level', '')]
    
    print(f"   🔒 Sensitive fields (protected): {sensitive_fields}")
    print(f"   🌐 Public fields (can be displayed): {public_fields}")
    print(f"   🤖 AI agents automatically respect these privacy levels!")
    
    # 8. Summary
    print(f"\n✅ Blog System Demo Complete!")
    print(f"   📋 Created semantic blog model with rich metadata")
    print(f"   📝 Added and queried blog posts with validation")
    print(f"   🤖 AI agents can discover and work with content intelligently")
    print(f"   🛡️  Policies automatically govern all operations")
    print(f"   📊 Analytics provide insights into system usage")
    print(f"   🧠 Semantic intelligence enables privacy-aware content handling")
    
    repo.close()

if __name__ == "__main__":
    import asyncio
    asyncio.run(demo_blog_system())