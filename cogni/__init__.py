"""Cogni - AI-native semantic content management system."""

__version__ = "1.0.0"
__author__ = "Cogni Team"
__description__ = (
    "AI-native content management with semantic intelligence and governance"
)

from .analytics.analytics_engine import AnalyticsEngine
from .mcp.interface import MCPInterface
from .models.content_model import ContentModel
from .models.mcp_models import MCPCapability
from .models.policy_models import OperationContext, PolicyDecision
from .models.semantic_field import SemanticField
from .policy.ml_policy_engine import MLPolicyEngine
from .repository.semantic_repository import SemanticRepository

__all__ = [
    # Core components
    "SemanticRepository",
    "MLPolicyEngine",
    "MCPInterface",
    "AnalyticsEngine",
    # Models
    "ContentModel",
    "SemanticField",
    "OperationContext",
    "PolicyDecision",
    "MCPCapability",
    # Metadata
    "__version__",
    "__author__",
    "__description__",
]
