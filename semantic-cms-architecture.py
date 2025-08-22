# Semantic CMS Implementation Architecture
# Using FastAPI, DuckDB, and Parquet

from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Dict, List, Optional, Any, Union
import duckdb
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
from pathlib import Path
import json
import asyncio
from datetime import datetime
import logging
from contextlib import asynccontextmanager

# =====================================
# Core Data Models and Schema Management
# =====================================

class SemanticField(BaseModel):
    """Rich semantic metadata for fields"""
    name: str
    data_type: str
    semantic_type: str  # e.g., "personal_identifier", "temporal_marker"
    privacy_level: str  # "public", "internal", "sensitive", "restricted"
    business_rules: List[str]
    validation_patterns: List[str] = []
    relationship_semantics: Optional[str] = None
    cultural_considerations: Optional[str] = None
    description: str

class ContentModel(BaseModel):
    """Complete content model definition"""
    name: str
    version: str
    fields: List[SemanticField]
    relationships: Dict[str, Any]
    governance_rules: Dict[str, Any]
    created_at: datetime
    updated_at: datetime

class OperationContext(BaseModel):
    """Context for policy decisions"""
    user_id: str
    operation: str  # "read", "write", "delete", "update"
    resource: str
    data: Optional[Dict[str, Any]] = None
    timestamp: datetime = Field(default_factory=datetime.now)

# =====================================
# Repository Layer (Parquet + DuckDB)
# =====================================

class SemanticRepository:
    """Parquet-based repository with semantic metadata"""
    
    def __init__(self, base_path: str):
        self.base_path = Path(base_path)
        self.data_path = self.base_path / "data"
        self.schema_path = self.base_path / "schemas"
        self.metadata_path = self.base_path / "metadata"
        
        # Ensure directories exist
        for path in [self.data_path, self.schema_path, self.metadata_path]:
            path.mkdir(parents=True, exist_ok=True)
        
        # Initialize DuckDB connection
        self.db = duckdb.connect(":memory:")
        self._setup_duckdb()
    
    def _setup_duckdb(self):
        """Configure DuckDB for optimal Parquet performance"""
        self.db.execute("INSTALL parquet;")
        self.db.execute("LOAD parquet;")
        self.db.execute("SET enable_optimizer=true;")
        self.db.execute("SET enable_profiling=true;")
    
    def register_content_model(self, model: ContentModel):
        """Register a new content model with semantic metadata"""
        schema_file = self.schema_path / f"{model.name}_v{model.version}.json"
        with open(schema_file, 'w') as f:
            json.dump(model.dict(), f, indent=2, default=str)
        
        # Create corresponding Parquet schema with embedded metadata
        fields = []
        for field in model.fields:
            # Embed semantic metadata in Parquet field metadata
            metadata = {
                'semantic_type': field.semantic_type,
                'privacy_level': field.privacy_level,
                'business_rules': json.dumps(field.business_rules),
                'description': field.description
            }
            
            # Map to PyArrow types
            if field.data_type == "string":
                pa_field = pa.field(field.name, pa.string(), metadata=metadata)
            elif field.data_type == "integer":
                pa_field = pa.field(field.name, pa.int64(), metadata=metadata)
            elif field.data_type == "timestamp":
                pa_field = pa.field(field.name, pa.timestamp('us'), metadata=metadata)
            else:
                pa_field = pa.field(field.name, pa.string(), metadata=metadata)
            
            fields.append(pa_field)
        
        schema = pa.schema(fields, metadata={
            'content_model': model.name,
            'version': model.version,
            'created_at': str(model.created_at)
        })
        
        return schema
    
    def write_data(self, content_model: str, data: List[Dict[str, Any]], 
                   partition_cols: Optional[List[str]] = None):
        """Write data to Parquet with semantic validation"""
        # Load content model for validation
        model = self.get_content_model(content_model)
        
        # Convert to DataFrame and apply semantic validation
        df = pd.DataFrame(data)
        validated_df = self._validate_semantics(df, model)
        
        # Write to partitioned Parquet
        table = pa.Table.from_pandas(validated_df)
        
        output_path = self.data_path / content_model
        pq.write_to_dataset(
            table, 
            root_path=output_path,
            partition_cols=partition_cols or ['year', 'month'],
            existing_data_behavior='overwrite_or_ignore'
        )
        
        # Register with DuckDB for querying
        self.db.execute(f"""
            CREATE OR REPLACE VIEW {content_model} AS 
            SELECT * FROM read_parquet('{output_path}/**/*.parquet')
        """)
    
    def _validate_semantics(self, df: pd.DataFrame, model: ContentModel) -> pd.DataFrame:
        """Apply semantic validation rules"""
        for field in model.fields:
            if field.name in df.columns:
                # Apply business rules
                for rule in field.business_rules:
                    if rule == "required" and df[field.name].isna().any():
                        raise ValueError(f"Required field {field.name} has null values")
                    # Add more validation logic as needed
        return df
    
    def get_content_model(self, name: str) -> ContentModel:
        """Retrieve content model by name"""
        schema_files = list(self.schema_path.glob(f"{name}_v*.json"))
        if not schema_files:
            raise ValueError(f"Content model {name} not found")
        
        # Get latest version
        latest_file = max(schema_files, key=lambda x: x.stat().st_mtime)
        with open(latest_file, 'r') as f:
            data = json.load(f)
        
        return ContentModel(**data)
    
    def query(self, sql: str) -> pd.DataFrame:
        """Execute semantic-aware queries"""
        return self.db.execute(sql).df()

