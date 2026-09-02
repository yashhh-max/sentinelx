# SentinelX Copilot REST API Documentation

Base Endpoint: `/api/v1/copilot`

---

## 1. Ask Copilot (`POST /api/v1/copilot/chat`)

### Request
```json
{
  "message": "Why was Router-17 marked non-compliant?",
  "session_id": "copilot-sess-abc12345",
  "user_id": "secops-admin",
  "user_role": "SECURITY_ADMIN",
  "context": {
    "audit_id": "AUD-DEMO-001",
    "finding_id": "FND-0017",
    "device_id": "DEV-0017"
  }
}
```

### Response
```json
{
  "answer": "Router-17 failed control CIS-SSH-001 because the configuration specifies SSH v1...",
  "confidence": "HIGH",
  "intent": "READ_FINDINGS",
  "citations": [
    {
      "source_file": "router17_perimeter.cfg",
      "line_start": 143,
      "line_end": 146,
      "evidence_ref": "EV-104",
      "citation_text": "router17_perimeter.cfg:L143-L146",
      "snippet": "ip ssh version 1"
    }
  ],
  "tools_used": [
    {
      "tool_name": "get_finding",
      "arguments": {"finding_id": "FND-0017"},
      "status": "SUCCESS",
      "summary": "Executed get_finding successfully (185ms)",
      "duration_ms": 185
    }
  ],
  "actions": [
    {
      "action_type": "VIEW_EVIDENCE",
      "label": "View Line Evidence",
      "target_id": "EV-104"
    },
    {
      "action_type": "REQUEST_APPROVAL",
      "label": "Request Human SecOps Approval",
      "target_id": "FND-0017"
    }
  ],
  "session_id": "copilot-sess-abc12345",
  "provider_used": "nvidia",
  "latency_ms": 412
}
```

---

## 2. Get Copilot Status (`GET /api/v1/copilot/status`)

### Response
```json
{
  "status": "OPERATIONAL",
  "default_provider": "nvidia",
  "nvidia_available": true,
  "local_fallback_available": true,
  "model_name": "nvidia/nemotron-3-ultra-550b-a55b",
  "max_tool_calls_per_turn": 10,
  "active_tools_count": 22
}
```

---

## 3. List Registered Tools (`GET /api/v1/copilot/tools`)

Returns full OpenAI/Nemotron-compatible function calling schemas for all 22 registered tools.

---

## 4. Reset Session (`POST /api/v1/copilot/reset`)
Query parameters: `session_id` (optional).
Resets active session memory and generates a clean session ID.
