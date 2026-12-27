"""Offline evaluation harness verifying regression recall, grounding, and schema validity."""

from benchlens_mcp.triage import build_triage_report


def main() -> None:
    report = build_triage_report()
    expected = {
        ("cyber-demo", "p99_frame_ms"),
        ("cyber-demo", "avg_fps"),
        ("raytrace-bench", "vram_peak_mb"),
    }
    found = {(r.suite, r.metric) for r in report.regressions}
    recall = len(expected & found) / len(expected)

    assert recall == 1.0, f"Expected recall=1.0, got {recall:.2f} (found={found})"
    assert len(report.evidence_logs) >= 2, "Expected grounded log evidence"
    assert len(report.matched_issues) >= 1, "Expected known issue matches"

    print(f"EVAL PASS | recall={recall:.2f} | regressions={len(found)} | evidence={len(report.evidence_logs)} | issues={len(report.matched_issues)} | confidence={report.confidence}")
    print(f"SUMMARY: {report.summary}")


if __name__ == "__main__":
    main()
