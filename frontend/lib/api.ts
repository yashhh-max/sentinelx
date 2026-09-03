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

// ── Enterprise Management APIs ────────────────────────────────────────

export function getAuthHeaders(role?: string, userId?: string) {
  const activeRole = role || (typeof window !== "undefined" ? localStorage.getItem("snx_role") || "SECURITY_ADMIN" : "SECURITY_ADMIN");
  const activeUser = userId || (typeof window !== "undefined" ? localStorage.getItem("snx_user_id") || "secops-admin@sentinelx.local" : "secops-admin@sentinelx.local");
  return {
    "Content-Type": "application/json",
    "X-User-Role": activeRole,
    "X-User-Id": activeUser,
    "X-Org-Id": "org-sentinelx-demo",
  };
}

export async function fetchManagementOverview(role?: string) {
  const res = await fetch(`${API_BASE}/management/overview`, {
    headers: getAuthHeaders(role),
    cache: "no-store",
  });
  if (!res.ok) throw new Error("Failed to load management overview");
  return res.json();
}

export async function fetchOrganizationProfile(role?: string) {
  const res = await fetch(`${API_BASE}/management/organization`, {
    headers: getAuthHeaders(role),
    cache: "no-store",
  });
  if (!res.ok) throw new Error("Failed to load organization profile");
  return res.json();
}

export async function fetchUsers(role?: string, query?: string, roleFilter?: string) {
  let url = `${API_BASE}/management/users`;
  const params = new URLSearchParams();
  if (query) params.append("query", query);
  if (roleFilter) params.append("role", roleFilter);
  if (params.toString()) url += `?${params.toString()}`;

  const res = await fetch(url, {
    headers: getAuthHeaders(role),
    cache: "no-store",
  });
  if (!res.ok) throw new Error("Failed to load users");
  return res.json();
}

export async function createUser(payload: any, role?: string) {
  const res = await fetch(`${API_BASE}/management/users`, {
    method: "POST",
    headers: getAuthHeaders(role),
    body: JSON.stringify(payload),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || "Failed to create user");
  }
  return res.json();
}

export async function toggleUserStatus(userId: string, statusValue: string, role?: string) {
  const res = await fetch(`${API_BASE}/management/users/${userId}/status`, {
    method: "PATCH",
    headers: getAuthHeaders(role),
    body: JSON.stringify({ status_value: statusValue }),
  });
  if (!res.ok) throw new Error("Failed to update user status");
  return res.json();
}

export async function fetchTeams(role?: string) {
  const res = await fetch(`${API_BASE}/management/teams`, {
    headers: getAuthHeaders(role),
    cache: "no-store",
  });
  if (!res.ok) throw new Error("Failed to load teams");
  return res.json();
}

export async function fetchRoles(role?: string) {
  const res = await fetch(`${API_BASE}/management/roles`, {
    headers: getAuthHeaders(role),
    cache: "no-store",
  });
  if (!res.ok) throw new Error("Failed to load roles");
  return res.json();
}

export async function fetchManagementDevices(role?: string) {
  const res = await fetch(`${API_BASE}/management/devices`, {
    headers: getAuthHeaders(role),
    cache: "no-store",
  });
  if (!res.ok) throw new Error("Failed to load management devices");
  return res.json();
}

export async function fetchManagementVendors() {
  const res = await fetch(`${API_BASE}/management/vendors`, { cache: "no-store" });
  if (!res.ok) throw new Error("Failed to load vendors");
  return res.json();
}

export async function fetchPolicies(role?: string, framework?: string, severity?: string) {
  let url = `${API_BASE}/management/policies`;
  const params = new URLSearchParams();
  if (framework) params.append("framework", framework);
  if (severity) params.append("severity", severity);
  if (params.toString()) url += `?${params.toString()}`;

  const res = await fetch(url, {
    headers: getAuthHeaders(role),
    cache: "no-store",
  });
  if (!res.ok) throw new Error("Failed to load policies");
  return res.json();
}

export async function createPolicy(payload: any, role?: string) {
  const res = await fetch(`${API_BASE}/management/policies`, {
    method: "POST",
    headers: getAuthHeaders(role),
    body: JSON.stringify(payload),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || "Failed to create policy");
  }
  return res.json();
}

export async function testPolicyConditions(payload: any, role?: string) {
  const res = await fetch(`${API_BASE}/management/policies/test`, {
    method: "POST",
    headers: getAuthHeaders(role),
    body: JSON.stringify(payload),
  });
  if (!res.ok) throw new Error("Failed to test policy");
  return res.json();
}

export async function fetchFrameworks() {
  const res = await fetch(`${API_BASE}/management/frameworks`, { cache: "no-store" });
  if (!res.ok) throw new Error("Failed to load frameworks");
  return res.json();
}

export async function fetchAuditSchedules(role?: string) {
  const res = await fetch(`${API_BASE}/management/schedules`, {
    headers: getAuthHeaders(role),
    cache: "no-store",
  });
  if (!res.ok) throw new Error("Failed to load audit schedules");
  return res.json();
}

export async function runScheduleNow(scheduleId: string, role?: string) {
  const res = await fetch(`${API_BASE}/management/schedules/${scheduleId}/run`, {
    method: "POST",
    headers: getAuthHeaders(role),
  });
  if (!res.ok) throw new Error("Failed to trigger audit sweep");
  return res.json();
}

export async function fetchExceptions(role?: string, statusFilter?: string) {
  let url = `${API_BASE}/management/exceptions`;
  if (statusFilter) url += `?status_filter=${statusFilter}`;
  const res = await fetch(url, {
    headers: getAuthHeaders(role),
    cache: "no-store",
  });
  if (!res.ok) throw new Error("Failed to load exceptions");
  return res.json();
}

