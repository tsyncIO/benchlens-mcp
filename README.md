# benchlens-mcp

Local-first **MCP server**, **regression detection engine**, **log triage API**, and **human-in-the-loop (HITL) feedback store** for benchmark and service performance workflows.

Built spec-first following [`github/spec-kit`](https://github.com/github/spec-kit) (`specs/001-benchlens-mcp/`), with Python dependencies managed by **`uv`**.

## Architecture

```text
AI Agent (Claude / Codex / LangGraph)
          │  (MCP stdio)
          ▼
   benchlens_mcp.mcp_server (FastMCP)
     ├── search_logs
     ├── compare_runs
     └── lookup_known_issues
          │
          ▼
   Core Services (schemas.py · core.py · triage.py · db.py)
          │
          ├── FastAPI REST API (/health, /runs/compare, /logs/search, /triage, /feedback)
          └── SQLite HITL Store (reports + approve/reject/correct feedback)
```

## Quickstart (`uv`)

```bash
# Install / sync environment
uv sync

# Run unit tests
PYTHONPATH=src uv run pytest -v

# Run offline evaluation harness
PYTHONPATH=src uv run python eval/eval_triage.py

# Start FastAPI server
PYTHONPATH=src uv run uvicorn benchlens_mcp.api:app --reload

# Start FastMCP stdio server
PYTHONPATH=src uv run python -m benchlens_mcp.mcp_server
```

## MCP Tools
- `compare_runs(baseline_file, candidate_file, threshold_pct=5.0)` — detects metric regressions and assigns severity (`low` | `medium` | `high`).
- `search_logs(query, level, log_file, limit)` — regex/keyword search over multi-service logs with line numbers.
- `lookup_known_issues(signature, issues_file, top_k)` — retrieves matching historical incidents and mitigation hints.
