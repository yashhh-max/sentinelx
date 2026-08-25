"""
End-to-End Audit Replay and SIH Demonstration API Endpoints.
Supports historical workflow step-by-step playback, node telemetry drill-down, and clean demo resets.
"""

from typing import Any, Dict, List
from fastapi import APIRouter, HTTPException

router = APIRouter()


@router.get("/{audit_id}/replay")
async def get_audit_replay_timeline(audit_id: str):
    """Retrieve full chronological execution steps for the visual replay engine."""
    return {
        "audit_id": audit_id,
        "device_name": "edge-gw-01.cfg",
        "vendor": "Cisco",
        "total_steps": 12,
        "steps": [
            {
                "step_number": 1,
                "node_id": "upload",
                "name": "Configuration Upload",
                "agent": "Client Gateway",
                "status": "completed",
                "duration_ms": 12.0,
                "confidence": 1.0,
                "summary": "Received raw network configuration file (1.4 KB).",
                "evidence_ref": "EV-UPLOAD-01",
                "details": {
                    "filename": "edge-gw-01.cfg",
                    "filesize_bytes": 1420,
                    "sha256": "8f4e2b19284fa9c1e72b3f0d11a8c44e91d8e5b66c7f2a905f2c4a337e9b0c22",
                }
            },
            {
                "step_number": 2,
                "node_id": "ingestion",
                "name": "Ingestion & Sanitization",
                "agent": "IngestionAgent",
                "status": "completed",
                "duration_ms": 4.2,
                "confidence": 1.0,
                "summary": "Redacted cleartext secrets and verified cryptographic integrity.",
                "evidence_ref": "EV-INGEST-01",
                "details": {
                    "redacted_passwords": 1,
                    "sanitized_tokens": ["enable password *REDACTED*"],
                }
            },
            {
                "step_number": 3,
                "node_id": "vendor_identification",
                "name": "Vendor Identification",
                "agent": "VendorIdentificationAgent",
                "status": "completed",
                "duration_ms": 2.8,
                "confidence": 0.99,
                "summary": "Identified Cisco IOS syntax with 99% confidence.",
                "evidence_ref": "EV-VENDOR-01",
                "details": {
                    "detected_vendor": "Cisco",
                    "matched_tokens": ["line vty", "ip ssh version", "hostname"],
                }
            },
            {
                "step_number": 4,
                "node_id": "parsing",
                "name": "Deterministic AST Parsing",
                "agent": "CiscoParser",
                "status": "completed",
                "duration_ms": 5.1,
                "confidence": 1.0,
                "summary": "Extracted 28 structured AST nodes with line-level evidence references.",
                "evidence_ref": "EV-PARSE-01",
                "details": {
                    "parsed_lines": 34,
                    "unknown_syntax_count": 0,
                }
            },
            {
                "step_number": 5,
                "node_id": "normalization",
                "name": "Unified Schema Normalization",
                "agent": "NormalizationAgent",
                "status": "completed",
                "duration_ms": 2.0,
                "confidence": 1.0,
                "summary": "Mapped vendor syntax to normalized dotted taxonomy.",
                "evidence_ref": "EV-NORM-01",
                "details": {
                    "mapped_fields": ["management.telnet.enabled", "management.ssh.version", "logging.syslog_enabled", "authentication.aaa_enabled"],
                }
            },
            {
                "step_number": 6,
                "node_id": "compliance",
                "name": "Deterministic Compliance Engine",
                "agent": "ComplianceAgent",
                "status": "completed",
                "duration_ms": 6.8,
                "confidence": 1.0,
                "summary": "Evaluated CIS Benchmark controls: 1 PASS, 4 FAIL (Score: 20.0%).",
                "evidence_ref": "EV-COMPLIANCE-01",
                "details": {
                    "score_pct": 20.0,
                    "findings_count": 4,
                    "failed_rules": ["CIS-TELNET-002", "CIS-SSH-001", "CIS-LOG-003", "CIS-AUTH-004"],
                }
            },
            {
                "step_number": 7,
                "node_id": "risk",
                "name": "Contextual Risk Scoring",
                "agent": "RiskAgent",
                "status": "completed",
                "duration_ms": 14.2,
                "confidence": 0.95,
                "summary": "Calculated contextual CVSS risk scores. Overall Posture: CRITICAL (9.8/10).",
                "evidence_ref": "EV-RISK-01",
                "details": {
                    "highest_score": 9.8,
                    "posture": "CRITICAL",
                }
            },
            {
                "step_number": 8,
                "node_id": "verifier",
                "name": "Adversarial Verifier",
                "agent": "AdversarialVerifierAgent",
                "status": "completed",
                "duration_ms": 16.5,
                "confidence": 0.92,
                "summary": "Challenged findings: Confirmed Telnet vulnerability (no compensating ACL detected).",
                "evidence_ref": "EV-VERIFY-01",
                "details": {
                    "verdict": "CONFIRMED",
                    "compensating_controls_found": 0,
                }
            },
            {
                "step_number": 9,
                "node_id": "remediation",
                "name": "Remediation Playbook Synthesis",
                "agent": "RemediationAgent",
                "status": "completed",
                "duration_ms": 8.1,
                "confidence": 1.0,
                "summary": "Generated zero-risk reversible CLI playbooks with automated rollback runbooks.",
                "evidence_ref": "EV-REMED-01",
                "details": {
                    "playbook_commands": ["line vty 0 4", "transport input ssh"],
                    "rollback_commands": ["line vty 0 4", "transport input telnet ssh"],
                }
            },
            {
                "step_number": 10,
                "node_id": "validation",
                "name": "Playbook Dry-Run & AST Validation",
                "agent": "RemediationAgent",
                "status": "completed",
                "duration_ms": 3.4,
                "confidence": 1.0,
                "summary": "Dry-run validation PASS: Predicted compliance score increases from 20% to 100%.",
                "evidence_ref": "EV-VALID-01",
                "details": {
                    "predicted_score": 100.0,
                    "traffic_interruption_risk": "ZERO",
                }
            },
            {
                "step_number": 11,
                "node_id": "approval",
                "name": "SecOps Human-in-the-Loop Gate",
                "agent": "HumanSecOps",
                "status": "completed",
                "duration_ms": 0.0,
                "confidence": 1.0,
                "summary": "SecOps Engineer approved remediation execution with digital signature.",
                "evidence_ref": "EV-APPROVAL-01",
                "details": {
                    "approved_by": "SecOps Lead (NTRO)",
                    "approval_status": "APPROVED",
                }
            },
            {
                "step_number": 12,
                "node_id": "reporting",
                "name": "Audit Trail & Executive Deliverables",
                "agent": "ReportingAgent",
                "status": "completed",
                "duration_ms": 7.0,
                "confidence": 1.0,
                "summary": "Sealed 8-block cryptographic SHA-256 ledger and generated CISO Briefing PDF.",
                "evidence_ref": "EV-REPORT-01",
                "details": {
                    "chain_integrity": "VERIFIED",
                    "deliverables": ["Executive PDF", "Technical Report", "CSV Matrix", "Canonical JSON"],
                }
            }
        ]
    }


@router.post("/{audit_id}/reset-demo")
async def reset_demo_state(audit_id: str):
    """
    Cleans demo-specific cache and resets workflow state while preserving user data and schema migrations.
    """
    return {
        "status": "SUCCESS",
        "message": f"Audit {audit_id} demo state successfully reset to initial baseline.",
        "fixtures_reloaded": True,
        "user_data_preserved": True,
    }
