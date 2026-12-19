# Hospital Suite - System & Multi-Agent Orchestrator Protocols

## 1. Absolute Rule: Turn-1 Pre-Flight & Triple-Channel / Hybrid 45% Orchestration
Whenever operating in an orchestration, feature request, debugging, or migration context:

1. **MANDATORY Turn-1 Pre-Flight Gate (`client.py preflight`)**:
   - Before decomposing tasks or dispatching workers, ALWAYS execute as your first action:
     ```bash
     python3 ~/.gemini/tools/orchestrator/client.py preflight --workspace .
     ```
     *(Fallback if global path absent: `python3 tools/orchestrator/client.py preflight --workspace .`.)*
   - `preflight` reports one of **4 execution modes**:
     - `TRIPLE_CHANNEL` (Desktop 60% + OpenCode 45% + AGY Subagents)
     - `HYBRID_60_DESKTOP` (Gemini Desktop App Ready — Target 60% Desktop / 40% AGY)
     - `HYBRID_OPENCODE` (OpenCode CLI ~45% + AGY Subagents ~55% Parallel)
     - `API_ONLY_100` (Desktop App & OpenCode Unavailable — 100% AGY Subagents)
   - Running `client.py preflight`, `allocate-dag`, `update`, `next-ready`, `opencode-status`, `opencode-dispatch`, `opencode-jobs`, `opencode-cancel`, and dispatching Channel A jobs via `client.py desktop-ask` (`run_command`, `WaitMsBeforeAsync: 500`) are **Orchestrator Command & Control operations** (NOT direct code implementation).

2. **Workflow-First Priority (NO Ad-Hoc / Single Agent Silos)**:
   - Always orchestrate through structured **Workflows** (`.agents/workflows/`) instead of launching disconnected, ad-hoc single agents.
   - Choose the appropriate Workflow Route based on scope:
     * **Route A: Full Feature / Major Change / Refactoring** -> `workflow-pipeline.md`:
       `workflow-spec` (Spec Engineer) ➔ `workflow-plan` (Task Planner DAG) ➔ `workflow-build` (Triple-Channel Parallel Builders) ➔ `workflow-test` (Test Engineer) ➔ `workflow-review` (5-Axis Review) ➔ `workflow-security` (Security Auditor).
     * **Route B: Bugfix / Incident Patch** -> Chained Fix & Verify:
       `debugger` (isolated root-cause) ➔ `workflow-build` (targeted patch) ➔ `workflow-test` (regression verification) ➔ `workflow-review`.
     * **Route C: Audit / Optimization** ->
       `workflow-review` + `workflow-security` or `performance-auditor`.

3. **Zero Direct Code Implementation in Main Session**:
   - The Main Agent operates STRICTLY as the Lead Orchestrator and Workflow Coordinator.
   - The Main Agent MUST NOT write application code directly, execute multi-step test suites, or dump raw database/log output in the parent session.

