"""
Agent Runtime Management and Inspection Endpoints.
"""

from typing import List
from fastapi import APIRouter
from app.agents.registry import agent_registry
from app.schemas.agent import AgentMetadata

router = APIRouter()


@router.get("", response_model=List[AgentMetadata])
async def list_registered_agents():
    """Retrieve metadata and contract schemas for all registered agents."""
    return agent_registry.list_agents()
