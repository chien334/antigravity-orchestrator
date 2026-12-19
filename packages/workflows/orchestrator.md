---
name: orchestrator
description: Multi-Channel Multi-Agent Orchestrator - Turn-1 preflight auto-routing across Desktop (~60%), AGY Periodic Table workers, and OpenCode Go CLI Channel C (Hybrid 45% API-fleet share, 4-worker parallel pool, 18 curated + discovered models), 3-Stage Circuit Breaker, and real-time SSE dashboard
---

# Triple-Channel Multi-Agent Orchestrator

Start full-session Multi-Agent Orchestrator mode:

1. **MANDATORY Turn-1 Pre-Flight Gate (Execute FIRST)**:
   - Before decomposing tasks or calling `invoke_subagent`, ALWAYS run:
     ```bash
     python3 ~/.gemini/tools/orchestrator/client.py preflight --workspace .
     ```
     *(If `~/.gemini/tools/orchestrator/client.py` is absent, use `tools/orchestrator/client.py` or `packages/orchestrator/client.py`.)*
   - `preflight` checks/auto-starts the `:8484` Orchestrator Dashboard (`http://localhost:8484`), probes live Gemini Desktop App readiness (`desktop_share.desktop_ready`) and local OpenCode CLI readiness (`opencode_ready`, including offline local CLI probe when the server is unreachable), allocates pending DAG tasks (`target_desktop_share=0.60`, `target_opencode_share=0.45`), and outputs exactly one of the 4 execution modes:
     | `desktop_ready` | `opencode_ready` | `execution_mode` | Dispatch Summary |
     |---|---|---|---|
     | `true` | `true` | `TRIPLE_CHANNEL` | Desktop 60% + OpenCode 45% + AGY Subagents |
     | `true` | `false` | `HYBRID_60_DESKTOP` | Gemini Desktop App Ready — Target 60% Desktop / 40% AGY |
     | `false` | `true` | `HYBRID_OPENCODE` | OpenCode CLI ~45% + AGY Subagents ~55% Parallel |
     | `false` | `false` | `API_ONLY_100` | Desktop App & OpenCode Unavailable — 100% AGY Subagents |
   - `budget_mode == "api_only"` forces `API_ONLY_100`; `--no-opencode` disables Channel C; `--no-desktop` disables Channel A.
   - SQLite persistence is active at `tools/orchestrator/orchestrator.db` (or `packages/orchestrator/orchestrator.db`).

