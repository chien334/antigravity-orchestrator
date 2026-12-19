---
name: workflow-pipeline
description: End-to-End Triple-Channel Multi-Agent Pipeline - Turn-1 preflight selects TRIPLE_CHANNEL, HYBRID_60_DESKTOP, HYBRID_OPENCODE, or API_ONLY_100 and routes Spec -> Plan -> Parallel Build -> Test -> Review -> Security across Desktop, AGY Fleet, and a 4-worker OpenCode Go CLI pool (45% share, 18 curated + discovered models, quota auto-rotation, 1-shot failover)
---

# End-to-End Multi-Agent Pipeline Workflow

## 1. Pipeline Overview & Triple-Channel Handoff Graph

This workflow orchestrates the complete software delivery lifecycle across 6 sequential and parallel stages, passing **file pointers instead of raw context** to keep workers focused and hallucination-free.

After running **Turn-1 `client.py preflight`**, the active execution mode determines channel dispatch:

- **`TRIPLE_CHANNEL`** (`desktop_ready=true`, `opencode_ready=true`): Desktop ~60% + OpenCode ~45% of non-security API fleet + AGY Subagents, all concurrently in the same turn.
- **`HYBRID_60_DESKTOP`** (`desktop_ready=true`, `opencode_ready=false`): Desktop ~60% + AGY Subagents ~40%.
- **`HYBRID_OPENCODE`** (`desktop_ready=false`, `opencode_ready=true`): OpenCode CLI ~45% (`ORCHESTRATOR_OPENCODE_SHARE=0.45`, 4-worker parallel pool `ORCHESTRATOR_OPENCODE_MAX_CONCURRENCY=4`) + AGY Subagents ~55%.
- **`API_ONLY_100`** (`desktop_ready=false`, `opencode_ready=false`, or `--api-only`/`--no-opencode`): 100% AGY Subagents (`invoke_subagent`).

When Desktop is ready (`HYBRID_60_DESKTOP` / `TRIPLE_CHANNEL`), **Channel A (`run_command` `WaitMsBeforeAsync=500` -> `client.py desktop-ask`, `$0.00` AGY API spend, `0` focus switches)** handles sequential heavy synthesis in Stages 1, 2, 5 plus max 1 heavy builder slice per `BUILD-PARALLEL` wave. Concurrently, **Channel B (`invoke_subagent(Model="pro"|"inherit")`)** handles AGY subagents (Helium `inherit` for bounded builders/testers/scouts, Neon `pro` for `>=4`-file builders and non-security strong personas, Carbon `pro` locked on Rule 1 security). **Channel C (OpenCode Go CLI `client.py opencode-dispatch`)** runs up to **4 parallel `opencode run` workers** (`max_concurrency=4`) across **18 curated `opencode-go/*` models in 4 strength tiers + dynamic `opencode models` discovery**, targeting ~45% API-fleet share. Eligible non-security strong personas (`spec-engineer`, `task-planner`, `code-reviewer`, `debugger`, `performance-auditor`) may take Tier-1/Tier-2 OpenCode candidates; sibling builders/tests/docs take Tier-3/Tier-4. The router auto-rotates on monthly quota `>=90%` or DeepSeek UTC `2x` peak windows and the worker performs at most **1 automatic failover** on transient runtime errors (`attempt_count <= 2`). When OpenCode is unavailable/busy/share reached, tasks spill cleanly to AGY API.

