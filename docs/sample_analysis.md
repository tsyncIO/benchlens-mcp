# Sample Benchmark & Log Triage Analysis

Captured directly from running **`benchlens-mcp`** (`MCPServer` tools + `build_triage_report()`) on the GPU/driver benchmark fixtures in `sample_data/` (`build-2026.12.20-baseline` vs. `build-2026.12.27-candidate`, RTX 4090 24GB).

## 1. Detected Regressions (`compare_runs`, 0.56 ms)

| Suite | Metric | Baseline | Candidate | Degradation | Severity |
| :--- | :--- | :---: | :---: | :---: | :---: |
| `cyber-demo` | `p99_frame_ms` | `9.8 ms` | `14.9 ms` | **+52.04%** | `HIGH` |
| `cyber-demo` | `avg_fps` | `142.4 fps` | `118.6 fps` | **-16.71%** | `MEDIUM` |
| `raytrace-bench` | `vram_peak_mb` | `11420.0 MB` | `12890.0 MB` | **+12.87%** | `MEDIUM` |

## 2. Correlated Log Evidence (`search_logs`, 0.18–0.23 ms)

- **Line 2 (`WARN`, `shader-cache`):** `Cache miss for pipeline hash 9f4c2a1; recompiling PSOs`
- **Line 3 (`ERROR`, `telemetry`):** `Frame pacing spike detected: p99_frame_ms=14.9 (baseline 9.8)`
- **Line 4 (`WARN`, `memory`):** `Peak VRAM climbed to 12890 MB (+12.9% vs baseline) during RT pass`

## 3. Matched Known Issues (`lookup_known_issues`, 0.35 ms)

1. **`ISSUE-1042`** *(score `0.75` standalone / `1.0` combined)* — Shader cache invalidation causes frame pacing spikes on new driver.
   - **Mitigation:** Pre-warm shader cache before timed capture window and verify hash stability.
2. **`ISSUE-1088`** *(score `0.25` standalone / `1.0` combined)* — RT pass VRAM growth from unfreed staging buffers.
   - **Mitigation:** Release scratch buffers at frame boundary and compare against baseline allocation trace.

## 4. Triage Summary (`rep-d76ed66c`, confidence `0.9`)

> Detected 3 regression(s) >= 5.0%. Worst: `cyber-demo.p99_frame_ms` degraded by **52.0%** (`9.8 -> 14.9 ms`).
