# Cogni - AI-Native Semantic Content Management System

Cogni is an intelligent content management system that combines semantic metadata with ML-powered governance policies. Unlike traditional CMS platforms, Cogni embeds rich semantic information directly into the data layer and provides standardized AI agent access through the Model Context Protocol (MCP).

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

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- Git

### Installation

```bash
# Clone the repository
git clone <repository-url>
cd cogni

# Set up development environment
make install-dev

# Copy environment configuration
cp .env.example .env

# Start the development server
make dev
```

The API will be available at `http://localhost:8000` with interactive documentation at `http://localhost:8000/docs`.

## 📋 Development Commands

```bash
# Install dependencies
make install-dev

# Run tests
make test
make test-cov  # with coverage

# Code quality
make format    # format code
make lint      # check code quality
make type-check # run type checker

# Development server
make dev       # with auto-reload
make run       # production mode
```

## 🏛️ Core Components

### Semantic Repository
- **Parquet-based storage** with embedded semantic metadata
- **DuckDB query engine** for high-performance analytics
- **Automatic schema validation** based on semantic rules

### Policy Engine
- **ML-powered governance** with confidence scoring
- **Context-aware decisions** based on user, operation, and data
- **Audit trails** for compliance and pattern analysis

### MCP Interface
- **Standardized AI agent access** through Model Context Protocol
- **Capability discovery** for intelligent automation
- **Governance integration** with all operations

### Analytics Engine
- **Real-time monitoring** of system health and performance
- **Policy effectiveness tracking** and optimization insights
- **Content evolution analysis** and growth patterns

## 📊 Example Usage

### Register a Content Model

```python
from cogni.models.content_model import ContentModel
from cogni.models.semantic_field import SemanticField

person_model = ContentModel(
    name="persons",
    version="1.0",
    fields=[
        SemanticField(
            name="email",
            data_type="string",
            semantic_type="contact_information",
            privacy_level="sensitive",
            business_rules=["required", "unique"],
            validation_patterns=["email_format"],
            description="Primary email address"
        )
    ],
    relationships={},
    governance_rules={"retention_period": "7_years"},
    created_at=datetime.now(),
    updated_at=datetime.now()
)
```

### Query with Governance

```python
# All queries automatically go through policy evaluation
result = await mcp_interface.execute_capability(
    "query_semantic_data",
    {"query": "SELECT * FROM persons WHERE email LIKE '%@company.com'"},
    user_context="analyst_user"
)
```

## 🛡️ Security & Governance

- **Field-level privacy controls** (public, internal, sensitive, restricted)
- **Automated policy enforcement** with ML-powered decision making
- **Comprehensive audit logging** for compliance requirements
- **Context-aware permissions** based on user, operation, and data sensitivity

## 📈 Development Roadmap

- [x] **Phase 1**: Core Repository Foundation
- [ ] **Phase 2**: Policy & Governance Engine  
- [ ] **Phase 3**: MCP Interface Layer
- [ ] **Phase 4**: Analytics & Observability
- [ ] **Phase 5**: Complete FastAPI Integration

## 🧪 Testing

```bash
# Run all tests
make test

# Run specific test categories
pytest tests/unit/           # Unit tests
pytest tests/integration/    # Integration tests
pytest tests/performance/    # Performance tests

# Run with coverage
make test-cov
```

## 📚 Documentation

- [API Documentation](http://localhost:8000/docs) - Interactive Swagger UI
- [Architecture Guide](docs/architecture.md) - Detailed system design
- [Development Guide](docs/development.md) - Contributing guidelines

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙋‍♀️ Support

- Create an [issue](https://github.com/cogni-team/cogni/issues) for bug reports or feature requests
- Join our [discussions](https://github.com/cogni-team/cogni/discussions) for questions and ideas
- Check out the [documentation](https://docs.cogni.dev) for detailed guides

---

**Built with ❤️ for the AI-native future**