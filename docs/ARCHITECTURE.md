# Architecture Specification: Multi-Agent Orchestrator

## 1. System Overview

The **Multi-Agent Orchestrator** coordinates autonomous subagents under a bounded, **1-Agent = 1-Skill** paradigm with zero context bloat, 5-Tier Periodic Table dynamic model routing plus an External Heavy-Analysis Offload tier (`gemini-desktop-app`), an **OpenCode Go CLI hybrid-parallel Channel C** (`opencode_worker.py`, 18 curated + dynamically discovered models, 4-worker pool, 45% default API-fleet share, quota/peak auto-rotation, 1-shot failover), condition-based parallel execution, Fast-Retry Circuit Breakers, and live SSE + SQLite telemetry.

Turn-1 `client.py preflight` resolves one of **4 execution modes**: `TRIPLE_CHANNEL` (Desktop + OpenCode + AGY), `HYBRID_60_DESKTOP` (Desktop + AGY), `HYBRID_OPENCODE` (OpenCode + AGY), or `API_ONLY_100` (AGY only).

### Module Layout

```text
packages/orchestrator/
├── models.py            # 3 AGY models (MODEL_REGISTRY) + 18 curated opencode-go/* models + dynamic discovery + pricing/allowance
├── router.py            # Smart Router, 4 execution profiles, quota/peak rotation, get_failover_candidates, analytics dedup
├── desktop_worker.py    # Cross-Platform Gemini Desktop App Bridge (macOS/Windows/Linux/Mock + SecretRedactor)
├── opencode_worker.py   # OpenCode Go CLI Channel C: 4-worker BoundedSemaphore pool, 1-shot failover, secret redaction, artifacts
├── server.py            # Dashboard SSE + SQLite (tasks, logs, desktop_jobs, opencode_jobs) + REST API + worker threads
├── dashboard.py         # Single-page Web Console HTML/JS (18+discovered models, pool slots, quota bars, failover badges)
├── client.py            # Python SDK & CLI (preflight, desktop-*, opencode-*, allocate-dag, recommend, models, export)
└── requirements.txt     # Zero external dependencies (Python 3.10+ stdlib only)
```

```mermaid
graph TD
    Client["Antigravity CLI / User"] -->|/orchestrator| Orchestrator["Fleet Orchestrator"]
    
    subgraph Routing["Smart Routing & Scheduling"]
        Router["5-Tier Smart Model Router<br/>POST /api/router/recommend<br/>(Rule 1 Security -> Rule 2 CB -> Rule 1.5 Desktop -> Rule 1.6 OpenCode)"]
        ReadyQueue["DAG Ready-Queue Evaluator<br/>GET /api/dag/ready"]
    end
    Orchestrator --> Router
    Orchestrator --> ReadyQueue

    subgraph DesktopBridge["Cross-Platform Gemini Desktop App Worker Bridge ($0.00 API Spend)"]
        DesktopAPI["Server Desktop Queue<br/>POST /api/desktop/dispatch<br/>mode: task (default) | chat + workspace"]
        Redactor["SecretRedactor + Split-Literal Sentinel<br/>(8 Credential Patterns + Clipboard Restore)"]
        MacDrv["MacOSGeminiDriver<br/>com.google.GeminiMacOS<br/>Silent Background (AXValue + Log Tail)"]
        WinDrv["WindowsGeminiDriver<br/>Gemini.exe / PWA<br/>Minimized .NET UIAutomation"]
        LinDrv["LinuxGeminiDriver<br/>Chromium/Edge PWA<br/>wl-copy / xclip / xdotool"]
        MockDrv["MockGeminiDriver<br/>Deterministic CI Simulator"]
        DesktopArtifact["Artifact Writer<br/>docs/reports/desktop_worker/{job_id}.md"]
    end

    subgraph OpenCodeBridge["OpenCode Go CLI Channel C (opencode_worker.py)"]
        OpenCodeAPI["Server OpenCode Queue<br/>POST /api/opencode/dispatch<br/>4-worker pool: opencode-worker-0..3"]
        OCManager["OpenCodeWorkerManager<br/>BoundedSemaphore(max_concurrency=4)<br/>_active_jobs + per-job cancel Event"]
        OCModels["18 curated opencode-go/* (4 tiers)<br/>+ dynamic `opencode models` TTL discovery"]
        OCFailover["Quota/Peak Auto-Rotation<br/>go / go-plus / go-teams · 90% threshold · 2x UTC peak<br/>1-Shot Transient Failover (attempt_count <= 2)"]
        OCArtifact["Artifact Writer<br/>docs/reports/opencode_worker/{job_id}.md"]
    end

    Router -->|"hybrid_desktop & read_only=True"| DesktopAPI
    Router -->|"opencode_cli / hybrid 45% share"| OpenCodeAPI
    DesktopAPI --> Redactor
    Redactor --> MacDrv & WinDrv & LinDrv & MockDrv
    MacDrv & WinDrv & LinDrv & MockDrv --> DesktopArtifact
    DesktopArtifact -->|"Compact Pointer"| Orchestrator
    OpenCodeAPI --> OCManager
    OCModels --> OCManager
    OCManager --> OCFailover
    OCFailover --> OCArtifact
    OCArtifact -->|"Compact Pointer"| Orchestrator

    subgraph Pipeline["6-Stage Artifact Handoff Pipeline ('Fast Hands, Deep Brain')"]
        Spec["Stage 1: spec-engineer<br/>⚡✦ Gemini 4 Neon (high)<br/>(✦ Carbon if security)<br/>docs/specs/*.spec.md"]
        Plan["Stage 2: task-planner<br/>⚡✦ Gemini 4 Neon (med/high)<br/>docs/plans/*.plan.md"]
        
        subgraph Stage3["Stage 3: Parallel Fan-Out (BUILD-PARALLEL)"]
            FE["Worker 1: Frontend UI <=3f<br/>⚡ Gemini 4 Helium (>40% fewer output tokens)"]
            BE["Worker 2: Backend Core <=3f<br/>⚡ Gemini 4 Helium (>40% fewer output tokens)"]
            MF["Worker 3: Multi-File >=4f<br/>⚡✦ Gemini 4 Neon (~105 tok/s)"]
        end

        Barrier["Barrier Synchronization<br/>Fan-In"]
        Test["Stage 4: test-engineer<br/>⚡ Gemini 4 Helium (>40% fewer output tokens)<br/>docs/reports/*.json"]
        CB{"3-Stage Circuit Breaker<br/>(retry 1->Helium xhigh | 2->Neon | >=3->Carbon)"}
        EscalateNeon["CB Stage 2 Escalation<br/>⚡✦ Gemini 4 Neon (high/xhigh)"]
        EscalateCarbon["CB Stage 3 Hard Trip<br/>✦ Gemini 4 Carbon (effort: high)"]

        Review["Stage 5: code-reviewer<br/>⚡✦ Gemini 4 Neon (high)<br/>docs/reviews/*.md"]
        Sec["Stage 6: security-auditor<br/>✦ Gemini 4 Carbon (effort: high)<br/>docs/security/*.md"]
        Audit["Mission Audit Exporter<br/>GET /api/audit/export"]
    end

    Orchestrator -->|Stage 1| Spec
    Spec -->|Pointer| Plan
    Plan --> ReadyQueue
    ReadyQueue -->|Unblocked Ready Set| FE & BE & MF
    FE & BE & MF --> Barrier
    Barrier --> Test
    Test --> CB
    CB -->|Pass| Review
    CB -.->|Retry == 2| EscalateNeon
    CB -.->|Retry >= 3| EscalateCarbon
    EscalateNeon --> Barrier
    EscalateCarbon --> Barrier
    Review --> Sec
    Sec --> Audit
    Audit --> Release["Production Release"]

    subgraph Telemetry["Observability & Persistence Engine"]
        DB_Engine[("SQLite: orchestrator.db<br/>WAL Mode: tasks, logs, desktop_jobs, opencode_jobs")]
        Analytics["Periodic Table Ledger + Quota Saved<br/>GET /api/analytics/models"]
        SSE["SSE Stream /events<br/>tasks + desktop_job_* + opencode_job_*"]
        Dashboard["Web Dashboard UI :8484<br/>Violet Neon + Cyan Helium + Emerald Carbon + Teal Desktop + Amber OpenCode"]
    end

    Orchestrator -.->|Record Tokens & Effort| DB_Engine
    FE & BE & MF -.->|Task Updates| DB_Engine
    DesktopAPI -.->|Job & Quota Saved| DB_Engine
    DB_Engine --> Analytics
    DB_Engine -.-> SSE
    SSE -.-> Dashboard
```

