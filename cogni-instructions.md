# Cogni Development Instructions for Claude Code

## Project Overview

Cogni is an AI-native content management system that combines semantic intelligence with adaptive governance. Unlike traditional CMS platforms, Cogni embeds rich semantic metadata directly into the data layer and uses ML-powered policies for intelligent content governance.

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

## Technology Stack

- **Backend**: Python FastAPI
- **Data Storage**: Parquet files with embedded metadata
- **Query Engine**: DuckDB
- **AI Interface**: Model Context Protocol (MCP)
- **Policy Engine**: ML-based governance (start with rule-based)
- **Analytics**: Real-time metrics and insights

## Development Phases

### Phase 1: Core Repository Foundation

**Goal**: Build the semantic repository layer with rich metadata

**Tasks**:
1. Set up project structure with proper Python packaging
2. Implement SemanticRepository class with Parquet + DuckDB integration
3. Create ContentModel and SemanticField data structures
4. Build schema registration system with embedded metadata
5. Implement basic data write/read operations with semantic validation

**Key Files**:
- `cogni/repository/semantic_repository.py`
- `cogni/models/content_model.py`
- `cogni/models/semantic_field.py`
- `tests/test_repository.py`

**Success Criteria**:
- Can register content models with rich semantic metadata
- Data writes validate against semantic rules
- Parquet files contain embedded field-level semantics
- DuckDB can query across semantic content models

### Phase 2: Policy & Governance Engine

**Goal**: Implement intelligent governance with context-aware decisions

**Tasks**:
1. Create OperationContext and PolicyDecision models
2. Build MLPolicyEngine with rule-based logic (ML placeholder)
3. Implement semantic-aware policy evaluation
4. Add decision logging and pattern analysis
5. Create policy insights and analytics

**Key Files**:
- `cogni/policy/ml_policy_engine.py`
- `cogni/models/policy_models.py`
- `cogni/analytics/policy_insights.py`
- `tests/test_policy_engine.py`

**Success Criteria**:
- Operations are evaluated based on semantic context
- Privacy levels and business rules are enforced
- Policy decisions include confidence scores and explanations
- Decision history enables pattern analysis

### Phase 3: MCP Interface Layer

**Goal**: Provide standardized AI agent access to semantic capabilities

**Tasks**:
1. Implement MCPInterface class with capability discovery
2. Create semantic query execution with governance checks
3. Build capability introspection for AI agents
4. Add operation validation endpoints
5. Test with example AI agent interactions

**Key Files**:
- `cogni/mcp/interface.py`
- `cogni/mcp/capabilities.py`
- `cogni/models/mcp_models.py`
- `examples/ai_agent_integration.py`

**Success Criteria**:
- AI agents can discover available capabilities
- Semantic queries execute with policy enforcement
- Rich metadata is accessible through MCP interface
- Operation validation provides actionable feedback

### Phase 4: Analytics & Observability

**Goal**: Continuous monitoring and system intelligence

**Tasks**:
1. Build AnalyticsEngine with comprehensive metrics collection
2. Implement real-time dashboard data aggregation
3. Create content evolution tracking
4. Add performance monitoring and optimization insights
5. Build feedback loops for policy improvement

**Key Files**:
- `cogni/analytics/analytics_engine.py`
- `cogni/analytics/metrics_collector.py`
- `cogni/analytics/dashboard.py`
- `cogni/monitoring/performance.py`

**Success Criteria**:
- Comprehensive system metrics are collected continuously
- Policy effectiveness is measured and analyzed
- Content evolution patterns are identified
- Performance bottlenecks are automatically detected

### Phase 5: FastAPI Application & Integration

**Goal**: Complete web API with all components integrated

**Tasks**:
1. Build FastAPI application with all endpoints
2. Implement proper error handling and validation
3. Add authentication and user context management
4. Create comprehensive API documentation
5. Build example usage scenarios and demos

**Key Files**:
- `cogni/api/main.py`
- `cogni/api/endpoints/`
- `cogni/api/middleware/`
- `docs/api_documentation.md`
- `examples/complete_workflow.py`

