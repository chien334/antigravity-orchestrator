---
name: multi-agent-orchestrator
description: Multi-agent orchestration skill following the 1-Agent = 1-Skill paradigm (addyosmani/agent-skills). Coordinates specialized subagents across the software delivery lifecycle with real-time SSE telemetry, context minimization, Periodic Table intelligent model routing (gemini-4-neon SWE Frontier #1 with xhigh effort & ~105 tok/s, gemini-4-carbon Security Frontier, gemini-4-helium token-saving high-efficiency workhorse with xhigh effort & >40% fewer output tokens), a Gemini Desktop peer channel, an OpenCode Go CLI Triple-Channel parallel worker pool (18 curated opencode-go/* models + dynamic discovery, 4-worker concurrency, hybrid ~45% share), automated DAG scheduling, and audit exports.
---

# Multi-Agent Orchestrator Skill

## 1. Overview & Mission

The **Multi-Agent Orchestrator** coordinates autonomous subagents to deliver complex software projects with high velocity, zero state drift, and rigorous quality gates. 

Rooted in the **1-Agent = 1-Skill** paradigm popularized by Addy Osmani's agent design patterns, every agent in the fleet operates under a bounded scope, specialized persona, and strict context minimization protocol.

### Core Objectives
1. **MANDATORY Turn-1 Pre-Flight & Triple-Channel Dispatch (~60% Desktop / Hybrid 45% OpenCode Go CLI + 55% AGY, or 100% AGY Fallback)**:
   On Turn 1 of every `/orchestrator` invocation, run `python3 ~/.gemini/tools/orchestrator/client.py preflight --workspace .` (auto-starts `:8484` if needed, probes `desktop_share.desktop_ready` and `opencode.ready and opencode.available`, and reports one of 4 execution modes):
   - **`TRIPLE_CHANNEL` (`desktop_ready == true` AND `opencode_ready == true`)**: Run Channel A `desktop-ask` + Channel B `invoke_subagent` + Channel C `opencode-dispatch --task <ID> --agent <ROLE> --model opencode-go/<model> --sync` concurrently in the same turn.
   - **`HYBRID_60_DESKTOP` (`desktop_ready == true`, OpenCode unavailable)**:
     - **Hard Invariant**: Never route `spec-engineer`, `task-planner`, `code-reviewer`, `doc-generator`, non-critical `debugger`, `performance-auditor`, or a wave's primary heavy `builder` to AGY `pro`/`inherit` `invoke_subagent`.
     - **Channel A (`gemini-desktop-app`, ~60% tasks, `$0.00` AGY API spend, `0` focus switches)**: Dispatch directly via `run_command(..., WaitMsBeforeAsync=500)` calling `python3 ~/.gemini/tools/orchestrator/client.py desktop-ask --task <ID> --agent <ROLE> --workspace . [--allow-edits] --prompt "..."` (max 1 task per `parallel_group`). *(There is no `invoke_subagent` desktop model option; Channel A is always dispatched via `run_command`.)*
     - **Channel B (`AGY Subagents`, ~40% tasks, concurrent in same turn)**: Dispatch sibling parallel builders/testers/scouts via `invoke_subagent(Model="inherit")` (`gemini-4-helium`), and Rule 1 security audits + CB Stage 2/3 via `invoke_subagent(Model="pro")` (`gemini-4-carbon` / `gemini-4-neon`).
   - **`HYBRID_OPENCODE` (`desktop_ready == false`, `opencode_ready == true`)**:
     - **Channel C (`OpenCode Go CLI`, hybrid default share `ORCHESTRATOR_OPENCODE_SHARE=0.45` of the API fleet, 4-worker parallel pool)**: Offload eligible non-security, `retry_count == 0` work via `python3 ~/.gemini/tools/orchestrator/client.py opencode-dispatch --task <ID> --agent <ROLE> --model opencode-go/<model> --reasoning-effort <effort> --workspace . --sync --prompt "..."` (or `POST /api/opencode/dispatch`). 18 curated `opencode-go/*` models across 4 strength tiers + dynamic discovery (`opencode models`); `ORCHESTRATOR_OPENCODE_MAX_CONCURRENCY=4` (clamped `1..8`) on strictly disjoint file scopes; quota-aware rotation (`ORCHESTRATOR_OPENCODE_PLAN` `go`/`go-plus`/`go-teams`, 90% threshold, DeepSeek `2x` UTC peak avoidance) and 1-shot transient failover; spills to Channel B AGY API on `allowance_exhausted`/saturation.
     - **Channel B (`AGY Subagents`, ~55%)**: Concurrently dispatch `invoke_subagent(Model="inherit")` / `Model="pro"` for Neon/Carbon/Helium roles, Rule 1 security, and Rule 2 retries.
   - **`API_ONLY_100` (`desktop_ready == false`, OpenCode unavailable or `--no-opencode` / `--budget-mode api_only`)**: Automatically fall back 100% to Channel B `invoke_subagent` across the Periodic Table fleet (`Model="pro"`/`"inherit"` for Neon/Carbon/Helium roles), with Channel C only if explicitly available (heavy/bulk coding, testing, docs, and scout work).
   - **Rule 1 Security Lock**: `security-auditor`, `has_security_impact=True`, security/auth/crypto/OWASP/CVE/RBAC scopes, and critical security debugging ALWAYS stay locked to AGY `gemini-4-carbon` (`high`) — NEVER OpenCode or Desktop.
   - **Rule 2 Circuit Breaker**: `retry_count >= 1` stays 100% on AGY API (Stage 1 Helium `xhigh`, Stage 2 Neon `high`, Stage 3 Carbon `high`).
2. **Divide and Conquer**: Deconstruct monolithic tasks into discrete, verifiable slices with clear boundary contracts.
3. **Context Minimization**: Prevent token bloat by using pointer-based file references (`file:///...`) and scoped briefings.
4. **Periodic Table Intelligent Model Routing (Neon SWE Fleet + Desktop Peer + OpenCode Go CLI)**: Dynamically match task complexity to the optimal model tier:
   - ✦ **Tier 1 (Frontier Security & Escalation)**: `gemini-4-carbon` ($2.00 / $10.00 / $0.50; $4/$20 Dec 1, 2026) — Stage 6 security audits, auth/crypto/OWASP/CVE/migration invariants (`has_security_impact`, `critical`), and Circuit Breaker Stage 3 (`retry >= 3`).
   - ⚡✦ **Tier 1.5 / 2 (SWE Frontier & Orchestrator Brain)**: `gemini-4-neon` (Element #10, $3.00 / $15.00 / $0.15, 95% cache savings, ~105 tok/s, `xhigh` effort, Coding Agent Index #1 `58.64`, Intelligence `61`, `gemini-pro-orchestrator-neon`) — Primary SWE Brain handling `orchestrator`, non-security `spec-engineer`, `task-planner`, `code-reviewer`, `debugger`, `performance-auditor`, multi-file `builder` (`>= 4` files), and Circuit Breaker Stage 2 (`retry == 2`) at ~32% lower cost/task than Carbon. *(Retired `gemini-4-argon` is aliased to `gemini-4-neon` for legacy DB compatibility only.)*
   - ⚡ **Tier 3 (Token-Saving High-Efficiency Workhorse)**: `gemini-4-helium` ($1.50 / $7.50 / $0.075, `>40%` fewer output tokens, `xhigh` effort) — Primary SWE Hands for bounded parallel `builder` slices (`<= 3` files), `test-engineer`, `scout`, and UI iteration. *(Legacy `gemini-4-hydrogen` is aliased to `gemini-4-helium`.)*
   - ⚙️ **Channel C (OpenCode Go CLI — 18 curated `opencode-go/*` models across 4 tiers + dynamic auto-discovery)**: Local subprocess channel (`opencode run -m provider/model#variant --format json --thinking --auto`, omitting `#variant` for no-variant models like `mimo-v2.6-pro`) with **4-worker parallel pool** (`max_concurrency=4`, `ORCHESTRATOR_OPENCODE_MAX_CONCURRENCY=4`, clamped `1..8`) on disjoint file scopes, hybrid default API-fleet share `ORCHESTRATOR_OPENCODE_SHARE=0.45`, and monthly Go allowance balancing per `ORCHESTRATOR_OPENCODE_PLAN` (`go`/`go-plus`/`go-teams`, $15–$400/model). Quota rotation at `>= 90%` (`ORCHESTRATOR_OPENCODE_QUOTA_THRESHOLD=0.90`), DeepSeek `2x` UTC peak avoidance, 1-shot transient failover (`ORCHESTRATOR_OPENCODE_FAILOVER=1`), artifacts under `docs/reports/opencode_worker/`. Handles eligible non-security `retry_count == 0` strong reasoning/planning/review (Tier 1 `glm-5.4`/`glm-5.3`), debugging/perf (Tier 2), builders (Tier 3), and docs/tests/scouts (Tier 4); spills over to AGY API on busy queue, share reached, or `allowance_exhausted`.
4. **"Fast Hands, Deep Brain" Topologies**: Accelerate end-to-end execution through Scout-Then-Architect (Helium scouts feed compact pointers to Neon), Fan-Out Builders with Dual Quality Gates (Helium bounded builders `<= 3` files + Neon multi-file `>= 4` files & 5-axis review + Carbon security), and the 3-Stage Fast-Retry Circuit Breaker (`retry 1` Helium `xhigh` ➔ `retry 2` Neon `high`/`xhigh` ➔ `retry >= 3` Carbon `high`).
5. **Automated DAG Scheduling**: Evaluate task dependencies (`depends_on`) automatically via a ready-queue evaluator for concurrent Fan-Out.
6. **Real-time Observability & Financial Analytics**: Stream subagent progress, telemetry, thoughts, and per-model token expenditure (USD & VND) via Server-Sent Events (SSE) and SQLite.
7. **Audit & Compliance Sign-off**: Export permanent post-mission execution reports in Markdown and structured JSON.

---

## 2. The 9 Specialized Personas (1-Agent = 1-Skill)

Each agent persona maps strictly to a single skill specialty. Agents never cross functional boundaries unless explicitly delegated.

```
+-----------------------------------------------------------------------------------+
|                           Multi-Agent Orchestrator                                |
|     (gemini-pro-orchestrator-neon, Smart Routing, DAG Ready Queue, SSE Telemetry) |
+-----------------------------------------------------------------------------------+
                                          |
   +--------------------------------------+-----------------------------------+
   |                    |                 |                 |                 |
   v                    v                 v                 v                 v
[1. Spec]          [2. Plan]         [3. Build]        [4. Test]        [5. Review]
Product Spec       Architect         Software Builder  Test Spec        Code Review
Gemini 4 Neon      Gemini 4 Neon     Helium (<=3f)     Gemini 4 Helium  Gemini 4 Neon
(effort: high)*    (medium/high)     Neon (>=4f)       (effort: medium) (effort: high)
   |                    |                 |                 |                 |
   +--------------------+-----------------+-----------------+-----------------+
                                          |
                       +--------------------+--------------------+
                       |                                         |
                       v                                         v
                [6. Security]                              [7. Release]
                Security Specialist                        DevOps & Deployment
                Gemini 4 Carbon (Effort: high)             Gemini 4 Helium / Neon
```
*\*Security/critical specs stay locked on `Gemini 4 Carbon` (`high`).*

| # | Persona | Primary Skill & Responsibility | Recommended Model & Effort | Output Artifact | Workflow Runbook |
|---|---------|--------------------------------|----------------------------|-----------------|------------------|
| 1 | **Multi-Agent Orchestrator** | Task scheduling, dependency resolution, SSE telemetry, context dispatch | ⚡✦ **Gemini 4 Neon** (`gemini-pro-orchestrator-neon`, `medium`/`high`) | Orchestrator Plan, DAG | [`workflow-pipeline.md`](../../workflows/workflow-pipeline.md) |
| 2 | **Product / Spec Specialist** | Requirements discovery, user stories, acceptance criteria, edge-case matrix | Channel A `desktop-ask` (read-only) / Channel C Tier-1 **OpenCode `glm-5.4` -> `glm-5.3` -> `qwen4-max`** (`high`, non-security & `retry_count == 0`) / ⚡✦ **Gemini 4 Neon** (`high`, spillover); ✦ **Carbon** `high` if security/critical (Rule 1) | `docs/specs/{feature_id}.spec.md` | [`workflow-spec.md`](../../workflows/workflow-spec.md) |
| 3 | **Architect / Planner** | System design, contract definition, database schemas, component topology | Channel A `desktop-ask` (read-only) / Channel C Tier-1 **OpenCode `glm-5.4` -> `glm-5.3` -> `qwen4-max`** (`high`, non-security) / ⚡✦ **Gemini 4 Neon** (`medium`/`high`, spillover) | `docs/plans/{feature_id}.plan.md` | [`workflow-plan.md`](../../workflows/workflow-plan.md) |
| 4 | **Software Builder** | Code implementation, UI/API development, minimal blast radius edits | Channel A `desktop-ask --allow-edits` (max 1/wave) / Channel C Tier-3 **OpenCode `deepseek-v4.1-flash` -> `gpt-5.6-luna` -> `minimax-m3.1-flash` -> `qwen3.8-flash`** (`high`, 4-worker pool, disjoint scopes) / ⚡ **Gemini 4 Helium** (`<= 3` files) / ⚡✦ **Neon** (`>= 4` files) | Source Code Files on disk | [`workflow-build.md`](../../workflows/workflow-build.md) |
| 5 | **Test Specialist** | Test suites, mocks, unit tests, integration tests, assertions | Channel C Tier-4 **OpenCode `hy4-flash` -> `gpt-6-luna` -> `claude-haiku-5-5`** (`high`, `--sync`) / ⚡ **Gemini 4 Helium** (`medium`; `xhigh` retry 1) | `docs/reports/test_report.json` | [`workflow-test.md`](../../workflows/workflow-test.md) |
| 6 | **Code Reviewer** | 5-axis code quality inspection, anti-pattern detection, invariants | Channel A `desktop-ask` (read-only) / Channel C Tier-1 **OpenCode `glm-5.4` -> `glm-5.3` -> `qwen4-max`** (`high`, non-security & `retry_count == 0`) / ⚡✦ **Gemini 4 Neon** (`high`, spillover) | `docs/reviews/review_signoff.md` | [`workflow-review.md`](../../workflows/workflow-review.md) |
| 7 | **Security Specialist** | Threat modeling, OWASP verification, secret scanning, RBAC checks | ✦ **Gemini 4 Carbon** (`high` — **Rule 1 locked, NEVER OpenCode/Desktop**; optional Neon CWE pre-scan) | `docs/security/security_audit.md` | [`workflow-security.md`](../../workflows/workflow-security.md) |
| 8 | **Root-Cause Debugger / Performance Auditor** | Deep failure isolation, performance profiling, complex multi-component diagnostics | Channel A `desktop-ask --allow-edits`/read-only (non-critical) / Channel C Tier-1–2 **OpenCode `deepseek-v4-pro` -> `minimax-m4` -> `mimo-v2.6-pro`** (`high`, non-security & `retry_count == 0`, peaking rotates to `minimax-m4`) / ⚡✦ **Gemini 4 Neon** (`high`/`xhigh`; ✦ **Carbon** if critical/security) | Diagnostic Report & Fix Plan | - |
| 9 | **Observability / Telemetry** | Instrumentation, heartbeat logging, quick formatting, dead code linting | Channel C Tier-4 **OpenCode `glm-5.3-flash` -> `gpt-6-luna` -> `claude-haiku-5-5`** (`low`) / ⚡ **Gemini 4 Helium** (`low`) | Telemetry Logs & Metrics | - |

---

## 3. Handoff Pipeline & Artifact Data Contracts (Output(N) ➔ Input(N+1))

Every stage delivers an explicit, structured file artifact that serves as the strictly bounded input for the next stage. Raw conversation histories are never passed directly to subagents; instead, only the target artifact path is provided:

```
[User Request]
       │
       ▼
[Stage 1: Spec] ──▶ docs/specs/{feature_id}.spec.md (Gemini 4 Neon, effort: high; Carbon if security)
                           │
                           ▼
                   [Stage 2: Plan] ──▶ docs/plans/{feature_id}.plan.md (Gemini 4 Neon)
                                               │
                                               ▼
                                      [GET /api/dag/ready] ──▶ Evaluates Unblocked Tasks
                                               │
                                               ▼
                                      [Stage 3: Parallel Builders] ──▶ Disjoint Code Files (Helium <=3f, >40% fewer output tokens | Neon >=4f)
                                                                               │
                                                                               ▼
                                      [Stage 4: Tests] ◀── (Code + Spec AC) ──▶ docs/reports/test_report.json (Gemini 4 Helium)
                                               │
                                               ▼
                                      [Stage 5: Review] ──▶ docs/reviews/review_signoff.md (Gemini 4 Neon, effort: high)
                                                                      │
                                                                      ▼
                                                              [Stage 6: Security] ──▶ docs/security/security_audit.md (Gemini 4 Carbon, effort: high)
                                                                                              │
                                                                                              ▼
                                                                                      [Audit Export & Release]
```

---

## 4. Periodic Table Intelligent Model Routing Matrix

To maximize precision, throughput, and financial economy, tasks are dynamically routed across the Periodic Table model tiers:

| Tier | Engine Model | Canonical ID | Input / 1M | Output / 1M | Cache Read / 1M | Tunable Reasoning Effort | Role Specialization & Rationale |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **Tier 1: Frontier Security** | **Gemini 4 Carbon** | `gemini-4-carbon` | **$2.00** *(+$4 Dec 1)* | **$10.00** *(+$20 Dec 1)* | **$0.50** | `low`, `medium`, `high` | • `security-auditor`: Deep OWASP/auth/crypto/CVE/migration audits (Rule 1 invariant).<br>• `critical` complexity & security specs.<br>• Circuit Breaker Stage 3 (`retry_count >= 3`) final escalation. |
| **Tier 1.5 / 2: SWE Frontier (`mid_frontier`)** | **Gemini 4 Neon (NEW)** | `gemini-4-neon` | **$3.00** | **$15.00** | **$0.15** *(95% off)* | `low`, `medium`, `high`, `xhigh` | • Coding Agent Index #1 (`58.64`), Intelligence `61` (`xhigh`), `~105 tok/s`, native `gemini-pro-orchestrator-neon`.<br>• Primary SWE brain for `orchestrator`, non-security `spec-engineer`, `task-planner`, `code-reviewer`, `debugger`, `performance-auditor`, multi-file `builder` (`>= 4` files), & CB Stage 2 (`retry == 2`) at ~32% lower cost/task than Carbon. |
| **Tier 3: Token-Saving High-Efficiency Workhorse** | **Gemini 4 Helium** | `gemini-4-helium` | **$1.50** | **$7.50** | **$0.075** *(95% off)* | `low`, `medium`, `high`, `xhigh` | • Bounded parallel `builder` (`<= 3` files), `ui-builder`, `test-engineer`, `scout` with `>40%` fewer output tokens at `$1.50 / $7.50 / $0.075`.<br>• Legacy `gemini-4-hydrogen` is aliased to `gemini-4-helium`.<br>• Circuit Breaker Stage 1 (`retry_count == 1`, `xhigh`). |
| **Tier 4: Micro / Bulk Fallback** | **Gemini 4 Helium (low)** | `gemini-4-helium` | **$1.50** | **$7.50** | **$0.075** *(95% off)* | `low`, `medium`, `high`, `xhigh` | • Docs, `code-simplifier`, `observability`, and micro-task fallback when OpenCode Go CLI is unavailable or share saturated (token-saving `>40%` fewer output tokens). |
| **Channel C: OpenCode Go CLI (4-Worker Parallel Pool)** | **18 curated `opencode-go/*` models + dynamic discovery** | **Tier 1 Frontier**: `glm-5.4`, `glm-5.3` ($200/$400/$205), `kimi-k3.1-pro`, `qwen4-max`, `qwen3.8-max`, `grok-4.7`; **Tier 2 Reasoning**: `deepseek-v4-pro` ($15/$60/$20, peak ×2), `minimax-m4`, `mimo-v2.6-pro` (no variant); **Tier 3 SWE**: `deepseek-v4.1-flash` ($100/$200/$105, peak ×2), `deepseek-v4.1-flash-fast`, `gpt-5.6-luna`, `minimax-m3.1-flash`, `qwen3.8-flash`; **Tier 4 Efficient/Bulk**: `gpt-6-luna`, `claude-haiku-5-5`, `glm-5.3-flash`, `hy4-flash` | Per-model | Per-model | Per-model | Per-model (`none`/`low`/`medium`/`high`/`xhigh`/`max`/`[]`) | • Local `opencode run -m provider/model#variant --format json --thinking --auto`; **hybrid default share `ORCHESTRATOR_OPENCODE_SHARE=0.45`** of API fleet; **`ORCHESTRATOR_OPENCODE_MAX_CONCURRENCY=4`** (clamped `1..8`) on disjoint file scopes; quota-aware rotation (`ORCHESTRATOR_OPENCODE_PLAN` `go`/`go-plus`/`go-teams`, `90%` threshold, DeepSeek `2x` UTC peak Mon–Fri 01–04 & 06–10 avoidance), 1-shot transient failover (`ORCHESTRATOR_OPENCODE_FAILOVER=1`), dynamic `opencode models` discovery (TTL 60s). Chains: `kimi-k3.1-pro` max critical non-security; `glm-5.4`/`glm-5.3` strong personas; `deepseek-v4-pro`/`minimax-m4` debug/perf; `deepseek-v4.1-flash`/`gpt-5.6-luna` builders; `hy4-flash`/`glm-5.3-flash`/`gpt-6-luna` tests/docs/bulk. |
| **Tier 1.5 / Peer Offload** | **Gemini Desktop App** (`EXTERNAL_WORKERS`) | `gemini-desktop-app` | **$0.00** | **$0.00** | **$0.00** | `None` | • **Conditional 60% Peer Model (`ORCHESTRATOR_DESKTOP_SHARE=0.60`)**: When `desktop-doctor` / `GET /api/desktop/status` reports `ready == true` (macOS/Windows), operates as a first-class peer model (`mode="task"`, `background=True`, `allow_edits=True/False`, `0` focus switches, `$0.00` AGY API spend) for sequential heavy stages (`spec-engineer`, `task-planner`, `code-reviewer`, `debugger`, `performance-auditor`, `doc-generator`) + **at most 1 heavy builder per `parallel_group`**.<br>• Combined with Channel C produces `TRIPLE_CHANNEL`; when Desktop is unavailable, `HYBRID_OPENCODE` or `API_ONLY_100` applies accordingly (`--no-desktop` / `--api-only` / `--no-opencode`). |

### Tunable Reasoning Effort Guidelines (`--reasoning-effort` / `--effort`)
- **`xhigh`** (Supported on **`gemini-4-neon`** and **`gemini-4-helium`**): Maximum depth thinking for challenging algorithmic edge cases, multi-file debugging, 5-axis quality-first reviews, and Stage 1 self-healing retries. *(Clamped to `high` on Carbon).*
- **`high`**: Activates deep multi-pass reasoning, autonomous verification loops, and vulnerability fuzzing. Use for `security-auditor` on Carbon, `spec-engineer` / `code-reviewer` / `debugger` on Neon, and bounded `builder` tasks on Helium.
- **`medium`** (Default): Balanced deep reasoning for `orchestrator`, `task-planner`, multi-file `builder` (`>= 4` files) on Neon, and bounded `builder`/`test-engineer` on Helium.
- **`low`**: Light reasoning check for OpenCode Tier-4 `glm-5.3-flash` / `gpt-6-luna` / `claude-haiku-5-5` low-cost tasks, token-efficient Helium `scout` runs, and `speed_first` Neon planning.
- **`max` / `none`**: OpenCode Go variants — `max` for critical non-security `kimi-k3.1-pro` / `glm-5.4` / `glm-5.3` deep reasoning; `none` (no thinking, supported on `hy4-flash`, `gpt-5.6-luna`, `gpt-6-luna`) for pure bulk/scaffolding.
- **No-Variant Models**: `opencode-go/mimo-v2.6-pro` has `supported_reasoning_efforts: []`; omit `--reasoning-effort` and `build_opencode_command()` emits no `#variant` / `#None` suffix.
- **Model-Specific Effort Validation**: `VALID_REASONING_EFFORTS = none, minimal, low, medium, high, xhigh, max`; `validate_reasoning_effort()` checks each model's supported list (defaulting to each model's catalog `default_reasoning_effort`).

---

## 5. "Fast Hands, Deep Brain" Advanced Topologies

To maximize fleet velocity while preserving mathematical correctness and security invariants, the orchestrator applies four advanced multi-agent topologies:

### Topology A: Scout-Then-Architect (Token Minimization)
1. **Parallel Token-Efficient Scouting**: The orchestrator dispatches 2 to 4 `gemini-4-helium` scouts (`effort: low`).
2. **Compact URI Pointers**: Scouts search the codebase using ripgrep and AST tools, returning strictly compact URI pointers (`file:///path/to/file#L10-L25`) and summary cards without dumping raw code files into the chat context.
3. **Deep Synthesis**: `gemini-4-neon` receives the consolidated pointer summary (< 4,000 tokens), avoiding context bloat, and crafts the master architecture specification and task DAG at `~105 tok/s` (2x Carbon speed).
4. **Efficiency Impact**: Cuts scout phase time from 3 minutes to 45 seconds and slashes prompt context tokens fed to the architect by **80%**.

### Topology B: Fan-Out Helium Builders + Neon Brain + Carbon Security Gate
1. **Contract Locking**: `gemini-4-neon` (`gemini-pro-orchestrator-neon` / `task-planner`) designs the feature specification and locks disjoint file contracts.
2. **Massive Parallel Implementation**: Up to 8 `gemini-4-helium` workers (`group: BUILD-PARALLEL`, `file_count <= 3`, `effort: medium`/`high`) implement assigned file slices concurrently with `>40%` fewer output tokens, while complex multi-file refactors (`file_count >= 4` or `complexity == "high"`) route to `gemini-4-neon`.
3. **Token-Efficient Test Execution**: A `gemini-4-helium` test engineer executes unit/integration test suites against spec acceptance criteria.
4. **Dual Quality Gate**:
   - `gemini-4-neon` (`effort: high`) performs the 5-axis code quality and architecture review (and optional CWE pre-scan).
   - `gemini-4-carbon` (`effort: high`) executes the final Rule 1 OWASP security audit before production release.

### Topology C: 3-Stage Fast-Retry & Escalation Circuit Breaker
```
             [Helium Builder / Fixer]
                       │
                 Executes Task
                       │
                    Result?
                  /        \
               PASS        FAIL
               /              \
       [Next DAG Stage]    Retry / Security?
                            /      |       \
                     retry==1   retry==2   retry>=3 OR Security
                        /          |             \
           Stage 1 Self-Fix   Stage 2 Escalation  Stage 3 Trip Hard
          (Helium, xhigh)     (Neon, high/xhigh)   (Carbon, high)
```
1. **Attempt 0 (`retry_count: 0`)**: Task executes on `gemini-4-helium` (`effort: medium` or `high`).
2. **Stage 1 (`retry_count: 1`)**: Fast self-healing retry turn on `gemini-4-helium` with elevated effort (`effort: xhigh`).
3. **Stage 2 (`retry_count: 2`)**: Escalates to **`gemini-4-neon`** (`high`, or `xhigh` if `complexity == "high"`; `status: "escalated_neon"`), resolving tough bugs 2x faster and at 32% lower cost than Carbon.
4. **Stage 3 (`retry_count >= 3`)**: Trips circuit breaker hard to **`gemini-4-carbon`** (`reasoning_effort: high`, `status: "tripped"`) for final frontier root-cause diagnosis.
5. **Zero-Downgrade Security Guardrail**: If failure logs match security terms (`auth`, `rbac`, `secret`, `leak`, `overflow`, `crypto`), circuit breaker trips immediately to Carbon without intermediate retries.

### Topology D: Smart Router Budget Modes (including Hybrid Desktop Offload)
- **`balanced` (Default)**: Hybrid parallel split (~45% OpenCode / ~55% AGY API of non-security work, plus ~60% Desktop when ready): strong non-security personas (`spec-engineer`, `task-planner`, `code-reviewer`) on Channel C Tier-1 `opencode-go/glm-5.4` -> `glm-5.3`; `debugger`/`performance-auditor` on Tier-2 `deepseek-v4-pro` -> `minimax-m4`; Builders on Tier-3 `deepseek-v4.1-flash` -> `gpt-5.6-luna` -> `minimax-m3.1-flash` -> `qwen3.8-flash`; bounded AGY Builders (`<= 3` files), Testers & Scouts on `gemini-4-helium` (`>40%` fewer output tokens) or Channel C Tier-4 `hy4-flash`; multi-file Builders (`>= 4` files) on `gemini-4-neon`; Micro-tier/Docs on OpenCode `glm-5.3-flash`/`gpt-6-luna` or AGY `gemini-4-helium` (`low`); Security strictly on `gemini-4-carbon`.
- **`speed_first` / `latency_sensitive`**: Bounded Builders, Testers, Docs, and medium-complexity Reviews on OpenCode `hy4-flash` / `gpt-6-luna` / AGY `gemini-4-helium`; Orchestrator/Specs/Plans on OpenCode Tier-1 `glm-5.4` or `gemini-4-neon` (`low`/`medium`); Debugging on `deepseek-v4-pro`/`minimax-m4`; Security strictly on Carbon.
- **`quality_first`**: Strong personas and medium Builders on Channel C Tier-1 `glm-5.4`/`glm-5.3` (`high`/`max`) or AGY `gemini-4-neon` (`xhigh`); `spec-engineer`, high-complexity planning, and Security on `gemini-4-carbon`.
- **`cost_saving` / `cost_first`**: Bounded Builders & Micro-tier on OpenCode Tier-4 `hy4-flash` / `gpt-6-luna` / `glm-5.3-flash` (or AGY `gemini-4-helium` `low` when OpenCode unavailable/saturated); heavy non-orchestrator roles on `gemini-4-helium` (`xhigh`); Orchestrator on `gemini-4-neon` (`low`); Security strictly on Carbon.
- **`opencode_first` / `opencode_only` / `offload_heavy_to_opencode` / `hybrid_opencode`**: Prefer Channel C OpenCode Go CLI for eligible non-security `retry_count == 0` tasks (up to 100% eligible, 4-worker parallel pool); spillover to AGY API on queue busy, share reached, `allowance_exhausted`, or balanced profile. `api_only` disables OpenCode; Rule 1 security and Rule 2 retries always remain on AGY API.
- **`hybrid_desktop` / `offload_heavy_to_desktop`**: Evaluates **Rule 1.5 (Desktop Offload Gate)** after Rule 1 (Security Guardrail) & Rule 2 (Circuit Breaker), using the **Turnkey Dual-Channel 60% `gemini-desktop-app` Peer Allocation Policy**:
  1. **Mandatory Turn-1 Pre-Flight Gate (`client.py preflight` / `desktop-doctor` / `GET /api/desktop/status`)**:
     - **When Gemini Desktop App IS installed & ready (`EXECUTION_MODE: HYBRID_60_DESKTOP`, `desktop_ready == true`)**: `gemini-desktop-app` operates as a **first-class peer model** (`mode="task"`, `background=True`, `allow_edits=True/False`, `0` focus switches, `$0.00` AGY API token spend) prioritized for **~60% of total SWE workload** (`ORCHESTRATOR_DESKTOP_SHARE=0.60`):
       - **Channel A Dispatch (`run_command`, `WaitMsBeforeAsync=500`)**: Because `invoke_subagent` only accepts AGY API models (`inherit`/`pro`) and has NO desktop model option, Channel A tasks (`spec-engineer`, `task-planner`, `code-reviewer`, `debugger`, `performance-auditor`, `doc-generator` + **at most 1 heavy builder per `parallel_group`** with `--allow-edits`) MUST execute via `run_command(WaitMsBeforeAsync=500)` calling `python3 ~/.gemini/tools/orchestrator/client.py desktop-ask ...` (or via a thin `Model="inherit"` wrapper that solely runs `client.py desktop-ask`).
       - **Channel B Dispatch (`invoke_subagent`, concurrent ~40% share)**: Sibling parallel builders (`<=3` files), `test-engineer`, `scout` on `Model="inherit"` (`gemini-4-helium`, `>40%` fewer output tokens); Neon spillover and **Rule 1 Security Audits** (`security-auditor`, `has_security_impact`, `critical` complexity) on `Model="pro"` (`gemini-4-carbon` / `gemini-4-neon`). When OpenCode is also ready (`TRIPLE_CHANNEL`), offload eligible Tier 1–4 work to Channel C (`client.py opencode-dispatch --task <ID> --agent <ROLE> --model opencode-go/<model> --sync`, hybrid share `ORCHESTRATOR_OPENCODE_SHARE=0.45`, 4-worker pool).
     - **When Gemini Desktop App is NOT installed or NOT ready (`desktop_ready == false`)**:
       - If OpenCode IS ready (`EXECUTION_MODE: HYBRID_OPENCODE`): run Channel C OpenCode Go CLI (~45%, 18 curated + dynamic models, 4-worker pool) + Channel B AGY Subagents (~55%) in parallel.
       - If OpenCode is NOT ready (`EXECUTION_MODE: API_ONLY_100`) — or `--no-desktop` / `--api-only` / `--no-opencode` / `--budget-mode api_only` is passed: automatically and seamlessly fall back **100% to `invoke_subagent` across the pure API fleet (`Gemini 4 Neon` + `Gemini 4 Helium` + `Gemini 4 Carbon`)**.
  2. **DAG Peer Allocation (`preflight --tasks-json ...` / `allocate-dag` / `POST /api/router/allocate-dag`)**: Automatically partitions DAG tasks across Channel A `gemini-desktop-app` (~60% target share), Channel B AGY subagents, and Channel C OpenCode Go CLI (`ORCHESTRATOR_OPENCODE_SHARE=0.45`, `SAFE (pool 4)` on disjoint file scopes) while preserving the single-window FIFO lock and Rule 1 Security Guardrail.

### Smart Router API & CLI
Run Turn-1 preflight first, and query the smart router before assigning workers:
```bash
# 0. Mandatory Turn-1 Pre-Flight Gate (auto-starts :8484 if needed, probes desktop_ready + opencode_ready, outputs 4-mode directives)
python3 ~/.gemini/tools/orchestrator/client.py preflight --workspace .
python3 ~/.gemini/tools/orchestrator/client.py preflight --tasks-json tasks.json --apply --workspace .
python3 ~/.gemini/tools/orchestrator/client.py preflight --budget-mode balanced --opencode-model opencode-go/glm-5.4 --workspace .
python3 ~/.gemini/tools/orchestrator/client.py preflight --no-desktop --workspace .
python3 ~/.gemini/tools/orchestrator/client.py preflight --no-opencode --workspace .

# Channel C status, dispatch (--task --agent --sync), jobs, and cancel
python3 ~/.gemini/tools/orchestrator/client.py opencode-status --format text
python3 ~/.gemini/tools/orchestrator/client.py opencode-dispatch \
  --task BUILD-01 --agent builder --model opencode-go/deepseek-v4.1-flash \
  --reasoning-effort high --workspace . --sync --prompt "Implement BUILD-01 on packages/orchestrator/router.py"
python3 ~/.gemini/tools/orchestrator/client.py opencode-jobs --limit 20 --format text
python3 ~/.gemini/tools/orchestrator/client.py opencode-cancel --job-id oc-20261218-a1b2

# Query CLI with budget mode and retry count
python3 ~/.gemini/tools/orchestrator/client.py recommend \
  --agent builder \
  --complexity medium \
  --budget-mode speed_first \
  --retry-count 1

# Hybrid Desktop offload check for heavy read-only synthesis
python3 ~/.gemini/tools/orchestrator/client.py recommend \
  --agent spec-engineer \
  --complexity high \
  --budget-mode hybrid_desktop \
  --desktop-available \
  --read-only

# Pre-flight & Conditional 60% Peer DAG Allocation (ORCHESTRATOR_DESKTOP_SHARE=0.60 + ORCHESTRATOR_OPENCODE_SHARE=0.45)
python3 ~/.gemini/tools/orchestrator/client.py desktop-doctor --format text
ORCHESTRATOR_DESKTOP_SHARE=0.60 ORCHESTRATOR_OPENCODE_SHARE=0.45 python3 ~/.gemini/tools/orchestrator/client.py allocate-dag \
  --target-desktop-share 0.60 --target-opencode-share 0.45 --apply

# Force 100% pure API fleet fallback (disables Desktop allocation)
python3 ~/.gemini/tools/orchestrator/client.py allocate-dag --no-desktop --apply
python3 ~/.gemini/tools/orchestrator/client.py allocate-dag --api-only --apply

# Channel A Dispatch to local Gemini Desktop App ($0.00 AGY API spend, 0 focus switches)
# Task mode (default) mounts workspace via Folders (ConnectedFolderNSMenu) — reference relative paths concisely
python3 ~/.gemini/tools/orchestrator/client.py desktop-ask \
  --task SPEC-01 \
  --agent spec-engineer \
  --mode task \
  --workspace . \
  --prompt "Inspect docs/specs/draft_brief.md and packages/orchestrator/router.py. Return a read-only critique without editing any files." \
  --driver auto

# Mutating heavy builder slice on Channel A (max 1 per parallel_group): include --allow-edits
python3 ~/.gemini/tools/orchestrator/client.py desktop-ask \
  --task BUILD-01 \
  --agent builder \
  --mode task \
  --workspace . \
  --allow-edits \
  --prompt "Implement BUILD-01 on packages/orchestrator/router.py cleanly and report changed files."

# Or standalone Chat mode without mounting a workspace folder
python3 packages/orchestrator/client.py desktop-dispatch \
  --task SPEC-02 \
  --mode chat \
  --prompt-file docs/specs/draft_brief.md \
  --async

# REST API: POST /api/desktop/dispatch (Task mode + workspace binding)
# {"task_id": "SPEC-01", "mode": "task", "workspace": ".", "prompt": "...", "driver": "auto", "async_mode": true}

# Security task always routes to Carbon regardless of budget mode
python3 packages/orchestrator/client.py recommend \
  --agent security-auditor \
  --complexity critical \
  --security-impact

# REST API: POST /api/router/recommend
# Request Body:
# {
#   "agent_type": "builder",
#   "complexity": "medium",
#   "has_security_impact": false,
#   "budget_mode": "speed_first",
#   "retry_count": 0
# }
# Response:
# {
#   "status": "ok",
#   "recommendation": {
#     "model": "gemini-4-helium",
#     "reasoning_effort": "high",
#     "tier": "high_throughput",
#     "rationale": "Parallel code implementation... dispatched to Gemini 4 Helium for >40% fewer output tokens at $1.50 / $7.50 / $0.075.",
#     "estimated_cost_tier": "$$$",
#     "fallback_model": "gemini-4-neon"
#   }
# }
```

---

## 6. Parallel Worker Execution & Automated DAG Ready-Queue

The Orchestrator implements a **Condition-Based Directed Acyclic Graph (DAG)** with automated Fan-Out and Fan-In:

```
                   ┌──▶ [Worker 1: Frontend UI] (Helium <=3f, >40% fewer out tok) ──┐
                   │                                                                   │
[Plan (Neon)] ─────┼──▶ [Worker 2: Backend API] (Helium <=3f, >40% fewer out tok) ───┼──▶ [Barrier Sync & Fan-In]
                   │                                                                   │
                   └──▶ [Worker 3: Multi-File] (Neon >=4f, ~105 tok/s) ────────────────┘
```

### Core Concurrency Invariants:
1. **Dependency Invariant (`depends_on`)**:
   - A task enters the `READY` state only when all tasks listed in `depends_on` have reached `status == "completed"`.
2. **Automated Ready-Queue Discovery**:
   - Instead of manual inspection, query `GET /api/dag/ready` or run `python3 packages/orchestrator/client.py next-ready`.
   - The endpoint automatically separates runnable unblocked tasks from blocked tasks and flags `can_fan_out: true` when multiple tasks can run concurrently.
3. **Decoupled File Scope Invariant**:
   - Parallel builder workers MUST operate on strictly disjoint, non-overlapping file paths (e.g., `packages/orchestrator/models.py` vs `dashboard.py` vs `client.py`).
4. **Barrier Synchronization (Fan-In)**:
   - When all subagents in a parallel group reach 100%, the Orchestrator synthesizes outputs, validates cross-cutting contracts, and advances to the next stage.

---

## 7. Context Minimization Protocol

Context window exhaustion is the primary source of hallucinations and drift in LLM agent swarms. The Orchestrator enforces:

1. **Pointers Over Copies**:
   - Never copy entire files into prompts.
   - Reference files using exact absolute paths and line numbers:
     `[models.py](file:///path/to/packages/orchestrator/models.py#L10-L60)`.
2. **Strictly Bounded Slices**:
   - Limit each subagent assignment to a maximum of 1-3 target files and 1 discrete objective.
3. **Structured Handoff Summaries**:
   - When a subagent completes a task, it reports:
     - Exact files modified or created.
     - Verification command and output.
     - Brief 2-3 sentence execution summary.
4. **No Sprawl**:
   - Subagents must not introduce speculative abstractions or modify unassigned files outside their scope.

---

## 8. Real-Time Telemetry & Per-Model Financial Analytics

Hospital Suite includes a zero-dependency, real-time Python dashboard powered by SSE (Server-Sent Events) and SQLite.

### Starting the Server
```bash
# Start server on default port 8484
python3 packages/orchestrator/server.py --port 8484

# Or customize port via environment variable
ORCHESTRATOR_PORT=9000 python3 packages/orchestrator/server.py
```

### Dashboard Features (`GET http://localhost:8484/`)
- **Obsidian Emerald Carbon, Neon Violet & Electric Cyan Helium Badges**: Visual indicators for `gemini-4-carbon`, **Neon Violet (`#a855f7`)** for `gemini-4-neon` / `gemini-pro-orchestrator-neon`, and electric cyan `#06b6d4` for `gemini-4-helium` with pulsing reasoning pills (including `xhigh`).
- **Per-Model Financial Ledger**: Dedicated breakdown of token consumption (prompt, completion, cache read), USD spend, VND spend (25,400 VND/USD), and 95% cache savings across Carbon, Neon (`$3.00 / $15.00 / $0.15`), Helium (`$1.50 / $7.50 / $0.075`), and all 18 curated OpenCode Go CLI models + dynamically discovered models (with Go plan allowance, monthly quota progress, pool slot utilization, failover badges, and `opencode_share`, synced jobs deduplicated).
- **Interactive SVG DAG Visualizer**: Graphical dependency graph displaying task nodes, active glowing pulse rings, and dependency arrows.
- **Smart Router Interactive Sandbox**: Test model routing recommendations with `speed_first` mode and simulate the 3-Stage Fast-Retry Circuit Breaker (`retry == 1` Helium `xhigh` ➔ `retry == 2` Neon ➔ `retry >= 3` Carbon).
- **One-Click Audit Exporter**: Button to instantly download signed Markdown audit post-mortems.

### REST API Endpoints
- `GET /`: Dashboard Web UI.
- `GET /events`: Server-Sent Events stream (`text/event-stream`, including `desktop_job_queued`, `desktop_job_started`, `desktop_job_completed`, `desktop_job_failed`, `desktop_job_cancelled`, `opencode_job_queued`, `opencode_job_started`, `opencode_job_completed`, `opencode_job_failed`, `opencode_job_cancelled`).
- `GET /api/state`: Full JSON snapshot of tasks, logs, `opencode_jobs`, and metrics (including `opencode_jobs_total/queued/running/completed/failed`, `opencode_cost_usd/vnd`, `opencode_saved_usd/vnd`, `opencode_tokens_total`, `opencode_share`).
- `GET /api/models`: Model registry metadata for 3 AGY tiers + `opencode_models` (18 curated models), `discovered_opencode_models`, `opencode_allowance`, `opencode_allowance_totals`, `opencode_default_model` (`opencode-go/deepseek-v4.1-flash`), and `external_workers` (`gemini-desktop-app`).
- `POST /api/router/recommend`: Smart model and reasoning effort recommendation (supporting `budget_mode`, `retry_count`, `desktop_available`, `read_only`, `prefer_desktop`, `opencode_available`, `prefer_opencode`, `opencode_queue_busy`, `current_opencode_share`, `opencode_target_share`, `opencode_model`, plus quota/plan/peak rotation using monthly spend).
- `POST /api/router/allocate-dag`: Triple-channel peer DAG allocator (`target_desktop_share`, `ORCHESTRATOR_DESKTOP_SHARE`, `target_opencode_share`, `ORCHESTRATOR_OPENCODE_SHARE=0.45`, `opencode_available`, `opencode_model`, `budget_mode`, `apply`, `no_desktop` / `api_only`), returning `execution_mode` (`TRIPLE_CHANNEL` / `HYBRID_60_DESKTOP` / `HYBRID_OPENCODE` / `API_ONLY_100`), `provider`, `provider_model`, `go_allowance_usd`, `opencode_target_share`, `achieved_opencode_share`, and OpenCode concurrency_safe (`SAFE (pool 4)`).
- `GET /api/dag/ready`: Evaluate DAG dependencies and return ready unblocked tasks.
- `GET /api/analytics/models`: Per-model token consumption, financial breakdown across AGY + OpenCode Go, `opencode_share`, and Desktop Worker `AGY Quota Saved` totals.
- `GET /api/desktop/status`: Cross-platform Gemini Desktop App readiness probe (`macos_ax`, `windows_uia`, `linux_pwa`, `orca`, `mock`).
- `POST /api/desktop/dispatch`: Enqueue or synchronously execute a secret-redacted, sentinel-framed job on the local Gemini Desktop App (`docs/reports/desktop_worker/{job_id}.md`).
- `GET /api/desktop/jobs` & `GET /api/desktop/jobs/{job_id}`: Inspect FIFO desktop worker queue and artifact pointers.
- `POST /api/desktop/cancel` & `POST /api/desktop/jobs/{job_id}/cancel`: Cancel a queued or active desktop job cleanly.
- `GET /api/opencode/status`: OpenCode Go CLI readiness, active plan (`go`/`go-plus`/`go-teams`), quota threshold + monthly spend/quota status, allowance totals, 4-worker pool slots (`active_count`, `max_concurrency`, `available_slots`, `pool_busy`), 18 curated + discovered models, share, queue depth, and metrics.
- `POST /api/opencode/dispatch`: Enqueue (`202`) or synchronously execute (`200`) a redacted OpenCode Go CLI job (`rejected_secrets` when strict mode blocks) with automatic 1-shot transient failover (`attempt_count`, `failover_from_model`, `failover_reason`) and safe artifacts under `docs/reports/opencode_worker/{job_id}.md`.
- `GET /api/opencode/jobs` & `GET /api/opencode/jobs/{job_id}`: Inspect the 4-worker pool job history, filters (`job_id`, `status`, `limit`), failover audit fields, and artifact pointers.
- `POST /api/opencode/cancel` & `POST /api/opencode/jobs/{job_id}/cancel`: Cancel a queued or active OpenCode Go CLI job (per-job subprocess isolation; sibling pool jobs keep running).
- `GET /api/audit/export?format=markdown|json`: Export signed mission audit report.
- `POST /api/tasks`: Upsert task status with `reasoning_effort` (`xhigh`), tokens, and dependencies.
- `POST /api/logs`: Append log entry.
- `POST /api/reset`: Reset all task, log, desktop, and opencode job states.

---

## 9. Subagent Reporting Protocol & CLI Usage

Subagents report their execution lifecycle via the `client.py` CLI or Python SDK.

### CLI Usage Guide

```bash
# 1. Announce task start with model and reasoning effort (including xhigh on Helium)
python3 packages/orchestrator/client.py update \
  --task TASK-01 \
  --agent builder \
  --status running \
  --progress 15 \
  --model gemini-4-helium \
  --reasoning-effort high \
  --complexity medium \
  --group BUILD-PARALLEL \
  --depends-on TASK-00 \
  --scope "Frontend component implementation" \
  --notes "Initiating parallel build on disjoint file slice"

# 2. Emit telemetry logs
python3 packages/orchestrator/client.py log \
  --task TASK-01 \
  --agent builder \
  --level info \
  --message "Component rendered and passed local type checks"

# 3. Discover next ready unblocked tasks
python3 packages/orchestrator/client.py next-ready

# 4. Mark task completed with token estimates
python3 packages/orchestrator/client.py update \
  --task TASK-01 \
  --agent builder \
  --status completed \
  --progress 100 \
  --input-tokens 24000 \
  --output-tokens 1800 \
  --cache-tokens 65000 \
  --notes "Implementation complete, passed syntax check"

# 5. Export mission audit report
python3 packages/orchestrator/client.py export --format markdown --out mission_audit_report.md
```

### Python SDK Usage

```python
from packages.orchestrator.client import OrchestratorClient

client = OrchestratorClient(base_url="http://localhost:8484")

# Query Smart Router with speed_first budget mode
rec = client.recommend(
    agent_type="builder",
    complexity="medium",
    budget_mode="speed_first",
    retry_count=0
)
print(f"Recommended model: {rec['recommendation']['model']}, effort: {rec['recommendation']['reasoning_effort']}")

# Announce task start on Gemini 4 Helium
client.update_task(
    task_id="TASK-01",
    agent_type="builder",
    status="running",
    progress=20,
    model="gemini-4-helium",
    reasoning_effort="high",
    complexity="medium",
    scope="Core UI component implementation",
    notes="Building with >40% fewer output tokens"
)

# Stream log or thought
client.log(
    task_id="TASK-01",
    agent_type="builder",
    level="thought",
    message="Rendering UI virtual DOM diff"
)

# Query ready queue
ready = client.next_ready()
print(f"Can fan out: {ready['can_fan_out']}, ready count: {len(ready['ready_tasks'])}")

# Complete task
client.update_task(
    task_id="TASK-01",
    agent_type="builder",
    status="completed",
    progress=100,
    input_tokens=15000,
    output_tokens=1200,
    cache_tokens=45000,
    notes="Zero syntax errors detected"
)
```