---

## 2. Core Subsystems

### 2.1 State & Persistence Engine (SQLite 3)
- Thread-safe access via mutex-guarded standard library `sqlite3`.
- Active WAL (Write-Ahead Logging) mode and `synchronous=NORMAL` for concurrent non-blocking readers and writer.
- **Non-Destructive Schema Migration**:
  - Automatically adds `reasoning_effort TEXT DEFAULT NULL` to the `tasks` table if absent upon startup.
  - Supports `xhigh` effort level.
  - Generates index `idx_tasks_model` on `tasks(model)` for sub-millisecond per-model aggregation queries.
- Persistent tables:
  * `tasks`: Stores `task_id`, `agent_type`, `model`, `reasoning_effort`, `complexity`, `status`, `progress`, `scope`, `notes`, `conv_id`, `depends_on`, `parallel_group`, `input_tokens`, `output_tokens`, `cache_tokens`, `total_tokens`, `created_at`, `updated_at`.
  * `logs`: Time-series event stream capped at 1000 items with levels (`info`, `warn`, `error`, `thought`).
  * `desktop_jobs`: Persistent FIFO queue and audit history for Desktop Worker executions (`job_id`, `task_id`, `status`, `os_platform`, `driver_name`, `app_path`, `prompt_chars`, `prompt_preview`, `redaction_count`, `redactions_json`, `artifact_path`, `summary_excerpt`, `output_chars`, `duration_ms`, `estimated_saved_usd`, `estimated_saved_vnd`, `clipboard_restored`, `error_message`, `created_at`, `started_at`, `completed_at`).
  * `opencode_jobs`: Persistent parallel worker pool queue and audit history for OpenCode Go CLI executions (`job_id`, `task_id`, `model`, `reasoning_effort`, `status`, `workspace_path`, `artifact_path`, `summary_excerpt`, `error_message`, `redaction_count`, `redactions_json`, `input_tokens`, `output_tokens`, `cache_tokens`, `total_tokens`, `pricing_multiplier`, `cost_usd`, `cost_vnd`, `saved_usd`, `saved_vnd`, `duration_ms`, `metadata_json`, `attempt_count`, `failover_from_model`, `failover_reason`, `synced_to_task`, `created_at`, `started_at`, `completed_at`). Idempotent migrations add `attempt_count INTEGER NOT NULL DEFAULT 1`, `failover_from_model TEXT`, `failover_reason TEXT`, `synced_to_task INTEGER NOT NULL DEFAULT 0`, plus index `idx_opencode_jobs_model_created ON opencode_jobs(model, created_at)` for monthly quota aggregation. Linked `tasks` rows sync transitions (`running` -> `completed`/`failed`/`cancelled`) and tokens once with `synced_to_task=1`, preventing double-counting in fleet metrics and analytics.

