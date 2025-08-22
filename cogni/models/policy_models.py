"""Policy and governance models."""

from typing import Dict, Any, Optional, List
from datetime import datetime
from pydantic import BaseModel, Field


class OperationContext(BaseModel):
    """Context for policy decisions."""
    
    user_id: str
    operation: str  # "read", "write", "delete", "update"
    resource: str
    data: Optional[Dict[str, Any]] = None
    timestamp: datetime = Field(default_factory=datetime.now)


class PolicyDecision(BaseModel):
    """Result of a policy decision."""
    
    allowed: bool
    confidence: float
    explanation: str
    suggested_alternatives: Optional[List[str]] = None