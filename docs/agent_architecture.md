# SentinelX Agent Architecture & Contracts

## 1. Agent Contract Specification
Every agent operating inside the SentinelX runtime must adhere to the standardized `BaseAgent` contract (`backend/app/agents/base.py`):

```python
class BaseAgent(ABC):
    name: str
    version: str
    role: str
    description: str
    input_schema: Type[BaseModel]
    output_schema: Type[BaseModel]

    async def run(self, input_data: BaseModel, audit_id: Optional[str] = None) -> AgentResult:
        ...

    async def execute(self, raw_input: Dict[str, Any], audit_id: Optional[str] = None) -> AgentResult:
        ...

    async def health_check(self) -> Dict[str, Any]:
        ...
```

### Agent Execution Telemetry (`AgentResult`)
Every execution returns an `AgentResult` object containing:
- `agent_name`: Name of the executing agent.
- `status`: Execution status (`completed`, `failed`, `waiting_approval`).
- `confidence`: Confidence score in [0.0, 1.0].
- `decision_summary`: Explainable, human-readable rationale for decisions made.
- `data`: Validated structured output payload.
- `evidence_refs`: Array of line-level evidence references (e.g. `["EV-101", "EV-104"]`).
- `tool_calls`: Log of deterministic tool invocations.
- `duration_ms`: Execution duration in milliseconds.
- `provider` & `model`: Active LLM provider and model identifier.

> **CRITICAL SECURITY & AUDIT RULE**: Private chain-of-thought tokens are never stored in databases or shown in the UI. Only clean, explainable decision summaries and evidence linkages are retained.

---

## 2. Core Agent Roles & Pipeline Stages

1. **OrchestratorAgent**: Receives audit request, prepares execution plan, manages dependencies, dispatches agents, tracks state transitions.
2. **VendorIdentificationAgent**: Determines hardware vendor, device family, operating system, and software version with confidence scoring.
3. **ConfigurationIntelligenceAgent**: Parses raw configuration files into structured Abstract Syntax Trees (ASTs) while maintaining line-level evidence references.
4. **NormalizationAgent**: Maps vendor-specific configuration parameters into the unified `NormalizedSecurityConfig` schema.
5. **UnknownPatternAgent**: Identifies unrecognized syntax and suggests candidate semantic classifications for human training.
6. **ComplianceAgent**: Executes deterministic rule evaluations against normalized configuration fields.
7. **RiskAgent**: Computes contextual risk severity, likelihood, and business impact based on device criticality and network exposure.
8. **AdversarialVerifierAgent**: Core innovation that actively attempts to disprove findings by checking compensating controls and surrounding context.
9. **RemediationAgent**: Generates vendor-specific CLI configuration scripts, rollback procedures, and verification commands.
10. **ValidationAgent**: Simulates remediation scripts to prevent operational disruption, syntax errors, or conflicting access controls.
11. **HumanApprovalAgent**: SecOps authorization gateway before any high-risk remediation is sealed.
12. **ReportAgent**: Compiles device audit summaries, framework compliance rates, and evidence matrices into PDF/JSON.
13. **LearningMemoryAgent**: Manages learned vendor mappings, versioning, confidence scoring, and provenance.
