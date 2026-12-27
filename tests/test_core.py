from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from benchlens_mcp.api import app
from benchlens_mcp.core import (
    DEFAULT_DATA_DIR,
    compare_runs,
    load_benchmark_run,
    lookup_known_issues,
    resolve_safe_path,
    search_logs,
)
from benchlens_mcp.db import BenchLensDB
from benchlens_mcp.triage import build_triage_report


def test_resolve_safe_path_blocks_traversal() -> None:
    with pytest.raises(ValueError):
        resolve_safe_path("../pyproject.toml", DEFAULT_DATA_DIR)


def test_compare_runs_detects_regressions() -> None:
    base = load_benchmark_run(DEFAULT_DATA_DIR / "baseline_run.json")
    cand = load_benchmark_run(DEFAULT_DATA_DIR / "candidate_run.json")
    findings = compare_runs(base, cand, threshold_pct=5.0)
    assert len(findings) == 3
    assert findings[0].suite == "cyber-demo"
    assert findings[0].metric == "p99_frame_ms"
    assert findings[0].severity == "high"


def test_search_logs_filters_by_level() -> None:
    errors = search_logs(DEFAULT_DATA_DIR / "service.log", level="ERROR")
    assert len(errors) == 1
    assert "p99_frame_ms" in errors[0].message


def test_lookup_known_issues_ranks_matches() -> None:
    matches = lookup_known_issues(
        DEFAULT_DATA_DIR / "known_issues.json",
        signature="shader-cache p99_frame_ms spike",
    )
    assert matches
    assert matches[0].issue_id == "ISSUE-1042"


def test_triage_report_and_hitl_feedback(tmp_path: Path) -> None:
    report = build_triage_report()
    assert len(report.regressions) == 3
    assert report.evidence_logs
    assert report.matched_issues

    db = BenchLensDB(tmp_path / "test.db")
    db.save_report(report)
    loaded = db.get_report(report.report_id)
    assert loaded is not None and loaded.report_id == report.report_id

    fb = db.save_feedback(report.report_id, "approved", "Matches PSO cache stall.")
    assert fb.status == "approved"
    assert len(db.list_feedback(report.report_id)) == 1


def test_fastapi_health_and_compare() -> None:
    client = TestClient(app)
    assert client.get("/health").status_code == 200
    resp = client.get("/runs/compare")
    assert resp.status_code == 200
    assert len(resp.json()) == 3
