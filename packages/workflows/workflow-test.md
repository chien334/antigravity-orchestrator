---
name: workflow-test
description: Stage 4 Testing Workflow - Implement tests matching acceptance criteria from docs/specs/{feature_id}.spec.md across Triple-Channel modes (TRIPLE_CHANNEL / HYBRID_60_DESKTOP / HYBRID_OPENCODE / API_ONLY_100) using Gemini 4 Helium or OpenCode Go CLI (18 curated + discovered models, 45% share, 4-worker pool) and produce docs/reports/test_report.json
---

# Stage 4: Automated Verification & Testing Workflow

## 1. Objective & Persona
- **Persona**: `test-engineer`
- **Turn-1 Pre-Flight & Execution Modes**: Governed by `python3 ~/.gemini/tools/orchestrator/client.py preflight --workspace .`, which selects `TRIPLE_CHANNEL`, `HYBRID_60_DESKTOP`, `HYBRID_OPENCODE`, or `API_ONLY_100`. This stage runs on **Channel B** or **Channel C**; Desktop Channel A (`desktop-ask`, `HYBRID_60_DESKTOP`/`TRIPLE_CHANNEL`) is reserved for sequential heavy synthesis, not bulk test fan-out.
- **Channel & Model Engine**:
  - ⚡ **Channel B — Gemini 4 Helium** (`invoke_subagent(Model="inherit")`, `--model gemini-4-helium`, `reasoning_effort: medium | high`), token-saving high-efficiency workhorse (`>40%` fewer output tokens, `$1.50 / $7.50 / $0.075`; legacy `gemini-4-hydrogen` is aliased to `gemini-4-helium`), 95% cache savings.
  - ⚙️ **Channel C — OpenCode Go CLI** (`client.py opencode-dispatch --task TEST-{FEATURE} --agent test-engineer --model opencode-go/hy4-flash --reasoning-effort high --workspace . --sync`), default Tier-4 bulk tester (`hy4-flash`, `$100/mo` Go allowance), with peers `gpt-6-luna`, `claude-haiku-5-5`, `glm-5.3-flash`, `qwen3.8-flash` from the **18 curated `opencode-go/*` models across 4 strength tiers + dynamic `opencode models` discovery**. Target share `ORCHESTRATOR_OPENCODE_SHARE=0.45`; **4-worker parallel pool** `ORCHESTRATOR_OPENCODE_MAX_CONCURRENCY=4` (each worker on disjoint test files). Quota/peak auto-rotation (`ORCHESTRATOR_OPENCODE_PLAN` `go`/`go-plus`/`go-teams`, 90% threshold, DeepSeek UTC `2x` peak avoidance) and 1-shot transient failover apply automatically.
  - *(Fallback **Gemini 4 Neon** (`Model="pro"`, `medium`) in `quality_first` mode; when OpenCode is unavailable/queue busy/share reached, spills to AGY Helium; in `API_ONLY_100`, 100% AGY subagents.)*
  - *(**Strong Persona Routing**: non-security strong personas `spec-engineer`, `task-planner`, `code-reviewer`, `debugger`, `performance-auditor` are eligible for OpenCode Tier-1/Tier-2 models — including `debugger` root-cause escalation on Tier-2 `deepseek-v4-pro`/`minimax-m4`/`mimo-v2.6-pro` and `code-reviewer` on Tier-1 `glm-5.4` — while security-impacting work stays locked to `gemini-4-carbon`.)*
  - *(**Rule 1 & Rule 2**: Security-sensitive test boundaries stay on `gemini-4-carbon` (`high`) and are NEVER routed to OpenCode or Desktop. 3-Stage Fast-Retry Circuit Breaker retries NEVER offload to Desktop or OpenCode: Stage 1 `retry_count == 1` Helium `Model="inherit"` `xhigh`; Stage 2 `retry_count == 2` Gemini 4 Neon `Model="pro"` `high`/`xhigh`; Stage 3 `retry_count >= 3` or security impact trips to `debugger` on Gemini 4 Carbon `Model="pro"` `high`.)*
- **Primary Skill**: `test-driven-development` *(+ `opencode-worker` when Channel C is active)*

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
     --notes "Writing unit and integration assertions with >40% fewer output tokens"
   ```
2. **Implement Test Scenarios**:
   - Write comprehensive unit tests for every branch, boundary condition, and edge case defined in the spec.
   - Use standard frameworks (e.g. `unittest`, `pytest`, `jest`, `vitest`).
   - For Channel C dispatch, use sync wakeup (`--sync`) and strictly disjoint test file scopes across concurrent OpenCode workers (check `client.py opencode-status` for pool slots and quota; failover fields `attempt_count`, `failover_from_model`, `failover_reason` are recorded in `opencode_jobs`).
3. **Execute Test Suite & 3-Stage Fast-Retry Circuit Breaker**:
   - Run tests and capture machine-readable output.
   - If tests fail:
     * **Stage 1 (`retry_count == 1`)**: Fast self-healing retry turn on `gemini-4-helium` with elevated reasoning (`--effort xhigh`).
     * **Stage 2 (`retry_count == 2`)**: Escalate to `debugger` / fixer on **Gemini 4 Neon** (`--model gemini-4-neon --effort high`, or `xhigh` if `complexity == "high"`).
     * **Stage 3 (`retry_count >= 3` or security impact)**: Trip circuit breaker hard! Escalate to `debugger` with **Gemini 4 Carbon** (`--model gemini-4-carbon --effort high`) for final frontier failure isolation. Rule 1 security boundaries NEVER route to OpenCode/Desktop.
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