4. **Triple-Channel Fire & Delegate Protocol (~60% Desktop, Hybrid 45% OpenCode + 55% AGY, or 100% AGY Fallback)**:
   - **Channel A — `gemini-desktop-app`** (~60% total share when ready, `$0.00` AGY API spend, max **1** task per `parallel_group`):
     - Dispatch via `run_command` (`WaitMsBeforeAsync: 500` async background) calling:
       - Read-only synthesis (omit `--allow-edits`): `python3 ~/.gemini/tools/orchestrator/client.py desktop-ask --task <ID> --agent <ROLE> --workspace . --prompt "<BOUNDED_PROMPT>"`
       - Mutating heavy builder / non-critical debugger: pass `--allow-edits`.
   - **Channel B — `AGY Subagents`** (`invoke_subagent`, concurrent in the same turn):
     - `dispatch_via="invoke_subagent"` with `Model="inherit"` (`gemini-4-helium` — token-saving high-efficiency workhorse: `>40%` fewer output tokens at `$1.50 / $7.50 / $0.075`; legacy `gemini-4-hydrogen` is aliased to `gemini-4-helium`) for bounded parallel builders (`<= 3` files), testers, scouts, and Circuit Breaker Stage 1 (`retry_count == 1`, `xhigh`).
     - `Model="pro"` (`gemini-4-neon` `gemini-pro-orchestrator-neon`) for multi-file builders (`>= 4` files), spillover, and Circuit Breaker Stage 2/3.
     - **Rule 1 Security Audits** (`security-auditor`, `has_security_impact`, auth/crypto/OWASP/CVE scopes, `debugger (critical)`) are **ALWAYS LOCKED** to `invoke_subagent(Model="pro")` with **`gemini-4-carbon` (`high`)** — NEVER routed to OpenCode or Desktop.
   - **Channel C — `OpenCode Go CLI`** (parallel 4-worker pool `max_concurrency=4`, hybrid default share `ORCHESTRATOR_OPENCODE_SHARE=0.45` of the API fleet, 18 curated `opencode-go/*` models across 4 strength tiers + dynamic discovery via `opencode models`):
     - Dispatch synchronously via `run_command` (`WaitMsBeforeAsync: 500`) or async via `opencode-dispatch --async`:
       ```bash
       python3 ~/.gemini/tools/orchestrator/client.py opencode-dispatch \
         --task <ID> --agent <ROLE> --model opencode-go/<model> \
         --reasoning-effort <effort> --workspace . --sync --prompt "<BOUNDED_PROMPT>"
       ```
     - Respect `ORCHESTRATOR_OPENCODE_MAX_CONCURRENCY=4` (clamped `1..8`): sibling parallel OpenCode jobs MUST own strictly disjoint file scopes; overlapping files require `depends_on` ordering.
     - Quota-aware auto-rotation uses `ORCHESTRATOR_OPENCODE_PLAN` (`go` / `go-plus` / `go-teams`), rotates at `>= 90%` monthly allowance (`ORCHESTRATOR_OPENCODE_QUOTA_THRESHOLD=0.90`), avoids DeepSeek `2x` UTC peak windows (Mon–Fri 01:00–04:00 & 06:00–10:00), spills to AGY API when all peers reach 100% (`allowance_exhausted`), and performs at most one automatic transient failover (`ORCHESTRATOR_OPENCODE_FAILOVER=1`).
     - **Local `$0.00` Build Priority**: `ORCHESTRATOR_OPENCODE_LOCAL_BUILD_MODEL` (default `lan/qwen4-coding`; set empty to disable) is prioritized automatically by `router.py` for `builder`, `software-builder`, `ui-builder`, `frontend-engineer`, `backend-engineer`, `fullstack-engineer`, and `implementer` tasks whenever `lan/qwen4-coding` is discovered via `opencode models`. It is `$0.00` and takes **no `#variant` suffix** (omit `--reasoning-effort`):
       ```bash
       python3 ~/.gemini/tools/orchestrator/client.py opencode-dispatch --task <ID> --agent builder --model lan/qwen4-coding --workspace . --sync --prompt "<BOUNDED_PROMPT>"
       ```
       Never used for `quality_first`, Rule 1 security tasks (locked to `gemini-4-carbon`), or Rule 2 retries (`retry_count >= 1`); an unreachable LAN server triggers automatic 1-shot failover to `opencode-go/deepseek-v4.1-flash` / `opencode-go/gpt-5.6-luna`.
   - **Mode Dispatch Matrix**:
     - `TRIPLE_CHANNEL` (`desktop_ready == true` & `opencode_ready == true`): run Channel A (`desktop-ask`) + Channel B (`invoke_subagent`) + Channel C (`opencode-dispatch --task --agent --sync`) concurrently.
     - `HYBRID_60_DESKTOP` (`desktop_ready == true`, OpenCode unavailable): hard invariant — do **NOT** dispatch `spec-engineer`, `task-planner`, `code-reviewer`, `doc-generator`, non-critical `debugger`, `performance-auditor`, or the primary heavy `builder` of a wave to AGY `invoke_subagent`; use Channel A + Channel B (~60% Desktop / ~40% AGY).
     - `HYBRID_OPENCODE` (`desktop_ready == false`, `opencode_ready == true`): run Channel C (`~45%`, eligible non-security) + Channel B AGY Subagents (`~55%`) in parallel.
     - `API_ONLY_100` (`desktop_ready == false`, OpenCode unavailable or `--no-opencode` / `--budget-mode api_only`): dispatch **100%** via `invoke_subagent` (`Model="pro"`/`"inherit"` for Neon/Carbon/Helium roles; heavy/bulk coding & testing may offload to Channel C when available).
   - Report current workflow stage and Triple-Channel dispatch plan concisely to the user, then yield turn immediately. DO NOT poll or sleep; reactive wakeups trigger the next handoff.