# =====================================
# ML Policy Layer
# =====================================

class PolicyDecision(BaseModel):
    """Result of a policy decision"""
    allowed: bool
    confidence: float
    explanation: str
    suggested_alternatives: Optional[List[str]] = None

class MLPolicyEngine:
    """ML-powered policy engine for intelligent governance"""
    
    def __init__(self, repository: SemanticRepository):
        self.repository = repository
        self.decision_history: List[Dict[str, Any]] = []
        # In production, this would load a trained ML model
        self.model = None  # Placeholder for ML model
    
    async def evaluate_operation(self, context: OperationContext) -> PolicyDecision:
        """Evaluate whether an operation should be allowed"""
        # For now, implement rule-based logic
        # In production, this would use ML model inference
        
        # Get content model for context
        try:
            model = self.repository.get_content_model(context.resource)
        except ValueError:
            return PolicyDecision(
                allowed=False,
                confidence=1.0,
                explanation=f"Unknown resource: {context.resource}"
            )
        
        # Apply semantic-aware policies
        decision = self._apply_semantic_policies(context, model)
        
        # Log decision for learning
        self.decision_history.append({
            "context": context.dict(),
            "decision": decision.dict(),
            "timestamp": datetime.now()
        })
        
        return decision
    
    def _apply_semantic_policies(self, context: OperationContext, 
                                model: ContentModel) -> PolicyDecision:
        """Apply semantic and contextual policy rules"""
        
        # Check field-level privacy restrictions
        if context.operation == "read" and context.data:
            for field_name in context.data.keys():
                field = next((f for f in model.fields if f.name == field_name), None)
                if field and field.privacy_level == "restricted":
                    return PolicyDecision(
                        allowed=False,
                        confidence=0.9,
                        explanation=f"Field {field_name} requires elevated permissions"
                    )
        
        # Check business rule compliance
        if context.operation in ["write", "update"] and context.data:
            for field in model.fields:
                if "required" in field.business_rules:
                    if field.name not in context.data or not context.data[field.name]:
                        return PolicyDecision(
                            allowed=False,
                            confidence=0.95,
                            explanation=f"Required field {field.name} is missing"
                        )
        
        # Default allow with medium confidence
        return PolicyDecision(
            allowed=True,
            confidence=0.7,
            explanation="Operation appears safe based on current policies"
        )
    
    def get_policy_insights(self) -> Dict[str, Any]:
        """Return insights about policy decisions for analytics"""
        if not self.decision_history:
            return {"total_decisions": 0}
        
        total = len(self.decision_history)
        allowed = sum(1 for d in self.decision_history if d["decision"]["allowed"])
        
        return {
            "total_decisions": total,
            "approval_rate": allowed / total,
            "recent_decisions": self.decision_history[-10:],
            "common_denial_reasons": self._analyze_denial_patterns()
        }
    
    def _analyze_denial_patterns(self) -> Dict[str, int]:
        """Analyze patterns in policy denials"""
        patterns = {}
        for decision in self.decision_history:
            if not decision["decision"]["allowed"]:
                reason = decision["decision"]["explanation"]
                patterns[reason] = patterns.get(reason, 0) + 1
        return patterns

# =====================================
# Analytics Layer
# =====================================

