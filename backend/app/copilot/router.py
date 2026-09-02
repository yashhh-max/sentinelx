"""
Tool Router, Intent Classifier, and Execution Gateway for SentinelX Copilot.
Enforces tool allowlist, RBAC validation, loop detection, and structured tool activity tracing.
"""

import time
import json
import logging
from typing import Any, Callable, Dict, List, Optional, Tuple
from sqlalchemy.ext.asyncio import AsyncSession

from app.copilot.schemas import CopilotIntent, ToolActivityRecord
from app.copilot.policy import PolicyEngine, LoopDetector
from app.copilot.tools import CopilotToolSuite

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
                    "environment": {"type": "string", "description": "Optional environment filter"},
                    "limit": {"type": "integer", "description": "Max devices to return", "default": 20}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_risk_assessment",
            "description": "Retrieve overall security posture, CVSS risk scores, and blast radius.",
            "parameters": {
                "type": "object",
                "properties": {
                    "audit_id": {"type": "string", "description": "Audit ID"},
                    "device_id": {"type": "string", "description": "Device ID"}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_compliance_result",
            "description": "Retrieve deterministic CIS/NIST compliance score and rule pass/fail statistics.",
            "parameters": {
                "type": "object",
                "properties": {
                    "audit_id": {"type": "string", "description": "Audit ID"},
                    "framework": {"type": "string", "description": "Framework (e.g., CIS, NIST)"}
                },
                "required": ["audit_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_evidence",
            "description": "Retrieve verbatim source configuration line evidence.",
            "parameters": {
                "type": "object",
                "properties": {
                    "audit_id": {"type": "string", "description": "Audit ID"},
                    "finding_id": {"type": "string", "description": "Finding ID"},
                    "evidence_ref": {"type": "string", "description": "Evidence reference code (e.g., EV-104)"}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_workflow",
            "description": "Retrieve the 12-stage multi-agent pipeline execution graph and durations.",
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
            "description": "Retrieve individual agent telemetry and deterministic decisions.",
            "parameters": {
                "type": "object",
                "properties": {
                    "audit_id": {"type": "string", "description": "Audit ID"},
                    "agent_name": {"type": "string", "description": "Agent name (e.g., AdversarialVerifierAgent)"}
                },
                "required": ["audit_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_learned_mappings",
            "description": "Retrieve adaptive learning memory syntax patterns ('Teach Once. Audit Forever.').",
            "parameters": {
                "type": "object",
                "properties": {
                    "vendor": {"type": "string", "description": "Vendor name (e.g., Vendor-X)"},
                    "target_field": {"type": "string", "description": "Target normalized schema field"}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_remediation_plan",
            "description": "Retrieve vendor CLI remediation runbook, rollback syntax, and safety analysis.",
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
            "name": "get_validation_result",
            "description": "Retrieve deterministic syntax validation and zero-traffic-drop test results.",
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
            "description": "Retrieve human approval state for a remediation change.",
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
            "description": "Cryptographically verify the tamper-evident SHA-256 ledger integrity from genesis to tip.",
            "parameters": {
                "type": "object",
                "properties": {
                    "audit_id": {"type": "string", "description": "Audit ID (e.g., AUD-DEMO-001)"}
                },
                "required": ["audit_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_report",
            "description": "Retrieve generated audit deliverable status and download URLs.",
            "parameters": {
                "type": "object",
                "properties": {
                    "audit_id": {"type": "string", "description": "Audit ID"},
                    "report_type": {"type": "string", "description": "EXECUTIVE or TECHNICAL", "default": "EXECUTIVE"}
                },
                "required": ["audit_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_benchmark_summary",
            "description": "Retrieve empirical multi-vendor benchmarking evaluation and accuracy metrics.",
            "parameters": {
                "type": "object",
                "properties": {}
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "simulate_remediation",
            "description": "Simulate remediation in an offline sandbox to evaluate traffic impact.",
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
    def classify_intent(message: str) -> CopilotIntent:
        """Classifies user intent from natural language inquiry."""
        msg = message.lower()
        if any(w in msg for w in ["integrity", "tamper", "ledger", "hash chain", "trustworthy", "verify audit"]):
            return CopilotIntent.VERIFY_INTEGRITY
        elif any(w in msg for w in ["generate report", "download report", "executive report", "pdf report", "generate an executive"]):
            return CopilotIntent.GENERATE_REPORT
        elif any(w in msg for w in ["simulate", "sandbox", "dry run"]):
            return CopilotIntent.SIMULATE_REMEDIATION
        elif any(w in msg for w in ["approve", "approval", "request approval"]):
            return CopilotIntent.REQUEST_APPROVAL
        elif any(w in msg for w in ["remediat", "fix", "rollback", "cli command", "playbook"]):
            return CopilotIntent.READ_REMEDIATION
        elif any(w in msg for w in ["finding", "vulnerability", "failed rule", "non-compliant", "non compliant", "why did", "why was"]):
            return CopilotIntent.READ_FINDINGS
        elif any(w in msg for w in ["risk", "highest risk", "cvss", "blast radius", "posture"]):
            return CopilotIntent.READ_RISK
        elif any(w in msg for w in ["compliance", "score", "benchmark", "cis", "nist"]):
            return CopilotIntent.READ_COMPLIANCE
        elif any(w in msg for w in ["evidence", "lines", "snippet", "config file"]):
            return CopilotIntent.READ_EVIDENCE
        elif any(w in msg for w in ["device", "router", "switch", "firewall", "hostname"]):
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
        loop_detector: Optional[LoopDetector] = None
    ) -> Tuple[Dict[str, Any], ToolActivityRecord]:
        """
        Safely execute a tool with allowlist checks, RBAC verification, and loop detection.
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

        # 3. Loop Detector Check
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

        # 4. Tool Execution
        handler = self._handlers[tool_name]
        try:
            # Inject db and user_role if handler accepts them
            kwargs = dict(arguments)
            kwargs["db"] = db
            if "user_role" in handler.__code__.co_varnames:
                kwargs["user_role"] = user_role

            result = await handler(**kwargs)
            duration_ms = int((time.time() - start_time) * 1000)

            # Summarize result for activity record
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


tool_router = ToolRouter()