### 2.2 Periodic Table SWE Fleet Routing Subsystem (`MODEL_REGISTRY`)
The runtime matches task requirements against the Periodic Table capability and financial tiers:

| Tier | Canonical Name | Target Personas | Pricing (In / Out / Cache per 1M) | Supported Reasoning Efforts | Rationale |
|---|---|---|---|:---:|---|
| **Tier 1: Frontier Security** | `gemini-4-carbon` | `security-auditor`, `critical` specs/debugging, CB Stage 3 | **$2.00 / $10.00 / $0.50** *(+$4/$20 Dec 1)* | `low`, `medium`, `high` | Rule 1 Frontier security audits (OWASP/auth/crypto/CVE/migration) and final Stage 3 Circuit Breaker escalation (`retry >= 3`). |
| **Tier 1.5 / 2: SWE Frontier (`mid_frontier`)** | `gemini-4-neon` | `orchestrator` (`gemini-pro-orchestrator-neon`), `spec-engineer`, `task-planner`, `code-reviewer`, `debugger`, `performance-auditor`, `builder` (`>=4` files) | **$3.00 / $15.00 / $0.15** *(95% off)* | `low`, `medium`, `high`, `xhigh` | Element #10: Coding Agent Index #1 (`58.64`), Intelligence `61`, `~105 tok/s` (2x Carbon speed), ~32% lower cost/task than Carbon; handles CB Stage 2 (`retry == 2`). |
| **Tier 3: Token-Saving High-Efficiency Workhorse** | `gemini-4-helium` | `builder` (`<=3` files), `test-engineer`, `scout`, `ui-builder` | **$1.50 / $7.50 / $0.075** *(95% off)* | `low`, `medium`, `high`, `xhigh` | Token-saving high-efficiency workhorse (`>40%` fewer output tokens at `$1.50 / $7.50 / $0.075`); legacy `gemini-4-hydrogen` is aliased to `gemini-4-helium`. |
| **Tier 4: Micro / Bulk AGY Fallback** | `gemini-4-helium` (low effort) | `code-simplifier`, `doc-generator`, `observability`, `scout`, `cost_saving` fallback | **$1.50 / $7.50 / $0.075** *(95% off)* | `low`, `medium`, `high`, `xhigh` | Cheapest AGY API tier when OpenCode Go CLI is unavailable or share is saturated (token-saving `>40%` fewer output tokens); bulk/micro work prefers Channel C OpenCode Go. |

*(Note: `gemini-4-argon` is retired and aliased to `gemini-4-neon` for legacy DB compatibility only, and legacy `gemini-4-hydrogen` is aliased to `gemini-4-helium`. The deprecated legacy micro-tier models are fully removed from the registry, aliases, docs, and dashboard.)*

#### OpenCode Go CLI Channel (`OPENCODE_MODELS`, 18 Curated Models Across 4 Strength Tiers + Dynamic Discovery)

Curated OpenCode Go models invoked via local `opencode run -m provider/model#variant --format json --thinking --auto` (models with no effort variants such as `opencode-go/mimo-v2.6-pro` omit `#variant`). `OPENCODE_MODELS` has **18** entries across the established tier tags; `MODEL_REGISTRY` remains **3** AGY models.

| Tier (Tag) | Canonical ID | Pricing (In / Out / Cache per 1M) | Go Allowance (`go`/`go-plus`/`go-teams`) | Efforts (Default) | Profile Roles |
| --- | --- | --- | --- | --- | --- |
| **1 Frontier** (`opencode_frontier`) | `opencode-go/glm-5.4` | **$1.40 / $4.40 / $0.26** | `200 / 400 / 205` | `low, high, max` (`high`) | Strong non-security personas & architecture/review primary |
| Tier 1 | `opencode-go/glm-5.3` | **$1.40 / $4.40 / $0.26** | `200 / 400 / 205` | `low, high, max` (`high`) | Frontier peer, quality-first synthesis |
| Tier 1 | `opencode-go/kimi-k3.1-pro` | **$2.00 / $10.00 / $0.20** | `60 / 120 / 65` | `low, high, max` (`max`) | Very hard non-security `critical` reasoning (1M context/output) |
| Tier 1 | `opencode-go/qwen4-max` | **$1.50 / $4.50 / $0.075** | `100 / 200 / 105` | `low, high, xhigh` (`high`) | Frontier architecture & synthesis peer |
| Tier 1 | `opencode-go/qwen3.8-max` | **$2.00 / $6.00 / $0.25** | `60 / 120 / 65` | `low, medium, xhigh` (`medium`) | Frontier max-class peer (`xhigh` capable) |
| Tier 1 | `opencode-go/grok-4.7` | **$2.00 / $6.00 / $0.50** | `60 / 120 / 65` | `low, medium, high, xhigh` (`high`) | 500k context frontier peer |
| **2 Reasoning** (`opencode_reasoning`) | `opencode-go/deepseek-v4-pro` | **$0.66 / $1.98 / $0.022** | `15 / 60 / 20` | `high, max` (`high`) | Hard debugging / performance RCA (UTC `2x` peak Mon–Fri 01–04 & 06–10) |
| Tier 2 | `opencode-go/minimax-m4` | **$0.80 / $3.10 / $0.05** | `60 / 120 / 65` | `low, medium, high, xhigh, max` (`high`) | Deep reasoning peer (1x — preferred during DeepSeek peak) |
| Tier 2 | `opencode-go/mimo-v2.6-pro` | **$0.435 / $0.87 / $0.003625** | `60 / 120 / 65` | `[]` (`None`) | Deep reasoning; no effort variant suffix |
| **3 SWE** (`opencode_swe`) | `opencode-go/deepseek-v4.1-flash` | **$0.15 / $0.60 / $0.003** | `100 / 200 / 105` | `low, high, max` (`high`) | Builder workhorse (UTC `2x` peak Mon–Fri 01–04 & 06–10) |
| Tier 3 | `opencode-go/deepseek-v4.1-flash-fast` | **$0.30 / $1.20 / $0.006** | `80 / 160 / 85` | `low, high, max` (`high`) | Faster DeepSeek SWE peer (UTC `2x` peak) |
| Tier 3 | `opencode-go/gpt-5.6-luna` | **$0.20 / $1.20 / $0.02** | `100 / 200 / 105` | `none, low, medium, high, xhigh, max` (`high`) | Preferred SWE peer during DeepSeek peak |
| Tier 3 | `opencode-go/minimax-m3.1-flash` | **$0.15 / $0.60 / $0.015** | `100 / 200 / 105` | `low, medium, high, xhigh, max` (`high`) | High-velocity builder (524k output ceiling) |
| Tier 3 | `opencode-go/qwen3.8-flash` | **$0.15 / $0.47 / $0.016** | `100 / 200 / 105` | `low, medium, xhigh` (`medium`) | Fast SWE builder peer |
| **4 Efficient/Bulk** (`opencode_efficient` / `opencode_bulk`) | `opencode-go/gpt-6-luna` | **$0.10 / $0.50 / $0.01** | `100 / 200 / 105` | `none, low, medium, high, xhigh, max` (`low`) | Efficient docs/micro/test peer |
| Tier 4 | `opencode-go/claude-haiku-5-5` | **$0.10 / $0.50 / $0.01** | `100 / 200 / 105` | `low, medium, high, xhigh, max` (`low`) | Efficient micro-task peer |
| Tier 4 | `opencode-go/glm-5.3-flash` | **$0.15 / $0.50 / $0.03** | `60 / 180 / 65` | `low, high, max` (`low`) | Docs, simplification, observability |
| Tier 4 (`opencode_bulk`) | `opencode-go/hy4-flash` | **$0.07 / $0.281 / $0.003** | `100 / 200 / 105` | `none, high` (`high`) | Bulk test/scout & cost/speed-first builders |

