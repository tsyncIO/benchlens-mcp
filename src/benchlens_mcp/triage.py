from __future__ import annotations

import uuid
from pathlib import Path

from benchlens_mcp.core import (
    DEFAULT_DATA_DIR,
    compare_runs,
    load_benchmark_run,
    lookup_known_issues,
    resolve_safe_path,
    search_logs,
)
from benchlens_mcp.schemas import TriageReport


def build_triage_report(
    baseline_file: str = "baseline_run.json",
    candidate_file: str = "candidate_run.json",
    log_file: str = "service.log",
    issues_file: str = "known_issues.json",
    threshold_pct: float = 5.0,
    data_dir: Path = DEFAULT_DATA_DIR,
) -> TriageReport:
    """Build a Pydantic-validated TriageReport from benchmark runs, logs, and known issues."""
    baseline = load_benchmark_run(resolve_safe_path(baseline_file, data_dir))
    candidate = load_benchmark_run(resolve_safe_path(candidate_file, data_dir))
    regressions = compare_runs(baseline, candidate, threshold_pct=threshold_pct)

    log_path = resolve_safe_path(log_file, data_dir)
    warn_logs = search_logs(log_path, level="WARN", limit=10)
    err_logs = search_logs(log_path, level="ERROR", limit=10)
    evidence_logs = sorted(err_logs + warn_logs, key=lambda e: e.line_number)

    metric_terms = [f"{r.suite} {r.metric}" for r in regressions]
    log_text = " ".join(f"{e.service} {e.message}" for e in evidence_logs)
    matched_issues = lookup_known_issues(
        resolve_safe_path(issues_file, data_dir),
        signature=log_text,
        extra_terms=metric_terms,
        top_k=5,
    )

    if not regressions:
        summary = f"No regressions >= {threshold_pct:.1f}% detected between {baseline.run_id} and {candidate.run_id}."
        confidence = 0.85
        actions = ["Approve candidate run or archive baseline comparison."]
    else:
        top = regressions[0]
        summary = (
            f"Detected {len(regressions)} regression(s) >= {threshold_pct:.1f}%. "
            f"Worst: {top.suite}.{top.metric} degraded by {top.degradation_pct:.1f}% "
            f"({top.baseline_value} -> {top.candidate_value} {top.unit})."
        )
        confidence = round(min(0.95, 0.55 + (0.15 if evidence_logs else 0.0) + (0.2 if matched_issues else 0.0)), 2)
        actions = [m.mitigation for m in matched_issues] or [
            "Inspect highlighted log evidence and rerun the affected suite in isolation."
        ]

    return TriageReport(
        report_id=f"rep-{uuid.uuid4().hex[:8]}",
        baseline_run_id=baseline.run_id,
        candidate_run_id=candidate.run_id,
        summary=summary,
        regressions=regressions,
        evidence_logs=evidence_logs,
        matched_issues=matched_issues,
        confidence=confidence,
        recommended_actions=actions,
    )