export async function createException(payload: any, role?: string) {
  const res = await fetch(`${API_BASE}/management/exceptions`, {
    method: "POST",
    headers: getAuthHeaders(role),
    body: JSON.stringify(payload),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || "Failed to create exception");
  }
  return res.json();
}

export async function reviewException(exceptionId: string, decision: string, notes?: string, role?: string) {
  const res = await fetch(`${API_BASE}/management/exceptions/${exceptionId}/review`, {
    method: "POST",
    headers: getAuthHeaders(role),
    body: JSON.stringify({ status: decision, notes }),
  });
  if (!res.ok) throw new Error("Failed to review exception");
  return res.json();
}

export async function fetchApprovals(role?: string, statusFilter?: string) {
  let url = `${API_BASE}/management/approvals`;
  if (statusFilter) url += `?status_filter=${statusFilter}`;
  const res = await fetch(url, {
    headers: getAuthHeaders(role),
    cache: "no-store",
  });
  if (!res.ok) throw new Error("Failed to load approvals");
  return res.json();
}

export async function takeApprovalAction(approvalId: string, decision: string, notes?: string, role?: string) {
  const res = await fetch(`${API_BASE}/management/approvals/${approvalId}/action`, {
    method: "POST",
    headers: getAuthHeaders(role),
    body: JSON.stringify({ decision, notes }),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || "Failed to take action on approval");
  }
  return res.json();
}

export async function fetchIntegrations(role?: string) {
  const res = await fetch(`${API_BASE}/management/integrations`, {
    headers: getAuthHeaders(role),
    cache: "no-store",
  });
  if (!res.ok) throw new Error("Failed to load integrations");
  return res.json();
}

export async function testIntegrationPing(integrationId: string, role?: string) {
  const res = await fetch(`${API_BASE}/management/integrations/${integrationId}/test`, {
    method: "POST",
    headers: getAuthHeaders(role),
  });
  if (!res.ok) throw new Error("Integration ping test failed");
  return res.json();
}

export async function fetchApiKeys(role?: string) {
  const res = await fetch(`${API_BASE}/management/api-keys`, {
    headers: getAuthHeaders(role),
    cache: "no-store",
  });
  if (!res.ok) throw new Error("Failed to load API keys");
  return res.json();
}

export async function createApiKey(payload: any, role?: string) {
  const res = await fetch(`${API_BASE}/management/api-keys`, {
    method: "POST",
    headers: getAuthHeaders(role),
    body: JSON.stringify(payload),
  });
  if (!res.ok) throw new Error("Failed to create API key");
  return res.json();
}

export async function fetchWebhooks(role?: string) {
  const res = await fetch(`${API_BASE}/management/webhooks`, {
    headers: getAuthHeaders(role),
    cache: "no-store",
  });
  if (!res.ok) throw new Error("Failed to load webhooks");
  return res.json();
}

export async function fetchLearningCenter(role?: string) {
  const res = await fetch(`${API_BASE}/management/learning`, {
    headers: getAuthHeaders(role),
    cache: "no-store",
  });
  if (!res.ok) throw new Error("Failed to load learning mappings");
  return res.json();
}

export async function fetchAgentOperations(role?: string) {
  const res = await fetch(`${API_BASE}/management/agents`, {
    headers: getAuthHeaders(role),
    cache: "no-store",
  });
  if (!res.ok) throw new Error("Failed to load agent operations");
  return res.json();
}

export async function fetchSystemHealth(role?: string) {
  const res = await fetch(`${API_BASE}/management/system-health`, {
    headers: getAuthHeaders(role),
    cache: "no-store",
  });
  if (!res.ok) throw new Error("Failed to load system health");
  return res.json();
}

export async function fetchManagementAuditLogs(role?: string, action?: string, actor?: string) {
  let url = `${API_BASE}/management/audit-log`;
  const params = new URLSearchParams();
  if (action) params.append("action", action);
  if (actor) params.append("actor", actor);
  if (params.toString()) url += `?${params.toString()}`;

  const res = await fetch(url, {
    headers: getAuthHeaders(role),
    cache: "no-store",
  });
  if (!res.ok) throw new Error("Failed to load audit logs");
  return res.json();
}

export async function fetchPlatformSettings(role?: string) {
  const res = await fetch(`${API_BASE}/management/settings`, {
    headers: getAuthHeaders(role),
    cache: "no-store",
  });
  if (!res.ok) throw new Error("Failed to load settings");
  return res.json();
}

export async function fetchNotifications(unreadOnly?: boolean) {
  const url = unreadOnly ? `${API_BASE}/notifications?unread_only=true` : `${API_BASE}/notifications`;
  const res = await fetch(url, { cache: "no-store" });
  if (!res.ok) throw new Error("Failed to load notifications");
  return res.json();
}

export async function markNotificationRead(id: string) {
  const res = await fetch(`${API_BASE}/notifications/${id}/read`, { method: "POST" });
  return res.json();
}

export async function markAllNotificationsRead() {
  const res = await fetch(`${API_BASE}/notifications/read-all`, { method: "POST" });
  return res.json();
}

export async function unifiedSearch(query: string) {
  const res = await fetch(`${API_BASE}/search?q=${encodeURIComponent(query)}`, { cache: "no-store" });
  if (!res.ok) throw new Error("Search failed");
  return res.json();
}

// Aliases for unified naming convention
export const decideApproval = takeApprovalAction;
export const testIntegrationConnection = testIntegrationPing;
export const fetchLearningRules = fetchLearningCenter;
export const fetchAgentHealth = fetchAgentOperations;

