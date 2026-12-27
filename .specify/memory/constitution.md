# BenchLens MCP Constitution

## Core Principles

### I. Specification-First SDLC (`github/spec-kit`)
No feature code is implemented before its `spec.md`, `plan.md`, and `tasks.md` exist and align with this constitution.

### II. Evidence-Grounded, Deterministic Analysis
All benchmark regressions and log matches must trace back to concrete source lines, run IDs, and numeric deltas. LLM reasoning may synthesize and prioritize findings, never fabricate metrics.

### III. Structured Contracts & Observability
Every MCP tool response and API payload MUST conform to a versioned Pydantic schema. All tool calls and triage executions MUST emit structured JSON logs.

### IV. Human-in-the-Loop (HITL) Safety
Automated triage reports are recommendations, not autonomous actions. Engineers can approve, reject, or annotate every report, with feedback persisted locally for auditability and future evaluation.

### V. Reproducible Local Tooling
- Python environment and dependencies are strictly managed with **`uv`** (`pyproject.toml` + `uv.lock`).
- Frontend (when added in Phase 3) is managed with **`npm`** (`package.json` + `package-lock.json`) or **`pnpm`**.
- Full local stack runs cleanly via `docker compose up` with zero proprietary API keys required for baseline/eval mode.

### VI. Verification Gate
Every phase closes with automated tests (`pytest`), schema checks, and evaluation harness verification (`eval/`).
