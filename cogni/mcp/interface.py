"""Model Context Protocol interface for AI agents."""

import json
from typing import Any, Dict, List

from fastapi import HTTPException

from ..models.mcp_models import MCPCapability
from ..models.policy_models import OperationContext
from ..policy.ml_policy_engine import MLPolicyEngine
from ..repository.semantic_repository import SemanticRepository


class MCPInterface:
    """Model Context Protocol interface for AI agents."""

    def __init__(self, repository: SemanticRepository, policy_engine: MLPolicyEngine):
        self.repository = repository
        self.policy_engine = policy_engine

    def get_capabilities(self) -> List[MCPCapability]:
        """Return available capabilities for AI agents."""
        return [
            MCPCapability(
                name="discover_content_models",
                description="Discover available content models and their semantic definitions",
                parameters={},
                returns={"content_models": "List[ContentModel]"},
            ),
            MCPCapability(
                name="query_semantic_data",
                description="Query data with semantic understanding",
                parameters={
                    "query": "SQL query string",
                    "context": "Optional context for governance",
                },
                returns={"data": "DataFrame", "metadata": "Dict"},
            ),
            MCPCapability(
                name="validate_operation",
                description="Check if an operation is allowed under current policies",
                parameters={"operation": "OperationContext"},
                returns={"decision": "PolicyDecision"},
            ),
            MCPCapability(
                name="get_semantic_metadata",
                description="Get semantic metadata for a content model",
                parameters={"content_model": "Name of the content model"},
                returns={"metadata": "Dict"},
            ),
            MCPCapability(
                name="suggest_query",
                description="Get AI-friendly query suggestions based on content models",
                parameters={
                    "intent": "What the AI agent wants to accomplish",
                    "content_model": "Optional specific content model",
                },
                returns={"suggestions": "List[str]", "explanations": "List[str]"},
            ),
        ]

    async def execute_capability(
        self, capability_name: str, parameters: Dict[str, Any], user_context: str
    ) -> Dict[str, Any]:
        """Execute a capability request from an AI agent."""

        if capability_name == "discover_content_models":
            return await self._discover_content_models()

        elif capability_name == "query_semantic_data":
            return await self._query_semantic_data(parameters, user_context)

        elif capability_name == "validate_operation":
            return await self._validate_operation(parameters)

        elif capability_name == "get_semantic_metadata":
            return await self._get_semantic_metadata(parameters)

        elif capability_name == "suggest_query":
            return await self._suggest_query(parameters)

        else:
            raise ValueError(f"Unknown capability: {capability_name}")

    async def _discover_content_models(self) -> Dict[str, Any]:
        """Discover all available content models."""
        schema_files = list(self.repository.schema_path.glob("*.json"))
        models = []

        for file in schema_files:
            with open(file) as f:
                model_data = json.load(f)
                # Add file metadata
                model_data["file_path"] = str(file)
                model_data["file_size"] = file.stat().st_size
                models.append(model_data)

        # Group by model name to show versions
        models_by_name = {}
        for model in models:
            name = model["name"]
            if name not in models_by_name:
                models_by_name[name] = []
            models_by_name[name].append(
                {
                    "version": model["version"],
                    "created_at": model["created_at"],
                    "fields_count": len(model["fields"]),
                    "relationships": model.get("relationships", {}),
                }
            )

        return {
            "content_models": models,
            "summary": {
                "total_models": len(models_by_name),
                "models_by_name": models_by_name,
            },
        }

    async def _query_semantic_data(
        self, parameters: Dict[str, Any], user_context: str
    ) -> Dict[str, Any]:
        """Execute a semantic query with policy checks."""
        # Check policy first - extract table name from query if possible
        query = parameters.get("query", "")
        resource = "query"  # Default resource name for queries

        # Try to extract table name from simple SELECT queries
        import re

        table_match = re.search(r"FROM\s+(\w+)", query, re.IGNORECASE)
        if table_match:
            resource = table_match.group(1)

        context = OperationContext(
            user_id=user_context,
            operation="read",
            resource=resource,
            data={"query": query},
        )

        decision = await self.policy_engine.evaluate_operation(context)
        if not decision.allowed:
            raise HTTPException(
                status_code=403,
                detail={
                    "error": decision.explanation,
                    "suggestions": decision.suggested_alternatives,
                },
            )

        # Execute query
        try:
            result = self.repository.query(parameters["query"])

            # Extract semantic metadata from results if available
            semantic_info = self._extract_semantic_info(result)

            return {
                "data": result.to_dict("records"),
                "metadata": {
                    "rows": len(result),
                    "columns": list(result.columns),
                    "policy_confidence": decision.confidence,
                    "semantic_info": semantic_info,
                },
            }
        except Exception as e:
            return {
                "error": str(e),
                "metadata": {"policy_confidence": decision.confidence},
            }

    async def _validate_operation(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Validate if an operation is allowed."""
        context = OperationContext(**parameters["operation"])
        decision = await self.policy_engine.evaluate_operation(context)

        return {
            "decision": decision.dict(),
            "context_summary": {
                "user": context.user_id,
                "operation": context.operation,
                "resource": context.resource,
                "timestamp": context.timestamp.isoformat(),
            },
        }

    async def _get_semantic_metadata(
        self, parameters: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Get semantic metadata for a content model."""
        content_model = parameters.get("content_model")

        try:
            metadata = self.repository.get_schema_metadata(content_model)

            # Enhance with additional semantic information
            model = self.repository.get_content_model(content_model)

            # Categorize fields by privacy level
            fields_by_privacy = {}
            for field in model.fields:
                level = field.privacy_level
                if level not in fields_by_privacy:
                    fields_by_privacy[level] = []
                fields_by_privacy[level].append(field.name)

            # Identify relationships
            relationships = model.relationships if model.relationships else {}

            return {
                "metadata": metadata,
                "semantic_analysis": {
                    "fields_by_privacy_level": fields_by_privacy,
                    "relationships": relationships,
                    "governance_rules": model.governance_rules,
                    "total_fields": len(model.fields),
                    "required_fields": [
                        f.name for f in model.fields if "required" in f.business_rules
                    ],
                    "unique_fields": [
                        f.name for f in model.fields if "unique" in f.business_rules
                    ],
                },
            }
        except Exception as e:
            return {"error": str(e)}

    async def _suggest_query(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Suggest queries based on intent and available models."""
        intent = parameters.get("intent", "")
        content_model = parameters.get("content_model", None)

        suggestions = []
        explanations = []

        if content_model:
            # Get specific model suggestions
            try:
                model = self.repository.get_content_model(content_model)

                # Basic query
                suggestions.append(f"SELECT * FROM {content_model} LIMIT 10")
                explanations.append(f"Retrieve first 10 records from {content_model}")

                # Count query
                suggestions.append(f"SELECT COUNT(*) as total FROM {content_model}")
                explanations.append(f"Count total records in {content_model}")

                # Query with sensitive fields excluded
                public_fields = [
                    f.name for f in model.fields if f.privacy_level == "public"
                ]
                if public_fields:
                    fields_str = ", ".join(public_fields)
                    suggestions.append(f"SELECT {fields_str} FROM {content_model}")
                    explanations.append(
                        f"Query only public fields from {content_model}"
                    )

            except Exception:
                pass

        # General suggestions based on intent keywords
        if "count" in intent.lower():
            suggestions.append("SELECT COUNT(*) FROM <table_name>")
            explanations.append("Template for counting records")

        if "recent" in intent.lower() or "latest" in intent.lower():
            suggestions.append(
                "SELECT * FROM <table_name> ORDER BY created_at DESC LIMIT 10"
            )
            explanations.append("Template for getting recent records")

        if "aggregate" in intent.lower() or "group" in intent.lower():
            suggestions.append(
                "SELECT <column>, COUNT(*) FROM <table_name> GROUP BY <column>"
            )
            explanations.append("Template for aggregation queries")

        return {
            "suggestions": suggestions,
            "explanations": explanations,
            "note": "Replace <table_name> and <column> with actual values",
        }

    def _extract_semantic_info(self, df) -> Dict[str, Any]:
        """Extract semantic information from query results."""
        # This would analyze the dataframe to provide semantic insights
        semantic_info = {
            "contains_sensitive_data": False,
            "data_categories": [],
            "recommended_privacy_level": "internal",
        }

        # Check column names for sensitive patterns
        sensitive_patterns = ["email", "ssn", "password", "credit", "phone"]
        for col in df.columns:
            if any(pattern in col.lower() for pattern in sensitive_patterns):
                semantic_info["contains_sensitive_data"] = True
                semantic_info["data_categories"].append(f"sensitive:{col}")

        return semantic_info