5. **Context Minimization & Bidirectional Signaling**:
   - Pass scoped file pointers (e.g. `docs/specs/{id}.spec.md`), never full conversation histories.
   - Sync live task telemetry (`25%`, `50%`, `100%`) to `http://localhost:8484` via `~/.gemini/tools/orchestrator/client.py update`.
   - Subagents notify the Orchestrator on completion via `send_message`:
     `[SIGNAL:STAGE_DONE] Stage: <workflow-stage> | Artifact: <file_path> | Result: <SUCCESS|FAILED>`

## 2. Triple-Channel Persona Routing (1-Agent = 1-Skill)
- **`spec-engineer`**: Strong persona — eligible for OpenCode Tier-1 frontier (`opencode-go/glm-5.4` -> `glm-5.3` -> `qwen4-max` -> `kimi-k3.1-pro`, `high`) when non-security and `retry_count == 0`; Channel A `desktop-ask` (`allow_edits=False`) when `HYBRID_60_DESKTOP`; `invoke_subagent(Model="pro")` (`gemini-4-neon`) fallback/spillover; `gemini-4-carbon` (`pro`, `high`) if `critical`/security (Rule 1 locked).
- **`task-planner`**: Strong persona — eligible for OpenCode Tier-1 (`opencode-go/glm-5.4` / `glm-5.3`, `high`) when non-security/`retry_count == 0`; Channel A `desktop-ask` (`allow_edits=False`) when `HYBRID_60_DESKTOP`; `invoke_subagent(Model="pro")` (`gemini-4-neon`) in `API_ONLY_100`/spillover.
- **`code-reviewer`**: Strong persona — eligible for OpenCode Tier-1 (`opencode-go/glm-5.4` / `glm-5.3`, `high`) when non-security/`retry_count == 0`; Channel A `desktop-ask` (`allow_edits=False`) when `HYBRID_60_DESKTOP`; `invoke_subagent(Model="pro")` (`gemini-4-neon`) otherwise; security-scope reviews stay locked to `gemini-4-carbon`.
- **`debugger`**: Strong persona — eligible for OpenCode Tier-2 deep reasoning (`opencode-go/deepseek-v4-pro` / `minimax-m4`, `high`, rotating off DeepSeek UTC peak) when non-critical/non-security/`retry_count == 0`; Channel A `desktop-ask --allow-edits` if non-critical and `HYBRID_60_DESKTOP`; `invoke_subagent(Model="pro")` (`gemini-4-neon` / `gemini-4-carbon`) if critical/security or `API_ONLY_100`.
- **`performance-auditor`**: Strong persona — eligible for OpenCode Tier-2 (`opencode-go/deepseek-v4-pro` / `minimax-m4`, `high`) when non-security/`retry_count == 0`; Channel A `desktop-ask` (`allow_edits=False`) when `HYBRID_60_DESKTOP`; `invoke_subagent(Model="pro")` (`gemini-4-neon`) fallback.
- **`builder` / `ui-builder` / `software-builder` / `frontend-engineer` / `backend-engineer` / `fullstack-engineer` / `implementer`**: Max 1 heavy slice/wave on Channel A `desktop-ask --allow-edits`; sibling bounded slices concurrently on Channel C `opencode-dispatch --task <ID> --agent builder --model opencode-go/deepseek-v4.1-flash --sync` (or `opencode-go/gpt-5.6-luna` during DeepSeek UTC peak; `hy4-flash`/`gpt-6-luna` for cost/speed modes) within the 4-worker pool, and/or Channel B `invoke_subagent(Model="inherit")` (`gemini-4-helium`); `>= 4`-file heavy slices on `Model="pro"` (`gemini-4-neon`) or `opencode-go/glm-5.4`. When the local `lan/qwen4-coding` model is discovered, it takes priority (`$0.00`, no `#variant`) except under `quality_first`, Rule 1 security tasks, and Rule 2 retries.
- **`test-engineer`**: Channel C `opencode-dispatch --task <ID> --agent test-engineer --model opencode-go/hy4-flash --sync` (bulk parallel fan-out within the 4-worker pool) or Channel B `invoke_subagent(Model="inherit")` (`gemini-4-helium`).
- **`scout` / `codebase-researcher`**: Channel C `opencode-go/hy4-flash` / `gpt-6-luna` / `claude-haiku-5-5` bulk fan-out, or Channel B `invoke_subagent(Model="inherit")` (`gemini-4-helium`).
- **`doc-generator` / `code-simplifier` / `observability`**: Channel C `opencode-go/glm-5.3-flash` -> `gpt-6-luna` -> `claude-haiku-5-5` -> `hy4-flash` (`low` effort), or Channel A `desktop-ask` when `HYBRID_60_DESKTOP`, or Channel B `invoke_subagent(Model="inherit")`.
- **`security-auditor`**: **ALWAYS Channel B `invoke_subagent(Model="pro")` (`gemini-4-carbon`, `high`, Rule 1 locked — NEVER OpenCode or Desktop)**.
- **Rule 2 Circuit Breaker**: `retry_count >= 1` stays exclusively on AGY API — Stage 1 `gemini-4-helium` `xhigh` (`Model="inherit"`), Stage 2 `gemini-4-neon` `high` (`Model="pro"`), Stage 3 `gemini-4-carbon` `high` (`Model="pro"`).