- **Dynamic Auto-Discovery (`models.py`)**:
  - `discover_opencode_models(force_refresh=False, binary_path=None, models_json_path=None)` runs `opencode models` (`timeout=5s`, skipped when binary absent or `ORCHESTRATOR_OPENCODE_DISCOVERY=0`), cached in a thread-safe `RLock` for `ORCHESTRATOR_OPENCODE_DISCOVERY_TTL=60` seconds (keyed by resolved binary/cache path).
  - Non-curated `<provider>/<model>` IDs are enriched from `~/.cache/opencode/models.json` (`cost`, `limit`, `reasoning_options`, name/description), assigned `execution_mode="opencode_cli"`, `discovered=True`, an inferred tier from input rate, and zero default rates for `*-free` / unpriced local models (e.g. `ollama/*`). Curated definitions take precedence on overlap.
  - `get_opencode_models(include_discovered=False)` defaults to curated 18 for stable status counts; `include_discovered=True` merges curated + discovered for execution/routing validation. Collision-safe `normalize_model_name()` checks exact curated canonical/alias first (so bare `gemini-4-argon` -> `gemini-4-neon`), then exact `<provider>/<model>` match in discovered models (preserving `opencode-go/gemini-4-argon`), then curated longest-substring match, then `gemini-4-neon`.