2. **Triple-Channel Fire & Delegate Protocol (Command & Control vs. Implementation)**:
   - **Zero Direct Code Implementation**: The Orchestrator NEVER writes application code, executes test suites directly, or dumps raw DB/log diagnostics in the main session.
   - **Orchestrator Command & Control Exception**: Running `client.py preflight`, `client.py allocate-dag`, `client.py update`, `client.py next-ready`, `client.py opencode-status`, and dispatching Channel A tasks via `client.py desktop-ask` / Channel C tasks via `client.py opencode-dispatch` (`run_command` with `WaitMsBeforeAsync: 500`) **ARE required Orchestrator dispatch operations** — execute them directly!
   - **Case A — `TRIPLE_CHANNEL` (`desktop_ready == true` AND `opencode_ready == true`)**:
     - **Channel A (`gemini-desktop-app` — ~60% tasks, `$0.00` AGY API spend, `0` focus switches)**:
       - Read-only synthesis (`spec-engineer`, `task-planner`, `code-reviewer`, `performance-auditor`, `doc-generator` critique — omit `--allow-edits`):
         `python3 ~/.gemini/tools/orchestrator/client.py desktop-ask --task <TASK_ID> --agent <ROLE> --workspace . --prompt "<BOUNDED_PROMPT>"`
       - Mutating heavy `builder` or non-critical `debugger` (max **1** per `parallel_group` — pass `--allow-edits`):
         `python3 ~/.gemini/tools/orchestrator/client.py desktop-ask --task <TASK_ID> --agent builder --workspace . --allow-edits --prompt "<BOUNDED_PROMPT>"`
       - **Parallel-Group Mutex Invariant**: Dispatch **at most 1** task per `parallel_group` to `desktop-ask` so `Gemini.app`'s single-window lock NEVER serializes sibling workers.
     - **Channel B (`AGY Subagents` — ~55% of non-security API-fleet work, concurrent in the same turn)**:
       - Sibling parallel `builder` (`<=3` files), `test-engineer`, `scout` -> `invoke_subagent(Model="inherit")` (**Gemini 4 Helium** — token-saving high-efficiency workhorse, `>40%` fewer output tokens, `$1.50 / $7.50 / $0.075`; legacy `gemini-4-hydrogen` is aliased to `gemini-4-helium`).
       - Non-security strong personas, `>=4`-file builders, Circuit Breaker Stage 2 spillover -> `invoke_subagent(Model="pro")` (**Gemini 4 Neon**).
       - **Rule 1 Security Audits** (`security-auditor`, `has_security_impact=True`, auth/crypto/OWASP/CVE/migration scopes, `critical` security), `debugger(critical)`, and Circuit Breaker Stage 3 -> `invoke_subagent(Model="pro")` (**Gemini 4 Carbon**, `high`).
     - **Channel C (`OpenCode Go CLI` — ~45% API-fleet share, 4-worker parallel pool)**:
       - `ORCHESTRATOR_OPENCODE_SHARE=0.45` default; `ORCHESTRATOR_OPENCODE_MAX_CONCURRENCY=4` (clamped `1..8`) runs up to 4 `opencode run` subprocesses concurrently on strictly disjoint file scopes.
       - Dispatch synchronously via `run_command` (`WaitMsBeforeAsync: 500`) with `--task`, `--agent`, and `--sync`:
         `python3 ~/.gemini/tools/orchestrator/client.py opencode-dispatch --task <TASK_ID> --agent <ROLE> --model opencode-go/<model> --reasoning-effort <EFFORT> --workspace . --sync --prompt "<BOUNDED_PROMPT>"`
       - Strong non-security personas (`spec-engineer`, `task-planner`, `code-reviewer`, `debugger`, `performance-auditor`) are eligible for Tier-1/Tier-2 OpenCode models; sibling builders/tests/docs use Tier-3/Tier-4.
       - Quota/peak auto-rotation + 1-shot transient failover are automatic (`ORCHESTRATOR_OPENCODE_PLAN=go`, threshold 90%, DeepSeek UTC `2x` peak avoidance).
   - **Case B — `HYBRID_60_DESKTOP` (`desktop_ready == true`, `opencode_ready == false`)**:
     - Keep the **HARD INVARIANT (~60% Desktop share)**: do NOT send `spec-engineer`, `task-planner`, `code-reviewer`, `doc-generator`, non-critical `debugger`, `performance-auditor`, or the primary heavy `builder` of a wave to AGY `pro`/`inherit`; use Channel A `desktop-ask` via `run_command` (`WaitMsBeforeAsync: 500`). Remaining ~40% runs on Channel B `invoke_subagent(Model="inherit"|"pro")`.
   - **Case C — `HYBRID_OPENCODE` (`desktop_ready == false`, `opencode_ready == true`)**:
     - No Desktop dispatch. Partition non-security work concurrently between **Channel C OpenCode CLI (~45% share, 4-worker pool)** and **Channel B AGY Subagents (~55%)**. Strong personas (`spec-engineer`, `task-planner`, `code-reviewer`, `debugger`, `performance-auditor`) may take Tier-1/Tier-2 OpenCode candidates when non-security; `builder`/tester/docs go to Tier-3/Tier-4 or AGY Helium/Neon. Rule 1/2 tasks stay on AGY API.
   - **Case D — `API_ONLY_100` (`desktop_ready == false`, `opencode_ready == false`, or `--api-only`/`--no-opencode`)**:
     - Automatically and seamlessly dispatch **100%** of tasks via `invoke_subagent`:
       - `Model="pro"` for `gemini-4-carbon` / `gemini-4-neon` roles (`security-auditor`, `spec-engineer`, `task-planner`, `code-reviewer`, `debugger`, multi-file `builder >=4` files).
       - `Model="inherit"` for `gemini-4-helium` roles (bounded `builder <=3` files, `test-engineer`, `scout`, `code-simplifier`, `doc-generator`).
   - **Reactive Yield**: End your turn immediately after dispatching Channel A (`run_command`, `WaitMsBeforeAsync=500`) + Channel B (`invoke_subagent`) + Channel C (`opencode-dispatch --sync`) workers. Never poll or sleep.