class AnalyticsEngine:
    """Comprehensive analytics for the semantic CMS"""
    
    def __init__(self, repository: SemanticRepository, policy_engine: MLPolicyEngine):
        self.repository = repository
        self.policy_engine = policy_engine
        self.metrics = {}
    
    async def collect_metrics(self):
        """Collect system-wide metrics"""
        self.metrics.update({
            "timestamp": datetime.now(),
            "repository_stats": self._get_repository_stats(),
            "policy_insights": self.policy_engine.get_policy_insights(),
            "performance_metrics": self._get_performance_metrics(),
            "content_evolution": self._analyze_content_evolution()
        })
    
    def _get_repository_stats(self) -> Dict[str, Any]:
        """Get repository statistics"""
        try:
            # Count records across all content models
            tables = self.repository.db.execute("""
                SELECT table_name, estimated_size 
                FROM duckdb_tables() 
                WHERE table_type = 'VIEW'
            """).fetchall()
            
            return {
                "content_models": len(tables),
                "table_stats": [{"name": t[0], "size": t[1]} for t in tables]
            }
        except Exception as e:
            return {"error": str(e)}
    
    def _get_performance_metrics(self) -> Dict[str, Any]:
        """Analyze query performance"""
        # In production, this would analyze query logs
        return {
            "avg_query_time": "45ms",
            "cache_hit_rate": 0.85,
            "most_queried_models": ["persons", "notes"]
        }
    
    def _analyze_content_evolution(self) -> Dict[str, Any]:
        """Analyze how content patterns are evolving"""
        # This would analyze trends in data patterns over time
        return {
            "schema_changes": 0,
            "new_semantic_patterns": [],
            "data_quality_trends": "improving"
        }
    
    def get_dashboard_data(self) -> Dict[str, Any]:
        """Return data for analytics dashboard"""
        return self.metrics

# =====================================
# MCP Interface Layer
# =====================================

class MCPCapability(BaseModel):
    """MCP capability definition"""
    name: str
    description: str
    parameters: Dict[str, Any]
    returns: Dict[str, Any]

class MCPInterface:
    """Model Context Protocol interface for AI agents"""
    
    def __init__(self, repository: SemanticRepository, policy_engine: MLPolicyEngine):
        self.repository = repository
        self.policy_engine = policy_engine
    
    def get_capabilities(self) -> List[MCPCapability]:
        """Return available capabilities for AI agents"""
        return [
            MCPCapability(
                name="discover_content_models",
                description="Discover available content models and their semantic definitions",
                parameters={},
                returns={"content_models": "List[ContentModel]"}
            ),
            MCPCapability(
                name="query_semantic_data",
                description="Query data with semantic understanding",
                parameters={
                    "query": "SQL query string",
                    "context": "Optional context for governance"
                },
                returns={"data": "DataFrame", "metadata": "Dict"}
            ),
            MCPCapability(
                name="validate_operation",
                description="Check if an operation is allowed under current policies",
                parameters={
                    "operation": "OperationContext"
                },
                returns={"decision": "PolicyDecision"}
            )
        ]
    
    async def execute_capability(self, capability_name: str, 
                                parameters: Dict[str, Any],
                                user_context: str) -> Dict[str, Any]:
        """Execute a capability request from an AI agent"""
        
        if capability_name == "discover_content_models":
            schema_files = list(self.repository.schema_path.glob("*.json"))
            models = []
            for file in schema_files:
                with open(file, 'r') as f:
                    models.append(json.load(f))
            return {"content_models": models}
        
        elif capability_name == "query_semantic_data":
            # Check policy first
            context = OperationContext(
                user_id=user_context,
                operation="read",
                resource="query",
                data={"query": parameters.get("query")}
            )
            
            decision = await self.policy_engine.evaluate_operation(context)
            if not decision.allowed:
                raise HTTPException(status_code=403, detail=decision.explanation)
            
            # Execute query
            result = self.repository.query(parameters["query"])
            return {
                "data": result.to_dict("records"),
                "metadata": {
                    "rows": len(result),
                    "columns": list(result.columns),
                    "policy_confidence": decision.confidence
                }
            }
        
        elif capability_name == "validate_operation":
            context = OperationContext(**parameters["operation"])
            decision = await self.policy_engine.evaluate_operation(context)
            return {"decision": decision.dict()}
        
        else:
            raise ValueError(f"Unknown capability: {capability_name}")

