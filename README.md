# 🧠 Cogni - AI-Native Semantic Content Management System

[![Python](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.111.0-green.svg)](https://fastapi.tiangolo.com)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

> **Cogni is a revolutionary AI-native content management system that combines semantic intelligence with adaptive governance. Unlike traditional CMS platforms, Cogni embeds rich semantic metadata directly into the data layer and uses ML-powered policies for intelligent content governance.**

## 🌟 Features

### 🧠 **Semantic Intelligence**
- **Rich Metadata**: Every field understands its semantic meaning, privacy level, and business rules
- **Self-Describing Data**: Content models with embedded governance and validation
- **Privacy-Aware**: Automatic field-level privacy classification and enforcement

### 🤖 **AI-Native Architecture**
- **MCP Integration**: Model Context Protocol for standardized AI agent access
- **Intelligent Governance**: ML-powered policy decisions with confidence scoring
- **Semantic Queries**: AI agents understand content structure and relationships

### 🛡️ **Enterprise Governance**
- **Policy Engine**: Context-aware access control with audit trails
- **Business Rules**: Automated validation and compliance enforcement
- **Analytics**: Real-time monitoring of content, policies, and performance

### ⚡ **Developer Experience**
- **FastAPI Backend**: Modern async Python web framework
- **CLI Tools**: Command-line interface for repository management
- **Interactive Docs**: Auto-generated API documentation
- **Modular Design**: Clean, extensible architecture

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/your-username/cogni.git
cd cogni

# Set up development environment
make install-dev

# Initialize a repository
cogni init ./my_cms_data

# Start the development server
make dev
```

The API will be available at `http://localhost:8000` with interactive documentation at `/docs`.

### Example: Blog Content Model

```python
from cogni import SemanticRepository, ContentModel, SemanticField
from datetime import datetime

# Create semantic blog model
blog_model = ContentModel(
    name="blog_posts",
    version="1.0",
    fields=[
        SemanticField(
            name="title",
            data_type="string",
            semantic_type="display_name",
            privacy_level="public",
            business_rules=["required", "max_length:200"],
            description="Blog post title"
        ),
        SemanticField(
            name="author_email",
            data_type="string", 
            semantic_type="contact_information",
            privacy_level="sensitive",  # Automatically protected
            business_rules=["required"],
            validation_patterns=["email_format"],
            description="Author email (not displayed publicly)"
        )
        # ... more fields
    ],
    governance_rules={
        "retention_period": "5_years",
        "moderation_required": True
    },
    created_at=datetime.now(),
    updated_at=datetime.now()
)

# Register with repository
repo = SemanticRepository("./data")
repo.register_content_model(blog_model)
```

## 🏗️ Architecture

```
AI Applications & Agents
           ↓
MCP Interface Layer (standardized AI access)
           ↓
ML-Powered Policy Layer ←→ Analytics Layer
           ↓                    ↓
Semantic Parquet Repository (self-describing data)
```

### Core Components

- **🗄️ SemanticRepository**: Parquet-based storage with DuckDB query engine
- **🛡️ MLPolicyEngine**: Intelligent governance with context-aware decisions
- **🤖 MCPInterface**: Standardized AI agent integration
- **📊 AnalyticsEngine**: Real-time monitoring and insights

## 📖 Documentation

- **[Getting Started Guide](examples/basic_usage.py)** - Complete workflow example
- **[AI Agent Integration](examples/ai_agent_integration.py)** - MCP interface demo
- **[Blog System Demo](demo_blog_system.py)** - Full semantic CMS example
- **[API Documentation](http://localhost:8000/docs)** - Interactive API docs (when running)

## 🛠️ Development

### Commands

```bash
# Setup
make install-dev      # Install development dependencies
make setup            # Complete development setup

# Development  
make dev              # Start development server with auto-reload
make format           # Format code with black and isort
make lint             # Run code quality checks
make type-check       # Run type checking with mypy

# Testing
make test             # Run test suite
make test-cov         # Run tests with coverage

# Repository Management
cogni init [path]     # Initialize new repository
cogni status [path]   # Show repository status
cogni describe model  # Show model metadata
cogni serve          # Start API server
```

### Project Structure

```
cogni/
├── repository/          # Semantic data storage layer
├── policy/             # ML-powered governance engine  
├── mcp/               # AI agent interface
├── analytics/         # Monitoring and insights
├── api/              # FastAPI application
├── models/           # Data models and schemas
└── cli.py           # Command-line interface

examples/             # Usage examples and demos
tests/               # Test suite
docs/               # Additional documentation
```

## 🎯 Use Cases

### Content Management
- **Intelligent Blogging**: Semantic blog posts with automatic governance
- **Documentation Systems**: Self-organizing knowledge bases
- **Media Libraries**: AI-searchable content with metadata extraction

### AI Integration  
- **Content Automation**: AI agents that understand content structure
- **Smart Recommendations**: Context-aware content suggestions
- **Compliance Monitoring**: Automated governance and audit trails

### Enterprise Solutions
- **Data Governance**: Field-level privacy and business rule enforcement
- **Multi-tenant Systems**: Semantic isolation with shared infrastructure  
- **Analytics Platforms**: Self-describing data for intelligent insights

## 🔬 Technical Highlights

### Semantic Metadata
Every field includes rich metadata:
- **Semantic Type**: `personal_identifier`, `contact_information`, `temporal_marker`, etc.
- **Privacy Level**: `public`, `internal`, `sensitive`, `restricted`
- **Business Rules**: `required`, `unique`, `min_length:N`, `max_length:N`
- **Validation Patterns**: `email_format`, custom regex patterns
- **Governance Rules**: Retention policies, deletion cascades, moderation rules

### AI-First Design
- **MCP Protocol**: Standardized interface for AI agent integration
- **Capability Discovery**: AI agents can introspect available operations
- **Context-Aware Policies**: ML-powered decisions based on user, operation, and data
- **Semantic Queries**: AI-friendly query suggestions and validation

### Performance & Scalability
- **Parquet Storage**: Columnar format optimized for analytics
- **DuckDB Engine**: Fast OLAP queries with automatic optimization
- **Async Architecture**: Non-blocking operations with FastAPI
- **Modular Design**: Horizontally scalable components

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guide](CONTRIBUTING.md) for details.

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙋‍♀️ Support & Community

- **Issues**: [GitHub Issues](https://github.com/your-username/cogni/issues)
- **Discussions**: [GitHub Discussions](https://github.com/your-username/cogni/discussions)
- **Documentation**: [Full Documentation](https://docs.cogni.dev)

## 🔮 Roadmap

- [ ] **Real ML Models**: Replace rule-based policies with trained models
- [ ] **Authentication System**: User management and role-based access
- [ ] **Web UI**: Browser-based content management interface
- [ ] **Plugin System**: Extensible architecture for custom integrations
- [ ] **Multi-tenant Support**: Shared infrastructure with tenant isolation
- [ ] **Advanced Analytics**: Machine learning insights and predictions

---

**Built with ❤️ for the AI-native future**

> *Cogni represents the next evolution of content management - where intelligence is embedded at every layer, not bolted on afterward.*