- **Smart Model Recommender (`recommend_model`)**:
  - Evaluates persona, complexity (`low`, `medium`, `high`, `critical`), `file_count`, security impact, retry count, `budget_mode` (`balanced`, `speed_first`, `latency_sensitive`, `quality_first`, `cost_saving`, `cost_first`, `hybrid_desktop`, `offload_heavy_to_desktop`, `api_only`, `opencode_first`, `opencode_only`, `offload_heavy_to_opencode`, `hybrid_opencode`), `desktop_available`, `read_only`, `prefer_desktop`, `opencode_available`, `prefer_opencode`, `opencode_queue_busy`, `opencode_monthly_spend`, `opencode_plan`, `opencode_quota_threshold`, `at_utc`, `opencode_discovered_models`, `current_opencode_share`, `opencode_target_share`, and `opencode_model`.
  - **Rule 1 (Strict Security Guardrail — Carbon Lock)**: Any task with `has_security_impact=True`, `complexity == "critical"` security scope, `security-auditor`, `debugger(critical)`, or cryptographic/auth/OWASP/CVE/RBAC/JWT/migration/vulnerability keywords strictly forces `gemini-4-carbon` (`effort: high`, `fallback_model: "gemini-4-neon"`). Rule 1 work NEVER routes to OpenCode or Desktop, regardless of `prefer_opencode`/`opencode_first`/`opencode_only`/failover.
  - **Rule 2 (3-Stage Circuit Breaker)**: `retry_count == 1` uses `gemini-4-helium` (`xhigh`), `retry_count == 2` escalates to **`gemini-4-neon`** (`high`/`xhigh`), and `retry_count >= 3` trips hard to **`gemini-4-carbon`** (`high`). Retries stay exclusively on AGY API.
  - **Rule 1.5 (Desktop Offload & Conditional 60% Peer Gate)**: Evaluated after Rule 1 (Security Guardrail) & Rule 2 (Circuit Breaker). Under `hybrid_desktop` / `offload_heavy_to_desktop` or `allocate-dag` (`ORCHESTRATOR_DESKTOP_SHARE=0.60`), when `desktop-doctor` / `GET /api/desktop/status` reports `ready == true` (macOS or Windows), `gemini-desktop-app` acts as a first-class peer model (`mode="task"`, `background=True`, `allow_edits=True/False`, `0` focus switches, `$0.00` AGY API spend) for sequential heavy stages (`spec-engineer`, `task-planner`, `code-reviewer`, `debugger`, `performance-auditor`, `doc-generator`) plus at most 1 heavy builder per `parallel_group`. When `ready == false` or `--no-desktop` / `--api-only` is passed, routing automatically falls back to the pure API/OpenCode fleet.
  - **Rule 1.6 (OpenCode Go CLI Hybrid 45% Channel, Quota/Peak Rotation & 1-Shot Failover)**: Evaluated alongside Rule 1.5 after Rule 1/2. When OpenCode CLI readiness is detected (`ORCHESTRATOR_AUTO_OPENCODE_ROUTING=1` default) or `opencode_available=true`, eligible non-security `retry_count == 0` tasks route to curated/dynamically discovered `opencode-go/*` (or other provider) models with target API-fleet share `ORCHESTRATOR_OPENCODE_SHARE=0.45`, spilling over to AGY API on `queue_busy`, `target_share_reached`, `profile_balanced_agy`, or `allowance_exhausted`. Strong personas (`spec-engineer`, `task-planner`, `code-reviewer`, `debugger`, `performance-auditor`) are eligible for Tier-1/Tier-2 when non-security: `spec-engineer`/`task-planner`/`code-reviewer` chain `glm-5.4 -> glm-5.3 -> qwen4-max -> kimi-k3.1-pro -> qwen3.8-max -> grok-4.7`; `debugger`/`performance-auditor` chain `deepseek-v4-pro -> minimax-m4 -> mimo-v2.6-pro -> glm-5.4 -> glm-5.3`; non-security `critical` prefers `kimi-k3.1-pro` (`max`); builders chain `deepseek-v4.1-flash -> gpt-5.6-luna -> minimax-m3.1-flash -> qwen3.8-flash -> deepseek-v4.1-flash-fast -> glm-5.4`; cost/speed builders and test/scout/docs use Tier-4 (`hy4-flash`, `gpt-6-luna`, `claude-haiku-5-5`, `glm-5.3-flash`). **Quota/Peak Auto-Rotation** compares monthly UTC spend per model in SQLite `opencode_jobs` against `ORCHESTRATOR_OPENCODE_PLAN` (`go`/`go-plus`/`go-teams`), rotating at `>= ORCHESTRATOR_OPENCODE_QUOTA_THRESHOLD` (default `0.90`) or away from DeepSeek models during the UTC Mon–Fri `01:00–04:00` / `06:00–10:00` `2x` peak window, recording `rotated_from`, `rotation_reason`, `candidate_chain`, and `monthly_utilization`. **1-Shot Failover** (`ORCHESTRATOR_OPENCODE_FAILOVER=1`) uses `router.get_failover_candidates()` and `opencode_worker.classify_opencode_failure()` to retry once on transient `timed_out` / HTTP 429 / 5xx / network errors (`attempt_count=2`, `failover_from_model`, `failover_reason`), never on `rejected_secrets`, `cancelled`, or auth/permission errors.

### 2.3 Cross-Platform Gemini Desktop App Worker Bridge (`desktop_worker.py`)
- **Silent Background Execution (`background=True` Default & `--allow-foreground` Opt-in)**:
  * **`background=True` (`--background`, Default)**: Runs with zero window focus theft (`0%` interruption while the user continues working in other apps) and zero clipboard mutation on macOS and Windows.
  * **`--allow-foreground` (Opt-in Only)**: Disabled by default; required only once when registering a brand-new unbookmarked workspace folder via the macOS `NSOpenPanel` (`Add new folder…`) sheet.
- **Interaction Modes (`--mode task` Default vs. `--mode chat`) & Direct Workspace Binding (`--workspace`)**:
  * **`Task` Mode (`--mode task`, Default)**: Selects `Task` mode in `Gemini.app` and binds `--workspace <path>` (auto-defaults to `os.getcwd()`) directly via `Folders` (`ConnectedFolderNSMenu`). Because `Gemini.app` reads the mounted workspace directly from disk, AGY agents do not need to copy huge source files into prompts — concise prompts referencing relative paths suffice.
  * **`Chat` Mode (`--mode chat`)**: Uses standard standalone chat without attaching a local workspace folder, suited for self-contained prompts or conceptual reviews.
  * **Execution Scope Contract (`allow_edits=True/False`)**: Analytical stages run with `allow_edits=False` (strictly read-only inspection, zero workspace mutations, avoiding interactive confirmation dialogs) and emit structured findings inside the Sentinel envelope to `docs/reports/desktop_worker/{job_id}.md`. At most 1 heavy builder slice per `parallel_group` may run with `allow_edits=True` on a strictly disjoint file slice when `ready == true`.
