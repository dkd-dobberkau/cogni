"""MCP (Model Context Protocol) models."""

from typing import Any, Dict

from pydantic import BaseModel


class MCPCapability(BaseModel):
    """MCP capability definition."""

    name: str
    description: str
    parameters: Dict[str, Any]
    returns: Dict[str, Any]
