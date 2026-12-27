from __future__ import annotations

import json
import logging
import time
from typing import Any

from mcp.server.mcpserver import MCPServer

from benchlens_mcp.core import (
    DEFAULT_DATA_DIR,
    compare_runs as _compare_runs,
    load_benchmark_run,
    lookup_known_issues as _lookup_known_issues,
    resolve_safe_path,
    search_logs as _search_logs,
)

logger = logging.getLogger("benchlens.mcp")
logging.basicConfig(level=logging.INFO, format="%(message)s")

mcp = MCPServer("benchlens-mcp")


def _log_tool_call(tool: str, start: float, result_count: int) -> None:
    payload = {
        "event": "mcp_tool_call",
        "tool": tool,
        "duration_ms": round((time.perf_counter() - start) * 1000, 2),
        "result_count": result_count,
    }
    logger.info(json.dumps(payload))


@mcp.tool()
def search_logs(
    query: str = "",
    level: str | None = None,
    log_file: str = "service.log",
    limit: int = 20,
) -> list[dict[str, Any]]:
    """Search service logs by keyword/regex and optional severity (INFO, WARN, ERROR)."""
    start = time.perf_counter()
    path = resolve_safe_path(log_file, DEFAULT_DATA_DIR)
    results = _search_logs(path, query=query, level=level, limit=limit)
    _log_tool_call("search_logs", start, len(results))
    return [r.model_dump() for r in results]


@mcp.tool()
def compare_runs(
    baseline_file: str = "baseline_run.json",
    candidate_file: str = "candidate_run.json",
    threshold_pct: float = 5.0,
) -> list[dict[str, Any]]:
    """Compare baseline and candidate benchmark runs and flag regressions >= threshold_pct."""
    start = time.perf_counter()
    base = load_benchmark_run(resolve_safe_path(baseline_file, DEFAULT_DATA_DIR))
    cand = load_benchmark_run(resolve_safe_path(candidate_file, DEFAULT_DATA_DIR))
    results = _compare_runs(base, cand, threshold_pct=threshold_pct)
    _log_tool_call("compare_runs", start, len(results))
    return [r.model_dump() for r in results]


@mcp.tool()
def lookup_known_issues(
    signature: str,
    issues_file: str = "known_issues.json",
    top_k: int = 5,
) -> list[dict[str, Any]]:
    """Retrieve historical known issues matching an error or regression signature."""
    start = time.perf_counter()
    path = resolve_safe_path(issues_file, DEFAULT_DATA_DIR)
    results = _lookup_known_issues(path, signature=signature, top_k=top_k)
    _log_tool_call("lookup_known_issues", start, len(results))
    return [r.model_dump() for r in results]


if __name__ == "__main__":
    mcp.run()