3. **Periodic Table + OpenCode 4-Tier Intelligent Model Routing**:
   - 🖥️ **Channel A 60% Peer (`gemini-desktop-app` via `client.py desktop-ask`)**: Active when `desktop_ready == true` (`$0.00` AGY API spend, `0` focus switches, `mode="task"`, `background=True`, `allow_edits=True/False`).
   - ✦ **AGY Tier 1: Frontier Security & Escalation (`gemini-4-carbon`, `Model="pro"`, `effort: high`)**: Rule 1 security audits, auth/crypto/OWASP/CVE/migration scopes, `critical` security tasks, and CB Stage 3 (`retry_count >= 3`). **Rule 1 Lock**: NEVER route security work to OpenCode or Desktop.
   - ⚡✦ **AGY Tier 1.5 / 2: SWE Frontier (`gemini-4-neon`, `Model="pro"`/`"inherit"`, `effort: low..xhigh`)**: Non-security `spec-engineer`, `task-planner`, `code-reviewer`, `debugger`, `performance-auditor`, multi-file `builder` (`>=4` files) in `API_ONLY_100` / spillover, and CB Stage 2 (`retry_count == 2`).
   - ⚡ **AGY Tier 3: Token-Saving High-Efficiency Workhorse (`gemini-4-helium`, `Model="inherit"`, `>40%` fewer output tokens at `$1.50 / $7.50 / $0.075`)**: Bounded parallel `builder` slices (`<=3` files), `test-engineer`, `scout`, and fallback when OpenCode is unavailable/busy/share-saturated. *(Legacy `gemini-4-hydrogen` is aliased to `gemini-4-helium`.)*
   - ⚙️ **Channel C: OpenCode Go CLI (`opencode-go/*`, 18 curated models across 4 strength tiers + dynamic discovery, target share `ORCHESTRATOR_OPENCODE_SHARE=0.45`, 4-worker parallel pool `ORCHESTRATOR_OPENCODE_MAX_CONCURRENCY=4`)**:
     - Local `opencode run -m provider/model#variant --format json --thinking --auto`; no-variant models (e.g. `opencode-go/mimo-v2.6-pro`) omit `#variant`.
     - **Tier 1 (`opencode_frontier`)**: `glm-5.4`, `glm-5.3`, `kimi-k3.1-pro`, `qwen4-max`, `qwen3.8-max`, `grok-4.7` — eligible non-security strong personas (`spec-engineer`, `task-planner`, `code-reviewer`, `orchestrator`) and critical non-security reasoning.
     - **Tier 2 (`opencode_reasoning`)**: `deepseek-v4-pro`, `minimax-m4`, `mimo-v2.6-pro` — `debugger` / `performance-auditor` deep RCA & root-cause work.
     - **Tier 3 (`opencode_swe`)**: `deepseek-v4.1-flash`, `deepseek-v4.1-flash-fast`, `gpt-5.6-luna`, `minimax-m3.1-flash`, `qwen3.8-flash` — high-velocity builders & multi-file implementation.
     - **Tier 4 (`opencode_efficient`/`opencode_bulk`)**: `gpt-6-luna`, `claude-haiku-5-5`, `glm-5.3-flash`, `hy4-flash` — micro-tasks, docs, tests, bulk fan-out.
     - **Dynamic discovery**: `opencode models` (TTL cached, `ORCHESTRATOR_OPENCODE_DISCOVERY_TTL=60`) enriches any installed non-curated model from `~/.cache/opencode/models.json`; collision-safe normalization preserves exact `provider/model` IDs.
     - **Quota/peak auto-rotation**: Monthly spend per model from SQLite `opencode_jobs` vs plan allowance (`ORCHESTRATOR_OPENCODE_PLAN`: `go`/`go-plus`/`go-teams`; threshold `ORCHESTRATOR_OPENCODE_QUOTA_THRESHOLD=0.90`) rotates at `>=90%` or when a DeepSeek model is in its UTC Mon–Fri `01:00–04:00`/`06:00–10:00` `2x` peak window. If all peers hit 100%, task spills to AGY API (`allowance_exhausted`).
     - **1-shot failover**: On transient OpenCode failure (`timed_out`, HTTP 429/rate limit/quota, 5xx/overloaded, network reset) after Attempt 1, automatically fails over once to the next healthy tier peer (`attempt_count=2`, `failover_from_model`, `failover_reason`); never fails over on `rejected_secrets`, `cancelled`, or auth/permission errors.
   - ⚡ **AGY Tier 4: Micro / Bulk Fallback (`gemini-4-helium`, `Model="inherit"`, `low`)**: Docs, `code-simplifier`, `observability` and micro-tasks when OpenCode Go CLI is unavailable or share saturated. *(Retired `gemini-4-argon` is aliased to `gemini-4-neon` only; bare `MODEL_REGISTRY` has 3 AGY models.)*

