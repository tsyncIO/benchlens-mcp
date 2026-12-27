# Implementation Plan: BenchLens MCP

**Feature:** `001-benchlens-mcp`  
**Stack:** Python 3.11+ (`uv`), FastAPI, Pydantic v2, FastMCP (`mcp`), SQLite, pytest, Docker Compose · Next.js / TypeScript (`pnpm`/`npm`) in Phase 3

## Architecture

```text
AI Agent (Claude / Codex / LangGraph)
          │
          ▼  (MCP stdio / SSE)
   mcp_server.py (FastMCP)
     ├── search_logs
     ├── compare_runs
     └── lookup_known_issues
          │
          ▼
   Core Services (schemas.py, triage.py, db.py)
          │
          ├── FastAPI REST API (main.py) ──► Next.js / TS Dashboard (Phase 3)
          └── SQLite HITL Store (feedback + reports)
```

## Directory Layout

```text
benchlens-mcp/
├── .specify/memory/constitution.md
├── specs/001-benchlens-mcp/
│   ├── spec.md
│   ├── plan.md
│   └── tasks.md
├── pyproject.toml           # Managed with uv
├── uv.lock
├── src/benchlens_mcp/
│   ├── __init__.py
│   ├── schemas.py           # Pydantic v2 contracts
│   ├── db.py                # SQLite report + HITL feedback store
│   ├── core.py              # Pure deterministic compare/search/lookup logic
│   ├── mcp_server.py        # FastMCP tool wrapper
│   ├── triage.py            # Report builder (deterministic + pluggable LLM)
│   └── api.py               # FastAPI app
├── sample_data/
│   ├── baseline_run.json
│   ├── candidate_run.json
│   ├── service.log
│   └── known_issues.json
├── tests/
│   └── test_core.py         # pytest suite
└── eval/
    └── eval_triage.py       # Offline evaluation harness
```

## Key Technical Decisions
1. **`uv` src-layout:** Clean editable install, fast locked env, standard Python packaging.
2. **Pure core logic (`core.py`):** Shared identically by FastMCP tools, FastAPI routes, and pytest — zero duplication.
3. **Zero-key default:** Deterministic keyword/tag retrieval works out of the box; optional ChromaDB embeddings and LLM synthesis plug in cleanly behind the same Pydantic schemas.
4. **Safe file access:** Restrict log/run reads to an allowlisted data directory.
