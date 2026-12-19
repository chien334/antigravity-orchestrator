---
name: workflow-plan
description: Stage 2 Planning Workflow - Ingest docs/specs/{feature_id}.spec.md, design architecture & Triple-Channel DAG via Channel A Gemini.app Desktop (HYBRID_60_DESKTOP / TRIPLE_CHANNEL desktop-ask), Channel C OpenCode Tier-1 (HYBRID_OPENCODE / TRIPLE_CHANNEL), or Channel B Gemini 4 Neon fallback, producing docs/plans/{feature_id}.plan.md
---

# Stage 2: Architecture & Task DAG Planning Workflow

## 1. Objective & Persona
- **Persona**: `task-planner` *(strong persona eligible for OpenCode Tier-1 when non-security)*
- **Triple-Channel Model & Dispatch Routing** (governed by Turn-1 `python3 ~/.gemini/tools/orchestrator/client.py preflight --workspace .`, which selects `TRIPLE_CHANNEL`, `HYBRID_60_DESKTOP`, `HYBRID_OPENCODE`, or `API_ONLY_100`):
  - **When `desktop_ready == true` (`HYBRID_60_DESKTOP` or `TRIPLE_CHANNEL`)**:
    🖥️ **Channel A — `gemini-desktop-app`** (`$0.00` AGY API spend, `0` focus switches, `mode="task"`, `allow_edits=False` — omit `--allow-edits`).
    **HARD INVARIANT**: Do **NOT** dispatch `task-planner` to an AGY `pro`/`inherit` `invoke_subagent` when `desktop_ready == true`! Dispatch via `run_command` (`WaitMsBeforeAsync: 500`):
    ```bash
    python3 ~/.gemini/tools/orchestrator/client.py desktop-ask \
      --task "PLAN-{FEATURE}" \
      --agent task-planner \
      --workspace . \
      --output "docs/reports/desktop_worker/PLAN-{FEATURE}.md" \
      --prompt "Read docs/specs/{feature_id}.spec.md. Design system topology, schemas, interface signatures, and a Triple-Channel Task DAG with disjoint file scopes (max 1 heavy builder per parallel_group on gemini-desktop-app, up to 4 concurrent OpenCode workers on disjoint files) for docs/plans/{feature_id}.plan.md. Read-only synthesis only."
    ```
  - **When `desktop_ready == false` and `opencode_ready == true` (`HYBRID_OPENCODE`, or as Channel C peer in `TRIPLE_CHANNEL`)**:
    ⚙️ **Channel C — OpenCode Tier-1 (`opencode-go/glm-5.4` -> `glm-5.3` -> `qwen4-max` -> `kimi-k3.1-pro` -> `qwen3.8-max` -> `grok-4.7`)**, `reasoning_effort: high` (`max`/`xhigh` for `quality_first`). Strong `task-planner` is eligible for Tier-1/Tier-2 OpenCode when non-security. Target API-fleet share `ORCHESTRATOR_OPENCODE_SHARE=0.45`, 4-worker parallel pool (`ORCHESTRATOR_OPENCODE_MAX_CONCURRENCY=4`), dynamic `opencode models` discovery, quota/peak auto-rotation, and 1-shot failover. Dispatch with `--task --agent --sync`:
    ```bash
    python3 ~/.gemini/tools/orchestrator/client.py opencode-dispatch \
      --task "PLAN-{FEATURE}" \
      --agent task-planner \
      --model opencode-go/glm-5.4 \
      --reasoning-effort high \
      --workspace . \
      --sync \
      --prompt "Read docs/specs/{feature_id}.spec.md and produce docs/plans/{feature_id}.plan.md with disjoint file contracts. Read-only synthesis only."
    ```
  - **When `desktop_ready == false` and `opencode_ready == false` (`API_ONLY_100`)** or OpenCode quota/share spillover:
    ⚡✦ **Channel B — Gemini 4 Neon** (`invoke_subagent(Model="pro")` or `"inherit"`, `--model gemini-4-neon`, `reasoning_effort: medium | high`).
    *(Escalate to ✦ **Gemini 4 Carbon** via `invoke_subagent(Model="pro")` only if modeling critical cryptographic/security architecture or executing Rule 1/Stage 3 escalation. Security planning NEVER routes to Desktop or OpenCode; Rule 2 retries stay on AGY API.)*
- **Primary Skill**: `planning-and-task-breakdown` & `api-and-interface-design` *(+ `gemini-desktop-worker` when Channel A Desktop is active; + `opencode-worker` when Channel C is active)*

