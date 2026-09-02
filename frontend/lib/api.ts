import { HealthStatus, SampleConfigMeta, WorkflowGraphResponse, WorkflowEvent } from "./types";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1";

export async function fetchHealth(): Promise<HealthStatus> {
  const res = await fetch(`${API_BASE}/health`, { cache: "no-store" });
  if (!res.ok) throw new Error(`Health check failed: ${res.statusText}`);
  return res.json();
}

export async function fetchWorkflowTemplate(): Promise<WorkflowGraphResponse> {
  const res = await fetch(`${API_BASE}/workflow/graph/template`, { cache: "no-store" });
  if (!res.ok) throw new Error(`Failed to load workflow template: ${res.statusText}`);
  return res.json();
}

export async function fetchSampleConfigs(): Promise<SampleConfigMeta[]> {
  const res = await fetch(`${API_BASE}/configs/samples`, { cache: "no-store" });
  if (!res.ok) throw new Error(`Failed to load sample configs: ${res.statusText}`);
  return res.json();
}

export async function fetchSampleContent(sampleId: string): Promise<{ id: string; filename: string; content: string }> {
  const res = await fetch(`${API_BASE}/configs/samples/${sampleId}/content`, { cache: "no-store" });
  if (!res.ok) throw new Error(`Failed to load sample content: ${res.statusText}`);
  return res.json();
}

export interface IngestResponse {
  audit_file_id: string;
  filename: string;
  vendor: string;
  platform: string;
  parser: string;
  line_count: number;
  sha256: string;
  sanitized: boolean;
  status: string;
  evidence_count: number;
  unknown_patterns_count: number;
  normalized_config?: any;
}

export async function ingestConfig(filename: string, content: string, auditId: string = "demo-audit"): Promise<IngestResponse> {
  const res = await fetch(`${API_BASE}/configs/ingest`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ filename, content, audit_id: auditId }),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || "Ingestion request failed");
  }
  return res.json();
}

export interface FindingRecord {
  finding_id: string;
  rule_id: string;
  framework: string;
  title: string;
  severity: string;
  status: string;
  field_path: string;
  current_value: any;
  expected_value: any;
  source_file?: string;
  line_start?: number;
  line_end?: number;
  raw_evidence?: string;
  evidence_ref?: string;
  remediation_template?: string;
  reference_url?: string;
}

export interface ComplianceAuditResponse {
  audit_id: string;
  filename: string;
  vendor: string;
  platform: string;
  framework: string;
  line_count: number;
  sha256: string;
  compliance_score_pct: number;
  total_rules_evaluated: number;
  passed_rules_count: number;
  failed_rules_count: number;
  findings_critical: number;
  findings_high: number;
  findings_medium: number;
  findings_low: number;
  findings: FindingRecord[];
  unknown_patterns_count: number;
}

export async function evaluateCompliance(
  filename: string,
  content: string,
  framework: string = "ALL",
  auditId?: string
): Promise<ComplianceAuditResponse> {
  const res = await fetch(`${API_BASE}/compliance/evaluate`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      filename,
      content,
      framework,
      audit_id: auditId || `audit-${Date.now().toString(36)}`,
    }),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || "Compliance evaluation request failed");
  }
  return res.json();
}

export async function fetchRecentEvents(auditId?: string): Promise<WorkflowEvent[]> {
  const url = auditId 
    ? `${API_BASE}/workflow/events/recent?audit_id=${auditId}`
    : `${API_BASE}/workflow/events/recent`;
  const res = await fetch(url, { cache: "no-store" });
  if (!res.ok) throw new Error(`Failed to load events: ${res.statusText}`);
  return res.json();
}

// ── SentinelX Copilot API ──────────────────────────────────────────────────

export interface EvidenceCitation {
  source_file?: string;
  line_start?: number;
  line_end?: number;
  evidence_ref?: string;
  audit_id?: string;
  finding_id?: string;
  snippet?: string;
  citation_text: string;
}

export interface CopilotAction {
  action_type: string;
  label: string;
  target_id?: string;
  payload?: any;
}

export interface ToolActivityRecord {
  tool_name: string;
  arguments: any;
  status: string;
  summary: string;
  duration_ms: number;
}

export interface FindingSummary {
  finding_id: string;
  device: string;
  control_id: string;
  status: string;
  expected: string;
  actual: string;
  evidence_id?: string;
  evidence_ref?: string;
  verification_status: string;
  risk: string;
}

export interface CopilotTelemetry {
  intent_classification_ms: number;
  retrieval_ms: number;
  llm_ms: number;
  guard_ms: number;
  total_latency_ms: number;
  cache_hit: boolean;
  tool_count: number;
  execution_mode: string;
  guard_verified: boolean;
  guard_retries: number;
}

export interface CopilotChatResponse {
  answer: string;
  confidence: "HIGH" | "MEDIUM" | "LOW" | "INSUFFICIENT_EVIDENCE";
  intent: string;
  execution_mode?: "FAST_FACTUAL" | "REASONING";
  finding_summary?: FindingSummary;
  citations: EvidenceCitation[];
  tools_used: ToolActivityRecord[];
  actions: CopilotAction[];
  session_id: string;
  provider_used: string;
  latency_ms: number;
  reasoning_summary?: string;
  telemetry?: CopilotTelemetry;
}

export interface CopilotStatus {
  status: string;
  default_provider: string;
  nvidia_available: boolean;
  local_fallback_available: boolean;
  model_name: string;
  max_tool_calls_per_turn: number;
  active_tools_count: number;
}

export async function sendCopilotMessage(
  message: string,
  context?: { audit_id?: string; finding_id?: string; device_id?: string; vendor?: string },
  sessionId?: string,
  userRole: string = "SECURITY_ADMIN"
): Promise<CopilotChatResponse> {
  const res = await fetch(`${API_BASE}/copilot/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      message,
      session_id: sessionId,
      user_role: userRole,
      context,
    }),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || "Copilot query failed");
  }
  return res.json();
}

export async function fetchCopilotStatus(): Promise<CopilotStatus> {
  const res = await fetch(`${API_BASE}/copilot/status`, { cache: "no-store" });
  if (!res.ok) throw new Error(`Copilot status check failed: ${res.statusText}`);
  return res.json();
}

export async function resetCopilotSession(sessionId?: string): Promise<{ status: string; session_id: string }> {
  const url = sessionId ? `${API_BASE}/copilot/reset?session_id=${sessionId}` : `${API_BASE}/copilot/reset`;
  const res = await fetch(url, { method: "POST" });
  if (!res.ok) throw new Error("Failed to reset Copilot session");
  return res.json();
}