- **Stdlib-Only OS Drivers (`BaseDesktopDriver`)**:
  * `MacOSGeminiDriver` (`macos_ax`, `darwin`): Discovers `com.google.GeminiMacOS` / `com.google.gemini` via `plistlib`, `mdfind`, and canonical `/Applications/Gemini.app` or PWA paths; verifies screen lock (`CGSSessionScreenIsLocked`) and `AXIsProcessTrustedWithOptions(null)`; ensures a usable `OmnichatWindow` with **0 focus switches** (via `AXMenuBar -> File -> Open App` + `AXHidden=True` when closed or in `MinichatWindow`); selects `Task` (default) or `Chat` mode and mounts `--workspace` via daemon-thread `AXPress` on `Folders` (`ConnectedFolderNSMenu`, zero `CGEvent` cursor movement); injects prompts via direct `AXValue` write + `AXPress` submit (zero synthetic keystrokes, zero clipboard touch); passively monitors `AXHidden` `OmnichatWindow` + `~/Library/Caches/com.google.GeminiMacOS/Logs/diagnostic*.log` (`removeStreamingConversation()` / `agentModeTask: ended` + Task-mode quiet debounce, `0` focus jumps across intermediate turns); and extracts verbatim responses from `AXStaticText.AXDescription` / `AXButton.AXDescription`.
  * `WindowsGeminiDriver` (`windows_uia`, `win32`): Discovers `%LOCALAPPDATA%\Programs\Gemini\Gemini.exe`, Start Menu `.lnk` / `Get-StartApps`, or Edge/Chrome PWA; executes static PowerShell (`-NoProfile -NonInteractive -Sta -WindowStyle Minimized -ExecutionPolicy Bypass -Command -`) using pure `.NET System.Windows.Automation` (`ValuePattern` + `InvokePattern` + `TextPattern`) with **`0` `SetForegroundWindow`, `0` `SendKeys`, and `0` `Clipboard`** via a private `0600` temp file (`AGY_DESKTOP_PROMPT_FILE`).
  * `LinuxGeminiDriver` (`linux_pwa`, `linux`): Detects `$DISPLAY`/`$WAYLAND_DISPLAY`, Chromium/Chrome/Edge `--app=https://gemini.google.com`, `wl-copy`/`xclip`/`xsel`, and `xdotool`/`wtype`; fails gracefully on headless hosts with `--driver mock` remediation.
  * `MockGeminiDriver` (`mock`): Zero-GUI deterministic simulator for CI/tests (`MOCK_DELAY_MS`, `[MOCK_TIMEOUT]`, `[MOCK_ERROR]`, `[MOCK_PARTIAL]`, `[MOCK_CHROME]`).
- **Security & Correctness Invariants**:
  * **Zero `shell=True` & Zero Prompt Interpolation**: All OS scripts are static and receive dynamic data strictly via `stdin`, `argv`, or `0600` env-referenced temp files.
  * **Pre-Flight `SecretRedactor`**: Scrubs 8 credential categories (Google/LLM/GitHub/AWS keys, JWT, PEM private keys, DB DSNs, Bearer/KV credentials) before injection or SQLite preview storage; `strict_secrets=True` aborts (`rejected_secrets`).
  * **Zero-Clipboard Silent Mode & Clipboard Save/Restore Invariant**: Default `background=True` execution on macOS (`AXValue` + `AXStaticText.AXDescription`) and Windows (`ValuePattern` + `TextPattern`) never touches the OS clipboard; fallback paths (`Cmd+V` / `Cmd+Shift+C` / `linux_pwa`) restore prior clipboard contents inside `try...finally` immediately (`<= 300ms`).
  * **Split-Literal Sentinel Protocol**: `SentinelEnvelope.build_prompt()` splits `"<<<AGY_DESKTOP_DONE:"` + `f"{job_id}>>>"` so echoed user prompts never trigger premature completion; completion requires busy-control absence, sentinel boundaries after `--- TASK CONTEXT ---`, and `>= 500ms` stability debounce.
  * **Single-Window Mutex & Path Traversal Guard**: Serializes GUI access via `threading.Lock` + `fcntl.flock`/`msvcrt.locking` + FIFO queue, and restricts `output_path` strictly inside `<workspace_root>/docs/reports`.
- **REST Endpoints, CLI & Quota Saved Accounting**:
  * Endpoints: `GET /api/desktop/status`, `POST /api/desktop/dispatch` (accepts `mode: "task" | "chat"`, `workspace: "."`, `background: true`, `allow_foreground: false`, `allow_edits: false`), `GET /api/desktop/jobs`, `GET /api/desktop/jobs/{job_id}`, `POST /api/desktop/cancel`, `POST /api/desktop/jobs/{job_id}/cancel`, `POST /api/router/allocate-dag`, plus SSE `desktop_job_*` events.
  * CLI (`client.py`): `desktop-doctor` (`desktop-status`), `allocate-dag --target-desktop-share 0.60 --apply` (`--no-desktop` / `--api-only`), `desktop-ask --mode task --workspace . --background` (`desktop-dispatch`, plus opt-in `--allow-foreground` for first-time `NSOpenPanel` folder registration), `desktop-jobs`, `desktop-cancel`.
  * Accounting: `compute_desktop_quota_saved()` estimates `ceil(chars / 4)` tokens against `gemini-4-carbon` baseline rates (`$2.00` in / `$10.00` out per 1M) as **AGY Quota Saved** (`usd` & `vnd`), while actual AGY API cost remains `$0.00`.

### 2.4 Conditional 60% `gemini-desktop-app` Peer Allocation Policy (`allocate-dag`)
1. **Pre-Flight Detection Gate (`desktop-doctor` / `GET /api/desktop/status`)**:
   - **When `ready == true` (macOS or Windows)**: `gemini-desktop-app` operates as a **first-class peer model** (`mode="task"`, `background=True`, `allow_edits=True/False`, `0` focus switches, `$0.00` AGY API token spend) prioritized for **~60% of total SWE workload** (`ORCHESTRATOR_DESKTOP_SHARE=0.60`):
     - **Sequential Heavy Stages**: `spec-engineer`, `task-planner`, `code-reviewer`, `debugger`, `performance-auditor`, and `doc-generator`.
     - **Single-Window FIFO Lock Protection**: Allocates **at most 1 heavy builder per `parallel_group`** to `gemini-desktop-app`, ensuring `Gemini.app`'s single-window FIFO lock NEVER blocks concurrent Fan-Out.
     - **Concurrent ~40% AGY API Fleet**: `gemini-4-helium` (`>40%` fewer output tokens) executes sibling parallel builders, `test-engineer`, and `scout`; `gemini-4-neon` handles spillover when the Desktop queue is busy; and `gemini-4-carbon` (`high`) remains strictly locked on **Rule 1 Security Audits**.
   - **When `ready == false` (missing app or locked screen)** — or `--no-desktop` / `--api-only` is passed: Automatically and seamlessly falls back **100% to the pure API/OpenCode fleet (`Gemini 4 Neon` + `Gemini 4 Helium` + `Gemini 4 Carbon` + OpenCode Go CLI)** with zero manual intervention.
