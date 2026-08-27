export interface WorkflowNodeData extends Record<string, any> {
  id: string;
  label: string;
  agent_name: string;
  stage_number: number;
  status: "pending" | "running" | "completed" | "failed" | "waiting_approval";
  duration_ms: number;
  confidence: number;
  summary: string;
  evidence_refs: string[];
  provider: string;
  model?: string;
  category?: "input" | "analysis" | "security" | "learning" | "output";
  inputs?: Record<string, any>;
  outputs?: Record<string, any>;
  tool_calls: Array<{
    tool_name: string;
    arguments: Record<string, any>;
    result_summary: string;
    duration_ms: number;
    timestamp: string;
  }>;
  errors?: string[];
}

export interface WorkflowNode {
  id: string;
  type: string;
  position: { x: number; y: number };
  data: WorkflowNodeData;
}

export interface WorkflowEdge {
  id: string;
  source: string;
  target: string;
  animated?: boolean;
  style?: Record<string, any>;
}

export interface WorkflowGraphResponse {
  audit_id: string;
  status: string;
  nodes: WorkflowNode[];
  edges: WorkflowEdge[];
  total_duration_ms: number;
  compliance_score?: number;
}

export interface WorkflowEvent {
  audit_id: string;
  node_id: string;
  agent_name: string;
  event_type: string;
  status: "pending" | "running" | "completed" | "failed" | "waiting_approval";
  message: string;
  payload?: Record<string, any>;
  evidence_ref?: string;
  timestamp: string;
}

export interface HealthStatus {
  status: string;
  version: string;
  project: string;
  environment: string;
  demo_mode: boolean;
  database: string;
  llm_provider: string;
  provider_health: {
    is_available: boolean;
    provider_name: string;
    model_name: string;
    latency_ms: number;
    message: string;
  };
}

export interface SampleConfigMeta {
  id: string;
  vendor: string;
  filename: string;
  device_type: string;
  description: string;
  synthetic_benchmark: boolean;
  highlight_features: string[];
}
