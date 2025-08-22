"""Add sample blog posts to test the blog content model."""

from datetime import datetime, timedelta
from cogni import SemanticRepository

def add_sample_posts():
    """Add sample blog posts."""
    
    repo = SemanticRepository("./semantic_cms_data")
    
    # Sample blog posts data
    sample_posts = [
        {
            "id": "post-001",
            "title": "Getting Started with Cogni: AI-Native Content Management",
            "slug": "getting-started-with-cogni",
            "content": """# Getting Started with Cogni

Cogni is a revolutionary AI-native content management system that combines semantic intelligence with adaptive governance. Unlike traditional CMS platforms, Cogni understands your content at a deep level.

## Key Features

- **Semantic Intelligence**: Rich metadata embedded directly in your data
- **AI-Powered Governance**: Smart policies that adapt to your needs
- **MCP Integration**: Standardized interface for AI agents
- **Real-time Analytics**: Comprehensive monitoring and insights

## Why Choose Cogni?

Traditional CMSs treat content as static files. Cogni treats content as intelligent, self-describing data that can be understood, analyzed, and governed by AI systems.

Start your journey with Cogni today and experience the future of content management.""",
            "author_name": "Alex Chen",
            "author_email": "alex@cogni.dev",
            "status": "published",
            "tags": "tutorial,getting-started,ai,cms",
            "created_at": datetime.now() - timedelta(days=7),
            "published_at": datetime.now() - timedelta(days=7)
        },
        {
            "id": "post-002", 
            "title": "Understanding Semantic Fields in Cogni",
            "slug": "understanding-semantic-fields",
            "content": """# Understanding Semantic Fields

Semantic fields are the core building blocks of Cogni's intelligence. They go beyond traditional database columns by embedding rich metadata that describes the meaning, privacy, and business rules of your data.

## Semantic Types

Every field has a semantic type that describes its meaning:

- `unique_identifier`: Unique keys and IDs
- `personal_identifier`: Names and personal information  
- `contact_information`: Email addresses, phone numbers
- `temporal_marker`: Timestamps and dates
- `user_generated_content`: Blog posts, comments, reviews
- `categorical_data`: Tags, categories, classifications

## Privacy Levels

Cogni automatically enforces privacy based on field-level settings:

- **Public**: Openly accessible data
- **Internal**: Company-internal information
- **Sensitive**: Requires special handling
- **Restricted**: Highest security level

This semantic understanding enables AI agents to work with your content intelligently while respecting privacy and business rules.""",
            "author_name": "Sarah Johnson",
            "author_email": "sarah@cogni.dev", 
            "status": "published",
            "tags": "semantic-fields,privacy,metadata,technical",
            "created_at": datetime.now() - timedelta(days=3),
            "published_at": datetime.now() - timedelta(days=3)
        },
        {
            "id": "post-003",
            "title": "Building AI Agents with Cogni's MCP Interface",
            "slug": "building-ai-agents-mcp",
            "content": """# Building AI Agents with MCP

The Model Context Protocol (MCP) interface in Cogni provides a standardized way for AI agents to interact with your semantic content. This enables powerful automation and intelligent content processing.

## Available Capabilities

Cogni exposes several key capabilities through MCP:

1. **discover_content_models**: Find and understand available content types
2. **query_semantic_data**: Execute intelligent queries with governance
3. **validate_operation**: Check if actions are allowed by policies
4. **get_semantic_metadata**: Retrieve rich field metadata
5. **suggest_query**: Get AI-friendly query recommendations

## Example: Smart Content Analysis

```python
# AI agent discovering content models
models = await mcp.execute_capability("discover_content_models", {}, "ai_agent")

# Analyzing content with semantic awareness
result = await mcp.execute_capability("query_semantic_data", {
    "query": "SELECT title, author_name, tags FROM blog_posts WHERE status='published'"
}, "ai_agent")
```

The MCP interface ensures that AI agents understand your content structure and respect your governance policies automatically.""",
            "author_name": "Mike Rodriguez",
            "author_email": "mike@cogni.dev",
            "status": "draft",
            "tags": "mcp,ai-agents,api,automation,technical",
            "created_at": datetime.now() - timedelta(days=1),
            "published_at": None
        }
    ]
    
    # Add the posts to the repository
    try:
        repo.write_data("blog_posts", sample_posts)
        print(f"✅ Successfully added {len(sample_posts)} sample blog posts!")
        
        # Query to show what was added
        result = repo.query("SELECT id, title, author_name, status FROM blog_posts ORDER BY created_at DESC")
        print(f"\n📋 Blog Posts Added:")
        for _, row in result.iterrows():
            status_icon = "🟢" if row['status'] == 'published' else "🟡"
            print(f"  {status_icon} {row['title']} by {row['author_name']} ({row['status']})")
        
        # Show some analytics
        status_counts = repo.query("SELECT status, COUNT(*) as count FROM blog_posts GROUP BY status")
        print(f"\n📊 Status Distribution:")
        for _, row in status_counts.iterrows():
            print(f"  • {row['status']}: {row['count']} posts")
            
        print(f"\n🌐 You can now query these blog posts through the API!")
        print(f"   Try: http://127.0.0.1:8000/content-models/blog_posts")
            
    except Exception as e:
        print(f"❌ Error adding blog posts: {e}")
    finally:
        repo.close()

if __name__ == "__main__":
    add_sample_posts()