# =====================================
# FastAPI Application
# =====================================

# Global instances
repository = None
policy_engine = None
analytics_engine = None
mcp_interface = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize services on startup"""
    global repository, policy_engine, analytics_engine, mcp_interface
    
    # Initialize core services
    repository = SemanticRepository("./semantic_cms_data")
    policy_engine = MLPolicyEngine(repository)
    analytics_engine = AnalyticsEngine(repository, policy_engine)
    mcp_interface = MCPInterface(repository, policy_engine)
    
    # Start analytics collection
    asyncio.create_task(periodic_analytics_collection())
    
    yield
    
    # Cleanup on shutdown
    if repository:
        repository.db.close()

app = FastAPI(
    title="Semantic CMS",
    description="AI-native content management with semantic intelligence",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

async def periodic_analytics_collection():
    """Collect analytics metrics periodically"""
    while True:
        await analytics_engine.collect_metrics()
        await asyncio.sleep(60)  # Collect every minute

# =====================================
# API Endpoints
# =====================================

@app.get("/")
async def root():
    return {"message": "Semantic CMS API", "version": "1.0.0"}

@app.post("/content-models/")
async def create_content_model(model: ContentModel):
    """Register a new content model"""
    schema = repository.register_content_model(model)
    return {"message": "Content model registered", "schema_fields": len(schema)}

@app.get("/content-models/")
async def list_content_models():
    """List all available content models"""
    return await mcp_interface.execute_capability("discover_content_models", {}, "system")

@app.post("/data/{content_model}")
async def write_data(content_model: str, data: List[Dict[str, Any]], 
                    user_id: str = "anonymous"):
    """Write data to a content model"""
    context = OperationContext(
        user_id=user_id,
        operation="write",
        resource=content_model,
        data={"records": len(data)}
    )
    
    decision = await policy_engine.evaluate_operation(context)
    if not decision.allowed:
        raise HTTPException(status_code=403, detail=decision.explanation)
    
    repository.write_data(content_model, data)
    return {"message": f"Written {len(data)} records", "confidence": decision.confidence}

@app.post("/query/")
async def query_data(query: str, user_id: str = "anonymous"):
    """Execute a semantic query"""
    result = await mcp_interface.execute_capability(
        "query_semantic_data", 
        {"query": query}, 
        user_id
    )
    return result

@app.get("/mcp/capabilities/")
async def get_mcp_capabilities():
    """Get available MCP capabilities for AI agents"""
    return {"capabilities": [cap.dict() for cap in mcp_interface.get_capabilities()]}

@app.post("/mcp/execute/")
async def execute_mcp_capability(capability_name: str, parameters: Dict[str, Any], 
                                user_id: str = "anonymous"):
    """Execute an MCP capability"""
    return await mcp_interface.execute_capability(capability_name, parameters, user_id)

@app.get("/analytics/dashboard/")
async def get_analytics_dashboard():
    """Get analytics dashboard data"""
    return analytics_engine.get_dashboard_data()

@app.get("/policy/insights/")
async def get_policy_insights():
    """Get policy engine insights"""
    return policy_engine.get_policy_insights()

# =====================================
# Example Usage
# =====================================

if __name__ == "__main__":
    import uvicorn
    
    # Example content model
    example_model = ContentModel(
        name="persons",
        version="1.0",
        fields=[
            SemanticField(
                name="id",
                data_type="string",
                semantic_type="unique_identifier",
                privacy_level="internal",
                business_rules=["required", "unique"],
                description="Unique person identifier"
            ),
            SemanticField(
                name="name",
                data_type="string",
                semantic_type="personal_identifier",
                privacy_level="sensitive",
                business_rules=["required"],
                description="Person's full name"
            ),
            SemanticField(
                name="email",
                data_type="string",
                semantic_type="contact_information",
                privacy_level="sensitive",
                business_rules=["unique"],
                validation_patterns=["email_format"],
                description="Primary email address"
            )
        ],
        relationships={
            "notes": {"type": "one_to_many", "foreign_key": "person_id"}
        },
        governance_rules={
            "retention_period": "7_years",
            "deletion_policy": "cascade_to_notes"
        },
        created_at=datetime.now(),
        updated_at=datetime.now()
    )
    
    print("Starting Semantic CMS...")
    print("Example content model:", example_model.name)
    
    uvicorn.run(app, host="0.0.0.0", port=8000)