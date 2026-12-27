from __future__ import annotations

from typing import Literal
from pydantic import BaseModel, Field


Severity = Literal["low", "medium", "high"]
LogLevel = Literal["INFO", "WARN", "ERROR"]
FeedbackStatus = Literal["approved", "rejected", "corrected"]


class MetricPoint(BaseModel):
    suite: str
    metric: str
    value: float
    unit: str
    higher_is_better: bool = True


class BenchmarkRun(BaseModel):
    run_id: str
    driver_version: str = "unknown"
    hardware: str = "unknown"
    metrics: list[MetricPoint]


class RegressionFinding(BaseModel):
    suite: str
    metric: str
    unit: str
    baseline_value: float
    candidate_value: float
    delta: float
    pct_change: float
    degradation_pct: float
    severity: Severity


class LogEvidence(BaseModel):
    line_number: int
    timestamp: str
    level: str
    service: str
    message: str


class KnownIssueMatch(BaseModel):
    issue_id: str
    title: str
    score: float = Field(ge=0.0, le=1.0)
    summary: str
    mitigation: str


class TriageReport(BaseModel):
    report_id: str
    baseline_run_id: str
    candidate_run_id: str
    summary: str
    regressions: list[RegressionFinding]
    evidence_logs: list[LogEvidence]
    matched_issues: list[KnownIssueMatch]
    confidence: float = Field(ge=0.0, le=1.0)
    recommended_actions: list[str]


class FeedbackRequest(BaseModel):
    report_id: str
    status: FeedbackStatus
    notes: str = ""


class FeedbackRecord(FeedbackRequest):
    feedback_id: int
    created_at: str
