from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Iterable

from benchlens_mcp.schemas import (
    BenchmarkRun,
    KnownIssueMatch,
    LogEvidence,
    RegressionFinding,
    Severity,
)

DEFAULT_DATA_DIR = Path(__file__).resolve().parents[2] / "sample_data"
LOG_LINE_RE = re.compile(
    r"^(?P<timestamp>\S+)\s+(?P<level>INFO|WARN|ERROR)\s+\[(?P<service>[^\]]+)\]\s+(?P<message>.+)$"
)


def resolve_safe_path(filename: str, base_dir: Path = DEFAULT_DATA_DIR) -> Path:
    """Resolve a filename inside base_dir, preventing path traversal."""
    root = base_dir.resolve()
    target = (root / filename).resolve()
    if root not in target.parents and target != root:
        raise ValueError(f"Path outside allowed data directory: {filename}")
    if not target.is_file():
        raise FileNotFoundError(f"File not found: {filename}")
    return target


def load_benchmark_run(path: Path) -> BenchmarkRun:
    data = json.loads(path.read_text(encoding="utf-8"))
    return BenchmarkRun.model_validate(data)


def _severity(degradation_pct: float) -> Severity:
    if degradation_pct >= 20.0:
        return "high"
    if degradation_pct >= 10.0:
        return "medium"
    return "low"


def compare_runs(
    baseline: BenchmarkRun,
    candidate: BenchmarkRun,
    threshold_pct: float = 5.0,
) -> list[RegressionFinding]:
    """Compare baseline vs. candidate metrics and return regressions >= threshold_pct."""
    base_map = {(m.suite, m.metric): m for m in baseline.metrics}
    findings: list[RegressionFinding] = []

    for c in candidate.metrics:
        b = base_map.get((c.suite, c.metric))
        if b is None or b.value == 0:
            continue

        delta = round(c.value - b.value, 4)
        pct_change = round((delta / b.value) * 100.0, 2)
        degradation_pct = -pct_change if b.higher_is_better else pct_change

        if degradation_pct >= threshold_pct:
            findings.append(
                RegressionFinding(
                    suite=c.suite,
                    metric=c.metric,
                    unit=c.unit,
                    baseline_value=b.value,
                    candidate_value=c.value,
                    delta=delta,
                    pct_change=pct_change,
                    degradation_pct=round(degradation_pct, 2),
                    severity=_severity(degradation_pct),
                )
            )

    findings.sort(key=lambda f: f.degradation_pct, reverse=True)
    return findings


def search_logs(
    log_path: Path,
    query: str = "",
    level: str | None = None,
    limit: int = 20,
) -> list[LogEvidence]:
    """Search log lines by substring/regex and optional severity level."""
    pattern = re.compile(query, re.IGNORECASE) if query else None
    wanted_level = level.upper() if level else None
    matches: list[LogEvidence] = []

    with log_path.open("r", encoding="utf-8", errors="replace") as f:
        for idx, raw in enumerate(f, start=1):
            line = raw.strip()
            if not line:
                continue
            m = LOG_LINE_RE.match(line)
            if m:
                ts, lvl, svc, msg = (
                    m.group("timestamp"),
                    m.group("level"),
                    m.group("service"),
                    m.group("message"),
                )
            else:
                ts, lvl, svc, msg = "", "INFO", "unknown", line

            if wanted_level and lvl != wanted_level:
                continue
            if pattern and not pattern.search(line):
                continue

            matches.append(
                LogEvidence(
                    line_number=idx,
                    timestamp=ts,
                    level=lvl,
                    service=svc,
                    message=msg,
                )
            )
            if len(matches) >= limit:
                break

    return matches


def _tokenize(text: str) -> set[str]:
    return {t for t in re.split(r"[^a-z0-9_]+", text.lower()) if len(t) >= 2}


def lookup_known_issues(
    issues_path: Path,
    signature: str,
    extra_terms: Iterable[str] = (),
    top_k: int = 5,
) -> list[KnownIssueMatch]:
    """Rank historical issues against an error/regression signature using token overlap."""
    raw_issues = json.loads(issues_path.read_text(encoding="utf-8"))
    query_tokens = _tokenize(signature)
    for term in extra_terms:
        query_tokens.update(_tokenize(term))

    if not query_tokens:
        return []

    scored: list[KnownIssueMatch] = []
    for item in raw_issues:
        doc_tokens = _tokenize(
            " ".join(
                [
                    item.get("title", ""),
                    item.get("summary", ""),
                    " ".join(item.get("tags", [])),
                ]
            )
        )
        overlap = query_tokens & doc_tokens
        if not overlap:
            continue
        score = round(min(1.0, len(overlap) / max(1, min(len(query_tokens), 5))), 2)
        scored.append(
            KnownIssueMatch(
                issue_id=item["issue_id"],
                title=item["title"],
                score=score,
                summary=item["summary"],
                mitigation=item["mitigation"],
            )
        )

    scored.sort(key=lambda s: s.score, reverse=True)
    return scored[:top_k]
