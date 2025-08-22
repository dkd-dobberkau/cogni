"""Fix blog posts with proper timestamp format."""

from datetime import datetime, timedelta
from cogni import SemanticRepository

def fix_blog_posts():
    """Add blog posts with proper datetime format."""
    
    repo = SemanticRepository("./semantic_cms_data")
    
    # Create timestamps as strings for now to avoid parsing issues
    now = datetime.now()
    
    sample_posts = [
        {
            "id": "post-001",
            "title": "Getting Started with Cogni: AI-Native Content Management",
            "slug": "getting-started-with-cogni",
            "content": "# Getting Started with Cogni\n\nCogni is a revolutionary AI-native content management system that combines semantic intelligence with adaptive governance. Unlike traditional CMS platforms, Cogni understands your content at a deep level.\n\n## Key Features\n\n- **Semantic Intelligence**: Rich metadata embedded directly in your data\n- **AI-Powered Governance**: Smart policies that adapt to your needs\n- **MCP Integration**: Standardized interface for AI agents\n- **Real-time Analytics**: Comprehensive monitoring and insights\n\n## Why Choose Cogni?\n\nTraditional CMSs treat content as static files. Cogni treats content as intelligent, self-describing data that can be understood, analyzed, and governed by AI systems.",
            "author_name": "Alex Chen",
            "author_email": "alex@cogni.dev",
            "status": "published",
            "tags": "tutorial,getting-started,ai,cms",
            "created_at": "2025-08-15T10:00:00",
            "published_at": "2025-08-15T10:00:00"
        },
        {
            "id": "post-002", 
            "title": "Understanding Semantic Fields in Cogni",
            "slug": "understanding-semantic-fields",
            "content": "# Understanding Semantic Fields\n\nSemantic fields are the core building blocks of Cogni's intelligence. They go beyond traditional database columns by embedding rich metadata that describes the meaning, privacy, and business rules of your data.\n\n## Semantic Types\n\nEvery field has a semantic type that describes its meaning:\n\n- `unique_identifier`: Unique keys and IDs\n- `personal_identifier`: Names and personal information  \n- `contact_information`: Email addresses, phone numbers\n- `temporal_marker`: Timestamps and dates\n- `user_generated_content`: Blog posts, comments, reviews\n- `categorical_data`: Tags, categories, classifications",
            "author_name": "Sarah Johnson",
            "author_email": "sarah@cogni.dev", 
            "status": "published",
            "tags": "semantic-fields,privacy,metadata,technical",
            "created_at": "2025-08-19T14:30:00",
            "published_at": "2025-08-19T14:30:00"
        },
        {
            "id": "post-003",
            "title": "Building AI Agents with Cogni MCP Interface",
            "slug": "building-ai-agents-mcp",
            "content": "# Building AI Agents with MCP\n\nThe Model Context Protocol (MCP) interface in Cogni provides a standardized way for AI agents to interact with your semantic content. This enables powerful automation and intelligent content processing.\n\n## Available Capabilities\n\nCogni exposes several key capabilities through MCP:\n\n1. **discover_content_models**: Find and understand available content types\n2. **query_semantic_data**: Execute intelligent queries with governance\n3. **validate_operation**: Check if actions are allowed by policies\n4. **get_semantic_metadata**: Retrieve rich field metadata\n5. **suggest_query**: Get AI-friendly query recommendations",
            "author_name": "Mike Rodriguez",
            "author_email": "mike@cogni.dev",
            "status": "draft",
            "tags": "mcp,ai-agents,api,automation,technical",
            "created_at": "2025-08-21T16:45:00",
            "published_at": "2025-08-21T16:45:00"  # Set published date even for drafts to avoid null issues
        }
    ]
    
    try:
        # Clear any existing data first
        import shutil
        from pathlib import Path
        data_dir = Path("./semantic_cms_data/data/blog_posts")
        if data_dir.exists():
            shutil.rmtree(data_dir)
            
        repo.write_data("blog_posts", sample_posts)
        print(f"✅ Successfully added {len(sample_posts)} blog posts!")
        
        # Verify the data was written
        result = repo.query("SELECT id, title, author_name, status FROM blog_posts ORDER BY created_at DESC")
        print(f"\n📋 Blog Posts in Database:")
        for _, row in result.iterrows():
            status_icon = "🟢" if row['status'] == 'published' else "🟡"
            print(f"  {status_icon} {row['id']}: {row['title']} by {row['author_name']} ({row['status']})")
            
        print(f"\n📊 Total posts: {len(result)}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        repo.close()

if __name__ == "__main__":
    fix_blog_posts()