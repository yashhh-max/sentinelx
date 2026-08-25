"""
Agent Registry for dynamic discovery, lifecycle management, and lookup.
"""

from typing import Dict, List, Optional, Type
from app.agents.base import BaseAgent
from app.schemas.agent import AgentMetadata
import logging

logger = logging.getLogger(__name__)


class AgentRegistry:
    """Registry maintaining registered agents in the SentinelX Agent Runtime."""

    def __init__(self):
        self._agents: Dict[str, Type[BaseAgent]] = {}
        self._instances: Dict[str, BaseAgent] = {}

    def register(self, agent_cls: Type[BaseAgent]) -> None:
        """Register an agent class."""
        self._agents[agent_cls.name] = agent_cls
        logger.info(f"Registered agent: {agent_cls.name} (v{agent_cls.version})")

    def get_agent_class(self, name: str) -> Optional[Type[BaseAgent]]:
        """Retrieve agent class by name."""
        return self._agents.get(name)

    def get_agent(self, name: str) -> Optional[BaseAgent]:
        """Retrieve or instantiate an agent singleton."""
        if name not in self._instances:
            cls = self.get_agent_class(name)
            if cls:
                self._instances[name] = cls()
        return self._instances.get(name)

    def list_agents(self) -> List[AgentMetadata]:
        """List metadata for all registered agents."""
        metadata_list = []
        for name, cls in self._agents.items():
            agent_instance = self.get_agent(name)
            if agent_instance:
                metadata_list.append(agent_instance.get_metadata())
        return metadata_list


agent_registry = AgentRegistry()
