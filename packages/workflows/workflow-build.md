---
name: workflow-build
description: Stage 3 Implementation Workflow - Execute Triple-Channel parallel build slices from docs/plans/{feature_id}.plan.md concurrently across Channel A Gemini.app Desktop (max 1 heavy slice/wave with --allow-edits), Channel B AGY Fleet, and Channel C OpenCode Go CLI (4-worker parallel pool, 45% share, 18 curated + discovered models, local $0.00 lan/qwen4-coding build priority, quota rotation & 1-shot failover) on disjoint files
---

# Stage 3: Parallel Software Implementation Workflow

## 1. Objective & Persona
- **Persona**: `builder` (or specialized `builder-fe`, `builder-be`, `builder-db`, `ui-builder`, plus non-security `debugger` / `performance-auditor` slices)
- **Triple-Channel Model & Dispatch Routing** (governed by Turn-1 `client.py preflight --workspace .`, which emits `TRIPLE_CHANNEL`, `HYBRID_60_DESKTOP`, `HYBRID_OPENCODE`, or `API_ONLY_100`, plus `allocate-dag --target-opencode-share 0.45 --opencode-available`):
  - **Primary Heavy Builder Slice when Desktop is ready (`HYBRID_60_DESKTOP` or `TRIPLE_CHANNEL`, Max 1 per `parallel_group`)**:
    🖥️ **Channel A — `gemini-desktop-app`** (`$0.00` AGY API spend, `0` focus switches, `mode="task"`, `allow_edits=True`).
    **HARD INVARIANT**: When `desktop_ready == true`, dispatch the primary heavy builder slice (`file_count >= 4` or `complexity == "high"`, max **1** per `parallel_group`) via `run_command` (`WaitMsBeforeAsync: 500`):
    ```bash
    python3 ~/.gemini/tools/orchestrator/client.py desktop-ask \
      --task "{TASK_ID}" \
      --agent builder \
      --workspace . \
      --allow-edits \
      --prompt "Implement {TASK_ID} per docs/plans/{feature_id}.plan.md. Scope is strictly limited to {TARGET_FILES}. Run local syntax/compile checks and report exact modified files and check results."
    ```
  - **Sibling Bounded Parallel Slices (`file_count <= 3`, Concurrent in Same Turn)**:
    ⚡ **Channel B — Gemini 4 Helium** (`invoke_subagent(Model="inherit")`, `--model gemini-4-helium`, `reasoning_effort: medium | high | xhigh`, token-saving high-efficiency workhorse with `>40%` fewer output tokens at `$1.50 / $7.50 / $0.075`; legacy `gemini-4-hydrogen` is aliased to `gemini-4-helium`) or ⚙️ **Channel C — OpenCode Go CLI** via `client.py opencode-dispatch --task "{TASK_ID}" --agent builder --model opencode-go/deepseek-v4.1-flash --reasoning-effort high --workspace . --sync` (or `opencode-go/hy4-flash` in cost/speed-first; default share `ORCHESTRATOR_OPENCODE_SHARE=0.45`).
    - **OpenCode 4-Worker Parallel Pool**: `ORCHESTRATOR_OPENCODE_MAX_CONCURRENCY=4` (clamped `1..8`) runs up to **4 concurrent `opencode run` subprocesses** (`opencode-worker-0..3`, `concurrency_safe=True`, `SAFE (pool 4)`). Concurrent OpenCode jobs MUST own strictly disjoint files; overlapping files require `depends_on` ordering. Cancelling one job terminates only that job's subprocess.
    - **18 Curated Models Across 4 Tiers + Dynamic Discovery**: Tier-1 frontier (`glm-5.4`, `glm-5.3`, `kimi-k3.1-pro`, `qwen4-max`, `qwen3.8-max`, `grok-4.7`) for non-security strong personas (`spec-engineer`, `task-planner`, `code-reviewer`, `debugger`, `performance-auditor` eligible when non-security); Tier-2 reasoning (`deepseek-v4-pro`, `minimax-m4`, `mimo-v2.6-pro`) for `debugger`/`performance-auditor`; Tier-3 SWE (`deepseek-v4.1-flash`, `deepseek-v4.1-flash-fast`, `gpt-5.6-luna`, `minimax-m3.1-flash`, `qwen3.8-flash`) for builders; Tier-4 efficient/bulk (`gpt-6-luna`, `claude-haiku-5-5`, `glm-5.3-flash`, `hy4-flash`) for docs/micro/tests/bulk. Additional installed models discovered dynamically via `opencode models` (TTL cache `ORCHESTRATOR_OPENCODE_DISCOVERY_TTL=60`, enriched from `~/.cache/opencode/models.json`).
    - **Quota/Peak Auto-Rotation & 1-Shot Failover**: Router tracks monthly spend in SQLite `opencode_jobs` against `ORCHESTRATOR_OPENCODE_PLAN` (`go`/`go-plus`/`go-teams`), rotates at `>=90%` (`ORCHESTRATOR_OPENCODE_QUOTA_THRESHOLD`) or DeepSeek UTC Mon–Fri `01:00–04:00`/`06:00–10:00` `2x` peak (e.g., builder -> `gpt-5.6-luna`), spills to AGY API at 100% (`allowance_exhausted`). Worker fails over once on transient `timed_out`/429/5xx/network errors (`attempt_count=2`, `failover_from_model`, `failover_reason`); never on `rejected_secrets`, `cancelled`, or auth errors.
    - **Local `$0.00` Build Priority**: `ORCHESTRATOR_OPENCODE_LOCAL_BUILD_MODEL` (default `lan/qwen4-coding`; set empty to disable) is prioritized automatically by `router.py` for `builder`, `software-builder`, `ui-builder`, `frontend-engineer`, `backend-engineer`, `fullstack-engineer`, and `implementer` slices whenever `lan/qwen4-coding` is discovered via `opencode models`. It costs `$0.00`, carries **no `#variant` suffix** (omit `--reasoning-effort`), and fails over once to the cloud SWE peers `opencode-go/deepseek-v4.1-flash` / `opencode-go/gpt-5.6-luna` when the LAN server is unreachable. It is never used for `quality_first`, Rule 1 security tasks (locked to `gemini-4-carbon`), or Rule 2 retries (`retry_count >= 1`).
  - **When `HYBRID_OPENCODE` (`desktop_ready == false`, `opencode_ready == true`)**:
    ⚙️ Dispatch ~45% of non-security eligible slices to Channel C OpenCode (up to 4 concurrent workers, `--sync`) and ~55% to Channel B AGY Subagents (`Model="inherit"` for `<=3` files, `Model="pro"` for `>=4` files), all on disjoint files.
  - **Additional Multi-File Slices (`file_count >= 4` spillover or `API_ONLY_100` mode)**:
    ⚡✦ **Channel B — Gemini 4 Neon** (`invoke_subagent(Model="pro")` or `"inherit"`, `--model gemini-4-neon`, `reasoning_effort: medium | high | xhigh`).
  - *(Security-sensitive builders touching auth/crypto/migrations stay strictly on Channel B `Model="pro"` **Gemini 4 Carbon**; **Rule 1 Carbon Security Lock** is never bypassed by OpenCode/Desktop/failover. `cost_saving` bounded slices fall back to Channel C `opencode-go/hy4-flash` or AGY `gemini-4-helium` `Model="inherit"`.)*
  - *(**Rule 2 3-Stage Circuit Breaker Escalation**: Retries NEVER offload to Desktop or OpenCode. `retry == 1` runs on Channel B Helium `Model="inherit"` (`xhigh`); `retry == 2` escalates to Channel B Neon `Model="pro"`; `retry >= 3` or security impact trips hard to Channel B Carbon `Model="pro"`.)*
