from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from benchlens_mcp.core import (
    DEFAULT_DATA_DIR,
    compare_runs,
    load_benchmark_run,
    resolve_safe_path,
    search_logs,
)
from benchlens_mcp.db import BenchLensDB
from benchlens_mcp.schemas import (
    FeedbackRecord,
    FeedbackRequest,
    LogEvidence,
    RegressionFinding,
    TriageReport,
)
from benchlens_mcp.triage import build_triage_report

WEB_DIR = Path(__file__).resolve().parents[2] / "web"

app = FastAPI(title="BenchLens MCP API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)
db = BenchLensDB()


@app.get("/")
def dashboard() -> FileResponse:
    return FileResponse(WEB_DIR / "index.html")


@app.get("/dist/app.js")
def dashboard_js() -> FileResponse:
    return FileResponse(WEB_DIR / "dist" / "app.js", media_type="application/javascript")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "benchlens-mcp"}


@app.get("/runs/compare", response_model=list[RegressionFinding])
def api_compare_runs(
    baseline_file: str = "baseline_run.json",
    candidate_file: str = "candidate_run.json",
    threshold_pct: float = 5.0,
) -> list[RegressionFinding]:
    try:
        base = load_benchmark_run(resolve_safe_path(baseline_file, DEFAULT_DATA_DIR))
        cand = load_benchmark_run(resolve_safe_path(candidate_file, DEFAULT_DATA_DIR))
    except (ValueError, FileNotFoundError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return compare_runs(base, cand, threshold_pct=threshold_pct)


@app.get("/logs/search", response_model=list[LogEvidence])
def api_search_logs(
    query: str = "",
    level: str | None = None,
    log_file: str = "service.log",
    limit: int = 20,
) -> list[LogEvidence]:
    try:
        path = resolve_safe_path(log_file, DEFAULT_DATA_DIR)
    except (ValueError, FileNotFoundError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return search_logs(path, query=query, level=level, limit=limit)


@app.post("/triage", response_model=TriageReport)
def api_create_triage(
    baseline_file: str = "baseline_run.json",
    candidate_file: str = "candidate_run.json",
    threshold_pct: float = 5.0,
) -> TriageReport:
    try:
        report = build_triage_report(
            baseline_file=baseline_file,
            candidate_file=candidate_file,
            threshold_pct=threshold_pct,
        )
    except (ValueError, FileNotFoundError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    db.save_report(report)
    return report


@app.post("/feedback", response_model=FeedbackRecord)
def api_submit_feedback(req: FeedbackRequest) -> FeedbackRecord:
    if db.get_report(req.report_id) is None:
        raise HTTPException(status_code=404, detail=f"Report not found: {req.report_id}")
    return db.save_feedback(req.report_id, req.status, req.notes)


@app.get("/feedback", response_model=list[FeedbackRecord])
def api_list_feedback(report_id: str | None = None) -> list[FeedbackRecord]:
    return db.list_feedback(report_id=report_id)
