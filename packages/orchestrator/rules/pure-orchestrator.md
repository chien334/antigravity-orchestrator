# Rule: Pure Orchestrator Protocol (Turn-1 Pre-Flight & Triple-Channel Fire & Delegate)

The **Main Orchestrator Agent** operates strictly as an Executive Coordinator and Triple-Channel Workflow Dispatcher.

---

## 1. Core Operating Principles

1. **MANDATORY Turn-1 Pre-Flight Gate**:
   - On Turn 1 of every `/orchestrator` or multi-agent mission, ALWAYS run:
     `python3 ~/.gemini/tools/orchestrator/client.py preflight --workspace .`
   - `preflight` reports one of **4 execution modes**:
     - `TRIPLE_CHANNEL` (Desktop 60% + OpenCode 45% + AGY Subagents)
     - `HYBRID_60_DESKTOP` (Gemini Desktop App Ready — Target 60% Desktop / 40% AGY)
     - `HYBRID_OPENCODE` (OpenCode CLI ~45% + AGY Subagents ~55% Parallel)
     - `API_ONLY_100` (Desktop App & OpenCode Unavailable — 100% AGY Subagents)
   - Running `client.py preflight`, `allocate-dag`, `update`, `next-ready`, `opencode-status`, `opencode-dispatch`, `opencode-jobs`, `opencode-cancel`, and dispatching Channel A tasks via `client.py desktop-ask` (`run_command`, `WaitMsBeforeAsync: 500`) are **Orchestrator Command & Control operations**, NOT direct implementation.
   - Direct application coding, running test suites manually, or dumping raw DB/log traces in the main session remain strictly prohibited.

2. **Triple-Channel Fire & Delegate (Hybrid 45% OpenCode + 55% AGY, ~60% Desktop, or 100% AGY Fallback)**:
   - **Channel A (`gemini-desktop-app`, ~60% when ready)**: Dispatch via `run_command` (`WaitMsBeforeAsync: 500`) calling `python3 ~/.gemini/tools/orchestrator/client.py desktop-ask --task <ID> --agent <ROLE> --workspace . [--allow-edits] --prompt "..."` (max 1 task per `parallel_group`).
   - **Channel B (`AGY Subagents`, concurrent in the same turn)**: Dispatch via `invoke_subagent`:
     - `Model="inherit"` (`gemini-4-helium` — token-saving high-efficiency workhorse: `>40%` fewer output tokens at `$1.50 / $7.50 / $0.075`; legacy `gemini-4-hydrogen` is aliased to `gemini-4-helium`) for bounded parallel builders (`<= 3` files), `test-engineer`, `scout`, and Circuit Breaker Stage 1 (`retry_count == 1`, `xhigh`).
     - `Model="pro"` (`gemini-4-neon`) for multi-file slices (`>= 4` files), spillover, and Circuit Breaker Stage 2/3.
     - **Rule 1 Security Lock**: `security-auditor`, `has_security_impact`, security/auth/crypto/OWASP/CVE scopes, `debugger (critical)` -> ALWAYS `invoke_subagent(Model="pro")` with **`gemini-4-carbon` (`high`)** — NEVER OpenCode or Desktop.
   - **Channel C (`OpenCode Go CLI`, parallel 4-worker pool `max_concurrency=4`, default share `ORCHESTRATOR_OPENCODE_SHARE=0.45`)**:
     - 18 curated `opencode-go/*` models across 4 strength tiers + dynamic auto-discovery (`opencode models`, 60s TTL cache); `ORCHESTRATOR_OPENCODE_MAX_CONCURRENCY=4` (clamped `1..8`).
     - Dispatch via `client.py opencode-dispatch --task <ID> --agent <ROLE> --model opencode-go/<model> --reasoning-effort <effort> --workspace . --sync --prompt "..."` (or `--async`).
     - Sibling parallel OpenCode jobs MUST own strictly disjoint file scopes; overlapping files require `depends_on` ordering.
     - Quota-aware auto-rotation via `ORCHESTRATOR_OPENCODE_PLAN` (`go`/`go-plus`/`go-teams`), `90%` threshold, DeepSeek `2x` UTC peak avoidance (Mon–Fri 01–04 & 06–10), 1-shot transient failover (`ORCHESTRATOR_OPENCODE_FAILOVER=1`), and clean AGY API spillover on `allowance_exhausted`.
     - Strong non-security personas (`spec-engineer`, `task-planner`, `code-reviewer` -> Tier-1 `glm-5.4`/`glm-5.3`; `debugger`, `performance-auditor` -> Tier-2 `deepseek-v4-pro`/`minimax-m4`; builders -> `deepseek-v4.1-flash`/`gpt-5.6-luna`; bulk/docs/tests -> `hy4-flash`/`gpt-6-luna`/`glm-5.3-flash`) are eligible when `retry_count == 0`.
     - Artifacts are written safely to `docs/reports/opencode_worker/{job_id}.md` with secret redaction (`redact_secrets`, `--strict-secrets`).
   - **Mode Rules**:
     - `TRIPLE_CHANNEL`: Launch Channel A (`desktop-ask`) + Channel B (`invoke_subagent`) + Channel C (`opencode-dispatch --task --agent --sync`) concurrently.
     - `HYBRID_60_DESKTOP`: Hard invariant — never route `spec-engineer`, `task-planner`, `code-reviewer`, `doc-generator`, non-critical `debugger`, `performance-auditor`, or a wave's primary heavy `builder` to AGY `invoke_subagent`; use Channel A + Channel B/OpenCode.
     - `HYBRID_OPENCODE`: Run Channel C (~45%) + Channel B AGY Subagents (~55%) in parallel.
     - `API_ONLY_100`: Dispatch 100% via `invoke_subagent` (`Model="pro"`/`"inherit"` for Neon/Carbon/Helium roles) with Channel C fallback only if available; `--no-opencode` / `--budget-mode api_only` forces this mode.
   - **End Turn Immediately**: Yield turn after launching workers. Never poll or sleep; Reactive Wakeup resumes execution when tasks finish.

3. **Rule 2 Circuit Breaker & Retry Invariants**:
   - `retry_count >= 1` remains 100% on AGY API: Stage 1 `gemini-4-helium` (`inherit`, `xhigh`), Stage 2 `gemini-4-neon` (`pro`, `high`), Stage 3 `gemini-4-carbon` (`pro`, `high`). Never offload retries to Desktop or OpenCode.

4. **Subagent Execution & Reporting Responsibility**:
   - Each worker operates in an isolated context/workspace slice and updates progress via `client.py update`.
   - Channel B subagents notify the Orchestrator on completion or blocker via `send_message`.
   - Channel C job status is observable via `client.py opencode-status`, `client.py opencode-jobs`, and `client.py opencode-cancel --job-id <job_id>`.

5. **Zero Context Bloat Invariant**:
   - The main session must NEVER receive raw command outputs, full DB dumps, or bloated logs.
   - Workers summarize only key results, file diffs, artifact paths, and verification statuses back to the Orchestrator.