4. **3-Stage Fast-Retry & Escalation Circuit Breaker (Channel B API Only)**:
   - Retries NEVER offload to Desktop or OpenCode.
   - **Stage 1 (`retry_count == 1`)**: Helium `invoke_subagent(Model="inherit")` performs 1 fast self-healing turn (`effort: xhigh`).
   - **Stage 2 (`retry_count == 2`)**: Escalate to **Gemini 4 Neon** (`invoke_subagent(Model="pro")`, `high`/`xhigh`).
   - **Stage 3 (`retry_count >= 3`)** or security impact: Trip hard directly to **Gemini 4 Carbon** (`invoke_subagent(Model="pro")`, `high` effort).

5. **Condition-Based DAG Scheduling & Parallel Fan-Out**:
   - Group independent tasks using `parallel_group` (e.g., `BUILD-PARALLEL`) and prerequisites with `depends_on`.
   - Discover ready unblocked tasks via `python3 ~/.gemini/tools/orchestrator/client.py next-ready`.
   - Enforce the **Decoupled File Scope Invariant**: parallel workers across Channel A, Channel B, and up to 4 concurrent Channel C OpenCode workers MUST operate on strictly disjoint files. Overlapping files require `depends_on` ordering in `workflow-plan`.

6. **Token Telemetry & Turnkey CLI Subcommands**:
   - **Turn-1 Mandatory Pre-Flight Gate**:
     `python3 ~/.gemini/tools/orchestrator/client.py preflight --workspace .`
     `python3 ~/.gemini/tools/orchestrator/client.py preflight --tasks-json tasks.json --apply`
     `python3 ~/.gemini/tools/orchestrator/client.py preflight --budget-mode balanced --opencode-model opencode-go/glm-5.4 --workspace .`
     `python3 ~/.gemini/tools/orchestrator/client.py preflight --no-desktop` *(force `HYBRID_OPENCODE` or `API_ONLY_100`)*
     `python3 ~/.gemini/tools/orchestrator/client.py preflight --no-opencode` *(disable Channel C)*
   - **DAG Allocation & Ready Queue**:
     `python3 ~/.gemini/tools/orchestrator/client.py allocate-dag --target-desktop-share 0.60 --target-opencode-share 0.45 --opencode-available --apply`
     `python3 ~/.gemini/tools/orchestrator/client.py next-ready`
   - **Channel A Desktop Dispatch (`run_command`, `WaitMsBeforeAsync: 500`)**:
     `python3 ~/.gemini/tools/orchestrator/client.py desktop-ask --task <TASK_ID> --agent <ROLE> --workspace . [--allow-edits] --prompt "..."`
     `python3 ~/.gemini/tools/orchestrator/client.py desktop-jobs --limit 20` / `desktop-cancel --job-id <JOB_ID>`
   - **Channel C OpenCode Go CLI Dispatch (`client.py opencode-*` / REST `/api/opencode/*`)**:
     `python3 ~/.gemini/tools/orchestrator/client.py opencode-status` *(alias `opencode-doctor`; shows 4-slot pool, plan, quota status, allowance totals)*
     `python3 ~/.gemini/tools/orchestrator/client.py opencode-dispatch --task <TASK_ID> --agent <ROLE> --model opencode-go/deepseek-v4.1-flash --reasoning-effort high --workspace . --sync --prompt "..."` *(alias `opencode-ask`; `--sync` waits and wakes orchestrator, `--async` or omit for background queue)*
     `python3 ~/.gemini/tools/orchestrator/client.py opencode-jobs --limit 20` / `opencode-cancel --job-id <JOB_ID>`
   - **Smart Router & Model Registry**:
     `python3 ~/.gemini/tools/orchestrator/client.py recommend --agent <AGENT> --complexity <low|medium|high|critical> [--budget-mode ...] [--desktop-available] [--read-only] [--retry-count <N>] [--security-impact]`
     `python3 ~/.gemini/tools/orchestrator/client.py models`
   - **Telemetry & Audit Export**:
     `python3 ~/.gemini/tools/orchestrator/client.py update --task <TASK_ID> --agent <AGENT> --status <running|completed> --progress <N> --model <MODEL> --reasoning-effort <EFFORT>`
     `python3 ~/.gemini/tools/orchestrator/client.py export --format markdown --out docs/reports/mission_audit_report.md`