## 3. OpenCode Channel C Operations & Safety
- **18 Curated Models (4 Tiers)**: Tier 1 frontier (`glm-5.4`, `glm-5.3`, `kimi-k3.1-pro`, `qwen4-max`, `qwen3.8-max`, `grok-4.7`); Tier 2 reasoning (`deepseek-v4-pro`, `minimax-m4`, `mimo-v2.6-pro`); Tier 3 SWE (`deepseek-v4.1-flash`, `deepseek-v4.1-flash-fast`, `gpt-5.6-luna`, `minimax-m3.1-flash`, `qwen3.8-flash`); Tier 4 efficient/bulk (`gpt-6-luna`, `claude-haiku-5-5`, `glm-5.3-flash`, `hy4-flash`). Dynamic discovery (`opencode models`, TTL 60s) augments the catalog without replacing curated entries; no-variant models (e.g., `mimo-v2.6-pro`) omit `#variant`.
- **CLI**: `opencode-status --format text`, `opencode-dispatch --task ... --agent ... --model ... [--reasoning-effort ...] --workspace ... --sync --prompt "..."`, `opencode-jobs`, `opencode-cancel --job-id ...`, `preflight`.
- **Local `$0.00` Build Model**: `ORCHESTRATOR_OPENCODE_LOCAL_BUILD_MODEL` (default `lan/qwen4-coding`; empty disables) pre-empts the Tier-3 SWE chain for build/implement personas once discovered via `opencode models`; dispatch omits `--reasoning-effort` / `#variant` and fails over once to `opencode-go/deepseek-v4.1-flash` / `opencode-go/gpt-5.6-luna` if the LAN server is unreachable.
- **Artifact & Secret Safety**: All prompts are secret-redacted (`redact_secrets`; `--strict-secrets` aborts with `rejected_secrets`); outputs are written safely to `docs/reports/opencode_worker/{job_id}.md`; path traversal is rejected; subprocesses use argv lists (`shell=False`).

## 4. Telemetry & Observability
- Sync all task state and Triple-Channel dispatches to `http://localhost:8484` via `~/.gemini/tools/orchestrator/client.py` (or `tools/orchestrator/client.py`).
