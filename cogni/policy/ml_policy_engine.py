"""ML-powered policy engine for intelligent governance."""

from datetime import datetime
from typing import Any, Dict, List, Optional

from ..models.content_model import ContentModel
from ..models.policy_models import OperationContext, PolicyDecision
from ..repository.semantic_repository import SemanticRepository


class MLPolicyEngine:
    """ML-powered policy engine for intelligent governance."""

    def __init__(self, repository: SemanticRepository):
        self.repository = repository
        self.decision_history: List[Dict[str, Any]] = []
        # In production, this would load a trained ML model
        self.model = None  # Placeholder for ML model

    async def evaluate_operation(self, context: OperationContext) -> PolicyDecision:
        """Evaluate whether an operation should be allowed."""
        # For now, implement rule-based logic
        # In production, this would use ML model inference

        # Get content model for context
        try:
            model = self.repository.get_content_model(context.resource)
        except ValueError:
            # For query operations or unknown resources, allow with lower confidence
            if context.operation == "read" and context.resource in ["query"]:
                return PolicyDecision(
                    allowed=True,
                    confidence=0.5,
                    explanation="Generic query operation allowed",
                )
            return PolicyDecision(
                allowed=False,
                confidence=1.0,
                explanation=f"Unknown resource: {context.resource}",
            )

        # Apply semantic-aware policies
        decision = self._apply_semantic_policies(context, model)

        # Log decision for learning
        self.decision_history.append(
            {
                "context": context.dict(),
                "decision": decision.dict(),
                "timestamp": datetime.now().isoformat(),
            }
        )

        return decision

    def _apply_semantic_policies(
        self, context: OperationContext, model: ContentModel
    ) -> PolicyDecision:
        """Apply semantic and contextual policy rules."""

        # Check field-level privacy restrictions
        if context.operation == "read" and context.data:
            for field_name in context.data.keys():
                field = next((f for f in model.fields if f.name == field_name), None)
                if field and field.privacy_level == "restricted":
                    # Check if user has elevated permissions (simplified for now)
                    if not self._has_elevated_permissions(context.user_id):
                        return PolicyDecision(
                            allowed=False,
                            confidence=0.9,
                            explanation=f"Field {field_name} requires elevated permissions",
                            suggested_alternatives=[
                                "Request access from administrator"
                            ],
                        )

        # Check business rule compliance for write operations
        # Note: Detailed data validation happens in the repository layer
        # Here we only check operation-level policies
        if context.operation in ["write", "update"] and context.data:
            # Check if this is a bulk operation that might exceed limits
            if "records" in context.data and context.data["records"] > 1000:
                return PolicyDecision(
                    allowed=False,
                    confidence=0.8,
                    explanation="Bulk write operations limited to 1000 records",
                    suggested_alternatives=["Split into smaller batches"],
                )

        # Check delete operations
        if context.operation == "delete":
            # Check if user can delete this resource
            if not self._can_delete_resource(context.user_id, context.resource):
                return PolicyDecision(
                    allowed=False,
                    confidence=0.85,
                    explanation="Insufficient permissions to delete this resource",
                    suggested_alternatives=[
                        "Archive the resource instead",
                        "Contact resource owner",
                    ],
                )

        # Default allow with medium confidence
        return PolicyDecision(
            allowed=True,
            confidence=0.7,
            explanation="Operation appears safe based on current policies",
        )

    def _has_elevated_permissions(self, user_id: str) -> bool:
        """Check if user has elevated permissions."""
        # Simplified check - in production would check actual permissions
        return user_id in ["admin", "system", "elevated_user"]

    def _can_delete_resource(self, user_id: str, resource: str) -> bool:
        """Check if user can delete a resource."""
        # Simplified check - in production would check ownership and permissions
        return user_id in ["admin", "system"] or resource.startswith("temp_")

    def _log_sensitive_access(self, context: OperationContext, field_name: str):
        """Log access to sensitive data for audit."""
        # In production, this would write to audit log
        pass

    def get_policy_insights(self) -> Dict[str, Any]:
        """Return insights about policy decisions for analytics."""
        if not self.decision_history:
            return {"total_decisions": 0}

        total = len(self.decision_history)
        allowed = sum(1 for d in self.decision_history if d["decision"]["allowed"])

        # Calculate confidence distribution
        confidence_scores = [d["decision"]["confidence"] for d in self.decision_history]
        avg_confidence = (
            sum(confidence_scores) / len(confidence_scores) if confidence_scores else 0
        )

        return {
            "total_decisions": total,
            "approval_rate": allowed / total if total > 0 else 0,
            "average_confidence": avg_confidence,
            "recent_decisions": self.decision_history[-10:],
            "common_denial_reasons": self._analyze_denial_patterns(),
            "operations_by_type": self._count_operations_by_type(),
        }

    def _analyze_denial_patterns(self) -> Dict[str, int]:
        """Analyze patterns in policy denials."""
        patterns = {}
        for decision in self.decision_history:
            if not decision["decision"]["allowed"]:
                reason = decision["decision"]["explanation"]
                patterns[reason] = patterns.get(reason, 0) + 1
        return patterns

    def _count_operations_by_type(self) -> Dict[str, int]:
        """Count operations by type."""
        operations = {}
        for decision in self.decision_history:
            op_type = decision["context"]["operation"]
            operations[op_type] = operations.get(op_type, 0) + 1
        return operations

    def train_on_feedback(
        self, decision_id: str, was_correct: bool, feedback: Optional[str] = None
    ):
        """Train the model based on feedback (placeholder for ML training)."""
        # In production, this would update the ML model based on feedback
        pass