**Success Criteria**:
- Full REST API with semantic CMS capabilities
- MCP endpoints work with real AI agents
- Analytics dashboard provides actionable insights
- Complete documentation enables easy adoption

## Implementation Guidelines

### Semantic Metadata Standards

Ensure all semantic fields include:
```python
{
    "semantic_type": "category",  # e.g., "personal_identifier", "temporal_marker"
    "privacy_level": "level",     # "public", "internal", "sensitive", "restricted"
    "business_rules": ["list"],   # ["required", "unique", "validated"]
    "description": "human-readable explanation",
    "relationship_semantics": "optional context"
}
```

### Policy Engine Patterns

Start with rule-based policies but design for ML:
- Context-aware decisions (user, operation, data, timestamp)
- Confidence scores for all decisions
- Detailed explanations for denials
- Pattern recognition for common scenarios
- Learning from decision outcomes

### MCP Capability Design

Each capability should provide:
- Clear description of what it does
- Required parameters with types
- Expected return format
- Semantic context awareness
- Governance integration

### Error Handling Strategy

- Semantic validation errors should be descriptive
- Policy denials should suggest alternatives
- System errors should preserve context
- All errors should be logged for analytics

## Testing Strategy

### Unit Tests
- Each component isolated with mocks
- Semantic validation edge cases
- Policy engine decision logic
- MCP capability responses

### Integration Tests
- End-to-end workflows with real data
- AI agent interaction scenarios
- Policy enforcement across operations
- Analytics data collection accuracy

### Performance Tests
- Large dataset query performance
- Concurrent operation handling
- Memory usage with embedded metadata
- DuckDB optimization effectiveness

## Example Content Models

### Person Model
```python
ContentModel(
    name="persons",
    fields=[
        SemanticField(
            name="id",
            semantic_type="unique_identifier",
            privacy_level="internal",
            business_rules=["required", "unique"]
        ),
        SemanticField(
            name="name",
            semantic_type="personal_identifier", 
            privacy_level="sensitive",
            business_rules=["required"]
        ),
        SemanticField(
            name="email",
            semantic_type="contact_information",
            privacy_level="sensitive", 
            business_rules=["unique"],
            validation_patterns=["email_format"]
        )
    ]
)
```

### Note Model
```python
ContentModel(
    name="notes",
    fields=[
        SemanticField(
            name="content",
            semantic_type="user_generated_content",
            privacy_level="internal",
            business_rules=["required"]
        ),
        SemanticField(
            name="person_id",
            semantic_type="foreign_key_reference",
            privacy_level="internal",
            business_rules=["required", "valid_person_reference"]
        )
    ]
)
```

## Key Success Metrics

### Technical Metrics
- Query response time < 100ms for typical operations
- Policy decision time < 50ms
- Metadata overhead < 10% of data size
- 99.9% uptime for API endpoints

### Functional Metrics
- AI agents can successfully introspect and operate
- Policy false positive rate < 5%
- Semantic validation catches 95%+ of data issues
- Analytics provide actionable insights

### User Experience Metrics
- Clear error messages with suggested fixes
- Intuitive MCP capability discovery
- Comprehensive documentation coverage
- Example workflows work out-of-the-box

## Development Environment Setup

```bash
# Create project structure
mkdir cogni && cd cogni
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Core dependencies
pip install fastapi uvicorn duckdb pandas pyarrow pydantic

# Development dependencies  
pip install pytest pytest-asyncio black isort mypy

# Project structure
mkdir -p cogni/{repository,policy,mcp,analytics,api,models}
mkdir -p tests/{unit,integration,performance}
mkdir -p examples docs
```

## Final Notes

- Start simple but design for complexity
- Prioritize semantic richness over performance initially
- Test with real AI agents early and often
- Document decisions and trade-offs thoroughly
- Build comprehensive examples for each capability

The goal is to create a genuinely AI-native content management system where intelligence is embedded at every layer, not bolted on afterward.