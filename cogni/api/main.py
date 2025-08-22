"""Main FastAPI application for Cogni semantic CMS."""

import asyncio
from contextlib import asynccontextmanager
from typing import Any, Dict, List

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from ..analytics.analytics_engine import AnalyticsEngine
from ..mcp.interface import MCPInterface
from ..models.content_model import ContentModel
from ..models.policy_models import OperationContext
from ..policy.ml_policy_engine import MLPolicyEngine
from ..repository.semantic_repository import SemanticRepository

# Global instances
repository = None
policy_engine = None
analytics_engine = None
mcp_interface = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize services on startup."""
    global repository, policy_engine, analytics_engine, mcp_interface

    # Initialize core services
    repository = SemanticRepository("./semantic_cms_data")
    policy_engine = MLPolicyEngine(repository)
    analytics_engine = AnalyticsEngine(repository, policy_engine)
    mcp_interface = MCPInterface(repository, policy_engine)

    # Start analytics collection
    analytics_task = asyncio.create_task(periodic_analytics_collection())

    yield

    # Cleanup on shutdown
    analytics_task.cancel()
    if repository:
        repository.close()


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    app = FastAPI(
        title="Cogni Semantic CMS",
        description="AI-native content management with semantic intelligence and governance",
        version="1.0.0",
        lifespan=lifespan,
        docs_url="/docs",
        redoc_url="/redoc",
    )

    # Add CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Configure appropriately for production
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    return app


app = create_app()


async def periodic_analytics_collection():
    """Collect analytics metrics periodically."""
    while True:
        try:
            await analytics_engine.collect_metrics()
            await asyncio.sleep(60)  # Collect every minute
        except asyncio.CancelledError:
            break
        except Exception as e:
            print(f"Error collecting analytics: {e}")
            await asyncio.sleep(60)


# Dependency to get current user (simplified for now)
async def get_current_user() -> str:
    """Get current user context (placeholder implementation)."""
    # In production, this would validate JWT tokens, API keys, etc.
    return "anonymous"


# Root endpoint
@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "message": "Cogni Semantic CMS API",
        "version": "1.0.0",
        "description": "AI-native content management with semantic intelligence",
        "docs": "/docs",
        "health": "/health",
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    try:
        # Test repository connection
        repository.db.execute("SELECT 1").fetchone()

        # Get basic system health
        health_data = analytics_engine.metrics.get("system_health", {})

        return {
            "status": "healthy",
            "timestamp": analytics_engine.metrics.get("timestamp"),
            "system_health": health_data,
            "services": {
                "repository": "ok",
                "policy_engine": "ok",
                "analytics": "ok",
                "mcp_interface": "ok",
            },
        }
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Service unhealthy: {str(e)}")


# Content Model Management
@app.post("/content-models/")
async def create_content_model(
    model: ContentModel, current_user: str = Depends(get_current_user)
):
    """Register a new content model with semantic metadata."""
    try:
        # Check policy for content model creation
        context = OperationContext(
            user_id=current_user,
            operation="write",
            resource="content_models",
            data={"model_name": model.name},
        )

        decision = await policy_engine.evaluate_operation(context)
        if not decision.allowed:
            raise HTTPException(
                status_code=403,
                detail={
                    "error": decision.explanation,
                    "suggestions": decision.suggested_alternatives,
                },
            )

        schema = repository.register_content_model(model)

        return {
            "message": f"Content model '{model.name}' registered successfully",
            "model_name": model.name,
            "version": model.version,
            "fields_count": len(schema),
            "policy_confidence": decision.confidence,
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/content-models/")
async def list_content_models(current_user: str = Depends(get_current_user)):
    """List all available content models."""
    try:
        result = await mcp_interface.execute_capability(
            "discover_content_models", {}, current_user
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/content-models/{model_name}")
async def get_content_model_metadata(
    model_name: str, current_user: str = Depends(get_current_user)
):
    """Get semantic metadata for a specific content model."""
    try:
        result = await mcp_interface.execute_capability(
            "get_semantic_metadata", {"content_model": model_name}, current_user
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))


# Data Operations
@app.post("/data/{content_model}")
async def write_data(
    content_model: str,
    data: List[Dict[str, Any]],
    current_user: str = Depends(get_current_user),
):
    """Write data to a content model with semantic validation."""
    try:
        # Policy check
        context = OperationContext(
            user_id=current_user,
            operation="write",
            resource=content_model,
            data={"records_count": len(data)},
        )

        decision = await policy_engine.evaluate_operation(context)
        if not decision.allowed:
            raise HTTPException(
                status_code=403,
                detail={
                    "error": decision.explanation,
                    "suggestions": decision.suggested_alternatives,
                },
            )

        # Write data
        repository.write_data(content_model, data)

        # Log performance
        analytics_engine.log_performance(
            operation="write_data",
            duration_ms=50,  # Would measure actual duration
            model=content_model,
        )

        return {
            "message": f"Successfully wrote {len(data)} records to {content_model}",
            "records_count": len(data),
            "content_model": content_model,
            "policy_confidence": decision.confidence,
        }

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/query/")
async def query_data(query: str, current_user: str = Depends(get_current_user)):
    """Execute a semantic query with governance checks."""
    try:
        result = await mcp_interface.execute_capability(
            "query_semantic_data", {"query": query}, current_user
        )

        # Log performance
        analytics_engine.log_performance(
            operation="query",
            duration_ms=45,  # Would measure actual duration
            cache_hit=False,
        )

        return result

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# MCP (Model Context Protocol) Endpoints
@app.get("/mcp/capabilities/")
async def get_mcp_capabilities():
    """Get available MCP capabilities for AI agents."""
    capabilities = mcp_interface.get_capabilities()
    return {
        "capabilities": [cap.dict() for cap in capabilities],
        "total_capabilities": len(capabilities),
        "description": "Available capabilities for AI agent integration",
    }


@app.post("/mcp/execute/")
async def execute_mcp_capability(
    capability_name: str,
    parameters: Dict[str, Any],
    current_user: str = Depends(get_current_user),
):
    """Execute an MCP capability request."""
    try:
        result = await mcp_interface.execute_capability(
            capability_name, parameters, current_user
        )
        return {
            "capability": capability_name,
            "result": result,
            "user_context": current_user,
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/mcp/validate/")
async def validate_operation(
    operation: Dict[str, Any], current_user: str = Depends(get_current_user)
):
    """Validate if an operation is allowed under current policies."""
    try:
        result = await mcp_interface.execute_capability(
            "validate_operation", {"operation": operation}, current_user
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/mcp/suggest-query/")
async def suggest_query(
    intent: str,
    content_model: str = None,
    current_user: str = Depends(get_current_user),
):
    """Get AI-friendly query suggestions based on intent."""
    try:
        result = await mcp_interface.execute_capability(
            "suggest_query",
            {"intent": intent, "content_model": content_model},
            current_user,
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Analytics and Monitoring
@app.get("/analytics/dashboard/")
async def get_analytics_dashboard():
    """Get comprehensive analytics dashboard data."""
    try:
        dashboard_data = analytics_engine.get_dashboard_data()
        return dashboard_data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/analytics/metrics/")
async def get_system_metrics():
    """Get current system metrics."""
    return {
        "current_metrics": analytics_engine.metrics,
        "collection_time": analytics_engine.metrics.get("timestamp"),
        "history_entries": len(analytics_engine.metrics_history),
    }


@app.get("/policy/insights/")
async def get_policy_insights():
    """Get policy engine insights and decision patterns."""
    try:
        insights = policy_engine.get_policy_insights()
        return {
            "policy_insights": insights,
            "summary": {
                "total_decisions": insights.get("total_decisions", 0),
                "approval_rate": insights.get("approval_rate", 0),
                "average_confidence": insights.get("average_confidence", 0),
            },
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/system/status/")
async def get_system_status():
    """Get detailed system status information."""
    try:
        return {
            "repository": {
                "connection": "ok",
                "data_path": str(repository.data_path),
                "schema_path": str(repository.schema_path),
            },
            "policy_engine": {
                "decisions_logged": len(policy_engine.decision_history),
                "model_loaded": policy_engine.model is not None,
            },
            "analytics": {
                "metrics_collected": analytics_engine.metrics != {},
                "performance_logs": len(analytics_engine.performance_logs),
            },
            "mcp_interface": {
                "capabilities_count": len(mcp_interface.get_capabilities())
            },
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "cogni.api.main:app", host="0.0.0.0", port=8000, reload=True, log_level="info"
    )
