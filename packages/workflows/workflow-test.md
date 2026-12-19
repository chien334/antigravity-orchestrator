---
name: workflow-test
description: Stage 4 Testing Workflow - Implement tests matching acceptance criteria from docs/specs/{feature_id}.spec.md using Gemini 4 Helium and produce docs/reports/test_report.json
---

# Stage 4: Automated Verification & Testing Workflow

## 1. Objective & Persona
- **Persona**: `test-engineer`
- **Channel & Model Engine**: ⚡ **Channel B — Gemini 4 Helium** (`invoke_subagent(Model="flash")`, `--model gemini-4-helium`, `reasoning_effort: medium | high`)  
  *Token-saving high-efficiency workhorse: >40% fewer output tokens at $1.50 / $7.50 / $0.075, with high-throughput test authoring and sandbox test execution (198 tok/s, ~2x faster than Neon) and 95% cache savings ($0.075 / 1M cache tokens).*  
  *(Legacy `gemini-4-hydrogen` is aliased to `gemini-4-helium`.)*  
  *(Fallback to ⚡ **Gemini 3.8 Flash** (`Model="flash"`, `low`) in `cost_saving` mode; **Gemini 4 Neon** (`Model="pro"`, `medium`) in `quality_first` mode).*  
  *(**3-Stage Fast-Retry Circuit Breaker**: Retries never offload to Desktop. At `retry_count == 1`, allow 1 fast self-healing turn on Helium (`Model="flash"`, `effort: xhigh`). At `retry_count == 2`, escalate to ⚡✦ **Gemini 4 Neon** (`Model="pro"`, `high` or `xhigh`). If regressions persist at `retry_count >= 3` or implicate security boundaries, trip hard to `debugger` on ✦ **Gemini 4 Carbon** (`Model="pro"`, `effort: high`).)*
- **Primary Skill**: `test-driven-development`

---

## 2. Input Contract
- **Prerequisite**: Stage 3 Builders must have completed implementation and passed syntax sanity checks.
- **Inputs Required**:
  1. Acceptance Criteria & Gherkin Scenarios from `docs/specs/{feature_id}.spec.md`.
  2. Modified source code files from Stage 3.
  3. Existing project test conventions.

---

## 3. Execution Steps
1. **Emit Start Telemetry**:
   ```bash
   python3 ~/.gemini/tools/orchestrator/client.py update \
     --task "TEST-{FEATURE}" \
     --agent "test-engineer" \
     --model "gemini-4-helium" \
     --effort "medium" \
     --complexity "medium" \
     --status "running" \
     --progress 20 \
     --scope "tests/test_{feature}.py" \
     --notes "Writing unit and integration assertions at 198 tok/sec"
   ```
2. **Implement Test Scenarios**:
   - Write comprehensive unit tests for every branch, boundary condition, and edge case defined in the spec.
   - Use standard frameworks (e.g. `unittest`, `pytest`, `jest`, `vitest`).
3. **Execute Test Suite & 3-Stage Fast-Retry Circuit Breaker**:
   - Run tests and capture machine-readable output.
   - If tests fail:
     * **Stage 1 (`retry_count == 1`)**: Fast self-healing retry turn on `gemini-4-helium` with elevated reasoning (`--effort xhigh`).
     * **Stage 2 (`retry_count == 2`)**: Escalate to `debugger` / fixer on **Gemini 4 Neon** (`--model gemini-4-neon --effort high`, or `xhigh` if `complexity == "high"`).
     * **Stage 3 (`retry_count >= 3` or security impact)**: Trip circuit breaker hard! Escalate to `debugger` with **Gemini 4 Carbon** (`--model gemini-4-carbon --effort high`) for final frontier failure isolation.
   - All tests must achieve 100% pass rate before advancing.
4. **Artifact Generation**: Produce `docs/reports/test_report.json`.
5. **Emit Completion Telemetry**:
   ```bash
   python3 ~/.gemini/tools/orchestrator/client.py update \
     --task "TEST-{FEATURE}" \
     --agent "test-engineer" \
     --model "gemini-4-helium" \
     --effort "medium" \
     --status "completed" \
     --progress 100 \
     --input-tokens {IN_TOK} \
     --output-tokens {OUT_TOK} \
     --cache-tokens {CACHE_TOK} \
     --scope "docs/reports/test_report.json" \
     --notes "All tests passed with 100% success rate on Gemini 4 Helium"
   ```

---

## 4. Output Contract (Artifact Schema)
Save to: `docs/reports/test_report.json`

```json
{
  "feature_id": "{feature_id}",
  "timestamp": "{ISO_8601_TIMESTAMP}",
  "tester": "test-engineer",
  "engine": "gemini-4-helium",
  "summary": {
    "total_tests": 12,
    "passed": 12,
    "failed": 0,
    "skipped": 0,
    "duration_seconds": 1.15
  },
  "test_suites": [
    {
      "name": "tests/test_{feature}.py",
      "status": "PASSED",
      "assertions": 28
    }
  ],
  "acceptance_criteria_verified": [
    "AC-1: Successful payload processing",
    "AC-2: Input boundary validation rejection",
    "AC-3: Error handling on network timeout"
  ],
  "verdict": "PASSED"
}
```

> **Handoff**: The test report `docs/reports/test_report.json` and git diff are passed as input to **Stage 5 (`workflow-review`)**.
