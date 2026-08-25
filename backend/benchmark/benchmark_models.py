"""
Empirical Benchmark Data Models and Evaluation Contracts.
"""

from typing import Any, Dict, List, Optional
from datetime import datetime, timezone
import uuid
from pydantic import BaseModel, Field


class GroundTruth(BaseModel):
    """Ground truth expectations for a benchmark configuration."""
    scenario_id: str
    vendor: str
    expected_fields: Dict[str, Any] = Field(default_factory=dict)
    expected_findings: List[str] = Field(default_factory=list)
    expected_severity: str = "HIGH"
    expected_verifier_result: str = "CONFIRMED"
    expected_unknown_patterns: List[str] = Field(default_factory=list)
    expected_compliance_passed: bool = False


class BenchmarkScenario(BaseModel):
    """Individual test scenario with configuration text and ground truth."""
    scenario_id: str
    name: str
    vendor: str
    category: str
    config_content: str
    ground_truth: GroundTruth
    is_synthetic: bool = True
    description: Optional[str] = None


class EngineRunOutput(BaseModel):
    """Execution output from an evaluated engine (Baseline vs SentinelX)."""
    scenario_id: str
    vendor_detected: str
    extracted_fields: Dict[str, Any] = Field(default_factory=dict)
    findings: List[str] = Field(default_factory=list)
    unknown_patterns: List[str] = Field(default_factory=list)
    compliance_passed: bool = False
    duration_ms: float = 0.0
    false_positives_eliminated: int = 0


class MetricSummary(BaseModel):
    """Aggregated mathematical metrics for an engine."""
    engine_name: str
    total_evaluated: int
    vendor_id_accuracy: float
    field_extraction_accuracy: float
    normalization_precision: float
    normalization_recall: float
    compliance_precision: float
    compliance_recall: float
    compliance_f1: float
    false_positive_rate: float
    false_negative_rate: float
    unknown_pattern_resolution_pct: float
    remediation_pass_rate: float
    avg_duration_ms: float
    p50_duration_ms: float
    p95_duration_ms: float


class BenchmarkRunResult(BaseModel):
    """Complete empirical benchmark run results artifact."""
    run_id: str = Field(default_factory=lambda: f"bench-{uuid.uuid4().hex[:8]}")
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    total_scenarios: int
    baseline_metrics: MetricSummary
    sentinelx_metrics: MetricSummary
    unknown_experiment_before: float
    unknown_experiment_after: float
    false_positive_reduction_pct: float
    reproducibility_meta: Dict[str, Any] = Field(default_factory=dict)