2. **CLI & REST Interface**:
   - CLI: `ORCHESTRATOR_DESKTOP_SHARE=0.60 python3 packages/orchestrator/client.py allocate-dag --target-desktop-share 0.60 --apply` (override with `--no-desktop` or `--api-only`).
   - REST: `POST /api/router/allocate-dag` (`{"target_desktop_share": 0.60, "apply": true, "no_desktop": false}`).

### 2.5 OpenCode Go CLI Worker Channel (`opencode_worker.py`)
- **Subprocess Contract**: Runs local `opencode run -m provider/model#variant --format json --thinking --auto` with prompt supplied on stdin, JSONL output parsed into `step_start`/`reasoning`/`text`/`step_finish` events, and raw/redacted transcripts written to `docs/reports/opencode_worker/{job_id}.md`. No-variant models (`supported_reasoning_efforts == []`, e.g. `opencode-go/mimo-v2.6-pro`) omit `#variant` entirely.
- **Parallel Worker Pool (`max_concurrency = 4`)**: `OpenCodeWorkerManager.__init__(max_concurrency=None)` resolves `ORCHESTRATOR_OPENCODE_MAX_CONCURRENCY` (default `4`, clamped `1..8`). A `threading.BoundedSemaphore(self.max_concurrency)` gates concurrent `subprocess.Popen` slots while a short `threading.Lock` protects `self._active_jobs: dict[job_id -> {model, started_at, task_id}]`; each job has its own cancel `threading.Event`/process handle so cancellation terminates only that job. `get_status()` reports `max_concurrency`, `active_count`, `available_slots`, `active_job_ids`, `lock_busy`/`pool_busy` (`active_count >= max_concurrency`), `supported_models` (curated 18), `discovered_models`/`discovered_models_count`, `allowance`, and `allowance_totals`. `StateStore._start_opencode_worker()` launches `opencode-worker-0 .. opencode-worker-{N-1}` named daemon threads consuming `self._opencode_queue` concurrently; `_resolve_router_opencode_context()` flags busy only when `active_count >= max_concurrency` or `queue_depth >= max_concurrency`.
- **Model Catalog & Effort Variants**: Supports all **18 curated `opencode-go/*` models across 4 strength tiers** plus dynamically discovered models via `opencode models`; per-model effort validation (`supported_reasoning_efforts`, e.g. `none` allowed for `hy4-flash`/`gpt-5.6-luna`/`gpt-6-luna`, `[]` for `mimo-v2.6-pro`) and model-dependent defaults.
- **Pricing, Allowance, Quota/Peak Rotation & 1-Shot Failover**: `compute_cost()` applies per-model rates and peak multipliers (DeepSeek V4 Pro/V4.1 Flash/Flash-Fast ×2 during UTC 01:00–04:00 and 06:00–10:00 Mon–Fri); `get_opencode_allowance_summary()` and `get_opencode_allowance_totals(plan)` expose `go`/`go-plus`/`go-teams` monthly allowances and default target share. `classify_opencode_failure()` distinguishes transient failures (`timed_out`, 429/rate limit/quota, 5xx/overloaded/unavailable, network reset/refused/broken pipe) from non-transient (`completed`, `cancelled`, `rejected_secrets`, missing binary/workspace, invalid args/traversal, auth/permission errors). On transient Attempt 1 failure with `failover_enabled` and `fallback_models` populated from `router.get_failover_candidates()`, `execute_job()` waits a cancel-polled `0.25s` jitter, adapts effort to the peer's supported efforts, runs Attempt 2 once, and records `attempt_count=2`, `failover_from_model`, `failover_reason` plus Attempt 2 model/tokens/cost/artifact.
- **SQLite Telemetry & Linked Task Sync**: `opencode_jobs` stores `attempt_count`, `failover_from_model`, `failover_reason`, and `synced_to_task` (indexed by `idx_opencode_jobs_model_created`). `get_opencode_monthly_spend()` aggregates UTC month-to-date spend per model (excluding `cancelled`/`rejected_secrets`) into `quota_status`. Linked `tasks` rows (only when `task_id` already exists in `tasks`) sync `running -> completed/failed/timed_out/cancelled` transitions, tokens/cost once, artifact pointer `[opencode:{job_id} -> {artifact_path}]`, `synced_to_task=1`, and broadcast `task_update`; unlinked jobs keep `synced_to_task=0`. Fleet metrics and `compute_model_analytics()` fold all `tasks` plus only un-synced `opencode_jobs` to prevent double counting, and `active_models` includes `job_count > 0` so top models never resolve to `"None"`.
- **Security & Isolation**: Pre-flight secret redaction (`redact_secrets`, 8 credential categories; `strict_secrets=True` rejects with `rejected_secrets` and never fails over), optional workspace binding, artifact path constrained under `docs/reports/`, argv-list subprocess invocation (never `shell=True`), timeout (1–3600s, default `ORCHESTRATOR_OPENCODE_TIMEOUT=600`), and per-job cancellation.
- **REST & CLI**: REST `GET /api/opencode/status`, `GET /api/opencode/jobs`, `GET /api/opencode/jobs/{id}`, `POST /api/opencode/dispatch`, `POST /api/opencode/cancel`, `POST /api/opencode/jobs/{id}/cancel`; CLI `preflight`, `opencode-status` (`opencode-doctor`), `opencode-dispatch` (`opencode-ask`, supports `--task <ID> --agent <ROLE> --sync` / `--async`, optional `--reasoning-effort`), `opencode-jobs`, `opencode-cancel`; SSE events `opencode_job_queued/started/completed/failed/cancelled` with failover fields.
- **Dashboard**: Amber OpenCode Go status pill, control-center modal (active `active_count / max_concurrency` slots, active plan, allowance/share banner, top model spend vs allowance bars, failover badge, dispatch form, live parallel jobs/artifacts), analytics cards and spend distribution for all **18 curated + dynamically discovered** OpenCode models, footer `Parallel Worker Pool (max 4 concurrent) · Quota Auto-Rotation · 1-Shot Failover`, and router sandbox controls (`opencode_available`, `prefer_opencode`, `opencode_queue_busy`, `opencode_target_share`, `opencode_model`).
- **Execution Modes (`client.py preflight`)**: `TRIPLE_CHANNEL` (Desktop + OpenCode + AGY), `HYBRID_60_DESKTOP` (Desktop + AGY), `HYBRID_OPENCODE` (OpenCode ~45% + AGY ~55%), `API_ONLY_100` (AGY only). `budget_mode == "api_only"` forces `API_ONLY_100`. Offline local CLI probe enables `HYBRID_OPENCODE`/`TRIPLE_CHANNEL` even when `:8484` is unreachable.

