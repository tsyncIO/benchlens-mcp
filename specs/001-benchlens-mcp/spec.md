# Feature Specification: BenchLens MCP

**Feature Branch:** `001-benchlens-mcp`  
**Status:** Draft (Ready for Review)  
**Created:** 2026-12-27

## 1. Problem Statement
Engineering and performance-testing teams routinely compare benchmark runs across builds, drivers, and hardware while manually digging through noisy multi-service logs and historical bug notes to diagnose regressions. **BenchLens MCP** provides a general-purpose, local-first **Model Context Protocol (MCP)** server, triage engine, and lightweight review dashboard that automates regression detection, log search, historical issue lookup, and human-in-the-loop (HITL) feedback.

## 2. Target Users & Use Cases
- **Performance / Test Engineers:** Compare baseline vs. candidate benchmark JSON/CSV runs (`nvbench`, FrameView-style, or generic metrics) and immediately spot statistically meaningful regressions.
- **AI Coding / Operations Agents:** Call structured MCP tools (`search_logs`, `compare_runs`, `lookup_known_issues`) during troubleshooting and root-cause analysis (RCA).
- **Engineering Leads:** Review structured triage reports, inspect evidence lines, and record Approve/Correct decisions.

## 3. Functional Requirements

### FR-1: Benchmark Regression Detection (`compare_runs`)
- Ingest a baseline and candidate benchmark run (JSON schema supporting `suite`, `metric`, `value`, `unit`, `higher_is_better`).
- Compute absolute and percentage deltas for every matched metric.
- Flag regressions exceeding configurable thresholds (default: `>= 5%` degradation).
- Return structured `RegressionFinding[]` objects with severity (`low` | `medium` | `high`).

### FR-2: Service Log Search (`search_logs`)
- Search structured/unstructured log files by keyword, regex, or severity (`INFO` | `WARN` | `ERROR`).
- Return bounded evidence snippets with line numbers, timestamps, and service names.

### FR-3: Historical Issue Retrieval / RAG (`lookup_known_issues`)
- Match error signatures and regression metrics against a local knowledge base of past incidents (`known_issues.json`, extensible to ChromaDB vector embeddings).
- Return ranked `KnownIssueMatch[]` records with mitigation hints and relevance scores.

### FR-4: MCP Server Interface
- Expose FR-1, FR-2, and FR-3 as typed tools via **FastMCP** (`mcp` Python SDK) over stdio/SSE so any MCP-compatible AI agent can invoke them.
- Emit structured JSON logs for every tool invocation (tool name, duration, result count).

### FR-5: Structured Triage Report API
- Expose a **FastAPI** backend (`/health`, `/runs/compare`, `/logs/search`, `/triage`, `/feedback`).
- Produce Pydantic-validated `TriageReport` objects containing: `report_id`, `summary`, `regressions`, `evidence_logs`, `matched_issues`, `confidence`, and `recommended_actions`.

### FR-6: Human-in-the-Loop (HITL) Feedback Loop
- Persist triage reports and engineer feedback (`approved` | `rejected` | `corrected` + notes) in **SQLite** (PostgreSQL-ready schema).

### FR-7: Evaluation Harness
- Provide a repeatable offline eval script (`eval/eval_triage.py`) verifying regression detection recall, evidence grounding, and schema validity across test fixtures.

### FR-8: Web Dashboard (Phase 3)
- Provide a minimal **Next.js / TypeScript** UI displaying run comparisons, triage reports, evidence logs, and Approve/Reject feedback buttons.

## 4. Non-Functional Requirements
- **Zero-key local mode:** All core flows run locally with deterministic fallback without requiring external LLM API keys.
- **Portability:** Single `docker-compose.yml` spins up backend and UI.
- **Observability:** Structured JSON logs on API and MCP tool boundaries.
- **Security:** Strictly validate file paths to prevent path traversal on log/run ingestion; never execute shell commands from log content.

## 5. Out of Scope (v0.1)
- Direct integration with proprietary internal CI/telemetry systems.
- Autonomous production rollbacks or ticket creation without human approval.
