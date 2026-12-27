# benchlens-mcp

Local-first **MCP server**, **regression detection engine**, **log triage API**, **review dashboard**, and **human-in-the-loop (HITL) feedback store** for benchmark and service performance workflows. Python dependencies are managed by **`uv`**.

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
          ├── FastAPI REST API + Dashboard (http://localhost:8000/)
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

# Start FastAPI server + TypeScript dashboard at http://localhost:8000/
PYTHONPATH=src uv run uvicorn benchlens_mcp.api:app --reload

# Start FastMCP stdio server
PYTHONPATH=src uv run python -m benchlens_mcp.mcp_server
```

## Frontend (`TypeScript`)

```bash
cd web
npm run build
```

The compiled dashboard bundle is written to `web/dist/app.js` and served directly by FastAPI at `/dist/app.js`.

## Vector Retrieval (`ChromaDB`)

`src/benchlens_mcp/vector_store.py` provides an optional `query_issues_chroma()` helper that indexes `sample_data/known_issues.json` into ChromaDB for semantic similarity lookup.

## Quickstart (Docker)

```bash
docker compose up --build
```

Then open **http://localhost:8000/** to run triage, inspect regressions and log evidence, and record Approve / Correct / Reject HITL feedback.

## MCP Tools
- `compare_runs(baseline_file, candidate_file, threshold_pct=5.0)` — detects metric regressions and assigns severity (`low` | `medium` | `high`).
- `search_logs(query, level, log_file, limit)` — regex/keyword search over multi-service logs with line numbers.
- `lookup_known_issues(signature, issues_file, top_k)` — retrieves matching historical incidents and mitigation hints.

## Sample Triage Analysis

See [`docs/sample_analysis.md`](docs/sample_analysis.md) for the live MCP output captured across `build-2026.12.20-baseline` vs. `build-2026.12.27-candidate` (3 regressions flagged, worst `p99_frame_ms` +52.0%, 3 log evidence lines, 2 known-issue matches, confidence `0.9`).

## API Endpoints
- `GET /` — BenchLens review dashboard
- `GET /health` — service health check
- `GET /runs/compare` — compare baseline vs. candidate benchmark JSON
- `GET /logs/search` — search service logs with optional level filter
- `POST /triage` — generate & persist a structured `TriageReport`
- `POST /feedback` · `GET /feedback` — record & list HITL feedback