- **Primary Skill**: `frontend-ui-engineering` / `api-and-interface-design` / `incremental-implementation` *(+ `opencode-worker` when Channel C is active)*

---

## 2. Input Contract
- **Prerequisite**: Stage 2 Plan completed, and all tasks in `depends_on` are in `completed` status (evaluated via `GET /api/dag/ready` or `python3 ~/.gemini/tools/orchestrator/client.py next-ready`).
- **Input Slice**: Specific Task ID entry from `docs/plans/{feature_id}.plan.md`.
- **Target File Boundary**: Strictly disjoint file sets per worker across Channel A, Channel B, and up to 4 concurrent Channel C OpenCode workers (Decoupled File Scope Invariant).

---

## 3. Execution Steps
1. **Emit Start Telemetry**:
   ```bash
   # Use --model gemini-desktop-app for Channel A primary slice, gemini-4-helium for <=3f Channel B, or gemini-4-neon for >=4f Channel B
   # For Channel C use opencode-go/deepseek-v4.1-flash (or auto-selected Tier-3/Tier-4 peer)
   python3 ~/.gemini/tools/orchestrator/client.py update \
     --task "{TASK_ID}" \
     --agent "builder" \
     --model "gemini-4-helium" \
     --reasoning-effort "high" \
     --group "{PARALLEL_GROUP}" \
     --status "running" \
     --progress 10 \
     --scope "{TARGET_FILES}" \
     --notes "Implementing disjoint file slice"
   ```
