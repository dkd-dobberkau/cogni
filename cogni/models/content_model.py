"""Content model definitions with semantic metadata."""

from datetime import datetime
from typing import Any, Dict, List

from pydantic import BaseModel

from .semantic_field import SemanticField


class ContentModel(BaseModel):
    """Complete content model definition."""

    name: str
    version: str
    fields: List[SemanticField]
    relationships: Dict[str, Any]
    governance_rules: Dict[str, Any]
    created_at: datetime
    updated_at: datetime
