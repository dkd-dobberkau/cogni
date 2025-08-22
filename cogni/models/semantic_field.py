"""Semantic field definitions for content models."""

from typing import List, Optional
from pydantic import BaseModel


class SemanticField(BaseModel):
    """Rich semantic metadata for fields."""
    
    name: str
    data_type: str
    semantic_type: str  # e.g., "personal_identifier", "temporal_marker"
    privacy_level: str  # "public", "internal", "sensitive", "restricted"
    business_rules: List[str]
    validation_patterns: List[str] = []
    relationship_semantics: Optional[str] = None
    cultural_considerations: Optional[str] = None
    description: str