"""
Tool Router, Intent Classifier, and Execution Gateway for SentinelX Copilot.
Enforces tool allowlist, RBAC validation, loop detection, and structured tool activity tracing.
"""

import time
import json
import logging
import asyncio
from typing import Any, Callable, Dict, List, Optional, Tuple
from sqlalchemy.ext.asyncio import AsyncSession

from app.copilot.schemas import CopilotIntent, CopilotExecutionMode, ToolActivityRecord
from app.copilot.policy import PolicyEngine, LoopDetector
from app.copilot.tools import CopilotToolSuite
from app.copilot.cache import copilot_cache

logger = logging.getLogger(__name__)


# Explicit allowlist of OpenAI/Nemotron-compatible tool definitions
TOOL_DEFINITIONS = [
    {
        "type": "function",
        "function": {
            "name": "search_audits",
            "description": "Search across network security audits by keyword, status, or vendor.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Search keyword or hostname"},
                    "status": {"type": "string", "description": "Audit status (e.g., COMPLETED, RUNNING)"},
                    "vendor": {"type": "string", "description": "Vendor name (e.g., Cisco, Juniper)"},
                    "limit": {"type": "integer", "description": "Max results to return", "default": 10}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_audit",
            "description": "Retrieve comprehensive audit status, compliance score, and finding counts.",
            "parameters": {
                "type": "object",
                "properties": {
                    "audit_id": {"type": "string", "description": "Unique audit ID (e.g., AUD-DEMO-001)"}
                },
                "required": ["audit_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_findings",
            "description": "Retrieve security findings filtered by audit, severity, or status.",
            "parameters": {
                "type": "object",
                "properties": {
                    "audit_id": {"type": "string", "description": "Optional audit ID"},
                    "severity": {"type": "string", "description": "CRITICAL, HIGH, MEDIUM, or LOW"},
                    "status": {"type": "string", "description": "FAIL or PASS"},
                    "limit": {"type": "integer", "description": "Max findings to return", "default": 20}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_finding",
            "description": "Retrieve detailed finding information, line evidence, and verifier reasoning.",
            "parameters": {
                "type": "object",
                "properties": {
                    "finding_id": {"type": "string", "description": "Finding ID (e.g., FND-0017 or CIS-SSH-001)"},
                    "audit_id": {"type": "string", "description": "Optional associated audit ID"}
                },
                "required": ["finding_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_device",
            "description": "Retrieve device inventory record, vendor, OS version, and criticality.",
            "parameters": {
                "type": "object",
                "properties": {
                    "device_id": {"type": "string", "description": "Unique device ID"},
                    "hostname": {"type": "string", "description": "Device hostname (e.g., Router-17-Core)"}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_devices",
            "description": "Retrieve fleet device inventory with risk scores and criticality.",
            "parameters": {
                "type": "object",
                "properties": {
                    "vendor": {"type": "string", "description": "Optional vendor filter"},
                    "environment": {"type": "string", "description": "production or staging"},
                    "limit": {"type": "integer", "description": "Max devices to return", "default": 10}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_risk_assessment",
            "description": "Retrieve contextual CVSS risk metrics, exposure factors, and blast radius.",
            "parameters": {
                "type": "object",
                "properties": {
                    "audit_id": {"type": "string", "description": "Audit ID to evaluate"},
                    "device_id": {"type": "string", "description": "Optional device ID"}
                },
                "required": ["audit_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_compliance_result",
            "description": "Retrieve deterministic compliance score and rule pass/fail breakdown.",
            "parameters": {
                "type": "object",
                "properties": {
                    "audit_id": {"type": "string", "description": "Audit ID"},
                    "framework": {"type": "string", "description": "CIS, NIST, or ALL"}
                },
                "required": ["audit_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_evidence",
            "description": "Retrieve exact line-numbered source configuration evidence snippet.",
            "parameters": {
                "type": "object",
                "properties": {
                    "audit_id": {"type": "string", "description": "Audit ID"},
                    "finding_id": {"type": "string", "description": "Optional finding ID"},
                    "evidence_ref": {"type": "string", "description": "Evidence ID (e.g., EV-104)"}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_workflow",
            "description": "Retrieve 12-stage multi-agent pipeline execution graph and live node states.",
            "parameters": {
                "type": "object",
                "properties": {
                    "audit_id": {"type": "string", "description": "Audit ID"}
                },
                "required": ["audit_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_agent_run",
            "description": "Retrieve individual agent execution log, confidence score, and decision telemetry.",
            "parameters": {
                "type": "object",
                "properties": {
                    "audit_id": {"type": "string", "description": "Audit ID"},
                    "agent_name": {"type": "string", "description": "Name of agent (e.g., AdversarialVerifierAgent)"}
                },
                "required": ["audit_id", "agent_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_learned_mappings",
            "description": "Retrieve active semantic mappings from the 'Teach Once. Audit Forever' memory store.",
            "parameters": {
                "type": "object",
                "properties": {
                    "vendor": {"type": "string", "description": "Optional vendor filter"},
                    "target_field": {"type": "string", "description": "Canonical field path"}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_remediation_plan",
            "description": "Retrieve vendor-specific CLI remediation commands, reversibility, and blast radius.",
            "parameters": {
                "type": "object",
                "properties": {
                    "finding_id": {"type": "string", "description": "Finding ID (e.g., FND-0017)"},
                    "audit_id": {"type": "string", "description": "Optional audit ID"}
                },
                "required": ["finding_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_validation_result",
            "description": "Retrieve syntax verification and zero-traffic-drop validation outcomes for a fix.",
            "parameters": {
                "type": "object",
                "properties": {
                    "finding_id": {"type": "string", "description": "Finding ID"},
                    "audit_id": {"type": "string", "description": "Optional audit ID"}
                },
                "required": ["finding_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_approval",
            "description": "Retrieve human approval workflow state and audit trail for a proposed remediation.",
            "parameters": {
                "type": "object",
                "properties": {
                    "finding_id": {"type": "string", "description": "Finding ID"},
                    "audit_id": {"type": "string", "description": "Optional audit ID"}
                },
                "required": ["finding_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "verify_audit_chain",
            "description": "Cryptographically recalculate SHA-256 block hash chain and verify zero ledger tampering.",
            "parameters": {
                "type": "object",
                "properties": {
                    "audit_id": {"type": "string", "description": "Audit ID to verify"}
                },
                "required": ["audit_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_report",
            "description": "Retrieve generated CISO executive summary or technical audit report.",
            "parameters": {
                "type": "object",
                "properties": {
                    "audit_id": {"type": "string", "description": "Audit ID"},
                    "report_type": {"type": "string", "description": "CISO_EXECUTIVE or TECHNICAL_DETAILED"}
                },
                "required": ["audit_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_benchmark_summary",
            "description": "Retrieve empirical benchmark accuracy metrics across all tested network vendors.",
            "parameters": {
                "type": "object",
                "properties": {}
            }
        }
    },
    # Action Tools
    {
        "type": "function",
        "function": {
            "name": "simulate_remediation",
            "description": "Simulate remediation application in sandbox environment to test zero-traffic-drop guarantee.",
            "parameters": {
                "type": "object",
                "properties": {
                    "finding_id": {"type": "string", "description": "Finding ID"},
                    "audit_id": {"type": "string", "description": "Optional audit ID"}
                },
                "required": ["finding_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "validate_remediation",
            "description": "Run formal syntax and reversibility validation on a remediation plan.",
            "parameters": {
                "type": "object",
                "properties": {
                    "finding_id": {"type": "string", "description": "Finding ID"},
                    "audit_id": {"type": "string", "description": "Optional audit ID"}
                },
                "required": ["finding_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "request_human_approval",
            "description": "Queue a validated remediation plan for SecOps human approval.",
            "parameters": {
                "type": "object",
                "properties": {
                    "finding_id": {"type": "string", "description": "Finding ID"},
                    "audit_id": {"type": "string", "description": "Optional audit ID"},
                    "notes": {"type": "string", "description": "Optional justification notes"}
                },
                "required": ["finding_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "generate_report",
            "description": "Generate an executive PDF or JSON compliance deliverable.",
            "parameters": {
                "type": "object",
                "properties": {
                    "audit_id": {"type": "string", "description": "Audit ID"},
                    "format": {"type": "string", "description": "PDF or JSON", "default": "PDF"}
                },
                "required": ["audit_id"]
            }
        }
    }
]


class ToolRouter:
    """Manages tool registration, security allowlists, and safe execution dispatch."""

    def __init__(self):
        self._handlers: Dict[str, Callable] = {
            "search_audits": CopilotToolSuite.search_audits,
            "get_audit": CopilotToolSuite.get_audit,
            "get_findings": CopilotToolSuite.get_findings,
            "get_finding": CopilotToolSuite.get_finding,
            "get_device": CopilotToolSuite.get_device,
            "get_devices": CopilotToolSuite.get_devices,
            "get_risk_assessment": CopilotToolSuite.get_risk_assessment,
            "get_compliance_result": CopilotToolSuite.get_compliance_result,
            "get_evidence": CopilotToolSuite.get_evidence,
            "get_workflow": CopilotToolSuite.get_workflow,
            "get_agent_run": CopilotToolSuite.get_agent_run,
            "get_learned_mappings": CopilotToolSuite.get_learned_mappings,
            "get_remediation_plan": CopilotToolSuite.get_remediation_plan,
            "get_validation_result": CopilotToolSuite.get_validation_result,
            "get_approval": CopilotToolSuite.get_approval,
            "verify_audit_chain": CopilotToolSuite.verify_audit_chain,
            "get_report": CopilotToolSuite.get_report,
            "get_benchmark_summary": CopilotToolSuite.get_benchmark_summary,
            "simulate_remediation": CopilotToolSuite.simulate_remediation,
            "validate_remediation": CopilotToolSuite.validate_remediation,
            "request_human_approval": CopilotToolSuite.request_human_approval,
            "generate_report": CopilotToolSuite.generate_report,
        }

    def get_tool_definitions(self) -> List[Dict[str, Any]]:
        """Return OpenAI / Nemotron compatible tool schema declarations."""
        return TOOL_DEFINITIONS

    def is_tool_allowed(self, tool_name: str) -> bool:
        """Check if tool is in the registered whitelist."""
        return tool_name in self._handlers

    @staticmethod
    def classify_mode_and_intent(message: str) -> Tuple[CopilotExecutionMode, CopilotIntent]:
        """
        Classifies user inquiry into Execution Mode (FAST_FACTUAL vs REASONING) and specific Intent.
        Fast factual questions avoid LLM inference and resolve via sub-50ms deterministic templates.
        """
        msg = message.lower().strip()

        # Check for deep reasoning triggers first
        is_reasoning = any(w in msg for w in [
            "why is this risky",
            "why is this finding risky",
            "compare",
            "relationship",
            "competing",
            "evaluate",
            "summarize complex",
            "explain why",
            "how does this affect",
            "root cause analysis",
            "what if",
            "risk impact"
        ]) and not any(w in msg for w in [
            "why was router-17",
            "why was router 17",
            "show the evidence",
            "what is the finding",
            "show evidence"
        ])

        intent = ToolRouter.classify_intent(message)
        mode = CopilotExecutionMode.REASONING if is_reasoning else CopilotExecutionMode.FAST_FACTUAL
        return mode, intent

    @staticmethod
    def classify_intent(message: str) -> CopilotIntent:
        """Classifies user intent from natural language inquiry."""
        msg = message.lower()
        if any(w in msg for w in ["integrity", "tamper", "ledger", "hash chain", "trustworthy", "verify audit"]):
            return CopilotIntent.VERIFY_INTEGRITY
        elif any(w in msg for w in ["generate report", "download report", "executive report", "pdf report", "generate an executive"]):
            return CopilotIntent.GENERATE_REPORT
        elif any(w in msg for w in ["simulate", "sandbox", "dry run"]):
            return CopilotIntent.SIMULATE_REMEDIATION
        elif any(w in msg for w in ["approve", "approval", "request approval", "can you apply"]):
            return CopilotIntent.REQUEST_APPROVAL
        elif any(w in msg for w in ["remediat", "how do i remediate", "fix", "rollback", "cli command", "playbook"]):
            return CopilotIntent.READ_REMEDIATION
        elif any(w in msg for w in ["risk", "highest risk", "cvss", "blast radius", "posture", "security posture"]):
            return CopilotIntent.READ_RISK
        elif any(w in msg for w in ["finding", "vulnerability", "failed rule", "non-compliant", "non compliant", "why did", "why was"]):
            return CopilotIntent.READ_FINDINGS
        elif any(w in msg for w in ["compliance", "score", "benchmark", "cis", "nist", "controls failed", "is this audit compliant"]):
            return CopilotIntent.READ_COMPLIANCE
        elif any(w in msg for w in ["evidence", "lines", "snippet", "config file", "show me the evidence", "show the evidence"]):
            return CopilotIntent.READ_EVIDENCE
        elif any(w in msg for w in ["device", "router", "switch", "firewall", "hostname", "what vendor"]):
            return CopilotIntent.READ_DEVICE
        elif any(w in msg for w in ["audit", "summary", "aud-"]):
            return CopilotIntent.READ_AUDIT
        elif any(w in msg for w in ["workflow", "agent", "pipeline", "stage"]):
            return CopilotIntent.READ_WORKFLOW
        elif any(w in msg for w in ["learn", "teach", "syntax", "pattern", "vendor-x"]):
            return CopilotIntent.READ_LEARNING
        return CopilotIntent.OTHER

    async def execute_tool(
        self,
        db: AsyncSession,
        tool_name: str,
        arguments: Dict[str, Any],
        user_role: str = "SECURITY_ADMIN",
        loop_detector: Optional[LoopDetector] = None,
        session_id: Optional[str] = None,
        use_cache: bool = True
    ) -> Tuple[Dict[str, Any], ToolActivityRecord]:
        """
        Safely execute a single tool with allowlist checks, RBAC verification, cache lookup, and loop detection.
        """
        start_time = time.time()

        # 1. Allowlist Check
        if not self.is_tool_allowed(tool_name):
            duration_ms = int((time.time() - start_time) * 1000)
            err_msg = f"Tool '{tool_name}' is not an authorized SentinelX Copilot tool."
            record = ToolActivityRecord(
                tool_name=tool_name,
                arguments=arguments,
                status="DENIED",
                summary=err_msg,
                duration_ms=duration_ms
            )
            return {"error": err_msg}, record

        # 2. RBAC Policy Check
        is_auth, rbac_msg = PolicyEngine.check_rbac(tool_name, user_role)
        if not is_auth:
            duration_ms = int((time.time() - start_time) * 1000)
            record = ToolActivityRecord(
                tool_name=tool_name,
                arguments=arguments,
                status="DENIED",
                summary=rbac_msg,
                duration_ms=duration_ms
            )
            return {"error": rbac_msg}, record

        # 3. Check Session / Request Cache for Read-Only Tools
        is_read_only = tool_name not in ["simulate_remediation", "validate_remediation", "request_human_approval", "generate_report"]
        if use_cache and is_read_only:
            cached_result = copilot_cache.get_tool_result(tool_name, arguments, session_id)
            if cached_result is not None:
                record = ToolActivityRecord(
                    tool_name=tool_name,
                    arguments=arguments,
                    status="SUCCESS",
                    summary=f"Retrieved {tool_name} from session cache (0ms)",
                    duration_ms=0
                )
                return cached_result, record

        # 4. Loop Detector Check
        if loop_detector:
            is_valid_loop, loop_msg = loop_detector.record_and_validate(tool_name, arguments)
            if not is_valid_loop:
                duration_ms = int((time.time() - start_time) * 1000)
                record = ToolActivityRecord(
                    tool_name=tool_name,
                    arguments=arguments,
                    status="FAILED",
                    summary=loop_msg,
                    duration_ms=duration_ms
                )
                return {"error": loop_msg}, record

        # 5. Tool Execution
        handler = self._handlers[tool_name]
        try:
            kwargs = dict(arguments)
            kwargs["db"] = db
            if "user_role" in handler.__code__.co_varnames:
                kwargs["user_role"] = user_role

            result = await handler(**kwargs)
            duration_ms = int((time.time() - start_time) * 1000)

            # Store in cache if successful read-only
            if is_read_only and isinstance(result, dict) and "error" not in result:
                copilot_cache.set_tool_result(tool_name, arguments, result, session_id)

            summary = f"Executed {tool_name} successfully ({duration_ms}ms)"
            if isinstance(result, dict) and "error" in result:
                summary = f"Error: {result['error']}"

            record = ToolActivityRecord(
                tool_name=tool_name,
                arguments=arguments,
                status="SUCCESS" if "error" not in result else "FAILED",
                summary=summary,
                duration_ms=duration_ms
            )
            return result, record

        except Exception as e:
            duration_ms = int((time.time() - start_time) * 1000)
            err_msg = f"Execution error in '{tool_name}': {str(e)}"
            logger.error(err_msg, exc_info=True)
            record = ToolActivityRecord(
                tool_name=tool_name,
                arguments=arguments,
                status="FAILED",
                summary=err_msg,
                duration_ms=duration_ms
            )
            return {"error": err_msg}, record

    async def execute_tools_parallel(
        self,
        db: AsyncSession,
        tool_requests: List[Tuple[str, Dict[str, Any]]],
        user_role: str = "SECURITY_ADMIN",
        loop_detector: Optional[LoopDetector] = None,
        session_id: Optional[str] = None,
        timeout_per_tool: float = 4.0
    ) -> List[Tuple[Dict[str, Any], ToolActivityRecord]]:
        """
        Executes multiple independent tools concurrently using asyncio.gather.
        Guarantees that a single failed/timed-out tool does not crash the overall request.
        """
        async def _exec_single(t_name: str, t_args: Dict[str, Any]):
            try:
                return await asyncio.wait_for(
                    self.execute_tool(
                        db=db,
                        tool_name=t_name,
                        arguments=t_args,
                        user_role=user_role,
                        loop_detector=loop_detector,
                        session_id=session_id
                    ),
                    timeout=timeout_per_tool
                )
            except asyncio.TimeoutError:
                err_rec = ToolActivityRecord(
                    tool_name=t_name,
                    arguments=t_args,
                    status="FAILED",
                    summary=f"Tool '{t_name}' timed out after {timeout_per_tool}s",
                    duration_ms=int(timeout_per_tool * 1000)
                )
                return {"error": f"Tool '{t_name}' timed out"}, err_rec
            except Exception as e:
                err_rec = ToolActivityRecord(
                    tool_name=t_name,
                    arguments=t_args,
                    status="FAILED",
                    summary=f"Tool '{t_name}' failed: {e}",
                    duration_ms=0
                )
                return {"error": f"Tool '{t_name}' failed: {e}"}, err_rec

        tasks = [_exec_single(t_name, t_args) for t_name, t_args in tool_requests]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        final_outputs: List[Tuple[Dict[str, Any], ToolActivityRecord]] = []
        for i, res in enumerate(results):
            if isinstance(res, Exception):
                t_name, t_args = tool_requests[i]
                final_outputs.append((
                    {"error": str(res)},
                    ToolActivityRecord(tool_name=t_name, arguments=t_args, status="FAILED", summary=f"Exception: {res}", duration_ms=0)
                ))
            else:
                final_outputs.append(res)

        return final_outputs


tool_router = ToolRouter()
