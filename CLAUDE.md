# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Cogni is an AI-native semantic content management system that combines semantic intelligence with adaptive governance. It embeds rich semantic metadata directly into the data layer using Parquet files and DuckDB, with ML-powered policies for intelligent content governance through the Model Context Protocol (MCP).

## Core Architecture

```
AI Applications & Agents
           ↓
MCP Interface Layer (standardized AI access)
           ↓
ML-Powered Policy Layer ←→ Analytics Layer
           ↓                    ↓
Semantic Parquet Repository (self-describing data)
```

## Development Commands

### Setup Development Environment
```bash
# Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Install dependencies
pip install fastapi uvicorn duckdb pandas pyarrow pydantic

# Development dependencies
pip install pytest pytest-asyncio black isort mypy ruff
```

### Run the Application
```bash
# Using the CLI
cogni serve --reload

# Using uvicorn directly
uvicorn cogni.api.main:app --reload --host 0.0.0.0 --port 8000

# Using Make commands
make dev  # development mode with reload
make run  # production mode
```

### Testing
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=cogni --cov-report=html

# Run specific test categories
pytest tests/unit/
pytest tests/integration/
pytest tests/performance/
```

### Code Quality
```bash
# Format code
black cogni/ tests/

# Sort imports
isort cogni/ tests/

# Type checking
mypy cogni/

# Linting
ruff check cogni/ tests/
```

## Project Structure and Key Components

### Repository Layer (`cogni/repository/`)
- **SemanticRepository**: Parquet-based storage with DuckDB query engine
  - Embeds semantic metadata directly in Parquet field metadata
  - Provides semantic validation on data writes
  - Manages content model schemas with versioning

### Policy Engine (`cogni/policy/`)
- **MLPolicyEngine**: Intelligent governance system
  - Context-aware policy evaluation (user, operation, resource, timestamp)
  - Returns confidence scores and explanations for all decisions
  - Tracks decision history for pattern analysis and learning

### MCP Interface (`cogni/mcp/`)
- **MCPInterface**: Model Context Protocol implementation for AI agents
  - Capability discovery for AI agents
  - Semantic query execution with governance checks
  - Operation validation endpoints

### Analytics (`cogni/analytics/`)
- **AnalyticsEngine**: System monitoring and insights
  - Real-time metrics collection
  - Policy effectiveness measurement
  - Content evolution tracking

## Semantic Metadata Standards

All content fields must include these semantic attributes:

```python
{
    "semantic_type": "category",      # e.g., "personal_identifier", "temporal_marker"
    "privacy_level": "level",          # "public", "internal", "sensitive", "restricted"
    "business_rules": ["list"],        # ["required", "unique", "validated"]
    "description": "explanation",      # Human-readable field description
    "relationship_semantics": "context" # Optional relationship context
}
```

## Development Phases and Current Status

The project follows a 5-phase implementation plan:

1. **Core Repository Foundation** - Semantic Parquet storage with DuckDB
2. **Policy & Governance Engine** - ML-powered intelligent governance
3. **MCP Interface Layer** - Standardized AI agent access
4. **Analytics & Observability** - Comprehensive monitoring
5. **FastAPI Application** - Complete web API integration

Currently, the `semantic-cms-architecture.py` file contains a complete reference implementation with all layers integrated.

## API Endpoints

### Content Model Management
- `POST /content-models/` - Register new content model with semantic metadata
- `GET /content-models/` - List all available content models

### Data Operations
- `POST /data/{content_model}` - Write data with semantic validation
- `POST /query/` - Execute semantic-aware queries

### MCP Capabilities
- `GET /mcp/capabilities/` - Discover available AI agent capabilities
- `POST /mcp/execute/` - Execute MCP capability with governance

### Analytics & Monitoring
- `GET /analytics/dashboard/` - Get comprehensive system metrics
- `GET /policy/insights/` - View policy decision patterns

## Key Implementation Considerations

### When Adding New Features
1. Always embed semantic metadata in data structures
2. Ensure all operations go through policy evaluation
3. Log decisions and metrics for analytics
4. Provide clear error messages with suggested alternatives
5. Test with real AI agent interactions early

### Performance Targets
- Query response time < 100ms for typical operations
- Policy decision time < 50ms
- Metadata overhead < 10% of data size
- Support for concurrent operations

### Security & Governance
- All data access must be validated through PolicyEngine
- Privacy levels must be enforced at field level
- Decision history must be maintained for audit
- Sensitive data must never be exposed without proper authorization

## Common Development Tasks

### Adding a New Content Model
1. Define SemanticField instances with complete metadata
2. Create ContentModel with fields and relationships
3. Register with repository using `register_content_model()`
4. Test semantic validation and policy enforcement

### Implementing a New MCP Capability
1. Add capability definition to `get_capabilities()`
2. Implement execution logic in `execute_capability()`
3. Ensure policy checks are applied
4. Add comprehensive error handling

### Adding Policy Rules
1. Extend `_apply_semantic_policies()` method
2. Include confidence scores in decisions
3. Provide clear explanations for denials
4. Log decisions for pattern analysis

## Testing Strategy

### Unit Tests Required For
- Semantic validation logic
- Policy decision rules
- MCP capability responses
- Analytics metric calculations

### Integration Tests Required For
- End-to-end data workflows
- AI agent interaction scenarios
- Policy enforcement across operations
- Performance under load

## CLI Usage

The `cogni` command-line tool provides easy project management:

```bash
# Initialize a new repository
cogni init [data_path]

# Show repository status
cogni status [data_path]

# Describe a content model
cogni describe model_name [data_path]

# Start the API server
cogni serve --host 0.0.0.0 --port 8000 --reload
```

## Example Usage

See the `examples/` directory for comprehensive usage examples:
- `basic_usage.py` - Core functionality demonstration
- `ai_agent_integration.py` - AI agent using MCP interface

## Next Implementation Steps

Based on current modular structure:
1. ✅ Create proper package structure (`cogni/` directory hierarchy)
2. ✅ Split `semantic-cms-architecture.py` into modular components
3. Add comprehensive test coverage
4. Implement actual ML model for policy decisions
5. Add authentication and user context management
6. ✅ Create example AI agent integrations