```mermaid
flowchart TD
    Start([User Request]) --> P0["0. Turn-1 Preflight<br/>client.py preflight --workspace .<br/>TRIPLE_CHANNEL | HYBRID_60_DESKTOP | HYBRID_OPENCODE | API_ONLY_100"]
    P0 --> S1["1. workflow-spec<br/>Desktop ask if ready, else OpenCode Tier-1 glm-5.4 / AGY Neon<br/>Carbon if security"]
    S1 -->|docs/specs/feature.spec.md| S2["2. workflow-plan<br/>Desktop ask if ready, else OpenCode Tier-1 glm-5.4 / AGY Neon"]

    S2 -->|Task DAG & Boundaries| S3Ready{"DAG Ready-Queue<br/>allocate-dag (60/40 + 45% OC) + next-ready"}
    S3Ready -->|Max 1 Heavy Slice / Group| S3A["3A. Heavy Builder<br/>Channel A: desktop-ask --allow-edits<br/>$0.00 API spend"]
    S3Ready -->|Fan-Out BUILD-PARALLEL <=3f| S3B["3B. Sibling Builders<br/>Ch-B: invoke_subagent(inherit)<br/>Ch-C: opencode-dispatch --sync (pool 4, 45% share)"]
    S3Ready -->|Additional >=4f / Spillover| S3C["3C. Multi-File Builder<br/>Channel B: invoke_subagent(pro) Neon<br/>or OpenCode Tier-3 deepseek-v4.1-flash"]

    S3A --> S3Sync{Barrier Sync<br/>Fan-In}
    S3B --> S3Sync
    S3C --> S3Sync

    S3Sync -->|Code Files + Spec Criteria| S4["4. workflow-test<br/>Ch-B invoke_subagent(inherit) / Ch-C opencode-go/hy4-flash"]

    S4 -->|Tests Pass| S5["5. workflow-review<br/>Desktop ask if ready, else OpenCode Tier-1 glm-5.4 / AGY Neon"]
    S4 -.->|Retry == 2 / CB Stage 2| SCB2["Circuit Breaker Stage 2<br/>Channel B: Neon (pro)"]
    SCB2 -.->|Retry >= 3 / CB Stage 3| SCB3["Circuit Breaker Stage 3<br/>Channel B: Carbon (pro)"]
    SCB2 --> S3Sync
    SCB3 --> S3Sync

    S5 -->|docs/reviews/review_signoff.md| S6["6. workflow-security<br/>Channel B: Carbon (pro, Rule 1 Locked)"]
    S6 -->|docs/security/security_audit.md| Audit["Audit Exporter<br/>GET /api/audit/export"]
    Audit --> Done([Ship / Release Ready])
```

---

## 2. Stage-by-Stage Triple-Channel Input/Output Contract Summary

| Stage | Workflow File | Persona | Primary Channel (`TRIPLE_CHANNEL` / `HYBRID_60_DESKTOP`) | `HYBRID_OPENCODE` / `API_ONLY_100` Fallback | Input Pointer | Output Artifact |
| :---: | :--- | :--- | :--- | :---: | :--- | :--- |
| **0** | `preflight` | `orchestrator` | `run_command`: `client.py preflight --workspace .` | Same (mode-aware) | User request | `EXECUTION_MODE` + 60/40 + 45% OpenCode plan |
| **1** | [`workflow-spec.md`](./workflow-spec.md) | `spec-engineer` | 🖥️ **Channel A**: `desktop-ask` *(if non-security)* | OpenCode Tier-1 `opencode-go/glm-5.4` / AGY `Model="pro"` (Neon / Carbon if sec) | User request & scout pointers | `docs/specs/{feature_id}.spec.md` |
| **2** | [`workflow-plan.md`](./workflow-plan.md) | `task-planner` | 🖥️ **Channel A**: `desktop-ask` | OpenCode Tier-1 `opencode-go/glm-5.4` / AGY `Model="pro"` (Neon) | `docs/specs/{feature_id}.spec.md` | `docs/plans/{feature_id}.plan.md` |
| **3** | [`workflow-build.md`](./workflow-build.md) | `builder` (1..N) | 🖥️ **Channel A** *(max 1 heavy/group, `--allow-edits`)* + ⚡ **Channel B** `invoke_subagent(Model="inherit")` + ⚙️ **Channel C** `opencode-dispatch --sync` (pool 4) | `Model="inherit"` (`<=3` files) or OpenCode `deepseek-v4.1-flash` / `hy4-flash`; `Model="pro"` (`>=4` files) | Task slice from `.plan.md` | Code changes on disjoint files |
| **4** | [`workflow-test.md`](./workflow-test.md) | `test-engineer` | ⚡ **Channel B**: `invoke_subagent(Model="inherit")` + ⚙️ **Channel C**: `opencode-go/hy4-flash` / `gpt-6-luna` | `Model="inherit"` (Helium) | Code + Gherkin AC from `.spec.md` | `docs/reports/test_report.json` |
| **5** | [`workflow-review.md`](./workflow-review.md) | `code-reviewer` | 🖥️ **Channel A**: `desktop-ask` *(if non-security)* | OpenCode Tier-1 `opencode-go/glm-5.4` / AGY `Model="pro"` (Neon / Carbon if sec) | Git Diff + `.plan.md` + test report | `docs/reviews/review_signoff.md` |
| **6** | [`workflow-security.md`](./workflow-security.md) | `security-auditor` | ✦ **Channel B**: `invoke_subagent(Model="pro")` *(Rule 1 Locked on Carbon)* | `Model="pro"` (Carbon) | Code diff + `review_signoff.md` | `docs/security/security_audit.md` |

---

## 3. Triple-Channel Orchestrator Dispatch Protocol