---

## 2. Input Contract
- **Prerequisite**: Stage 1 must be completed.
- **Input Artifact**: `docs/specs/{feature_id}.spec.md`
- **Context Provided**:
  * Pointers to existing code, database schemas, and configuration.
  * Acceptance criteria from the spec.

---

## 3. Execution Steps
1. **Emit Start Telemetry**:
   ```bash
   # Use --model gemini-desktop-app in HYBRID_60_DESKTOP/TRIPLE_CHANNEL, opencode-go/glm-5.4 in HYBRID_OPENCODE, or gemini-4-neon in API_ONLY_100
   python3 ~/.gemini/tools/orchestrator/client.py update \
     --task "PLAN-{FEATURE}" \
     --agent "task-planner" \
     --model "gemini-desktop-app" \
     --complexity "high" \
     --status "running" \
     --progress 20 \
     --scope "docs/specs/{feature_id}.spec.md" \
     --notes "Designing system contracts and Triple-Channel Task DAG"
   ```
2. **Architecture & Contract Modeling**: Define database schema, API signatures, and data contracts between modules.
3. **DAG Breakdown & Triple-Channel 60/40 + 45% OpenCode Model Allocation**:
   - Split tasks into minimal blast-radius units.
   - Assign `parallel_group` to tasks that operate on disjoint files (Decoupled File Scope Invariant). Sibling OpenCode jobs in a `parallel_group` MUST target strictly disjoint scopes; overlapping files require `depends_on` ordering.
   - Tag prerequisite dependencies using `depends_on`.
   - Allocate models with `python3 ~/.gemini/tools/orchestrator/client.py allocate-dag --target-desktop-share 0.60 --target-opencode-share 0.45 --opencode-available --apply`:
     * 🖥️ **Channel A (`gemini-desktop-app`, ~60% share when `desktop_ready == true`)**: Sequential heavy stages (`spec-engineer`, `task-planner`, `code-reviewer`, `doc-generator`, non-critical `debugger`, `performance-auditor`) with `allow_edits=False`, PLUS **at most 1 primary heavy `builder` per `parallel_group`** with `allow_edits=True` (`--allow-edits`) on strictly disjoint files (ensuring `Gemini.app`'s single-window lock never blocks concurrent siblings).
     * ✦ **AGY Tier 1 (`gemini-4-carbon`, `Model="pro"`) — Rule 1 Security Lock**: Rule 1 security audits (`security-auditor`), auth/authz, OWASP/CVE/migrations, `debugger(critical)` and Circuit Breaker Stage 3 (`retry_count >= 3`, `effort: high`). Never offloaded to Desktop or OpenCode.
     * ⚡✦ **AGY Tier 1.5 / 2 (`gemini-4-neon`, `Model="pro"`/`"inherit"`)**: `API_ONLY_100` fallback / Desktop spillover for specs, plans, 5-axis reviews, debugging, multi-file builders (`>= 4` files), and Rule 2 CB Stage 2 (`retry_count == 2`).
     * ⚡ **AGY Tier 3 (`gemini-4-helium`, `Model="inherit"`)**: Sibling bounded parallel builders (`<= 3` files), `test-engineer`, and `scout` on the token-saving high-efficiency workhorse (`>40%` fewer output tokens at `$1.50 / $7.50 / $0.075`; legacy `gemini-4-hydrogen` is aliased to `gemini-4-helium`) (`effort: medium`/`high`/`xhigh`).
     * ⚙️ **Channel C OpenCode Go CLI (`opencode-go/*`, 18 curated models across 4 strength tiers + dynamic discovery, target share `ORCHESTRATOR_OPENCODE_SHARE=0.45`, 4-worker parallel pool `ORCHESTRATOR_OPENCODE_MAX_CONCURRENCY=4`)**: Eligible non-security `retry_count == 0` tasks via `client.py opencode-dispatch --task <ID> --agent <ROLE> --sync`. Strong personas (`spec-engineer`, `task-planner`, `code-reviewer`, `debugger`, `performance-auditor`) may take Tier-1 (`glm-5.4`/`glm-5.3`/`qwen4-max`/`kimi-k3.1-pro`/`qwen3.8-max`/`grok-4.7`) or Tier-2 (`deepseek-v4-pro`/`minimax-m4`/`mimo-v2.6-pro`); builders default to Tier-3 (`deepseek-v4.1-flash`/`gpt-5.6-luna`/`minimax-m3.1-flash`/`qwen3.8-flash`/`deepseek-v4.1-flash-fast`); docs/micro/tests/scouts use Tier-4 (`glm-5.3-flash`/`gpt-6-luna`/`claude-haiku-5-5`/`hy4-flash`). Router rotates away at `>=90%` monthly plan allowance or DeepSeek UTC Mon–Fri `01:00–04:00`/`06:00–10:00` `2x` peak; spills to AGY API (`allowance_exhausted`) at 100%; worker performs max 1 transient failover.
     * ⚡ **AGY Tier 4 (`gemini-4-helium` `low`, `Model="inherit"`)**: Cost-first bulk scaffolding, simplification, and micro-telemetry fallback when OpenCode is unavailable or share saturated.
   - Define Rule 2 3-Stage Fast-Retry Circuit Breaker thresholds (`retry == 1` Helium `xhigh` ➔ `retry == 2` Neon `high`/`xhigh` ➔ `retry >= 3` Carbon `high`), always on AGY API.
4. **Artifact Generation**: Produce `docs/plans/{feature_id}.plan.md`.
5. **Emit Completion Telemetry**:
   ```bash
   python3 ~/.gemini/tools/orchestrator/client.py update \
     --task "PLAN-{FEATURE}" \
     --agent "task-planner" \
     --model "gemini-desktop-app" \
     --status "completed" \
     --progress 100 \
     --scope "docs/plans/{feature_id}.plan.md" \
     --notes "Plan DAG finalized with Triple-Channel allocation, disjoint worker slices, and 3-Stage Circuit Breaker"
   ```

---

## 4. Output Contract (Artifact Schema)
Save to: `docs/plans/{feature_id}.plan.md`

```markdown
# Architectural Plan: {Feature Name}

## 1. System Topology & Contracts
- **Module Boundaries**: ...
- **Database Schema Changes**: ...
- **Interface Signatures**: ...

## 2. Disjoint File Scope Allocation (Triple-Channel 60/40 + 45% OpenCode)
| Task ID | Persona | Channel & Model (`HYBRID_60_DESKTOP` / `TRIPLE_CHANNEL`) | `HYBRID_OPENCODE` / `API_ONLY_100` Fallback | Parallel Group | Depends On | Disjoint Target Files |
|---|---|---|---|---|---|---|
| `BUILD-01` | `builder` | 🖥️ Ch-A: `gemini-desktop-app` (`--allow-edits`) | ⚙️ Ch-C: `opencode-go/deepseek-v4.1-flash` (`--sync`) / `gemini-4-neon` (`pro`) | `BUILD-PARALLEL` | `PLAN-{FEATURE}` | `src/core/{a,b,c,d}.py` (`>=4` files) |
| `BUILD-02` | `builder` | ⚡ Ch-B: `gemini-4-helium` (`inherit`) / ⚙️ Ch-C: `opencode-go/deepseek-v4.1-flash` | `gemini-4-helium` (`inherit`) / Ch-C `opencode-go/deepseek-v4.1-flash` | `BUILD-PARALLEL` | `PLAN-{FEATURE}` | `src/frontend/ViewA.tsx` (`<=3` files) |
| `BUILD-03` | `builder` | ⚡ Ch-B: `gemini-4-helium` (`inherit`) / ⚙️ Ch-C: `opencode-go/deepseek-v4.1-flash` | `gemini-4-helium` (`inherit`) / Ch-C `opencode-go/deepseek-v4.1-flash` | `BUILD-PARALLEL` | `PLAN-{FEATURE}` | `src/backend/ServiceB.py` (`<=3` files) |
| `TEST-01`  | `test-engineer` | ⚡ Ch-B: `gemini-4-helium` (`inherit`) / ⚙️ Ch-C: `opencode-go/hy4-flash` | `gemini-4-helium` (`inherit`) / Ch-C `opencode-go/hy4-flash` | - | `BUILD-01, BUILD-02, BUILD-03` | `tests/test_feature.py` |

## 3. 3-Stage Circuit Breaker Policy
- **Stage 1 (`retry_count == 1`)**: `gemini-4-helium` (`inherit`, `xhigh` effort)
- **Stage 2 (`retry_count == 2`)**: `gemini-4-neon` (`pro`, `high` / `xhigh` effort)
- **Stage 3 (`retry_count >= 3`)**: `gemini-4-carbon` (`pro`, `high` effort)
```

> **Handoff**: The approved plan unblocks Stage 3 concurrent Triple-Channel builders evaluated via `python3 ~/.gemini/tools/orchestrator/client.py next-ready`.
