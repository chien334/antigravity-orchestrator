---
name: opencode-worker
description: OpenCode Go CLI Worker Skill for Channel C parallel hybrid execution. Documents the 4-worker concurrent pool (ORCHESTRATOR_OPENCODE_MAX_CONCURRENCY=4, disjoint file scopes), 18 curated opencode-go/* models across 4 strength tiers + dynamic auto-discovery via `opencode models`, local $0.00 build priority (ORCHESTRATOR_OPENCODE_LOCAL_BUILD_MODEL, default lan/qwen4-coding), quota-aware auto-rotation (ORCHESTRATOR_OPENCODE_PLAN go/go-plus/go-teams, 90% threshold, DeepSeek UTC 2x peak avoidance), 1-shot transient failover, secret redaction, artifact safety (`docs/reports/opencode_worker/`), and Rule 1 Carbon Security Lock.
---

# OpenCode Go CLI Worker Skill (Channel C)

## 1. Overview & Architecture

The **OpenCode Worker** (`packages/orchestrator/opencode_worker.py`, `OpenCodeWorkerManager`) runs local `opencode run` subprocesses as **Channel C** of the Triple-Channel Orchestrator (`TRIPLE_CHANNEL`). It executes eligible non-security, `retry_count == 0` SWE work **in parallel** with:

- **Channel A** — `gemini-desktop-app` via `desktop-ask` (`run_command`, `WaitMsBeforeAsync=500`, max 1 desktop task per `parallel_group`).
- **Channel B** — AGY subagents via `invoke_subagent` (`gemini-4-neon`, `gemini-4-helium`, and Rule-1-locked `gemini-4-carbon`).
- **Channel C** — OpenCode Go CLI via `client.py opencode-dispatch` (default share `ORCHESTRATOR_OPENCODE_SHARE=0.45` of the API fleet, i.e., a **Hybrid ~45% OpenCode / ~55% AGY Subagents** split of non-security API work).

Key architectural invariants:
- **Parallel 4-Worker Pool**: `max_concurrency=4` via `ORCHESTRATOR_OPENCODE_MAX_CONCURRENCY=4` (clamped `1..8`) guarded by a `threading.BoundedSemaphore` plus a short `_state_lock` over `_active_jobs`; both `OpenCodeWorkerManager` and `StateStore` launch up to 4 concurrent `opencode run` subprocesses (`opencode-worker-0 .. opencode-worker-{N-1}`), removing single-thread FIFO serialization.
- **Disjoint File Ownership**: Sibling parallel OpenCode jobs in a `parallel_group` MUST target strictly disjoint file scopes (overlapping files require `depends_on` ordering in `workflow-plan`). `allocate_dag_models` marks OpenCode tasks `concurrency_safe = True` (`SAFE (pool 4)`).
- **Per-Job Isolation**: Each job has its own cancel `threading.Event` and subprocess handle; cancelling one running job terminates only that job without disturbing sibling concurrent workers.
- **Zero External Dependencies**: Python 3.10+ stdlib only; subprocesses are invoked as argv lists (never `shell=True`).

### Execution Modes (from `client.py preflight`)

| `desktop_ready` | `opencode_ready` | `execution_mode` | Summary |
|---|---|---|---|
| `True` | `True` | `TRIPLE_CHANNEL` | Desktop 60% + OpenCode 45% + AGY Subagents |
| `True` | `False` | `HYBRID_60_DESKTOP` | Gemini Desktop App Ready — Target 60% Desktop / 40% AGY |
| `False` | `True` | `HYBRID_OPENCODE` | OpenCode CLI ~45% + AGY Subagents ~55% Parallel |
| `False` | `False` | `API_ONLY_100` | Desktop App & OpenCode Unavailable — 100% AGY Subagents |

`budget_mode == "api_only"` forces `API_ONLY_100` (disables OpenCode and Desktop). `preflight --no-opencode` disables Channel C.

---

## 2. Configuration & Environment Variables

| Environment Variable | Type | Default | Valid Range / Values | Purpose |
|---|---|---|---|---|
| `ORCHESTRATOR_OPENCODE_SHARE` | `float` | `0.45` | `0.0 .. 1.0` (clamped) | Target OpenCode share across API-fleet tasks. |
| `ORCHESTRATOR_OPENCODE_MAX_CONCURRENCY` | `int` | `4` | `1 .. 8` (clamped) | Parallel `opencode run` worker pool size. |
| `ORCHESTRATOR_OPENCODE_PLAN` | `str` | `"go"` | `"go"`, `"go-plus"`, `"go-teams"` | Active OpenCode Go subscription tier for per-model monthly USD allowance. |
| `ORCHESTRATOR_OPENCODE_QUOTA_THRESHOLD` | `float` | `0.90` | `0.50 .. 1.0` (clamped) | Monthly utilization ratio at which the router rotates to the next healthy peer in tier. |
| `ORCHESTRATOR_OPENCODE_FAILOVER` | `bool` (`"1"`/`"0"`) | `"1"` | truthy/falsy | Enables automatic 1-shot failover to a tier peer on transient OpenCode runtime failures. |
| `ORCHESTRATOR_OPENCODE_TIMEOUT` | `int` | `600` | `1 .. 3600` (sec) | Default per-job subprocess timeout. |
| `ORCHESTRATOR_OPENCODE_DISCOVERY_TTL` | `int` | `60` | `>= 0` (sec) | TTL cache lifetime for `opencode models` dynamic discovery (`0` forces fresh check). |
| `ORCHESTRATOR_OPENCODE_DISCOVERY` | `bool` (`"1"`/`"0"`) | `"1"` | truthy/falsy | Allows disabling CLI subprocess discovery in isolated hermetic unit tests. |
| `ORCHESTRATOR_OPENCODE_LOCAL_BUILD_MODEL` | `str` | `"lan/qwen4-coding"` | model id, or `""` to disable | Local LAN `$0.00` build/implement priority model; only prioritized when discovered via `opencode models`. |
| `ORCHESTRATOR_AUTO_OPENCODE_ROUTING` | `bool` (`"1"`/`"0"`) | `"1"` | truthy/falsy | Controls server auto-detection in `_resolve_router_opencode_context`. |
| `ORCHESTRATOR_OPENCODE_BIN` | `str` | unset | path or bin name | Explicit path to `opencode` binary (verified `/home/andrew/.opencode/bin/opencode`, `v2.6.4`). |

---

## 3. 18-Model Curated Matrix (4 Strength Tiers) & Dynamic Auto-Discovery

`OPENCODE_MODELS` contains **18 curated `opencode-go/*` models** across 4 logical strength tiers (using the 5 established tier tags `opencode_frontier`, `opencode_reasoning`, `opencode_swe`, `opencode_efficient`, `opencode_bulk`). Bare `MODEL_REGISTRY` remains **3** AGY models (`gemini-4-carbon`, `gemini-4-neon`, `gemini-4-helium`; `gemini-4-argon` still aliases to `gemini-4-neon`, and legacy `gemini-4-hydrogen` is aliased to `gemini-4-helium`).

### Tier 1 — Frontier Architecture, Spec, Planning & Review (`opencode_frontier`)
| Canonical ID | Rates ($ in/out/cache per 1M) | Context / Max Out | Efforts | Default Effort | Monthly Allowance (`go` / `go-plus` / `go-teams`) |
|---|---|---|---|---|---|
| `opencode-go/glm-5.4` | `1.40 / 4.40 / 0.26` | `1,000,000 / 131,072` | `low, high, max` | `high` | `200 / 400 / 205` |
| `opencode-go/glm-5.3` | `1.40 / 4.40 / 0.26` | `1,000,000 / 131,072` | `low, high, max` | `high` | `200 / 400 / 205` |
| `opencode-go/kimi-k3.1-pro` | `2.00 / 10.00 / 0.20` | `1,048,576 / 1,048,576` | `low, high, max` | `max` | `60 / 120 / 65` |
| `opencode-go/qwen4-max` | `1.50 / 4.50 / 0.075` | `1,000,000 / 262,144` | `low, high, xhigh` | `high` | `100 / 200 / 105` |
| `opencode-go/qwen3.8-max` | `2.00 / 6.00 / 0.25` | `1,000,000 / 131,072` | `low, medium, xhigh` | `medium` | `60 / 120 / 65` |
| `opencode-go/grok-4.7` | `2.00 / 6.00 / 0.50` | `500,000 / 500,000` | `low, medium, high, xhigh` | `high` | `60 / 120 / 65` |

### Tier 2 — Deep Reasoning, Root-Cause Debugging & Performance (`opencode_reasoning`)
| Canonical ID | Rates ($ in/out/cache per 1M) | Context / Max Out | Efforts | Default Effort | Monthly Allowance (`go` / `go-plus` / `go-teams`) | Peak Window |
|---|---|---|---|---|---|---|
| `opencode-go/deepseek-v4-pro` | `0.66 / 1.98 / 0.022` | `1,000,000 / 384,000` | `high, max` | `high` | `15 / 60 / 20` | `2x` UTC Mon-Fri 01–04 & 06–10 |
| `opencode-go/minimax-m4` | `0.80 / 3.10 / 0.05` | `1,000,000 / 262,144` | `low, medium, high, xhigh, max` | `high` | `60 / 120 / 65` | None (1x — preferred during DeepSeek peak) |
| `opencode-go/mimo-v2.6-pro` | `0.435 / 0.87 / 0.003625` | `1,048,576 / 131,072` | `[]` (no effort variants) | `None` | `60 / 120 / 65` | None (command omits `#variant`) |

### Tier 3 — High-Velocity SWE Builders & Multi-File Implementation (`opencode_swe`)
| Canonical ID | Rates ($ in/out/cache per 1M) | Context / Max Out | Efforts | Default Effort | Monthly Allowance (`go` / `go-plus` / `go-teams`) | Peak Window |
|---|---|---|---|---|---|---|
| `opencode-go/deepseek-v4.1-flash` | `0.15 / 0.60 / 0.003` | `1,000,000 / 384,000` | `low, high, max` | `high` | `100 / 200 / 105` | `2x` UTC Mon-Fri 01–04 & 06–10 |
| `opencode-go/deepseek-v4.1-flash-fast` | `0.30 / 1.20 / 0.006` | `1,000,000 / 384,000` | `low, high, max` | `high` | `80 / 160 / 85` | `2x` UTC Mon-Fri 01–04 & 06–10 |
| `opencode-go/gpt-5.6-luna` | `0.20 / 1.20 / 0.02` | `1,050,000 / 128,000` | `none, low, medium, high, xhigh, max` | `high` | `100 / 200 / 105` | None (preferred SWE peer during DeepSeek peak) |
| `opencode-go/minimax-m3.1-flash` | `0.15 / 0.60 / 0.015` | `1,000,000 / 524,288` | `low, medium, high, xhigh, max` | `high` | `100 / 200 / 105` | None |
| `opencode-go/qwen3.8-flash` | `0.15 / 0.47 / 0.016` | `1,000,000 / 131,072` | `low, medium, xhigh` | `medium` | `100 / 200 / 105` | None |

### Tier 4 — Efficient Micro-Tasks, Docs, Tests & Bulk Fan-Out (`opencode_efficient` / `opencode_bulk`)
| Canonical ID | Tier Tag | Rates ($ in/out/cache per 1M) | Context / Max Out | Efforts | Default Effort | Monthly Allowance (`go` / `go-plus` / `go-teams`) |
|---|---|---|---|---|---|---|
| `opencode-go/gpt-6-luna` | `opencode_efficient` | `0.10 / 0.50 / 0.01` | `1,050,000 / 128,000` | `none, low, medium, high, xhigh, max` | `low` | `100 / 200 / 105` |
| `opencode-go/claude-haiku-5-5` | `opencode_efficient` | `0.10 / 0.50 / 0.01` | `1,000,000 / 128,000` | `low, medium, high, xhigh, max` | `low` | `100 / 200 / 105` |
| `opencode-go/glm-5.3-flash` | `opencode_efficient` | `0.15 / 0.50 / 0.03` | `1,000,000 / 131,072` | `low, high, max` | `low` | `60 / 180 / 65` |
| `opencode-go/hy4-flash` | `opencode_bulk` | `0.07 / 0.281 / 0.003` | `1,048,576 / 65,536` | `none, high` | `high` | `100 / 200 / 105` |

### Dynamic Auto-Discovery (`opencode models` + Cache Enrichment)
- `discover_opencode_models(force_refresh=False, binary_path=None, models_json_path=None)` runs `opencode models` (`timeout=5s`, skipped cleanly when the binary is absent or `ORCHESTRATOR_OPENCODE_DISCOVERY=0`), caches results for `ORCHESTRATOR_OPENCODE_DISCOVERY_TTL` seconds (default `60`, thread-safe `threading.RLock`), and enriches non-curated model IDs (`<provider>/<model_id>`) from `~/.cache/opencode/models.json` (`cost`, `limit`, `reasoning_options`, description/name).
- Discovered models get `execution_mode="opencode_cli"`, `discovered=True`, inferred tier from input rate (`>= 1.2` frontier, `>= 0.4` reasoning, `>= 0.14` swe, else bulk), and zero default rates for `*-free` / unpriced local models (e.g., `ollama/*`).
- Curated definitions take precedence on overlap. `get_opencode_models(include_discovered=False)` defaults to the 18 curated models for stable status counts; `include_discovered=True` merges curated + discovered models for execution and routing validation.
- **Collision-Safe Normalization**: exact curated canonical/alias match first (bare `gemini-4-argon` -> `gemini-4-neon`), then exact `<provider>/<model>` match among discovered models (preserving `opencode-go/gemini-4-argon`), then curated longest-substring match, then `gemini-4-neon`.
- **No-Variant Model Guard**: models with `supported_reasoning_efforts == []` (e.g., `opencode-go/mimo-v2.6-pro`) build `opencode run -m <provider_model> --format json --thinking --auto` with **no** `#variant` / `#None` suffix.

---

## 4. Strength-Matched Persona Routing (Hybrid 45% Share)

`ORCHESTRATOR_OPENCODE_SHARE=0.45` splits eligible non-security API work concurrently across OpenCode CLI (~45%) and AGY API (~55%), or up to 100% eligible under `opencode_first` / `opencode_only` / `offload_heavy_to_opencode`. Callers may still pass an explicit custom target share.

| Persona / Profile | Candidate Chain (primary -> same-tier peers -> cross-tier) | Effort | AGY Spillover |
|---|---|---|---|
| `security-auditor` / `has_security_impact` / security scope / `debugger (critical)` | **RULE 1 LOCKED: NEVER OpenCode** -> `gemini-4-carbon` | `high` | N/A |
| Critical Non-Security (`complexity == "critical"`) | `kimi-k3.1-pro` -> `glm-5.4` -> `glm-5.3` -> `qwen4-max` -> `grok-4.7` -> `qwen3.8-max` | `max` (clamped per model) | `gemini-4-neon` |
| `spec-engineer`, `task-planner`, `code-reviewer`, `orchestrator` | `glm-5.4` -> `glm-5.3` -> `qwen4-max` -> `kimi-k3.1-pro` -> `qwen3.8-max` -> `grok-4.7` | `high` (`max`/`xhigh` on `quality_first`/`critical`) | `gemini-4-neon` |
| `debugger`, `performance-auditor` | `deepseek-v4-pro` -> `minimax-m4` -> `mimo-v2.6-pro` -> `glm-5.4` -> `glm-5.3` | `high` (`max` on `quality_first`; `None` for `mimo-v2.6-pro`) | `gemini-4-neon` |
| `builder`, `software-builder`, `ui-builder`, `frontend-engineer` (`medium` / multi-file) | `deepseek-v4.1-flash` -> `gpt-5.6-luna` -> `minimax-m3.1-flash` -> `qwen3.8-flash` -> `deepseek-v4.1-flash-fast` -> `glm-5.4` | `high` (`max` on `quality_first`) | `gemini-4-helium` (or `neon` if `>= 4` files) |
| `builder`, `ui-builder` (`cost_saving` / `speed_first`) | `hy4-flash` -> `gpt-6-luna` -> `claude-haiku-5-5` -> `qwen3.8-flash` -> `minimax-m3.1-flash` | `high` (`cost_saving`) / `none` (`speed_first`) | `gemini-4-helium` |
| `test-engineer`, `scout`, `codebase-researcher` | `hy4-flash` -> `gpt-6-luna` -> `claude-haiku-5-5` -> `glm-5.3-flash` -> `qwen3.8-flash` | `high` (`test-engineer`) / `none` (`scout`, `gpt-6-luna`) | `gemini-4-helium` |
| `code-simplifier`, `doc-generator`, `observability` | `glm-5.3-flash` -> `gpt-6-luna` -> `claude-haiku-5-5` -> `hy4-flash` | `low` (`none`/`low` on `speed_first`/`cost_saving`) | `gemini-4-helium` |

*(Table cells omit the `opencode-go/` prefix for brevity; canonical IDs always use `opencode-go/<model>`. For build/implement personas the discovered local `lan/qwen4-coding` model pre-empts the cloud chain — see **Local `$0.00` Build Priority** below.)*

### Rule 1 Carbon Security Lock & Rule 2 Circuit Breaker Invariants
- **Rule 1 (Zero-Downgrade Security Guardrail)**: `security-auditor`, `has_security_impact=True`, security/auth/crypto/OWASP/CVE/RBAC/JWT/migration/vulnerability scopes, `debugger(critical)`, and `complexity == "critical"` security specs MUST remain locked to **AGY `gemini-4-carbon` (`high` effort, `invoke_subagent(Model="pro")`)**. They MUST NEVER route to OpenCode or Desktop, regardless of `prefer_opencode`, `opencode_first`, `opencode_only`, `offload_heavy_to_opencode`, or failover.
- **Rule 2 (3-Stage SWE Circuit Breaker)**: any task with `retry_count >= 1` stays exclusively on AGY API:
  - Stage 1 (`retry_count == 1`): `gemini-4-helium` (`Model="inherit"`, `xhigh`)
  - Stage 2 (`retry_count == 2`): `gemini-4-neon` (`Model="pro"`, `high`)
  - Stage 3 (`retry_count >= 3`): `gemini-4-carbon` (`Model="pro"`, `high`)

### Local `$0.00` Build Priority (`lan/qwen4-coding`)

`ORCHESTRATOR_OPENCODE_LOCAL_BUILD_MODEL` (default `lan/qwen4-coding`; set it **empty** to disable) names a LAN-hosted model that `router.py` prioritizes **ahead of the cloud Tier-3 SWE chain** for build/implement work, but only when that model id is actually discovered by `opencode models`:

- **Eligible personas**: `builder`, `software-builder`, `ui-builder`, `frontend-engineer`, `backend-engineer`, `fullstack-engineer`, `implementer`.
- **`$0.00` cost**: no monthly allowance consumption, no quota rotation, and no DeepSeek `2x` peak exposure.
- **No `#variant` suffix**: the LAN model exposes no reasoning-effort variants, so dispatch omits `--reasoning-effort` and the No-Variant Model Guard builds `opencode run -m lan/qwen4-coding --format json --thinking --auto`.
- **Never eligible**: `quality_first` budget mode, Rule 1 security tasks (permanently locked to AGY `gemini-4-carbon`), and Rule 2 retries (`retry_count >= 1`) — all keep their existing cloud/AGY routing.
- **1-shot failover**: if the LAN server is unreachable, the worker fails over once to the cloud SWE peers `opencode-go/deepseek-v4.1-flash` -> `opencode-go/gpt-5.6-luna` (normal transient-failover rules apply; results record `attempt_count=2`, `failover_from_model`, `failover_reason`).

```bash
python3 ~/.gemini/tools/orchestrator/client.py opencode-dispatch --task <ID> --agent builder --model lan/qwen4-coding --workspace . --sync --prompt "<BOUNDED_PROMPT>"
```

---

## 5. Quota-Aware Auto-Rotation & DeepSeek UTC Peak Avoidance

Monthly USD spend is aggregated per model from SQLite `opencode_jobs` (UTC month-to-date, excluding `cancelled` and `rejected_secrets`) and compared against plan allowances resolved from `ORCHESTRATOR_OPENCODE_PLAN` (`go` default / `go-plus` / `go-teams`).
- **Quota Threshold**: `ORCHESTRATOR_OPENCODE_QUOTA_THRESHOLD=0.90` (clamped `0.50..1.0`). When a model's monthly utilization reaches `>= 90%`, the router rotates to the next healthy peer in the candidate chain and records `rotated_from` + `rotation_reason="quota_threshold"`.
- **DeepSeek `2x` Peak Avoidance**: DeepSeek models (`opencode-go/deepseek-v4-pro`, `opencode-go/deepseek-v4.1-flash`, `opencode-go/deepseek-v4.1-flash-fast`) are billed at a `2x` peak multiplier during **Mon–Fri UTC 01:00–04:00 and 06:00–10:00**. During those windows the router rotates to non-peak peers (e.g., `builder` -> `gpt-5.6-luna` / `minimax-m3.1-flash`, `debugger` -> `minimax-m4`), recording `rotation_reason="peak_window_2x"`.
- **4-Pass Selection Algorithm**:
  1. **Pass 1** — healthy + off-peak: first candidate with `utilization < threshold` AND `multiplier <= 1.0`.
  2. **Pass 2** — healthy under threshold with peak allowed: if all 1x peers are above threshold, first candidate with `utilization < threshold` (preferring lowest utilization/multiplier).
  3. **Pass 3** — threshold exceeded but under 100% cap: lowest utilization `< 1.0`.
  4. **Pass 4** — all candidates `>= 1.0`: reject OpenCode for this task, set `opencode_spillover_reason="allowance_exhausted"`, and spill cleanly to the AGY API fallback (`gemini-4-neon` or `gemini-4-helium`).
- Recommendations include `candidate_chain`, `rotated_from`, `rotation_reason`, and `monthly_utilization`.

---

## 6. 1-Shot Transient Runtime Failover

`ORCHESTRATOR_OPENCODE_FAILOVER=1` enables at most **one** automatic peer failover inside `OpenCodeWorkerManager.execute_job()` (max `attempt_count == 2`) on transient errors:
- **Transient (`classify_opencode_failure` -> eligible for 1-shot failover)**: `timed_out`, HTTP `429` / rate limit / quota exceeded, HTTP `5xx` / overloaded / service unavailable, network resets / refused / broken pipe.
- **Non-Transient (NEVER fail over)**: `completed`, `cancelled`, `rejected_secrets`, missing binary, nonexistent workspace, invalid prompt/args, path traversal errors, explicit authentication/permission errors.
- Flow: Attempt 1 runs `primary_model` inside a concurrency slot. On transient failure with `cancel` unset and `fallback_models` populated by `router.get_failover_candidates(...)`, wait brief `0.25s` jitter (cancel-polled every `0.05s`), adapt `reasoning_effort` to the peer's supported efforts (or `None` for no-variant models such as `mimo-v2.6-pro`), and run Attempt 2 on the peer. Results record `attempt_count`, `failover_from_model`, `failover_reason`, and actual model/tokens/cost from Attempt 2.
- Failover never bypasses **Rule 1** (Rule 1 tasks never enter OpenCode) and never retries `rejected_secrets` or `cancelled`.

---

## 7. CLI Commands & Dispatch Templates

```bash
# 0. Turn-1 preflight (auto-starts :8484, probes Desktop + OpenCode, outputs execution_mode)
python3 ~/.gemini/tools/orchestrator/client.py preflight --workspace .
python3 ~/.gemini/tools/orchestrator/client.py preflight --budget-mode balanced --opencode-model opencode-go/glm-5.4 --workspace .
python3 ~/.gemini/tools/orchestrator/client.py preflight --no-opencode --workspace .

# 1. Channel C readiness, worker pool slots, plan, quota status, and allowance totals
python3 ~/.gemini/tools/orchestrator/client.py opencode-status --format text
python3 ~/.gemini/tools/orchestrator/client.py opencode-status --json

# 2. Synchronous Channel C dispatch (waits for OpenCode and wakes the orchestrator via --sync)
python3 ~/.gemini/tools/orchestrator/client.py opencode-dispatch \
  --task BUILD-01 \
  --agent builder \
  --model opencode-go/deepseek-v4.1-flash \
  --reasoning-effort high \
  --workspace . \
  --sync \
  --prompt "<BOUNDED_PROMPT_WITH_FILE_POINTERS>"

# Async dispatch (default when neither --sync nor --async is given)
python3 ~/.gemini/tools/orchestrator/client.py opencode-dispatch \
  --task DOC-01 \
  --agent doc-generator \
  --model opencode-go/glm-5.3-flash \
  --workspace . \
  --async \
  --prompt "<BOUNDED_PROMPT>"

# 3. Inspect jobs (status, tokens, cost, attempt_count, failover_*, artifact_path)
python3 ~/.gemini/tools/orchestrator/client.py opencode-jobs --limit 20 --format text

# 4. Cancel a queued or active job (terminates only that job's subprocess)
python3 ~/.gemini/tools/orchestrator/client.py opencode-cancel --job-id oc-20261218-a1b2
```

- `opencode-dispatch` accepts `--sync` / `--async` (mutually exclusive, default async), `--task`, `--agent`, `--model`, optional `--reasoning-effort` (omit for no-variant models such as `opencode-go/mimo-v2.6-pro` and `lan/qwen4-coding`), `--workspace`, and `--prompt` / `--prompt-file`.
- Dispatch model: `opencode run -m <provider/model#variant> --format json --thinking --auto` (variant suffix omitted when the model has no effort variants).
- REST equivalents: `GET /api/opencode/status`, `POST /api/opencode/dispatch`, `GET /api/opencode/jobs`, `GET /api/opencode/jobs/{job_id}`, `POST /api/opencode/cancel`, `POST /api/opencode/jobs/{job_id}/cancel`.

---

## 8. Security, Secret Redaction & Artifact Safety

- **Secret Redaction**: Every prompt passes through `redact_secrets(...)` before being written to subprocess stdin/SQLite previews; credentialed patterns (API keys, tokens, PEM private keys, DSN credentials, bearer secrets) are scrubbed. With `strict_secrets=True`, any detected secret aborts immediately with `status="rejected_secrets"` (never failover-retried).
- **Artifact Path Safety**: Output artifacts are written inside `<workspace_root>/docs/reports/opencode_worker/{job_id}.md`. Custom output paths must resolve strictly inside the allowed reports root (`_validate_output_path` / `_validate_workspace_path` reject path traversal and invalid job IDs).
- **No Shell Injection**: `subprocess.Popen` is invoked with argv lists (`shell=False`); prompts are sent via stdin, never interpolated into a shell command.
- **Telemetry Sync Without Double Counting**: When an `opencode_jobs` row has a linked `task_id` that already exists in `tasks`, the server synchronizes `running` -> `completed`/`failed`/`cancelled` transitions, appends tokens/cost once, sets `synced_to_task=1`, and broadcasts `task_update`. Fleet metrics and analytics fold ALL `tasks` plus ONLY un-synced `opencode_jobs` (`synced_to_task == 0`).
