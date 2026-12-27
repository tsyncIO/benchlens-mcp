# Tasks: BenchLens MCP (`001-benchlens-mcp`)

## Phase 0 — Spec & Project Bootstrap
- [x] Initialize repository with `uv init` and `git init -b main`
- [x] Configure local git author (`Tanvir Kabir Shaon <mtanvir360@gmail.com>`)
- [x] Write `.specify/memory/constitution.md`
- [x] Write `specs/001-benchlens-mcp/spec.md`
- [x] Write `specs/001-benchlens-mcp/plan.md`
- [x] Write `specs/001-benchlens-mcp/tasks.md`
- [ ] User review & approval of specification

## Phase 1 — Core Engine, Schemas & Sample Data
- [ ] Add dependencies via `uv add fastapi uvicorn pydantic mcp` and `uv add --dev pytest httpx`
- [ ] Create realistic `sample_data/` (`baseline_run.json`, `candidate_run.json`, `service.log`, `known_issues.json`)
- [ ] Implement `src/benchlens_mcp/schemas.py` (Pydantic v2 contracts)
- [ ] Implement `src/benchlens_mcp/core.py` (`compare_runs`, `search_logs`, `lookup_known_issues`) with safe path checks
- [ ] Implement `src/benchlens_mcp/db.py` (SQLite store for reports & HITL feedback)
- [ ] Implement `src/benchlens_mcp/triage.py` (structured `TriageReport` synthesis)

## Phase 2 — MCP Server, FastAPI & Verification
- [ ] Implement `src/benchlens_mcp/mcp_server.py` (FastMCP tools + structured JSON logging)
- [ ] Implement `src/benchlens_mcp/api.py` (REST endpoints)
- [ ] Write `tests/test_core.py` and verify with `uv run pytest`
- [ ] Write `eval/eval_triage.py` and run offline evaluation

## Phase 3 — Frontend Dashboard & Docker
- [ ] Scaffold minimal Next.js / TypeScript dashboard in `web/` (managed with `npm`/`pnpm`)
- [ ] Add `Dockerfile` and `docker-compose.yml`
- [ ] Update `README.md` with architecture diagram, quickstart, and demo instructions
