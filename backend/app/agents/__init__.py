"""SentinelX Agent Runtime Package."""

from app.agents.base import BaseAgent
from app.agents.registry import AgentRegistry, agent_registry
from app.agents.ingestion import IngestionAgent
from app.agents.vendor import VendorIdentificationAgent
from app.agents.normalization import NormalizationAgent
from app.agents.compliance import ComplianceAgent
from app.agents.orchestrator import OrchestratorAgent
from app.agents.risk import RiskAgent
from app.agents.verifier import AdversarialVerifierAgent
from app.agents.remediation import RemediationAgent
from app.agents.training import TrainingAgent, training_agent
from app.agents.reporting import ReportingAgent, reporting_agent
from app.agents.copilot import SentinelXCopilotAgent, copilot_agent

# Auto-register all core agents including Copilot Control Plane
agent_registry.register(IngestionAgent)
agent_registry.register(VendorIdentificationAgent)
agent_registry.register(NormalizationAgent)
agent_registry.register(ComplianceAgent)
agent_registry.register(OrchestratorAgent)
agent_registry.register(RiskAgent)
agent_registry.register(AdversarialVerifierAgent)
agent_registry.register(RemediationAgent)
agent_registry.register(TrainingAgent)
agent_registry.register(ReportingAgent)
agent_registry.register(SentinelXCopilotAgent)

__all__ = [
    "BaseAgent",
    "AgentRegistry",
    "agent_registry",
    "IngestionAgent",
    "VendorIdentificationAgent",
    "NormalizationAgent",
    "ComplianceAgent",
    "OrchestratorAgent",
    "RiskAgent",
    "AdversarialVerifierAgent",
    "RemediationAgent",
    "TrainingAgent",
    "training_agent",
    "ReportingAgent",
    "reporting_agent",
    "SentinelXCopilotAgent",
    "copilot_agent",
]