### Step 0: Mandatory Turn-1 Pre-Flight Gate
Execute `preflight` as the very first action on Turn 1:
```bash
python3 ~/.gemini/tools/orchestrator/client.py preflight --workspace .
# Or with pre-registered tasks / JSON task list:
python3 ~/.gemini/tools/orchestrator/client.py preflight --tasks-json tasks.json --apply --workspace .
# Force specific fleet subsets when needed:
python3 ~/.gemini/tools/orchestrator/client.py preflight --no-desktop --workspace .
python3 ~/.gemini/tools/orchestrator/client.py preflight --no-opencode --workspace .
python3 ~/.gemini/tools/orchestrator/client.py preflight --target-opencode-share 0.45 --workspace .
python3 ~/.gemini/tools/orchestrator/client.py preflight --budget-mode balanced --opencode-model opencode-go/glm-5.4 --workspace .
```
- **`TRIPLE_CHANNEL`**: Dispatch across Channel A (`desktop-ask`), Channel B (`invoke_subagent`), and Channel C (`opencode-dispatch`) concurrently. Max 1 Desktop task per `parallel_group`; up to 4 OpenCode workers on disjoint files.
- **`HYBRID_60_DESKTOP`**: **HARD INVARIANT**: Do NOT dispatch `spec-engineer`, `task-planner`, `code-reviewer`, `doc-generator`, non-critical `debugger`, or the wave's primary heavy `builder` to AGY `pro`/`inherit` `invoke_subagent`! Dispatch them to **Channel A (`desktop-ask`)** via `run_command(WaitMsBeforeAsync=500)`.
- **`HYBRID_OPENCODE`**: Dispatch ~45% of eligible non-security work to Channel C OpenCode (4-worker pool) and ~55% to Channel B AGY Subagents, concurrently. Strong non-security personas may use Tier-1/Tier-2 OpenCode models.
- **`API_ONLY_100`**: Dispatch 100% of tasks via `invoke_subagent` (`Model="pro"`/`"inherit"` for Neon/Carbon/Helium roles). No Desktop or OpenCode dispatch.
- **Rule 1/2 Always**: Security-impacting tasks (`security-auditor`, `has_security_impact=True`, auth/crypto/OWASP/CVE/migration, `debugger(critical)`) lock to `gemini-4-carbon` (`high`); `retry_count >= 1` stays on AGY API Circuit Breaker.

### Step 1 ➔ Step 2 Triple-Channel Handoff:
When Desktop is ready (`HYBRID_60_DESKTOP` or `TRIPLE_CHANNEL`), dispatch `task-planner` via **Channel A** (`run_command`, `WaitMsBeforeAsync=500`, omit `--allow-edits` for read-only planning synthesis):
```bash
python3 ~/.gemini/tools/orchestrator/client.py desktop-ask \
  --task PLAN-01 \
  --agent task-planner \
  --workspace . \
  --output docs/reports/desktop_worker/PLAN-01.md \
  --prompt "Read docs/specs/{feature_id}.spec.md. Design system architecture, component boundaries, database schemas, and produce the complete task DAG, parallel groups, and disjoint file contracts for docs/plans/{feature_id}.plan.md."
```
When Desktop is not ready but OpenCode is (`HYBRID_OPENCODE`), dispatch non-security `task-planner` to **Channel C Tier-1** synchronously:
```bash
python3 ~/.gemini/tools/orchestrator/client.py opencode-dispatch \
  --task PLAN-01 \
  --agent task-planner \
  --model opencode-go/glm-5.4 \
  --reasoning-effort high \
  --workspace . \
  --sync \
  --prompt "Read docs/specs/{feature_id}.spec.md and produce docs/plans/{feature_id}.plan.md with disjoint file scopes."
```
*(Fallback in `API_ONLY_100` mode: `invoke_subagent(TypeName="task-planner", Role="Architect and Task Planner", Model="pro", Prompt=...)`.)*

### Step 2 ➔ Step 3 Automated 60/40 + 45% DAG Allocation & Concurrent Triple-Channel Fan-Out:
Before dispatching Stage 3 builders, run `allocate-dag` + `next-ready`:
```bash
python3 ~/.gemini/tools/orchestrator/client.py allocate-dag --target-desktop-share 0.60 --target-opencode-share 0.45 --opencode-available --apply
python3 ~/.gemini/tools/orchestrator/client.py next-ready
python3 ~/.gemini/tools/orchestrator/client.py opencode-status
```

When multiple tasks in `BUILD-PARALLEL` are ready simultaneously, launch **Channel A** (`run_command` `WaitMsBeforeAsync=500`, max 1 heavy builder with `--allow-edits`), **Channel B** (`invoke_subagent(Model="inherit")` for sibling bounded builders), and **Channel C** (up to 4 concurrent `client.py opencode-dispatch --sync` workers on disjoint files) **concurrently in the same turn**:

1. **Channel A — Primary Heavy Builder (Max 1 per `parallel_group`, via `run_command` `WaitMsBeforeAsync=500`)**:
```bash
python3 ~/.gemini/tools/orchestrator/client.py desktop-ask \
  --task BUILD-01 \
  --agent builder \
  --workspace . \
  --allow-edits \
  --prompt "Execute BUILD-01 from docs/plans/{feature_id}.plan.md. Scope is strictly limited to <DISJOINT_HEAVY_FILES>. Run local compile/syntax checks and summarize diffs."
```

2. **Channel B — Sibling Parallel Builders & Testers (`invoke_subagent(Model="inherit")`, launched in same turn)**:
```python
invoke_subagent(
    TypeName="builder",
    Role="Sibling API Builder Worker",
    Model="inherit",  # Gemini 4 Helium (>40% fewer output tokens)
    Prompt="""
Execute Task BUILD-02 from file:///path/to/docs/plans/{feature_id}.plan.md.
Scope is strictly limited to <DISJOINT_SIBLING_FILES>.
Report progress and tokens via python3 ~/.gemini/tools/orchestrator/client.py update --task BUILD-02 --agent builder --status completed --progress 100 --model gemini-4-helium --reasoning-effort high.
"""
)
```
*(When `API_ONLY_100` is active, dispatch builder slices via `invoke_subagent` — `Model="inherit"` for `<=3` files and `Model="pro"` for `>=4` files — plus Channel C if OpenCode becomes available.)*
```bash
# Channel C concurrent dispatch (target share ORCHESTRATOR_OPENCODE_SHARE=0.45, 4-worker pool via ORCHESTRATOR_OPENCODE_MAX_CONCURRENCY=4)
# Each sibling job must own strictly disjoint files; router auto-rotates on quota >=90% or DeepSeek UTC 2x peak, 1-shot failover on transient errors.
python3 ~/.gemini/tools/orchestrator/client.py opencode-dispatch \
  --task BUILD-03 --agent builder --model opencode-go/deepseek-v4.1-flash --reasoning-effort high \
  --workspace . --sync --prompt "Execute BUILD-03 from docs/plans/{feature_id}.plan.md on <DISJOINT_FILES>."
```

### Step 3 ➔ Step 4 Barrier Sync & Test Execution:
Wait via reactive wakeup until Channel A (`run_command` completion), Channel B (`send_message`), and Channel C OpenCode jobs finish and report `status == "completed"` in SQLite (linked tasks are synced without double-counting), then dispatch `test-engineer` via **Channel B** `invoke_subagent(TypeName="test-engineer", Role="Test Specialist", Model="inherit", ...)` (`gemini-4-helium`) or **Channel C** `client.py opencode-dispatch --task TEST-01 --agent test-engineer --model opencode-go/hy4-flash --workspace . --sync`.

### 3-Stage Fast-Retry & Circuit Breaker Protocol (Channel B API Only):
Retries never offload to Desktop or OpenCode.
- **Stage 1 (`retry_count == 1`)**: `invoke_subagent(Model="inherit")` (`gemini-4-helium`, `reasoning_effort: xhigh`).
- **Stage 2 (`retry_count == 2`)**: `invoke_subagent(Model="pro")` (`gemini-4-neon`, `reasoning_effort: high`/`xhigh`).
- **Stage 3 (`retry_count >= 3`) or Security Impact**: `invoke_subagent(Model="pro")` (`gemini-4-carbon`, `reasoning_effort: high`).

### Step 4 ➔ Step 5 ➔ Step 6 Verification Gate:
- **Stage 5 (`workflow-review`)**: When Desktop is ready (`HYBRID_60_DESKTOP`/`TRIPLE_CHANNEL`) and non-security, dispatch `code-reviewer` via **Channel A (`client.py desktop-ask`, read-only — omit `--allow-edits`)**; otherwise in `HYBRID_OPENCODE` dispatch non-security `code-reviewer` to **Channel C Tier-1** (`opencode-go/glm-5.4 --sync`) or AGY `invoke_subagent(Model="pro")` (`gemini-4-neon`) in `API_ONLY_100`.
- **Stage 6 (`workflow-security`)**: If review status is `APPROVED`, **ALWAYS** dispatch `security-auditor` via **Channel B `invoke_subagent(Model="pro")`** (`gemini-4-carbon`, Rule 1 locked — never downgraded and never offloaded to Desktop or OpenCode).

### Post-Mission Step: Audit Export
```bash
python3 ~/.gemini/tools/orchestrator/client.py export --format markdown --out docs/reports/mission_audit_report.md
```