---

## 3. "Fast Hands, Deep Brain" Multi-Agent Topologies

### 3.1 Topology Pattern A: Scout-Then-Architect (Token Minimization)
1. **Helium Scouts**: Token-efficient reconnaissance workers run ripgrep and AST checks with `>40%` fewer output tokens.
2. **Compact Pointers**: Return only URI references (`file:///...#L10-L40`) and summary structures.
3. **Neon Synthesis**: The architect (`gemini-4-neon`, `~105 tok/s`) ingests < 4,000 prompt tokens (80% reduction), drafting architecture with zero context bloat at 2x Carbon speed.

### 3.2 Topology Pattern B: Fan-Out Helium Builders + Neon Brain + Carbon Security Gate
1. **Parallel Execution**: Bounded disjoint builders (`<= 3` files) execute simultaneously on `gemini-4-helium` with `>40%` fewer output tokens, while multi-file refactors (`>= 4` files) run on `gemini-4-neon`.
2. **Token-Efficient Testing**: Test suites run on `gemini-4-helium`.
3. **Dual Quality Gate**: Code is inspected across 5 quality axes by `gemini-4-neon` (`high`), followed by OWASP security fuzzing by `gemini-4-carbon` (`high`).

### 3.3 Topology Pattern C: 3-Stage Fast-Retry & Escalation Circuit Breaker
- **Attempt 0 (`retry_count: 0`)**: Task runs on `gemini-4-helium` (`medium` or `high` effort).
- **Stage 1 (`retry_count: 1`)**: 1 fast self-healing turn on `gemini-4-helium` (`xhigh` effort).
- **Stage 2 (`retry_count: 2`)**: Escalates to **Gemini 4 Neon** (`high`, or `xhigh` if `complexity == "high"`).
- **Stage 3 (`retry_count >= 3`) or Security Impact**: Trips circuit breaker hard to **Gemini 4 Carbon** (`reasoning_effort: high`) for final frontier root-cause diagnosis.

### 3.4 Context Cache Economics
- `gemini-4-helium` (`$0.075 / 1M`) and `gemini-4-neon` (`$0.15 / 1M`) both deliver a **95% cache read discount** off input token rates.
- Repeated builder and reviewer turns referencing long architecture specifications save massive operational cost (~32% lower cost/task on Neon vs Carbon).

---

## 4. Condition-Based DAG Ready-Queue Evaluator
- Evaluates task prerequisite relationships via `depends_on`.
- Endpoint `GET /api/dag/ready` identifies all `pending` tasks whose prerequisite tasks are all `completed`.
- Automatically sets `can_fan_out = True` when two or more tasks are ready to run concurrently, identifying the target `fan_out_group`.
- Ensures the **Decoupled File Scope Invariant**: parallel builder workers must only edit non-overlapping file sets.

---

## 5. Per-Model Financial Analytics & Token Telemetry
- Measures:
  * Prompt Tokens (`input_tokens`)
  * Completion Tokens (`output_tokens`)
  * Antigravity Cache Read Tokens (`cache_tokens`)
  * Total Token Footprint
  * Cache Hit Rate Percentage (`cache_tokens / (input_tokens + cache_tokens) * 100`)
- Financial Calculation:
  * Converts token usage to actual USD cost based on `MODEL_REGISTRY` rates.
  * Calculates cache savings: `baseline_cost_without_cache - actual_cost`.
  * Multiplies by the fixed exchange rate `USD_TO_VND_RATE = 25400.0` for local currency reporting.
- Endpoint `GET /api/analytics/models` provides per-model breakdowns across all 5 tiers.

---

## 6. Mission Audit Exporter
- Endpoint `GET /api/audit/export?format=markdown|json` and CLI `client.py export`.
- Compiles the full execution transcript:
  1. 5-Tier Per-Model Consumption & Financial Ledger table.
  2. Complete Task Execution Matrix with status, reasoning efforts (`xhigh`), progress, and file scopes.
  3. Verification and compliance signatures.

---

## 7. Reliability & Zero-Dependency Guarantees
- Strictly uses standard library Python 3.10+: `sqlite3`, `http.server`, `urllib`, `json`, `argparse`, `threading`, `time`.
- No external Python package managers or pip installations required (`requirements.txt` is empty/stdlib-only).
- Web Dashboard is rendered as a standalone vanilla HTML/JS single-page application with embedded SVG graphs, Tailwind CSS, **Neon Violet (`#a855f7`) badges for Neon (`gemini-pro-orchestrator-neon`)**, electric cyan badges for Helium, and emerald badges for Carbon.