2. **Minimal Blast-Radius Implementation**:
   - Write code strictly adhering to the architectural contracts defined in the plan.
   - Do not touch files assigned to parallel peers (across Channel A, Channel B, or sibling Channel C OpenCode workers).
   - Run syntax and compile sanity checks locally (`python3 -m py_compile`, `tsc --noEmit`, etc.).
3. **Channel C OpenCode Sync Dispatch Pattern** (for eligible non-security slices):
   ```bash
   python3 ~/.gemini/tools/orchestrator/client.py opencode-dispatch \
     --task "{TASK_ID}" \
     --agent builder \
     --model opencode-go/deepseek-v4.1-flash \
     --reasoning-effort high \
     --workspace . \
     --sync \
     --prompt "Implement {TASK_ID} from docs/plans/{feature_id}.plan.md. Scope strictly limited to {TARGET_FILES}. Do not modify files owned by sibling workers."
   ```
   *(No-variant models such as `opencode-go/mimo-v2.6-pro` omit `--reasoning-effort`; command omits `#variant` automatically. Check pool slots, plan, quota status via `client.py opencode-status`.)*
4. **Channel C Local `$0.00` Build Dispatch** (when `lan/qwen4-coding` is discovered via `opencode models`):
   ```bash
   python3 ~/.gemini/tools/orchestrator/client.py opencode-dispatch --task "{TASK_ID}" --agent builder --model lan/qwen4-coding --workspace . --sync --prompt "<BOUNDED_PROMPT>"
   ```
   *(Local priority applies to `builder`, `software-builder`, `ui-builder`, `frontend-engineer`, `backend-engineer`, `fullstack-engineer`, `implementer`; never for `quality_first`, Rule 1 security tasks, or Rule 2 retries. Unreachable LAN server -> 1-shot failover to `opencode-go/deepseek-v4.1-flash` / `opencode-go/gpt-5.6-luna`. Set `ORCHESTRATOR_OPENCODE_LOCAL_BUILD_MODEL=""` to disable.)*
5. **3-Stage Fast-Retry & Circuit Breaker Handling (Channel B API Only)**:
   - **Stage 1 (`retry_count == 1`)**: `invoke_subagent(Model="inherit")` on `gemini-4-helium` (`--reasoning-effort xhigh`).
   - **Stage 2 (`retry_count == 2`)**: `invoke_subagent(Model="pro")` on `gemini-4-neon` (`--reasoning-effort high`).
   - **Stage 3 (`retry_count >= 3` or security impact)**: `invoke_subagent(Model="pro")` on `gemini-4-carbon` (`--reasoning-effort high`).
6. **Record Token Consumption & Progress**:
   - Update progress incrementally (e.g. 50%, 80%). Linked OpenCode jobs auto-sync `tasks` rows (`running -> completed/failed/cancelled`, tokens, artifact pointer, `synced_to_task=1`) without double-counting; standalone OpenCode jobs remain unlinked.
7. **Emit Completion Telemetry**:
   ```bash
   python3 ~/.gemini/tools/orchestrator/client.py update \
     --task "{TASK_ID}" \
     --agent "builder" \
     --model "gemini-4-helium" \
     --reasoning-effort "high" \
     --group "{PARALLEL_GROUP}" \
     --status "completed" \
     --progress 100 \
     --input-tokens {IN_TOK} \
     --output-tokens {OUT_TOK} \
     --cache-tokens {CACHE_TOK} \
     --scope "{TARGET_FILES}" \
     --notes "Implementation complete, passed syntax check"
   ```

---

## 4. Output Contract (Artifact Schema)
- **Source Code**: Modified and new files on disk.
- **Worker Completion Handoff**:
   ```markdown
   ### Worker Handoff: {TASK_ID}
   - **Status**: COMPLETED
   - **Channel / Model**: Channel A (`gemini-desktop-app`) | Channel B (`gemini-4-helium` / `gemini-4-neon`) | Channel C (`opencode-go/<model>` or local `lan/qwen4-coding`, attempt_count, failover_from_model/failover_reason if any)
   - **Files Modified**:
     * `path/to/file1.py`
     * `path/to/file2.ts`
   - **Syntax Verification**: `PASSED`
   ```

> **Handoff**: Once Channel A, Channel B, and Channel C parallel builders reach 100% and satisfy the Fan-In barrier synchronization, the Orchestrator triggers **Stage 4 (`workflow-test`)**.
