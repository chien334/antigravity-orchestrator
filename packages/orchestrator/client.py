#!/usr/bin/env python3
"""
Multi-Agent Orchestrator Client
Python library and CLI utility for sending telemetry, task updates, and logs to the Orchestrator Server.
Features Gemini 4 Carbon, Gemini 4 Neon (#1 SWE Coding Agent), Gemini 4 Helium,
and OpenCode Go CLI channel: smart SWE model routing, 3-Stage Circuit Breaker escalation,
DAG ready-queue querying, model analytics, and audit exporting.
"""

import argparse
import json
import os
import shlex
import subprocess
import sys
import time
from typing import Any, Dict, List, Optional, Union
import urllib.error
import urllib.parse
import urllib.request

try:
    import models as _models
except ImportError:
    try:
        from . import models as _models
    except ImportError:
        try:
            from packages.orchestrator import models as _models
        except ImportError:
            _models = None


def _clamp_share_ratio(value: Any, default: float) -> float:
    """Parse and clamp a share ratio into [0.0, 1.0]."""
    if _models is not None and hasattr(_models, "clamp_desktop_share"):
        return float(_models.clamp_desktop_share(value, default))
    try:
        num = float(default if value is None else value)
    except (TypeError, ValueError):
        return default
    if num != num or num in (float("inf"), float("-inf")):
        return default
    return max(0.0, min(1.0, num))


DEFAULT_BASE_URL = os.environ.get("ORCHESTRATOR_URL", "http://localhost:8484").rstrip("/")
DEFAULT_DESKTOP_TARGET_SHARE: float = (
    float(_models.DEFAULT_DESKTOP_TARGET_SHARE)
    if _models is not None and hasattr(_models, "DEFAULT_DESKTOP_TARGET_SHARE")
    else _clamp_share_ratio(os.environ.get("ORCHESTRATOR_DESKTOP_SHARE"), 0.60)
)
DEFAULT_OPENCODE_TARGET_SHARE: float = (
    float(_models.DEFAULT_OPENCODE_TARGET_SHARE)
    if _models is not None and hasattr(_models, "DEFAULT_OPENCODE_TARGET_SHARE")
    else _clamp_share_ratio(os.environ.get("ORCHESTRATOR_OPENCODE_SHARE"), 0.45)
)
_BUDGET_MODE_CHOICES: tuple[str, ...] = (
    "balanced",
    "quality_first",
    "speed_first",
    "latency_sensitive",
    "cost_saving",
    "cost_first",
    "hybrid_desktop",
    "offload_heavy_to_desktop",
    "api_only",
    "opencode_first",
    "opencode_only",
    "offload_heavy_to_opencode",
    "hybrid_opencode",
)
_OPENCODE_DIRECTIVE_MODELS: tuple[str, ...] = (
    "opencode-go/glm-5.4",
    "opencode-go/glm-5.3",
    "opencode-go/kimi-k3.1-pro",
    "opencode-go/deepseek-v4-pro",
    "opencode-go/deepseek-v4.1-flash",
    "opencode-go/gpt-5.6-luna",
    "opencode-go/hy4-flash",
)


def _fmt_rate(val: Any) -> str:
    """Format per-1M token USD rate cleanly (e.g. $3.00, $15.00, $0.15, $0.075)."""
    try:
        num = float(val or 0.0)
    except (TypeError, ValueError):
        return "$0.00"
    trimmed = f"{num:.6f}".rstrip("0").rstrip(".")
    if "." not in trimmed or len(trimmed.split(".")[1]) < 2:
        return f"${num:.2f}"
    return f"${trimmed}"


def _normalize_desktop_driver(driver: Optional[str]) -> str:
    """Normalize driver aliases (e.g. linux_x11 -> linux_pwa) while preserving defaults."""
    val = (driver or "auto").strip()
    if val == "linux_x11":
        return "linux_pwa"
    return val


def _to_pct(val: Any, default_ratio: float = 0.0) -> int:
    """Convert a 0.0-1.0 ratio or 0-100 percentage into a rounded integer percentage."""
    try:
        num = float(default_ratio if val is None else val)
    except (TypeError, ValueError):
        num = default_ratio
    if 0.0 <= num <= 1.0:
        return int(round(num * 100))
    return int(round(num))


def _is_local_orchestrator_url(base_url: str) -> tuple[bool, int]:
    """Return (is_local, port) for an orchestrator server URL."""
    parsed = urllib.parse.urlparse(base_url)
    host = (parsed.hostname or "").lower()
    is_local = host in ("127.0.0.1", "localhost", "::1")
    port = parsed.port or (443 if parsed.scheme == "https" else 8484)
    return is_local, port


def _find_server_script(explicit_path: Optional[str] = None) -> Optional[str]:
    """Locate the local Orchestrator server.py script for optional auto-start."""
    candidates: List[str] = []
    if explicit_path:
        candidates.append(os.path.expanduser(explicit_path))
    here_dir = os.path.dirname(os.path.abspath(__file__))
    candidates.append(os.path.join(here_dir, "server.py"))
    candidates.append(os.path.expanduser("~/.gemini/tools/orchestrator/server.py"))
    candidates.append(os.path.join(os.getcwd(), "tools", "orchestrator", "server.py"))
    candidates.append(os.path.join(os.getcwd(), "packages", "orchestrator", "server.py"))
    candidates.append(os.path.expanduser("~/SourceCodes/hospital-suite/tools/orchestrator/server.py"))
    for cand in candidates:
        if cand and os.path.isfile(cand):
            return os.path.abspath(cand)
    return None


def _resolve_client_command_path() -> str:
    """Return canonical client.py path usable across any workspace."""
    global_client = os.path.expanduser("~/.gemini/tools/orchestrator/client.py")
    if os.path.isfile(global_client):
        return "~/.gemini/tools/orchestrator/client.py"
    return os.path.abspath(__file__)


def _default_opencode_concurrency() -> int:
    """Resolve OpenCode max parallel worker pool size (clamped 1..8, default 4)."""
    if _models is not None and hasattr(_models, "clamp_opencode_concurrency"):
        return int(_models.clamp_opencode_concurrency(os.environ.get("ORCHESTRATOR_OPENCODE_MAX_CONCURRENCY"), 4))
    raw = os.environ.get("ORCHESTRATOR_OPENCODE_MAX_CONCURRENCY")
    try:
        val = int(4 if raw is None or str(raw).strip() == "" else str(raw).strip())
    except ValueError:
        val = 4
    return max(1, min(8, val))


def _default_opencode_plan(plan: Optional[str] = None) -> str:
    """Resolve active OpenCode Go subscription plan ('go' | 'go-plus' | 'go-teams')."""
    if _models is not None and hasattr(_models, "get_opencode_plan"):
        return str(_models.get_opencode_plan(plan))
    cand = plan if (plan is not None and str(plan).strip() != "") else os.environ.get("ORCHESTRATOR_OPENCODE_PLAN")
    if cand is None or str(cand).strip() == "":
        return "go"
    norm = str(cand).strip().lower().replace("_", "-")
    return norm if norm in ("go", "go-plus", "go-teams") else "go"


def _probe_local_opencode() -> Optional[dict]:
    """Lazy-import opencode_worker.detect_opencode_environment for offline preflight probes."""
    if "opencode_worker" in sys.modules and sys.modules["opencode_worker"] is None:
        return None
    ow_mod = None
    try:
        import opencode_worker as ow_mod  # type: ignore[no-redef]
    except ImportError:
        try:
            from . import opencode_worker as ow_mod  # type: ignore[no-redef]
        except ImportError:
            try:
                from packages.orchestrator import opencode_worker as ow_mod  # type: ignore[no-redef]
            except ImportError:
                ow_mod = None
    if ow_mod is None:
        return None
    detect_fn = getattr(ow_mod, "detect_opencode_environment", None)
    if not callable(detect_fn):
        return None
    try:
        probe = detect_fn()
        return probe if isinstance(probe, dict) else None
    except Exception:
        return None


def _is_opencode_ready_info(oc_info: Any) -> bool:
    """Return True iff OpenCode CLI status reports both ready and available."""
    if not isinstance(oc_info, dict):
        return False
    available_val = oc_info.get("available", True if "available" not in oc_info else False)
    return bool(oc_info.get("ready", False) and available_val)


def _resolve_allowance_totals(
    totals_candidate: Any = None,
    per_model_dict: Any = None,
    plan: Optional[str] = None,
    fallback_model_count: int = 0,
) -> dict[str, Any]:
    """Resolve OpenCode Go monthly USD allowance totals, model count, plan, and default share."""
    candidate_plan = totals_candidate.get("plan") if isinstance(totals_candidate, dict) else None
    active_plan = _default_opencode_plan(plan or candidate_plan)
    per_dict = per_model_dict if isinstance(per_model_dict, dict) else {}

    if isinstance(totals_candidate, dict) and "total_monthly_usd" in totals_candidate:
        try:
            total_usd = float(totals_candidate.get("total_monthly_usd") or 0.0)
        except (TypeError, ValueError):
            total_usd = 0.0
        try:
            count_val = int(totals_candidate.get("model_count") or fallback_model_count or len(per_dict))
        except (TypeError, ValueError):
            count_val = int(fallback_model_count or len(per_dict))
        raw_share = totals_candidate.get("default_target_share")
        return {
            "plan": str(candidate_plan or active_plan),
            "total_monthly_usd": round(total_usd, 2),
            "model_count": count_val,
            "default_target_share": _clamp_share_ratio(raw_share, DEFAULT_OPENCODE_TARGET_SHARE),
        }

    if isinstance(per_model_dict, dict) and "total_monthly_usd" in per_model_dict:
        return _resolve_allowance_totals(
            totals_candidate=per_model_dict,
            per_model_dict=None,
            plan=active_plan,
            fallback_model_count=fallback_model_count,
        )

    if per_dict:
        total_usd = 0.0
        count = 0
        for item in per_dict.values():
            if not isinstance(item, dict):
                continue
            count += 1
            usage = item.get("go_monthly_usage")
            val = None
            if isinstance(usage, dict) and active_plan in usage and usage[active_plan] is not None:
                val = usage[active_plan]
            if val is None and isinstance(item.get("go_allowance"), dict):
                val = item["go_allowance"].get("monthly_usd")
            if val is None:
                val = item.get("go_allowance_usd")
            if val is not None:
                try:
                    total_usd += float(val)
                except (TypeError, ValueError):
                    pass
        if count > 0 and total_usd > 0.0:
            return {
                "plan": active_plan,
                "total_monthly_usd": round(total_usd, 2),
                "model_count": count,
                "default_target_share": DEFAULT_OPENCODE_TARGET_SHARE,
            }

    if _models is not None and hasattr(_models, "get_opencode_allowance_totals"):
        totals = dict(_models.get_opencode_allowance_totals(plan=active_plan))
        totals.setdefault("plan", active_plan)
        totals.setdefault("total_monthly_usd", 0.0)
        totals.setdefault("model_count", int(fallback_model_count or len(per_dict)))
        totals.setdefault("default_target_share", DEFAULT_OPENCODE_TARGET_SHARE)
        return totals

    return {
        "plan": active_plan,
        "total_monthly_usd": 0.0,
        "model_count": int(fallback_model_count or len(per_dict)),
        "default_target_share": DEFAULT_OPENCODE_TARGET_SHARE,
    }


def _map_api_model_to_invoke_subagent(model_name: str) -> str:
    """Map AGY API model IDs to Antigravity invoke_subagent Model choices.

    Bounded Helium workers run on ``inherit`` (`gemini-4-helium`), while
    Carbon, Neon, and explicit ``pro`` models map to ``pro``.
    """
    lower = (model_name or "").strip().lower()
    if "helium" in lower or "hydrogen" in lower or "inherit" in lower:
        return "inherit"
    if any(k in lower for k in ("carbon", "neon", "pro")):
        return "pro"
    if _is_opencode_channel_model(lower):
        return "pro"
    return "inherit"


def _is_opencode_channel_model(model_name: str) -> bool:
    """Return True if model_name belongs to the OpenCode Go CLI channel."""
    lower = (model_name or "").strip().lower()
    if lower.startswith("opencode-go/") or "opencode/" in lower:
        return True
    if _models is not None and hasattr(_models, "is_opencode_model") and not lower.startswith("gemini-"):
        try:
            return bool(_models.is_opencode_model(model_name))
        except Exception:
            return False
    return False


def _default_opencode_effort_for_model(model_name: Optional[str]) -> Optional[str]:
    """Return sensible default reasoning effort for an OpenCode model, or None when unvarianted."""
    raw = (model_name or "").strip()
    if not raw:
        return "high"
    if _models is not None and hasattr(_models, "get_model_metadata"):
        try:
            meta = _models.get_model_metadata(raw)
            if isinstance(meta, dict) and meta.get("execution_mode") == "opencode_cli":
                efforts = meta.get("supported_reasoning_efforts") or []
                if not efforts:
                    return None
                return meta.get("default_reasoning_effort") or efforts[0]
        except Exception:
            pass
    if "mimo" in raw.lower():
        return None
    return "high"


def _format_opencode_dispatch_command(
    client_cmd: str,
    task_id: str = "",
    agent_type: str = "",
    model: str = "opencode-go/deepseek-v4.1-flash",
    reasoning_effort: Optional[str] = None,
    workspace: str = ".",
    sync: bool = True,
    prompt_placeholder: str = "<BOUNDED_PROMPT>",
) -> str:
    """Build a copy-ready `client.py opencode-dispatch` command line."""
    ws = workspace or "."
    ws_arg = ws if (ws == "." or " " not in ws) else shlex.quote(ws)
    parts = [f"python3 {client_cmd} opencode-dispatch"]
    if task_id:
        tid_arg = task_id if task_id == "<TASK_ID>" else shlex.quote(task_id)
        parts.append(f"--task {tid_arg}")
    if agent_type:
        ag_arg = agent_type if agent_type == "<ROLE>" else shlex.quote(agent_type)
        parts.append(f"--agent {ag_arg}")
    model_arg = model if model == "<MODEL>" else shlex.quote(model)
    parts.append(f"--model {model_arg}")
    if reasoning_effort:
        eff_arg = reasoning_effort if reasoning_effort == "<EFFORT>" else shlex.quote(str(reasoning_effort))
        parts.append(f"--reasoning-effort {eff_arg}")
    parts.append(f"--workspace {ws_arg}")
    if sync:
        parts.append("--sync")
    parts.append(f'--prompt "{prompt_placeholder}"')
    return " ".join(parts)


def _resolve_local_build_model_from_oc_info(
    oc_info: Any,
    oc_status_res: Any = None,
) -> Optional[str]:
    """Extract active $0.00 local build model ID from OpenCode status payloads."""
    if isinstance(oc_info, dict):
        direct = oc_info.get("local_build_model")
        if direct and str(direct).strip():
            return str(direct).strip()
    if isinstance(oc_status_res, dict):
        top_direct = oc_status_res.get("local_build_model")
        if top_direct and str(top_direct).strip():
            return str(top_direct).strip()
    configured = (
        str(_models.get_opencode_local_build_model()).strip()
        if _models is not None and hasattr(_models, "get_opencode_local_build_model")
        else str(os.environ.get("ORCHESTRATOR_OPENCODE_LOCAL_BUILD_MODEL", "lan/qwen4-coding")).strip()
    )
    if not configured:
        return None
    discovered = []
    if isinstance(oc_info, dict) and oc_info.get("discovered_models"):
        discovered = oc_info.get("discovered_models") or []
    elif isinstance(oc_status_res, dict) and oc_status_res.get("discovered_opencode_models"):
        raw_disc = oc_status_res.get("discovered_opencode_models")
        discovered = list(raw_disc.keys()) if isinstance(raw_disc, dict) else list(raw_disc or [])
    cfg_lower = configured.lower()
    for item in discovered:
        item_str = str(item or "").strip()
        if item_str.lower() == cfg_lower:
            return item_str
    return None


def _build_channel_c_directive(
    client_cmd: str,
    ws_display: str,
    target_opencode_share: float,
    max_concurrency: int,
    plan: str,
    opencode_model: Optional[str] = None,
    local_build_model: Optional[str] = None,
) -> dict[str, Any]:
    """Construct the Channel C directive payload shared across TRIPLE_CHANNEL and HYBRID_OPENCODE."""
    cmd_model = opencode_model or "opencode-go/deepseek-v4.1-flash"
    cmd_effort = _default_opencode_effort_for_model(cmd_model)
    directive: dict[str, Any] = {
        "engine": "opencode_cli",
        "target_share": round(float(target_opencode_share), 4),
        "max_concurrency": int(max_concurrency),
        "plan": str(plan),
        "tool": "opencode_dispatch",
        "wait_ms_before_async": 500,
        "models": list(_OPENCODE_DIRECTIVE_MODELS),
        "roles": [
            "spec-engineer",
            "task-planner",
            "code-reviewer",
            "debugger (non-critical)",
            "performance-auditor",
            "builder",
            "test-engineer",
            "scout",
            "code-simplifier",
            "doc-generator",
            "observability",
        ],
        "command_template": _format_opencode_dispatch_command(
            client_cmd=client_cmd,
            task_id="<TASK_ID>",
            agent_type="<ROLE>",
            model=cmd_model,
            reasoning_effort=cmd_effort,
            workspace=ws_display,
            sync=True,
        ),
    }
    clean_local = str(local_build_model).strip() if local_build_model and str(local_build_model).strip() else None
    if clean_local:
        directive["local_build_model"] = clean_local
        directive["local_build_command_template"] = _format_opencode_dispatch_command(
            client_cmd=client_cmd,
            task_id="<TASK_ID>",
            agent_type="builder",
            model=clean_local,
            reasoning_effort=None,
            workspace=ws_display,
            sync=True,
        )
    return directive


def _format_desktop_ask_command(
    client_cmd: str,
    task_id: str,
    agent_type: str,
    workspace: str,
    allow_edits: bool,
    prompt_placeholder: str = "<BOUNDED_PROMPT>",
) -> str:
    """Build a copy-ready `client.py desktop-ask` command line."""
    ws = workspace or "."
    ws_arg = ws if (ws == "." or " " not in ws) else shlex.quote(ws)
    edits_flag = " --allow-edits" if allow_edits else ""
    return (
        f'python3 {client_cmd} desktop-ask --task {task_id} --agent {agent_type} '
        f'--workspace {ws_arg}{edits_flag} --prompt "{prompt_placeholder}"'
    )


def format_preflight_text(res: dict) -> str:
    """Render Turn-1 /orchestrator preflight result as an unambiguous LLM/human directive block."""
    lines: List[str] = []
    mode = res.get("execution_mode", "API_ONLY_100")
    banner = res.get("execution_banner") or f"EXECUTION_MODE: {mode}"
    lines.append("=" * 76)
    lines.append(banner)
    lines.append("=" * 76)

    srv_url = res.get("server_url", DEFAULT_BASE_URL)
    reachable = res.get("server_reachable", False)
    auto_started = res.get("server_auto_started", False)
    lines.append(f"Server:         {srv_url} (reachable={reachable}, auto_started={auto_started})")

    desk_ready = bool(res.get("desktop_ready", False))
    desk_status = res.get("desktop_status") or {}
    desk_info = desk_status.get("desktop") or {}
    perms = desk_info.get("permissions") or {}
    if desk_ready:
        lines.append(
            f"Desktop Ready:  True (driver={desk_info.get('driver_name', 'auto')}, "
            f"app={desk_info.get('app_name') or 'Gemini'}, "
            f"accessibility={perms.get('accessibility', 'granted')}, "
            f"screen_lock={perms.get('screen_lock', 'unlocked')})"
        )
    else:
        lines.append("Desktop Ready:  False")

    oc_ready = bool(res.get("opencode_ready", False))
    oc_status_res = res.get("opencode_status") or {}
    oc_info = oc_status_res.get("opencode") or {}
    oc_share = res.get("opencode_share") or oc_status_res.get("opencode_share") or {}
    oc_totals = _resolve_allowance_totals(
        totals_candidate=oc_status_res.get("allowance_totals") or oc_info.get("allowance_totals"),
        per_model_dict=oc_status_res.get("allowance") or oc_info.get("allowance"),
        plan=res.get("opencode_plan") or oc_status_res.get("plan"),
        fallback_model_count=oc_info.get("models_count") or 0,
    )
    oc_max_conc = int(
        res.get("opencode_max_concurrency")
        or oc_info.get("max_concurrency")
        or _default_opencode_concurrency()
    )
    oc_plan = oc_totals["plan"]
    raw_oc_tgt = oc_share.get("target_share", res.get("target_opencode_share", DEFAULT_OPENCODE_TARGET_SHARE))
    oc_target_share = _clamp_share_ratio(raw_oc_tgt, DEFAULT_OPENCODE_TARGET_SHARE)
    oc_target_pct = _to_pct(oc_target_share)
    if oc_ready:
        oc_active = int(oc_info.get("active_count", 0) or 0)
        lines.append(
            f"OpenCode Ready: True (version={oc_info.get('version') or '-'}, "
            f"max_concurrency={oc_max_conc}, active={oc_active}/{oc_max_conc}, "
            f"plan={oc_plan}, target_share={oc_target_share:.2f} [{oc_target_pct}%])"
        )
    else:
        oc_state = "disabled" if res.get("opencode_disabled") else "unavailable/not_ready"
        lines.append(
            f"OpenCode Ready: False (status={oc_state}, available={bool(oc_info.get('available', False))}, "
            f"max_concurrency={oc_max_conc}, plan={oc_plan}, "
            f"target_share={oc_target_share:.2f} [{oc_target_pct}%])"
        )

    lines.append(f"Reason:         {res.get('reason', '-')}")
    lines.append(f"Workspace:      {res.get('workspace', '.')}")

    share_info = res.get("desktop_share") or desk_status.get("desktop_share") or {}
    if share_info:
        cur_pct = _to_pct(share_info.get("current_share", 0.0))
        tgt_pct = _to_pct(share_info.get("target_share", res.get("target_desktop_share", DEFAULT_DESKTOP_TARGET_SHARE)))
        lines.append(
            f"Share Target:   {tgt_pct}% Desktop / {100 - tgt_pct}% AGY API "
            f"(live DB share: {cur_pct}% across {share_info.get('eligible_tasks', 0)} eligible tasks)"
        )

    client_cmd = res.get("client_script") or _resolve_client_command_path()
    ws = res.get("workspace", ".")
    ws_arg = ws if (ws == "." or " " not in ws) else shlex.quote(ws)
    ch_a = res.get("channel_a_tasks") or []
    ch_b = res.get("channel_b_tasks") or []
    directives = res.get("directives") or {}

    lines.append("")
    if mode == "TRIPLE_CHANNEL" or (desk_ready and oc_ready):
        lines.append("HARD INVARIANT (TRIPLE_CHANNEL):")
        lines.append(
            f"  - Run all 3 execution channels concurrently: Channel A (~60% Desktop), "
            f"Channel C (~{oc_target_pct}% API-fleet via OpenCode CLI, max {oc_max_conc} parallel workers), "
            f"and Channel B (AGY Subagents + Rule 1 security)."
        )
        lines.append("  - Dispatch Channel A via `run_command` (WaitMsBeforeAsync=500) — max 1 task per parallel_group.")
        lines.append(
            f"  - Dispatch Channel C via `run_command` (WaitMsBeforeAsync=500, `--sync`) — up to {oc_max_conc} concurrent workers on strictly disjoint file scopes."
        )
        lines.append("  - Dispatch Channel B concurrently in the SAME turn via `invoke_subagent`.")
    elif desk_ready:
        lines.append("HARD INVARIANT (HYBRID_60_DESKTOP):")
        lines.append(
            "  - Do NOT route spec-engineer, task-planner, code-reviewer, doc-generator,\n"
            "    non-critical debugger, performance-auditor, OR the primary heavy builder\n"
            "    of a wave to AGY `pro`/`inherit` `invoke_subagent`!"
        )
        lines.append("  - Dispatch Channel A (~60%) via `run_command` (WaitMsBeforeAsync=500 async background).")
        lines.append("  - Dispatch Channel B (~40%) concurrently in the SAME turn via `invoke_subagent`.")
    elif mode == "HYBRID_OPENCODE" or oc_ready:
        lines.append("DIRECTIVE (HYBRID_OPENCODE):")
        lines.append(
            f"  - Desktop App is unavailable or disabled. Distribute eligible non-security workloads concurrently\n"
            f"    across Channel C (OpenCode CLI ~{oc_target_pct}%, max {oc_max_conc} parallel workers on disjoint file scopes)\n"
            f"    and Channel B (AGY Subagents ~{100 - oc_target_pct}%)."
        )
        lines.append(
            '  - Channel B `invoke_subagent` routing:\n'
            '    * `Model="pro"` [Gemini 4 Carbon / Neon]: '
            'security-auditor (Rule 1), CB Stage 2/3, critical complexity, multi-file builder (>=4 files)\n'
            '    * `Model="inherit"` [Gemini 4 Helium]: '
            'bounded builder (<=3 files), test-engineer, scout, code-simplifier, doc-generator, CB Stage 1'
        )
    else:
        lines.append("DIRECTIVE (API_ONLY_100):")
        lines.append("  - Desktop App and OpenCode CLI are unavailable or disabled. Dispatch 100% of tasks via `invoke_subagent`:")
        lines.append(
            '    * `Model="pro"` [Gemini 4 Carbon / Neon]: '
            'security-auditor, spec-engineer, task-planner, code-reviewer, debugger, multi-file builder (>=4 files)'
        )
        lines.append(
            '    * `Model="inherit"` [Gemini 4 Helium]: '
            'bounded builder (<=3 files), test-engineer, scout, code-simplifier, doc-generator'
        )

    if desk_ready:
        lines.append("")
        lines.append("--- CHANNEL A: Gemini Desktop App (~60% tasks, $0.00 AGY API spend, 0 focus switches) ---")
        lines.append("  Execution Tool: `run_command` with `WaitMsBeforeAsync: 500` (async background)")
        lines.append("  Owned Roles:    spec-engineer, task-planner, code-reviewer, doc-generator,")
        lines.append("                  performance-auditor, non-critical debugger, + max 1 heavy builder/parallel_group")
        lines.append("  Read-Only Cmd (omit --allow-edits):")
        lines.append(
            f'    python3 {client_cmd} desktop-ask --task <TASK_ID> --agent <ROLE> '
            f'--workspace {ws_arg} --prompt "<BOUNDED_PROMPT>"'
        )
        lines.append("  Mutating Cmd (builder/debugger — max 1 per parallel_group):")
        lines.append(
            f'    python3 {client_cmd} desktop-ask --task <TASK_ID> --agent builder '
            f'--workspace {ws_arg} --allow-edits --prompt "<BOUNDED_PROMPT>"'
        )
        lines.append("")
        lines.append("--- CHANNEL B: AGY Subagents (Concurrent Fan-Out & Rule 1 Security) ---")
        lines.append("  Execution Tool: `invoke_subagent` (launched concurrently in the same turn)")
        lines.append('  - Bounded parallel builders (<=3 files), test-engineer, scout, CB Stage 1: `invoke_subagent(Model="inherit", ...)` (Gemini 4 Helium)')
        lines.append(
            '  - Rule 1 critical security audits (`security-auditor`, `has_security_impact`, `critical` complexity)\n'
            '    & Circuit Breaker Stage 2/3 escalations: `invoke_subagent(Model="pro", ...)` (Gemini 4 Carbon / Neon)'
        )

    if oc_ready or mode in ("TRIPLE_CHANNEL", "HYBRID_OPENCODE"):
        oc_local_build = res.get("opencode_local_build_model") or _resolve_local_build_model_from_oc_info(
            oc_info, oc_status_res
        )
        ch_c_dir = directives.get("channel_c") or _build_channel_c_directive(
            client_cmd=client_cmd,
            ws_display=ws,
            target_opencode_share=oc_target_share,
            max_concurrency=oc_max_conc,
            plan=oc_plan,
            opencode_model=res.get("opencode_model"),
            local_build_model=oc_local_build,
        )
        cmd_tpl = ch_c_dir.get("command_template") or _format_opencode_dispatch_command(
            client_cmd=client_cmd,
            task_id="<TASK_ID>",
            agent_type="<ROLE>",
            model=res.get("opencode_model") or "opencode-go/deepseek-v4.1-flash",
            reasoning_effort="high",
            workspace=ws,
            sync=True,
        )
        lines.append("")
        lines.append(
            f"--- CHANNEL C: OpenCode Go CLI (~{oc_target_pct}% API-fleet tasks — "
            f"Pool max_concurrency={oc_max_conc}, plan={oc_plan}, target_share={oc_target_share:.2f}) ---"
        )
        lines.append("  Execution Tool: `run_command` with `WaitMsBeforeAsync: 500` (`--sync`, disjoint file scopes per parallel worker)")
        lines.append(f"  Command Template:\n    {cmd_tpl}")
        local_build = ch_c_dir.get("local_build_model") or oc_local_build
        if local_build:
            local_cmd = ch_c_dir.get("local_build_command_template") or _format_opencode_dispatch_command(
                client_cmd=client_cmd,
                task_id="<TASK_ID>",
                agent_type="builder",
                model=local_build,
                reasoning_effort=None,
                workspace=ws,
                sync=True,
            )
            lines.append(f"  Local Build Priority: {local_build} ($0.00)")
            lines.append(f"  Local Build Cmd:\n    {local_cmd}")
        lines.append("  Owned Roles:    spec-engineer, task-planner, code-reviewer, debugger (non-critical), performance-auditor, builder, test-engineer, scout, code-simplifier, doc-generator")
        lines.append(f"  Preferred Models: {', '.join(ch_c_dir.get('models') or _OPENCODE_DIRECTIVE_MODELS)}")

    if ch_a or ch_b:
        lines.append("")
        lines.append(f"--- ALLOCATED DAG TASKS ({len(ch_a)} Channel A / {len(ch_b)} Channel B) ---")
        if ch_a:
            lines.append("  Channel A (`gemini-desktop-app` via `run_command` WaitMsBeforeAsync=500):")
            for item in ch_a:
                grp = f" group={item['parallel_group']}" if item.get("parallel_group") else ""
                lines.append(
                    f"    * [{item['task_id']}] agent={item['agent_type']} "
                    f"allow_edits={bool(item.get('allow_edits'))}{grp}"
                )
                lines.append(f"      {item['suggested_command']}")
        if ch_b:
            lines.append("  Channel B (`AGY Subagents` via `invoke_subagent`):")
            for item in ch_b:
                grp = f" group={item['parallel_group']}" if item.get("parallel_group") else ""
                lines.append(
                    f"    * [{item['task_id']}] agent={item['agent_type']} "
                    f"model={item.get('model')} -> invoke_subagent(Model=\"{item.get('invoke_subagent_model', 'pro')}\"){grp}"
                )

    oc_tasks = res.get("opencode_tasks") or []
    if oc_tasks:
        lines.append("")
        lines.append(f"--- OPENCODE GO TASKS ({len(oc_tasks)}) ---")
        for item in oc_tasks:
            grp = f" group={item['parallel_group']}" if item.get("parallel_group") else ""
            lines.append(
                f"    * [{item['task_id']}] agent={item['agent_type']} "
                f"model={item.get('model')} effort={item.get('reasoning_effort') or '-'}{grp}"
            )
            if item.get("suggested_command"):
                lines.append(f"      {item['suggested_command']}")

    return "\n".join(lines)


def _default_api_token() -> str:
    """Resolve the Orchestrator API token from the environment (empty string when unset)."""
    return (
        os.environ.get("ORCHESTRATOR_API_TOKEN")
        or os.environ.get("ORCHESTRATOR_DESKTOP_TOKEN")
        or ""
    )


class OrchestratorClient:
    """Client for interacting with the Multi-Agent Orchestrator Server."""

    def __init__(self, base_url: Optional[str] = None, api_token: Optional[str] = None):
        self.base_url = (base_url or DEFAULT_BASE_URL).rstrip("/")
        resolved_token = _default_api_token() if api_token is None else api_token
        self.api_token = str(resolved_token or "").strip()

    def _auth_headers(self) -> dict:
        """Return token auth headers for every request (empty when no token is configured)."""
        if not self.api_token:
            return {}
        return {
            "Authorization": f"Bearer {self.api_token}",
            "X-Orchestrator-Token": self.api_token,
        }

    def _request(
        self,
        method: str,
        path: str,
        payload: Optional[dict] = None,
        timeout: int = 10,
    ) -> dict:
        url = f"{self.base_url}{path}"
        data = None
        headers = {}
        if payload is not None:
            data = json.dumps(payload).encode("utf-8")
            headers["Content-Type"] = "application/json"
        headers.update(self._auth_headers())

        req = urllib.request.Request(
            url,
            data=data,
            headers=headers,
            method=method.upper(),
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as response:
                raw = response.read().decode("utf-8")
                try:
                    return json.loads(raw)
                except json.JSONDecodeError as je:
                    return {"error": f"Invalid JSON response from {url}: {je}"}
        except urllib.error.HTTPError as e:
            err_body = ""
            try:
                err_body = e.read().decode("utf-8", errors="replace")
            except Exception:
                pass
            if err_body:
                try:
                    parsed = json.loads(err_body)
                    if isinstance(parsed, dict):
                        if "error" not in parsed:
                            parsed["error"] = parsed.get("message") or f"HTTP {e.code} from {url}"
                        return parsed
                except json.JSONDecodeError:
                    pass
            return {"error": f"HTTP {e.code} from {url}: {err_body or e.reason}"}
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            return {"error": f"Failed to connect to Orchestrator at {url}: {e}"}

    def _post(self, path: str, payload: dict, timeout: int = 10) -> dict:
        return self._request("POST", path, payload=payload, timeout=timeout)

    def _get(self, path: str, timeout: int = 10) -> dict:
        return self._request("GET", path, payload=None, timeout=timeout)

    def update_task(
        self,
        task_id: str,
        agent_type: str,
        status: str,
        progress: Optional[int] = None,
        scope: Optional[str] = None,
        notes: Optional[str] = None,
        conv_id: Optional[str] = None,
        model: Optional[str] = None,
        complexity: Optional[str] = None,
        depends_on: Optional[list] = None,
        parallel_group: Optional[str] = None,
        input_tokens: Optional[int] = None,
        output_tokens: Optional[int] = None,
        cache_tokens: Optional[int] = None,
        reasoning_effort: Optional[str] = None,
    ) -> dict:
        """Update or create a task status in the Orchestrator dashboard."""
        payload = {
            "task_id": task_id,
            "agent_type": agent_type,
            "status": status,
        }
        if progress is not None:
            payload["progress"] = progress
        if scope is not None:
            payload["scope"] = scope
        if notes is not None:
            payload["notes"] = notes
        if conv_id is not None:
            payload["conv_id"] = conv_id
        if model is not None:
            payload["model"] = model
        if complexity is not None:
            payload["complexity"] = complexity
        if depends_on is not None:
            payload["depends_on"] = depends_on
        if parallel_group is not None:
            payload["parallel_group"] = parallel_group
        if input_tokens is not None:
            payload["input_tokens"] = input_tokens
        if output_tokens is not None:
            payload["output_tokens"] = output_tokens
        if cache_tokens is not None:
            payload["cache_tokens"] = cache_tokens
        if reasoning_effort is not None:
            payload["reasoning_effort"] = reasoning_effort

        return self._post("/api/tasks", payload)

    def kill_task(self, task_id: str, reason: Optional[str] = None) -> dict:
        """Kill or cancel a running task via the Orchestrator."""
        payload = {"task_id": task_id}
        if reason:
            payload["reason"] = reason
        return self._post("/api/tasks/kill", payload)

    def log(
        self,
        task_id: str,
        agent_type: str,
        message: str,
        level: str = "info",
    ) -> dict:
        """Append a log event to the Orchestrator dashboard."""
        payload = {
            "task_id": task_id,
            "agent_type": agent_type,
            "level": level,
            "message": message,
        }
        return self._post("/api/logs", payload)

    def get_state(self) -> dict:
        """Retrieve full state snapshot (tasks, logs, metrics)."""
        return self._get("/api/state")

    def reset(self) -> dict:
        """Reset state in the Orchestrator dashboard."""
        return self._post("/api/reset", {})

    def list_models(self) -> dict:
        """Retrieve registered models, pricing, and capabilities (GET /api/models)."""
        return self._get("/api/models")

    def recommend_model(
        self,
        agent_type: str,
        complexity: str = "medium",
        scope: str = "",
        file_count: int = 0,
        has_security_impact: bool = False,
        budget_mode: str = "balanced",
        retry_count: int = 0,
        desktop_available: Optional[bool] = None,
        read_only: bool = False,
        prefer_desktop: bool = False,
        desktop_target_share: float = DEFAULT_DESKTOP_TARGET_SHARE,
        desktop_queue_busy: Optional[bool] = None,
        opencode_available: Optional[bool] = None,
        prefer_opencode: bool = False,
        opencode_target_share: float = DEFAULT_OPENCODE_TARGET_SHARE,
        opencode_queue_busy: Optional[bool] = None,
        current_opencode_share: Optional[float] = None,
        opencode_model: Optional[str] = None,
        **kwargs,
    ) -> dict:
        """Call POST /api/router/recommend to dynamically recommend model and reasoning effort."""
        files = kwargs.get("files", file_count)
        sec_impact = kwargs.get("security_impact", has_security_impact)
        retries = kwargs.get("retries", retry_count)
        desk_avail = kwargs.get("desktop_available", desktop_available)
        ro = kwargs.get("read_only", read_only)
        pref_desk = kwargs.get("prefer_desktop", prefer_desktop)
        target_share = kwargs.get("target_desktop_share", desktop_target_share)
        queue_busy = kwargs.get("queue_busy", desktop_queue_busy)
        oc_avail = kwargs.get("opencode_available", opencode_available)
        pref_oc = kwargs.get("prefer_opencode", prefer_opencode)
        oc_target = kwargs.get("target_opencode_share", opencode_target_share)
        oc_busy = kwargs.get("opencode_queue_busy", opencode_queue_busy)
        payload: dict[str, Any] = {
            "agent_type": agent_type,
            "complexity": complexity,
            "scope": scope,
            "file_count": files,
            "has_security_impact": sec_impact,
            "budget_mode": budget_mode,
            "retry_count": retries,
            "desktop_target_share": float(target_share if target_share is not None else DEFAULT_DESKTOP_TARGET_SHARE),
            "opencode_target_share": float(oc_target if oc_target is not None else DEFAULT_OPENCODE_TARGET_SHARE),
        }
        if desk_avail is not None:
            payload["desktop_available"] = bool(desk_avail)
        if queue_busy is not None:
            payload["desktop_queue_busy"] = bool(queue_busy)
        if oc_avail is not None:
            payload["opencode_available"] = bool(oc_avail)
        if oc_busy is not None:
            payload["opencode_queue_busy"] = bool(oc_busy)
        if current_opencode_share is not None:
            payload["current_opencode_share"] = float(current_opencode_share)
        if opencode_model:
            payload["opencode_model"] = str(opencode_model)
        if ro:
            payload["read_only"] = True
        if pref_desk:
            payload["prefer_desktop"] = True
        if pref_oc:
            payload["prefer_opencode"] = True
        return self._post("/api/router/recommend", payload)

    def recommend(
        self,
        agent_type: str,
        complexity: str = "medium",
        scope: str = "",
        files: int = 0,
        security_impact: bool = False,
        budget_mode: str = "balanced",
        retry_count: int = 0,
        desktop_available: Optional[bool] = None,
        read_only: bool = False,
        prefer_desktop: bool = False,
        desktop_target_share: float = DEFAULT_DESKTOP_TARGET_SHARE,
        desktop_queue_busy: Optional[bool] = None,
        opencode_available: Optional[bool] = None,
        prefer_opencode: bool = False,
        opencode_target_share: float = DEFAULT_OPENCODE_TARGET_SHARE,
        opencode_queue_busy: Optional[bool] = None,
        current_opencode_share: Optional[float] = None,
        opencode_model: Optional[str] = None,
        **kwargs,
    ) -> dict:
        """Alias for recommend_model matching plan specification."""
        file_count = kwargs.pop("file_count", files)
        has_sec = kwargs.pop("has_security_impact", security_impact)
        retries = kwargs.pop("retries", retry_count)
        desk_avail = kwargs.pop("desktop_available", desktop_available)
        ro = kwargs.pop("read_only", read_only)
        pref_desk = kwargs.pop("prefer_desktop", prefer_desktop)
        target_share = kwargs.pop("target_desktop_share", desktop_target_share)
        queue_busy = kwargs.pop("queue_busy", desktop_queue_busy)
        oc_avail = kwargs.pop("opencode_available", opencode_available)
        pref_oc = kwargs.pop("prefer_opencode", prefer_opencode)
        oc_target = kwargs.pop("target_opencode_share", opencode_target_share)
        oc_busy = kwargs.pop("opencode_queue_busy", opencode_queue_busy)
        return self.recommend_model(
            agent_type=agent_type,
            complexity=complexity,
            scope=scope,
            file_count=file_count,
            has_security_impact=has_sec,
            budget_mode=budget_mode,
            retry_count=retries,
            desktop_available=desk_avail,
            read_only=ro,
            prefer_desktop=pref_desk,
            desktop_target_share=target_share,
            desktop_queue_busy=queue_busy,
            opencode_available=oc_avail,
            prefer_opencode=pref_oc,
            opencode_target_share=oc_target,
            opencode_queue_busy=oc_busy,
            current_opencode_share=current_opencode_share,
            opencode_model=opencode_model,
            **kwargs,
        )

    def allocate_dag(
        self,
        tasks: Optional[List[Dict[str, Any]]] = None,
        desktop_available: Optional[bool] = None,
        desktop_target_share: float = DEFAULT_DESKTOP_TARGET_SHARE,
        apply: bool = False,
        budget_mode: str = "balanced",
        desktop_queue_busy: Optional[bool] = None,
        opencode_available: Optional[bool] = None,
        opencode_target_share: float = DEFAULT_OPENCODE_TARGET_SHARE,
        opencode_model: Optional[str] = None,
    ) -> dict:
        """Allocate pending DAG tasks across Gemini Desktop App, OpenCode Go CLI, and AGY API models."""
        if tasks is None:
            state = self.get_state()
            if isinstance(state, dict) and "error" in state:
                return state
            raw_tasks = state.get("tasks", []) if isinstance(state, dict) else []
            if isinstance(raw_tasks, dict):
                raw_tasks = list(raw_tasks.values())
            task_list = [
                t for t in raw_tasks
                if isinstance(t, dict) and str(t.get("status", "pending")).lower() == "pending"
            ]
        else:
            task_list = list(tasks)

        payload: dict[str, Any] = {
            "tasks": task_list,
            "desktop_target_share": float(desktop_target_share if desktop_target_share is not None else DEFAULT_DESKTOP_TARGET_SHARE),
            "opencode_target_share": float(opencode_target_share if opencode_target_share is not None else DEFAULT_OPENCODE_TARGET_SHARE),
            "apply": bool(apply),
            "budget_mode": budget_mode,
        }
        if desktop_available is not None:
            payload["desktop_available"] = bool(desktop_available)
        if desktop_queue_busy is not None:
            payload["desktop_queue_busy"] = bool(desktop_queue_busy)
        if opencode_available is not None:
            payload["opencode_available"] = bool(opencode_available)
        if opencode_model:
            payload["opencode_model"] = str(opencode_model)

        return self._post("/api/router/allocate-dag", payload)

    def get_ready_tasks(self) -> dict:
        """Retrieve ready and unblocked tasks from the DAG Ready Queue (GET /api/dag/ready)."""
        return self._get("/api/dag/ready")

    def next_ready(self) -> dict:
        """Call GET /api/dag/ready to retrieve ready and unblocked tasks."""
        return self.get_ready_tasks()

    def get_model_analytics(self) -> dict:
        """Retrieve per-model token consumption and financial spend breakdown (GET /api/analytics/models)."""
        return self._get("/api/analytics/models")

    def export_audit(
        self,
        fmt: Optional[str] = None,
        format: Optional[str] = None,
        out_path: Optional[str] = None,
        output: Optional[str] = None,
    ) -> Union[str, dict]:
        """Fetch audit report from GET /api/audit/export?format=... and optionally write to file.

        Supports format/fmt='markdown' or 'json'.
        """
        export_format = (format or fmt or "markdown").lower()
        target_path = out_path or output
        url = f"{self.base_url}/api/audit/export?format={export_format}"
        req = urllib.request.Request(url, headers=self._auth_headers(), method="GET")
        try:
            with urllib.request.urlopen(req, timeout=15) as res:
                content = res.read().decode("utf-8")
                if export_format == "json":
                    try:
                        data = json.loads(content)
                    except json.JSONDecodeError:
                        data = content
                else:
                    data = content
        except urllib.error.URLError as e:
            return {"error": f"Failed to export audit from Orchestrator at {url}: {e}"}

        if target_path:
            try:
                parent_dir = os.path.dirname(target_path)
                if parent_dir and not os.path.exists(parent_dir):
                    os.makedirs(parent_dir, exist_ok=True)
                with open(target_path, "w", encoding="utf-8") as f:
                    if isinstance(data, (dict, list)):
                        f.write(json.dumps(data, indent=2))
                    else:
                        f.write(str(data))
            except Exception as e:
                return {"error": f"Failed to write audit report to {target_path}: {e}"}

        return data

    def desktop_status(
        self,
        driver: str = "auto",
        target_os: str = "auto",
        app_path: Optional[str] = None,
        os_override: Optional[str] = None,
    ) -> dict:
        """Probe cross-platform Gemini Desktop App readiness and driver health (GET /api/desktop/status)."""
        eff_driver = _normalize_desktop_driver(driver)
        eff_os = (os_override if os_override is not None else target_os) or "auto"
        params: dict[str, str] = {
            "driver": eff_driver,
            "target_os": eff_os,
        }
        if app_path:
            params["app_path"] = app_path
        query = urllib.parse.urlencode(params)
        return self._get(f"/api/desktop/status?{query}", timeout=15)

    def desktop_dispatch(
        self,
        prompt: str,
        task_id: Optional[str] = None,
        driver: str = "auto",
        timeout_sec: int = 240,
        output_path: Optional[str] = None,
        redact_secrets: bool = True,
        strict_secrets: bool = False,
        restore_clipboard: bool = True,
        new_chat: bool = True,
        async_mode: bool = False,
        target_os: str = "auto",
        app_path: Optional[str] = None,
        metadata: Optional[dict] = None,
        job_id: Optional[str] = None,
        mode: str = "task",
        workspace_path: Optional[str] = None,
        no_workspace: bool = False,
        background: bool = True,
        allow_edits: bool = False,
    ) -> dict:
        """Dispatch a bounded prompt to the local Gemini Desktop Worker (POST /api/desktop/dispatch)."""
        eff_mode = (mode or "task").strip().lower() or "task"
        eff_workspace = None if no_workspace else workspace_path
        payload: dict[str, Any] = {
            "prompt": prompt,
            "driver": _normalize_desktop_driver(driver),
            "target_os": target_os or "auto",
            "timeout_sec": int(timeout_sec),
            "redact_secrets": bool(redact_secrets),
            "strict_secrets": bool(strict_secrets),
            "restore_clipboard": bool(restore_clipboard),
            "new_chat": bool(new_chat),
            "async_mode": bool(async_mode),
            "mode": eff_mode,
            "workspace_path": eff_workspace,
            "no_workspace": bool(no_workspace),
            "background": bool(background),
            "allow_edits": bool(allow_edits),
        }
        if task_id is not None:
            payload["task_id"] = task_id
        if output_path is not None:
            payload["output_path"] = output_path
        if app_path is not None:
            payload["app_path"] = app_path
        if metadata is not None:
            payload["metadata"] = metadata
        if job_id is not None:
            payload["job_id"] = job_id

        req_timeout = 15 if async_mode else max(30, int(timeout_sec) + 20)
        return self._post("/api/desktop/dispatch", payload, timeout=req_timeout)

    def desktop_jobs(
        self,
        job_id: Optional[str] = None,
        status: Optional[str] = None,
        limit: int = 50,
    ) -> dict:
        """List queued, running, or completed desktop worker jobs (GET /api/desktop/jobs)."""
        params: dict[str, Any] = {"limit": int(limit)}
        if job_id:
            params["job_id"] = job_id
        if status:
            params["status"] = status
        query = urllib.parse.urlencode(params)
        return self._get(f"/api/desktop/jobs?{query}")

    def desktop_cancel(self, job_id: str) -> dict:
        """Cancel a queued or running desktop worker job (POST /api/desktop/cancel)."""
        return self._post("/api/desktop/cancel", {"job_id": job_id})

    # ------------------------------------------------------------------
    # OpenCode Go CLI Channel SDK
    # ------------------------------------------------------------------

    def opencode_status(self) -> dict:
        """Probe local OpenCode CLI readiness, Go allowance, queue and share (GET /api/opencode/status)."""
        return self._get("/api/opencode/status", timeout=15)

    def opencode_dispatch(
        self,
        prompt: str,
        model: Optional[str] = None,
        reasoning_effort: Optional[str] = None,
        task_id: Optional[str] = None,
        timeout_sec: int = 600,
        output_path: Optional[str] = None,
        redact_secrets: bool = True,
        strict_secrets: bool = False,
        async_mode: bool = True,
        workspace_path: Optional[str] = None,
        metadata: Optional[dict] = None,
        job_id: Optional[str] = None,
    ) -> dict:
        """Dispatch a prompt to the local OpenCode CLI worker (POST /api/opencode/dispatch)."""
        payload: dict[str, Any] = {
            "prompt": prompt,
            "timeout_sec": int(timeout_sec),
            "redact_secrets": bool(redact_secrets),
            "strict_secrets": bool(strict_secrets),
            "async_mode": bool(async_mode),
        }
        if model:
            payload["model"] = str(model)
        if reasoning_effort:
            payload["reasoning_effort"] = str(reasoning_effort)
        if task_id is not None:
            payload["task_id"] = task_id
        if output_path is not None:
            payload["output_path"] = output_path
        if workspace_path is not None:
            payload["workspace_path"] = workspace_path
        if metadata is not None:
            payload["metadata"] = metadata
        if job_id is not None:
            payload["job_id"] = job_id
        req_timeout = 15 if async_mode else max(30, int(timeout_sec) + 20)
        return self._post("/api/opencode/dispatch", payload, timeout=req_timeout)

    def opencode_jobs(
        self,
        job_id: Optional[str] = None,
        status: Optional[str] = None,
        limit: int = 50,
    ) -> dict:
        """List queued, running, or completed OpenCode CLI jobs (GET /api/opencode/jobs)."""
        params: dict[str, Any] = {"limit": int(limit)}
        if job_id:
            params["job_id"] = job_id
        if status:
            params["status"] = status
        query = urllib.parse.urlencode(params)
        return self._get(f"/api/opencode/jobs?{query}")

    def opencode_cancel(self, job_id: str) -> dict:
        """Cancel a queued or running OpenCode CLI job (POST /api/opencode/cancel)."""
        return self._post("/api/opencode/cancel", {"job_id": job_id})

    def preflight(
        self,
        auto_start: bool = True,
        tasks: Optional[List[Dict[str, Any]]] = None,
        target_desktop_share: float = DEFAULT_DESKTOP_TARGET_SHARE,
        apply: bool = False,
        driver: str = "auto",
        target_os: str = "auto",
        wait_timeout: float = 2.0,
        server_script: Optional[str] = None,
        db_path: Optional[str] = None,
        workspace: str = ".",
        no_desktop: bool = False,
        opencode_available: Optional[bool] = None,
        no_opencode: bool = False,
        target_opencode_share: float = DEFAULT_OPENCODE_TARGET_SHARE,
        budget_mode: str = "balanced",
        opencode_model: Optional[str] = None,
    ) -> dict:
        """Run Turn-1 /orchestrator pre-flight: ensure server health, probe Gemini Desktop and OpenCode CLI readiness, and emit a 4-mode execution plan."""
        client_cmd = _resolve_client_command_path()
        ws_display = workspace or "."
        eff_driver = _normalize_desktop_driver(driver)
        eff_budget_mode = (budget_mode or "balanced").strip().lower() or "balanced"
        eff_desktop_share = _clamp_share_ratio(target_desktop_share, DEFAULT_DESKTOP_TARGET_SHARE)
        eff_opencode_share = _clamp_share_ratio(target_opencode_share, DEFAULT_OPENCODE_TARGET_SHARE)
        clean_oc_model = str(opencode_model).strip() if opencode_model and str(opencode_model).strip() else None

        status_res = self.desktop_status(driver=eff_driver, target_os=target_os)
        is_conn_err = (
            isinstance(status_res, dict)
            and "error" in status_res
            and "Failed to connect" in str(status_res.get("error", ""))
        )
        server_reachable = not is_conn_err
        auto_started = False

        if not server_reachable and auto_start:
            is_local, port = _is_local_orchestrator_url(self.base_url)
            srv_path = _find_server_script(server_script)
            if is_local and srv_path:
                cmd = [sys.executable, srv_path, "--port", str(port)]
                resolved_db = db_path or os.environ.get("ORCHESTRATOR_DB") or os.path.join(
                    os.path.dirname(srv_path), "orchestrator.db"
                )
                if resolved_db:
                    cmd.extend(["--db", resolved_db])
                try:
                    subprocess.Popen(
                        cmd,
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                        stdin=subprocess.DEVNULL,
                        start_new_session=True,
                    )
                    deadline = time.monotonic() + max(0.2, float(wait_timeout))
                    while time.monotonic() < deadline:
                        probe = self._get("/api/state", timeout=1)
                        if isinstance(probe, dict) and "error" not in probe:
                            server_reachable = True
                            auto_started = True
                            break
                        time.sleep(0.15)
                except OSError:
                    pass
                if server_reachable:
                    status_res = self.desktop_status(driver=eff_driver, target_os=target_os)

        desk_info = status_res.get("desktop") or {} if isinstance(status_res, dict) else {}
        desk_share = status_res.get("desktop_share") or {} if isinstance(status_res, dict) else {}
        perms = desk_info.get("permissions") or {}
        screen_lock = perms.get("screen_lock")

        if eff_budget_mode == "api_only":
            desktop_ready = False
            reason = "Pure API mode explicitly forced (--budget-mode api_only)"
        elif no_desktop:
            desktop_ready = False
            reason = "Pure API mode explicitly forced (--no-desktop / --api-only)"
        elif not server_reachable or (isinstance(status_res, dict) and "error" in status_res and "desktop" not in status_res):
            desktop_ready = False
            reason = (
                str(status_res.get("error"))
                if isinstance(status_res, dict) and status_res.get("error")
                else f"Orchestrator server at {self.base_url} is unreachable"
            )
        else:
            if "desktop_ready" in desk_share:
                desktop_ready = bool(desk_share["desktop_ready"]) and screen_lock != "locked"
            else:
                desktop_ready = bool(desk_info.get("ready", False)) and screen_lock != "locked"

            if desktop_ready:
                reason = (
                    f"Gemini Desktop App ready via driver={desk_info.get('driver_name', 'auto')} "
                    f"(accessibility={perms.get('accessibility', 'granted')}, "
                    f"screen_lock={screen_lock or 'unlocked'})"
                )
            else:
                reasons: List[str] = []
                if screen_lock == "locked":
                    reasons.append("screen_lock=locked")
                if not desk_info.get("app_detected", True):
                    reasons.append("Gemini Desktop App not detected")
                if perms.get("accessibility") and perms.get("accessibility") != "granted":
                    reasons.append(f"accessibility={perms.get('accessibility')}")
                for warn in (desk_info.get("warnings") or []):
                    if warn and warn not in reasons:
                        reasons.append(str(warn))
                reason = "; ".join(reasons) or "Gemini Desktop App unavailable or not ready"

        # Probe OpenCode Go CLI channel readiness (online via server, or offline local CLI fallback)
        oc_status_res: dict = {}
        opencode_ready = False
        opencode_disabled = bool(no_opencode or opencode_available is False or eff_budget_mode == "api_only")
        if not opencode_disabled:
            if server_reachable:
                oc_probe = self.opencode_status()
                if isinstance(oc_probe, dict) and "error" not in oc_probe:
                    oc_status_res = oc_probe
                    oc_info = oc_probe.get("opencode") or {}
                    opencode_ready = _is_opencode_ready_info(oc_info)
                if opencode_available is True:
                    opencode_ready = True
            else:
                local_oc = _probe_local_opencode()
                if isinstance(local_oc, dict):
                    opencode_ready = _is_opencode_ready_info(local_oc)
                    local_totals = _resolve_allowance_totals(
                        totals_candidate=local_oc.get("allowance_totals"),
                        per_model_dict=local_oc.get("allowance"),
                        fallback_model_count=local_oc.get("models_count") or 0,
                    )
                    oc_status_res = {
                        "status": "ok",
                        "opencode": local_oc,
                        "opencode_share": {
                            "target_share": float(eff_opencode_share),
                            "current_share": 0.0,
                            "eligible_tasks": 0,
                            "opencode_tasks": 0,
                            "opencode_ready": opencode_ready,
                        },
                        "allowance_totals": local_totals,
                        "plan": local_totals["plan"],
                        "offline_probe": True,
                    }
                if opencode_available is True:
                    opencode_ready = True

        oc_info_dict = oc_status_res.get("opencode") if isinstance(oc_status_res, dict) else {}
        if not isinstance(oc_info_dict, dict):
            oc_info_dict = {}
        oc_totals = _resolve_allowance_totals(
            totals_candidate=(oc_status_res.get("allowance_totals") if isinstance(oc_status_res, dict) else None)
            or oc_info_dict.get("allowance_totals"),
            per_model_dict=(oc_status_res.get("allowance") if isinstance(oc_status_res, dict) else None)
            or oc_info_dict.get("allowance"),
            plan=oc_status_res.get("plan") if isinstance(oc_status_res, dict) else None,
            fallback_model_count=oc_info_dict.get("models_count") or 0,
        )
        oc_max_conc = int(oc_info_dict.get("max_concurrency") or _default_opencode_concurrency())
        oc_plan = oc_totals["plan"]
        oc_local_build = _resolve_local_build_model_from_oc_info(oc_info_dict, oc_status_res)

        allocation: Optional[dict] = None
        channel_a_tasks: List[Dict[str, Any]] = []
        channel_b_tasks: List[Dict[str, Any]] = []
        opencode_tasks: List[Dict[str, Any]] = []
        pending_count = 0

        if server_reachable:
            task_list: Optional[List[Dict[str, Any]]] = None
            if tasks is not None:
                task_list = list(tasks)
                pending_count = len(task_list)
            else:
                state_res = self.get_state()
                if isinstance(state_res, dict) and "error" not in state_res:
                    raw_tasks = state_res.get("tasks", [])
                    if isinstance(raw_tasks, dict):
                        raw_tasks = list(raw_tasks.values())
                    pending_tasks = [
                        t for t in raw_tasks
                        if isinstance(t, dict) and str(t.get("status", "")).lower() == "pending"
                    ]
                    pending_count = len(pending_tasks)
                    if pending_tasks:
                        task_list = pending_tasks

            if task_list:
                allocation = self.allocate_dag(
                    tasks=task_list,
                    desktop_available=desktop_ready,
                    desktop_target_share=eff_desktop_share,
                    apply=apply,
                    budget_mode=eff_budget_mode,
                    opencode_available=opencode_ready,
                    opencode_target_share=eff_opencode_share,
                    opencode_model=clean_oc_model,
                )

        if isinstance(allocation, dict) and allocation.get("allocations"):
            for item in allocation["allocations"]:
                assigned_model = str(item.get("assigned_model") or item.get("model") or "")
                tid = str(item.get("task_id") or "")
                agent = str(item.get("agent_type") or "builder")
                entry = dict(item)
                if assigned_model.lower() == "gemini-desktop-app":
                    allow_edits = bool(item.get("allow_edits", False))
                    entry["channel"] = "A"
                    entry["dispatch_via"] = "run_command"
                    entry["wait_ms_before_async"] = 500
                    entry["suggested_command"] = _format_desktop_ask_command(
                        client_cmd=client_cmd,
                        task_id=tid,
                        agent_type=agent,
                        workspace=ws_display,
                        allow_edits=allow_edits,
                    )
                    channel_a_tasks.append(entry)
                elif str(item.get("execution_mode", "")).lower() == "opencode_cli" or _is_opencode_channel_model(assigned_model):
                    effort = entry.get("reasoning_effort")
                    entry["channel"] = "C"
                    entry["dispatch_via"] = "opencode_cli"
                    entry["wait_ms_before_async"] = 500
                    entry["suggested_command"] = _format_opencode_dispatch_command(
                        client_cmd=client_cmd,
                        task_id=tid,
                        agent_type=agent,
                        model=assigned_model,
                        reasoning_effort=str(effort) if effort else None,
                        workspace=ws_display,
                        sync=True,
                    )
                    opencode_tasks.append(entry)
                else:
                    entry["channel"] = "B"
                    entry["dispatch_via"] = "invoke_subagent"
                    entry["invoke_subagent_model"] = _map_api_model_to_invoke_subagent(assigned_model)
                    channel_b_tasks.append(entry)

        channel_a_directive = (
            {
                "engine": "gemini-desktop-app",
                "target_share": round(eff_desktop_share, 4),
                "tool": "run_command",
                "wait_ms_before_async": 500,
                "roles": [
                    "spec-engineer",
                    "task-planner",
                    "code-reviewer",
                    "doc-generator",
                    "performance-auditor",
                    "debugger",
                    "primary_heavy_builder_max_1_per_parallel_group",
                ],
                "command_template": _format_desktop_ask_command(
                    client_cmd=client_cmd,
                    task_id="<TASK_ID>",
                    agent_type="<ROLE>",
                    workspace=ws_display,
                    allow_edits=False,
                ),
                "command_template_mutating": _format_desktop_ask_command(
                    client_cmd=client_cmd,
                    task_id="<TASK_ID>",
                    agent_type="builder",
                    workspace=ws_display,
                    allow_edits=True,
                ),
            }
            if desktop_ready
            else None
        )
        channel_c_directive = (
            _build_channel_c_directive(
                client_cmd=client_cmd,
                ws_display=ws_display,
                target_opencode_share=eff_opencode_share,
                max_concurrency=oc_max_conc,
                plan=oc_plan,
                opencode_model=clean_oc_model,
                local_build_model=oc_local_build,
            )
            if opencode_ready
            else None
        )

        if eff_budget_mode == "api_only":
            execution_mode = "API_ONLY_100"
            execution_banner = (
                "EXECUTION_MODE: API_ONLY_100 "
                "(Desktop App & OpenCode Unavailable — 100% AGY Subagents)"
            )
            ch_b_target = 1.0
            ch_b_roles = [
                "security-auditor",
                "spec-engineer",
                "task-planner",
                "code-reviewer",
                "debugger",
                "builder (>=4 files)",
            ]
        elif desktop_ready and opencode_ready:
            execution_mode = "TRIPLE_CHANNEL"
            execution_banner = (
                "EXECUTION_MODE: TRIPLE_CHANNEL "
                "(Desktop 60% + OpenCode 45% + AGY Subagents)"
            )
            ch_b_target = round(max(0.0, 1.0 - eff_desktop_share) * max(0.0, 1.0 - eff_opencode_share), 4)
            ch_b_roles = [
                "builder (<=3 files sibling)",
                "test-engineer",
                "scout",
                "security-auditor (Rule 1)",
                "critical complexity",
                "CB Stage 1/2/3",
            ]
        elif desktop_ready:
            execution_mode = "HYBRID_60_DESKTOP"
            execution_banner = (
                "EXECUTION_MODE: HYBRID_60_DESKTOP "
                "(Gemini Desktop App Ready — Target 60% Desktop / 40% AGY)"
            )
            ch_b_target = round(max(0.0, 1.0 - eff_desktop_share), 4)
            ch_b_roles = [
                "builder (<=3 files sibling)",
                "test-engineer",
                "scout",
                "security-auditor (Rule 1)",
                "critical complexity",
                "CB Stage 2/3",
            ]
        elif opencode_ready:
            execution_mode = "HYBRID_OPENCODE"
            execution_banner = (
                "EXECUTION_MODE: HYBRID_OPENCODE "
                "(OpenCode CLI ~45% + AGY Subagents ~55% Parallel)"
            )
            ch_b_target = round(max(0.0, 1.0 - eff_opencode_share), 4)
            ch_b_roles = [
                "security-auditor (Rule 1)",
                "spec-engineer",
                "task-planner",
                "code-reviewer",
                "debugger",
                "builder (>=4 files)",
                "builder (<=3 files -> inherit)",
                "test-engineer (-> inherit)",
            ]
        else:
            execution_mode = "API_ONLY_100"
            execution_banner = (
                "EXECUTION_MODE: API_ONLY_100 "
                "(Desktop App & OpenCode Unavailable — 100% AGY Subagents)"
            )
            ch_b_target = 1.0
            ch_b_roles = [
                "security-auditor",
                "spec-engineer",
                "task-planner",
                "code-reviewer",
                "debugger",
                "builder (>=4 files)",
            ]

        directives = {
            "channel_a": channel_a_directive,
            "channel_b": {
                "engine": "agy_subagents",
                "target_share": ch_b_target,
                "tool": "invoke_subagent",
                "pro_roles": ch_b_roles,
            },
            "channel_c": channel_c_directive,
        }

        return {
            "status": "ok",
            "server_url": self.base_url,
            "server_reachable": server_reachable,
            "server_auto_started": auto_started,
            "desktop_ready": desktop_ready,
            "execution_mode": execution_mode,
            "execution_banner": execution_banner,
            "target_desktop_share": float(eff_desktop_share),
            "reason": reason,
            "workspace": ws_display,
            "client_script": client_cmd,
            "pending_task_count": pending_count,
            "desktop_status": status_res if isinstance(status_res, dict) else {},
            "desktop_share": desk_share,
            "channel_a_tasks": channel_a_tasks,
            "channel_b_tasks": channel_b_tasks,
            "opencode_tasks": opencode_tasks,
            "opencode_ready": opencode_ready,
            "opencode_disabled": opencode_disabled,
            "opencode_max_concurrency": oc_max_conc,
            "opencode_plan": oc_plan,
            "opencode_local_build_model": oc_local_build,
            "target_opencode_share": float(eff_opencode_share),
            "opencode_share": (oc_status_res.get("opencode_share") or {}) if isinstance(oc_status_res, dict) else {},
            "opencode_status": oc_status_res if isinstance(oc_status_res, dict) else {},
            "budget_mode": eff_budget_mode,
            "opencode_model": clean_oc_model,
            "allocation": allocation,
            "directives": directives,
        }


def auto_detect_tokens_and_conv(conv_id=None, in_tok=None, out_tok=None, cache_tok=None):
    """Auto-detect current Antigravity conversation ID and token metrics if not explicitly provided."""
    brain_dir = os.path.expanduser("~/.gemini/antigravity/brain")
    if not conv_id:
        conv_id = os.environ.get("AGY_CONVERSATION_ID")
    if not conv_id and os.path.isdir(brain_dir):
        candidates = []
        try:
            for entry in os.scandir(brain_dir):
                if entry.is_dir() and entry.name != "tempmediaStorage":
                    t_path = os.path.join(entry.path, ".system_generated", "logs", "transcript.jsonl")
                    if os.path.isfile(t_path):
                        candidates.append((os.path.getmtime(t_path), entry.name, t_path))
            if candidates:
                candidates.sort(key=lambda x: x[0], reverse=True)
                conv_id = candidates[0][1]
        except Exception:
            pass

    if (in_tok is None or out_tok is None or cache_tok is None) and conv_id and os.path.isdir(brain_dir):
        t_path = os.path.join(brain_dir, conv_id, ".system_generated", "logs", "transcript.jsonl")
        if os.path.isfile(t_path):
            calc_in, calc_out, calc_cache = 0, 0, 0
            try:
                with open(t_path, "r", encoding="utf-8") as f:
                    for line in f:
                        try:
                            d = json.loads(line)
                            calc_in += d.get("input_tokens", 0)
                            calc_out += d.get("output_tokens", 0)
                            calc_cache += d.get("cache_read_tokens", 0)
                        except Exception:
                            pass
                if in_tok is None:
                    in_tok = calc_in
                if out_tok is None:
                    out_tok = calc_out
                if cache_tok is None:
                    cache_tok = calc_cache
            except Exception:
                pass

    return conv_id, in_tok, out_tok, cache_tok


def main():
    parser = argparse.ArgumentParser(description="Multi-Agent Orchestrator CLI")
    parser.add_argument(
        "--url",
        type=str,
        default=DEFAULT_BASE_URL,
        help=f"Orchestrator base URL (default: {DEFAULT_BASE_URL})",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    # update
    update_parser = subparsers.add_parser("update", help="Update or create a task")
    update_parser.add_argument("--task", required=True, help="Task ID (e.g. TASK-01)")
    update_parser.add_argument("--agent", required=True, help="Agent persona name (e.g. builder, reviewer)")
    update_parser.add_argument(
        "--status",
        required=True,
        choices=["pending", "running", "completed", "blocked", "failed"],
        help="Task status",
    )
    update_parser.add_argument("--progress", type=int, default=None, help="Task progress percentage (0-100)")
    update_parser.add_argument("--scope", type=str, default=None, help="Task scope or description")
    update_parser.add_argument("--notes", type=str, default=None, help="Additional notes or status update")
    update_parser.add_argument("--conv-id", type=str, default=None, help="Subagent conversation ID")
    update_parser.add_argument(
        "--model",
        type=str,
        default=None,
        help=(
            "Assigned Model (e.g. gemini-4-neon, neon, gemini-4-carbon, carbon, "
            "gemini-4-helium, helium, opencode-go/glm-5.3, opencode-go/kimi-k3.1-pro, "
            "opencode-go/deepseek-v4-pro, opencode-go/deepseek-v4.1-flash, "
            "opencode-go/glm-5.3-flash, opencode-go/hy4-flash, gemini-desktop-app)"
        ),
    )
    update_parser.add_argument(
        "--reasoning-effort",
        "--effort",
        dest="reasoning_effort",
        type=str,
        default=None,
        choices=["none", "minimal", "low", "medium", "high", "xhigh", "max"],
        help="Tunable reasoning effort for models supporting reasoning depth (none, minimal, low, medium, high, xhigh, max)",
    )
    update_parser.add_argument(
        "--complexity",
        "--tier",
        dest="complexity",
        type=str,
        default=None,
        choices=["low", "medium", "high", "critical"],
        help="Task complexity tier (low, medium, high, critical)",
    )
    update_parser.add_argument(
        "--depends-on",
        type=str,
        default=None,
        help="Comma-separated prerequisite task IDs that must complete before this task (e.g. TASK-01,TASK-02)",
    )
    update_parser.add_argument(
        "--group",
        "--parallel-group",
        dest="parallel_group",
        type=str,
        default=None,
        help="Parallel execution group tag (e.g. BUILD-PARALLEL, AUDIT-FANOUT)",
    )
    update_parser.add_argument("--input-tokens", type=int, default=None, help="Input (prompt) tokens consumed")
    update_parser.add_argument("--output-tokens", type=int, default=None, help="Output (completion) tokens generated")
    update_parser.add_argument("--cache-tokens", type=int, default=None, help="Context cache read tokens")

    # log
    log_parser = subparsers.add_parser("log", help="Append a log message")
    log_parser.add_argument("--task", default="GENERAL", help="Task ID")
    log_parser.add_argument("--agent", default="system", help="Agent persona name")
    log_parser.add_argument("--message", required=True, help="Log message text")
    log_parser.add_argument(
        "--level",
        default="info",
        choices=["info", "warn", "error", "thought"],
        help="Log severity level",
    )

    # kill
    kill_parser = subparsers.add_parser("kill", help="Kill or cancel an active task/agent")
    kill_parser.add_argument("--task", required=True, help="Task ID to cancel/kill")
    kill_parser.add_argument("--reason", default="Killed by user CLI", help="Optional reason for cancellation")

    # state
    subparsers.add_parser("state", help="Get current orchestrator state")

    # reset
    subparsers.add_parser("reset", help="Reset all orchestrator tasks and logs")

    # models
    models_parser = subparsers.add_parser(
        "models",
        aliases=["list-models", "model-list"],
        help="List registered models, pricing, and capabilities",
    )
    models_parser.add_argument("--json", action="store_true", help="Output raw JSON response")
    models_parser.add_argument(
        "--format",
        choices=["json", "text"],
        default="json",
        help="Output format (json, text, default: json)",
    )

    # recommend
    recommend_parser = subparsers.add_parser(
        "recommend",
        help="Recommend optimal model and reasoning effort via Smart Router",
    )
    recommend_parser.add_argument(
        "--agent",
        required=True,
        help="Agent persona name (e.g. security-auditor, spec-engineer, task-planner, code-reviewer, builder, test-engineer)",
    )
    recommend_parser.add_argument(
        "--complexity",
        type=str,
        default="medium",
        choices=["low", "medium", "high", "critical"],
        help="Task complexity tier (low, medium, high, critical, default: medium)",
    )
    recommend_parser.add_argument("--scope", type=str, default="", help="Task scope description")
    recommend_parser.add_argument("--files", "--file-count", dest="files", type=int, default=0, help="Number of files to be modified")
    recommend_parser.add_argument(
        "--security-impact",
        "--has-security-impact",
        dest="security_impact",
        action="store_true",
        help="Flag if task has cybersecurity or vulnerability impact",
    )
    recommend_parser.add_argument(
        "--budget-mode",
        type=str,
        default="balanced",
        choices=list(_BUDGET_MODE_CHOICES),
        help=f"Routing optimization mode ({', '.join(_BUDGET_MODE_CHOICES)}; default: balanced)",
    )
    recommend_parser.add_argument(
        "--retry-count",
        "--retries",
        dest="retry_count",
        type=int,
        default=0,
        help="Prior failure retry count for 3-Stage Circuit Breaker (0=Helium, 1=Helium xhigh, 2=Neon high, 3+=Carbon high, default: 0)",
    )
    rec_desktop_group = recommend_parser.add_mutually_exclusive_group()
    rec_desktop_group.add_argument(
        "--desktop-available",
        dest="desktop_available",
        action="store_const",
        const=True,
        default=None,
        help="Indicate local Gemini Desktop App bridge is ready for offload",
    )
    rec_desktop_group.add_argument(
        "--no-desktop",
        "--api-only",
        dest="desktop_available",
        action="store_const",
        const=False,
        help="Disable Desktop App offload and force pure API model routing",
    )
    recommend_parser.add_argument(
        "--target-desktop-share",
        dest="target_desktop_share",
        type=float,
        default=0.60,
        help="Target Gemini Desktop App peer share ratio 0.0-1.0 (default: 0.60)",
    )
    recommend_parser.add_argument(
        "--desktop-queue-busy",
        "--queue-busy",
        dest="desktop_queue_busy",
        action="store_const",
        const=True,
        default=None,
        help="Indicate local Gemini Desktop App queue is currently busy",
    )
    recommend_parser.add_argument(
        "--read-only",
        action="store_true",
        help="Indicate task is strictly non-mutating / read-only",
    )
    recommend_parser.add_argument(
        "--prefer-desktop",
        action="store_true",
        help="Prefer offloading eligible non-mutating synthesis to Gemini Desktop App",
    )
    rec_opencode_group = recommend_parser.add_mutually_exclusive_group()
    rec_opencode_group.add_argument(
        "--opencode-available",
        dest="opencode_available",
        action="store_const",
        const=True,
        default=None,
        help="Indicate local OpenCode CLI channel is ready for allowance-balanced offload",
    )
    rec_opencode_group.add_argument(
        "--no-opencode",
        dest="opencode_available",
        action="store_const",
        const=False,
        help="Disable OpenCode Go CLI offload and route only to Desktop/AGY API",
    )
    recommend_parser.add_argument(
        "--target-opencode-share",
        dest="target_opencode_share",
        type=float,
        default=DEFAULT_OPENCODE_TARGET_SHARE,
        help=f"Target OpenCode Go share ratio 0.0-1.0 (default: {DEFAULT_OPENCODE_TARGET_SHARE:.2f})",
    )
    recommend_parser.add_argument(
        "--opencode-queue-busy",
        dest="opencode_queue_busy",
        action="store_const",
        const=True,
        default=None,
        help="Indicate local OpenCode CLI queue is currently busy",
    )
    recommend_parser.add_argument(
        "--prefer-opencode",
        action="store_true",
        help="Prefer routing eligible tasks to the OpenCode Go CLI channel",
    )
    recommend_parser.add_argument(
        "--current-opencode-share",
        dest="current_opencode_share",
        type=float,
        default=None,
        help="Override current OpenCode Go share ratio (0.0-1.0)",
    )
    recommend_parser.add_argument(
        "--opencode-model",
        type=str,
        default=None,
        help="Force or constrain a specific OpenCode Go model (e.g. opencode-go/kimi-k3.1-pro)",
    )
    recommend_parser.add_argument("--json", action="store_true", help="Output raw JSON response")
    recommend_parser.add_argument(
        "--format",
        choices=["json", "text"],
        default="json",
        help="Output format (json, text, default: json)",
    )

    # allocate-dag
    allocate_dag_parser = subparsers.add_parser(
        "allocate-dag",
        aliases=["allocate_dag"],
        help="Allocate pending DAG tasks across Gemini Desktop App (60%% target) and API models",
    )
    allocate_dag_parser.add_argument(
        "--target-desktop-share",
        dest="target_desktop_share",
        type=float,
        default=0.60,
        help="Target Gemini Desktop App peer share ratio 0.0-1.0 (default: 0.60)",
    )
    alloc_desktop_group = allocate_dag_parser.add_mutually_exclusive_group()
    alloc_desktop_group.add_argument(
        "--desktop-available",
        dest="desktop_available",
        action="store_const",
        const=True,
        default=None,
        help="Assume local Gemini Desktop App bridge is ready",
    )
    alloc_desktop_group.add_argument(
        "--no-desktop",
        "--api-only",
        dest="desktop_available",
        action="store_const",
        const=False,
        help="Disable Desktop App offload and route 100%% to API/OpenCode models",
    )
    allocate_dag_parser.add_argument(
        "--budget-mode",
        type=str,
        default="balanced",
        choices=list(_BUDGET_MODE_CHOICES),
        help=f"Routing optimization mode ({', '.join(_BUDGET_MODE_CHOICES)}; default: balanced)",
    )
    allocate_dag_parser.add_argument(
        "--target-opencode-share",
        dest="opencode_target_share",
        type=float,
        default=DEFAULT_OPENCODE_TARGET_SHARE,
        help=f"Target OpenCode Go channel share ratio 0.0-1.0 (default: {DEFAULT_OPENCODE_TARGET_SHARE:.2f})",
    )
    alloc_opencode_group = allocate_dag_parser.add_mutually_exclusive_group()
    alloc_opencode_group.add_argument(
        "--opencode-available",
        dest="opencode_available",
        action="store_const",
        const=True,
        default=None,
        help="Assume local OpenCode Go CLI channel is ready",
    )
    alloc_opencode_group.add_argument(
        "--no-opencode",
        dest="opencode_available",
        action="store_const",
        const=False,
        help="Disable OpenCode Go CLI offload and route only to Desktop/AGY API",
    )
    allocate_dag_parser.add_argument(
        "--opencode-model",
        type=str,
        default=None,
        help="Preferred OpenCode Go model for eligible tasks (e.g. opencode-go/glm-5.3)",
    )
    allocate_dag_parser.add_argument(
        "--apply",
        action="store_true",
        help="Persist assigned models to pending tasks on the Orchestrator server",
    )
    allocate_dag_parser.add_argument("--json", action="store_true", help="Output raw JSON response")
    allocate_dag_parser.add_argument(
        "--format",
        choices=["text", "json"],
        default="text",
        help="Output format (text, json, default: text)",
    )

    # next-ready
    next_ready_parser = subparsers.add_parser(
        "next-ready",
        aliases=["next_ready", "ready"],
        help="Query DAG Ready-Queue for unblocked tasks ready for immediate execution",
    )
    next_ready_parser.add_argument("--json", action="store_true", help="Output raw JSON response")
    next_ready_parser.add_argument(
        "--format",
        choices=["json", "text"],
        default="json",
        help="Output format (json, text, default: json)",
    )

    # analytics
    analytics_parser = subparsers.add_parser(
        "analytics",
        aliases=["model-analytics"],
        help="Retrieve per-model token consumption and financial spend breakdown",
    )
    analytics_parser.add_argument("--json", action="store_true", help="Output raw JSON response")
    analytics_parser.add_argument(
        "--format",
        choices=["json", "text"],
        default="json",
        help="Output format (json, text, default: json)",
    )

    # export
    export_parser = subparsers.add_parser(
        "export",
        aliases=["audit-export", "export-audit"],
        help="Export mission audit report in Markdown or JSON format",
    )
    export_parser.add_argument(
        "--format",
        "--fmt",
        dest="format",
        type=str,
        default="markdown",
        choices=["markdown", "json"],
        help="Export format (markdown, json, default: markdown)",
    )
    export_parser.add_argument(
        "--output",
        "--out",
        dest="output",
        type=str,
        default=None,
        help="Output file path to save report (writes to stdout if omitted)",
    )

    # desktop-status / desktop-doctor
    desktop_status_parser = subparsers.add_parser(
        "desktop-status",
        aliases=["desktop-doctor"],
        help="Check cross-platform Gemini Desktop App readiness, permissions, and active driver",
    )
    desktop_status_parser.add_argument(
        "--driver",
        type=str,
        default="auto",
        choices=["auto", "macos_ax", "orca", "windows_uia", "linux_pwa", "linux_x11", "mock"],
        help="Desktop automation driver to probe (default: auto)",
    )
    desktop_status_parser.add_argument(
        "--target-os",
        "--os",
        dest="target_os",
        type=str,
        default="auto",
        choices=["auto", "darwin", "win32", "linux"],
        help="Target OS platform override for diagnostics (default: auto)",
    )
    desktop_status_parser.add_argument(
        "--app-path",
        type=str,
        default=None,
        help="Explicit path to Gemini Desktop App bundle or executable",
    )
    desktop_status_parser.add_argument("--json", action="store_true", help="Output raw JSON response")
    desktop_status_parser.add_argument(
        "--format",
        choices=["json", "text"],
        default="json",
        help="Output format (json, text, default: json)",
    )

    # desktop-dispatch / desktop-ask
    desktop_dispatch_parser = subparsers.add_parser(
        "desktop-dispatch",
        aliases=["desktop-ask"],
        help="Dispatch a bounded read-only analysis task to the local Gemini Desktop App",
    )
    desktop_dispatch_parser.add_argument("--prompt", type=str, default=None, help="Prompt text to send")
    desktop_dispatch_parser.add_argument("--prompt-file", type=str, default=None, help="Path to Markdown/text file containing prompt")
    desktop_dispatch_parser.add_argument(
        "--context-file",
        action="append",
        default=None,
        help="Optional context file path(s) to append to the prompt",
    )
    desktop_dispatch_parser.add_argument("--task", "--task-id", dest="task", type=str, default=None, help="Optional Orchestrator task ID")
    desktop_dispatch_parser.add_argument("--agent", type=str, default=None, help="Optional requesting agent persona metadata")
    desktop_dispatch_parser.add_argument(
        "--driver",
        type=str,
        default="auto",
        choices=["auto", "macos_ax", "orca", "windows_uia", "linux_pwa", "linux_x11", "mock"],
        help="Desktop automation driver (default: auto)",
    )
    desktop_dispatch_parser.add_argument(
        "--target-os",
        "--os",
        dest="target_os",
        type=str,
        default="auto",
        choices=["auto", "darwin", "win32", "linux"],
        help="Target OS override (default: auto)",
    )
    desktop_dispatch_parser.add_argument("--app-path", type=str, default=None, help="Explicit Gemini app path")
    desktop_dispatch_parser.add_argument(
        "--mode",
        type=str,
        default="task",
        choices=["task", "chat"],
        help="Execution mode in Gemini Desktop App: task (Workspace Agent, default) or chat (Quick Q&A)",
    )
    desktop_dispatch_parser.add_argument(
        "-w",
        "--workspace",
        dest="workspace",
        type=str,
        default=None,
        help="Workspace directory path to attach in task mode (defaults to current working directory unless --no-workspace)",
    )
    desktop_dispatch_parser.add_argument(
        "--no-workspace",
        action="store_true",
        help="Disable automatic current working directory workspace attachment",
    )
    desktop_dispatch_parser.add_argument(
        "--background",
        dest="background",
        action="store_true",
        default=True,
        help="Run silently in background without stealing mouse/clipboard/focus (default)",
    )
    desktop_dispatch_parser.add_argument(
        "--allow-foreground",
        dest="background",
        action="store_false",
        help="Allow foreground UI interaction (only needed once to bookmark a new workspace folder)",
    )
    desktop_dispatch_parser.add_argument(
        "--allow-edits",
        action="store_true",
        default=False,
        help="Authorize Gemini.app Task mode to edit specified files inside --workspace directly (and silently approve edit confirmation cards in background)",
    )
    desktop_dispatch_parser.add_argument("--timeout", type=int, default=240, help="Job timeout in seconds (default: 240)")
    desktop_dispatch_parser.add_argument("--output", "--out", dest="output", type=str, default=None, help="Optional output Markdown artifact path inside docs/reports/")
    desktop_dispatch_parser.add_argument("--no-redact", action="store_true", help="Disable pre-flight secret redaction")
    desktop_dispatch_parser.add_argument("--strict-secrets", action="store_true", help="Reject job if any secret pattern is detected")
    desktop_dispatch_parser.add_argument("--no-restore-clipboard", action="store_true", help="Do not restore prior OS clipboard after paste")
    desktop_dispatch_parser.add_argument("--no-new-chat", action="store_true", help="Reuse active chat instead of opening a new chat")
    desktop_dispatch_parser.add_argument("--async", dest="async_mode", action="store_true", help="Queue job asynchronously and return immediately")
    desktop_dispatch_parser.add_argument("--json", action="store_true", help="Output raw JSON response")
    desktop_dispatch_parser.add_argument(
        "--format",
        choices=["json", "text"],
        default="json",
        help="Output format (json, text, default: json)",
    )

    # desktop-jobs
    desktop_jobs_parser = subparsers.add_parser(
        "desktop-jobs",
        help="List queued, running, and completed Gemini Desktop Worker jobs",
    )
    desktop_jobs_parser.add_argument("--job-id", type=str, default=None, help="Filter by specific desktop job ID")
    desktop_jobs_parser.add_argument("--status", type=str, default=None, help="Filter by job status (queued, running, completed, failed, timed_out, cancelled, rejected_secrets)")
    desktop_jobs_parser.add_argument("--limit", type=int, default=50, help="Maximum number of jobs to return (default: 50)")
    desktop_jobs_parser.add_argument("--json", action="store_true", help="Output raw JSON response")
    desktop_jobs_parser.add_argument(
        "--format",
        choices=["json", "text"],
        default="json",
        help="Output format (json, text, default: json)",
    )

    # desktop-cancel
    desktop_cancel_parser = subparsers.add_parser(
        "desktop-cancel",
        help="Cancel a queued or running Gemini Desktop Worker job",
    )
    desktop_cancel_parser.add_argument("pos_job_id", nargs="?", metavar="job_id", default=None, help="Desktop job ID to cancel")
    desktop_cancel_parser.add_argument("--job-id", dest="job_id", type=str, default=None, help="Desktop job ID to cancel")
    desktop_cancel_parser.add_argument("--json", action="store_true", help="Output raw JSON response")
    desktop_cancel_parser.add_argument(
        "--format",
        choices=["json", "text"],
        default="json",
        help="Output format (json, text, default: json)",
    )

    # opencode-status / opencode-doctor
    opencode_status_parser = subparsers.add_parser(
        "opencode-status",
        aliases=["opencode-doctor"],
        help="Check local OpenCode CLI readiness, Go allowance, queue depth, and share",
    )
    opencode_status_parser.add_argument("--json", action="store_true", help="Output raw JSON response")
    opencode_status_parser.add_argument(
        "--format",
        choices=["json", "text"],
        default="text",
        help="Output format (json, text, default: text)",
    )

    # opencode-dispatch / opencode-ask
    opencode_dispatch_parser = subparsers.add_parser(
        "opencode-dispatch",
        aliases=["opencode-ask"],
        help="Dispatch a bounded prompt to the local OpenCode Go CLI worker",
    )
    opencode_dispatch_parser.add_argument("--prompt", type=str, default=None, help="Prompt text to send")
    opencode_dispatch_parser.add_argument("--prompt-file", type=str, default=None, help="Path to text/Markdown file containing prompt")
    opencode_dispatch_parser.add_argument(
        "--context-file",
        action="append",
        default=None,
        help="Optional context file path(s) to append to the prompt",
    )
    opencode_dispatch_parser.add_argument(
        "--model",
        type=str,
        default="opencode-go/deepseek-v4.1-flash",
        help="OpenCode Go model ID (default: opencode-go/deepseek-v4.1-flash)",
    )
    opencode_dispatch_parser.add_argument(
        "--reasoning-effort",
        "--effort",
        dest="reasoning_effort",
        type=str,
        default=None,
        choices=["none", "minimal", "low", "medium", "high", "xhigh", "max"],
        help="Reasoning effort / variant passed to OpenCode CLI (model-dependent)",
    )
    opencode_dispatch_parser.add_argument("--task", "--task-id", dest="task", type=str, default=None, help="Optional Orchestrator task ID")
    opencode_dispatch_parser.add_argument("--agent", type=str, default=None, help="Optional requesting agent persona metadata")
    opencode_dispatch_parser.add_argument(
        "-w",
        "--workspace",
        dest="workspace",
        type=str,
        default=None,
        help="Workspace directory passed to OpenCode CLI (defaults to current directory unless --no-workspace)",
    )
    opencode_dispatch_parser.add_argument(
        "--no-workspace",
        action="store_true",
        help="Do not attach a workspace directory",
    )
    opencode_dispatch_parser.add_argument("--timeout", type=int, default=600, help="Job timeout in seconds (default: 600)")
    opencode_dispatch_parser.add_argument("--output", "--out", dest="output", type=str, default=None, help="Optional artifact path inside docs/reports/")
    opencode_dispatch_parser.add_argument("--no-redact", action="store_true", help="Disable pre-flight secret redaction")
    opencode_dispatch_parser.add_argument("--strict-secrets", action="store_true", help="Reject job if any secret pattern is detected")
    oc_sync_group = opencode_dispatch_parser.add_mutually_exclusive_group()
    oc_sync_group.add_argument(
        "--sync",
        dest="async_mode",
        action="store_false",
        default=True,
        help="Wait for completion instead of queueing asynchronously (recommended for RunCommand)",
    )
    oc_sync_group.add_argument(
        "--async",
        dest="async_mode",
        action="store_true",
        default=argparse.SUPPRESS,
        help="Queue job asynchronously and return immediately (default when neither --sync nor --async is passed)",
    )
    opencode_dispatch_parser.add_argument("--job-id", type=str, default=None, help="Optional explicit job ID")
    opencode_dispatch_parser.add_argument("--json", action="store_true", help="Output raw JSON response")
    opencode_dispatch_parser.add_argument(
        "--format",
        choices=["json", "text"],
        default="text",
        help="Output format (json, text, default: text)",
    )

    # opencode-jobs
    opencode_jobs_parser = subparsers.add_parser(
        "opencode-jobs",
        help="List queued, running, and completed OpenCode CLI worker jobs",
    )
    opencode_jobs_parser.add_argument("--job-id", type=str, default=None, help="Filter by specific OpenCode job ID")
    opencode_jobs_parser.add_argument("--status", type=str, default=None, help="Filter by job status (queued, running, completed, failed, timed_out, cancelled, rejected_secrets)")
    opencode_jobs_parser.add_argument("--limit", type=int, default=50, help="Maximum number of jobs to return (default: 50)")
    opencode_jobs_parser.add_argument("--json", action="store_true", help="Output raw JSON response")
    opencode_jobs_parser.add_argument(
        "--format",
        choices=["json", "text"],
        default="json",
        help="Output format (json, text, default: json)",
    )

    # opencode-cancel
    opencode_cancel_parser = subparsers.add_parser(
        "opencode-cancel",
        help="Cancel a queued or running OpenCode CLI worker job",
    )
    opencode_cancel_parser.add_argument("pos_job_id", nargs="?", metavar="job_id", default=None, help="OpenCode job ID to cancel")
    opencode_cancel_parser.add_argument("--job-id", dest="job_id", type=str, default=None, help="OpenCode job ID to cancel")
    opencode_cancel_parser.add_argument("--json", action="store_true", help="Output raw JSON response")
    opencode_cancel_parser.add_argument(
        "--format",
        choices=["json", "text"],
        default="json",
        help="Output format (json, text, default: json)",
    )

    # preflight
    default_share_env = _clamp_share_ratio(os.environ.get("ORCHESTRATOR_DESKTOP_SHARE"), DEFAULT_DESKTOP_TARGET_SHARE)
    default_opencode_share_env = _clamp_share_ratio(
        os.environ.get("ORCHESTRATOR_OPENCODE_SHARE"),
        DEFAULT_OPENCODE_TARGET_SHARE,
    )
    preflight_parser = subparsers.add_parser(
        "preflight",
        help="Turn-1 /orchestrator pre-flight: auto-start server if needed, probe Gemini Desktop & OpenCode readiness, and print 4-mode dispatch directives",
    )
    preflight_auto_group = preflight_parser.add_mutually_exclusive_group()
    preflight_auto_group.add_argument(
        "--auto-start",
        dest="auto_start",
        action="store_true",
        default=True,
        help="Auto-start local server.py daemon if unreachable (default: True)",
    )
    preflight_auto_group.add_argument(
        "--no-auto-start",
        dest="auto_start",
        action="store_false",
        help="Do not attempt to auto-start server.py if unreachable",
    )
    preflight_parser.add_argument(
        "--wait-timeout",
        type=float,
        default=2.0,
        help="Seconds to wait for auto-started server health (default: 2.0)",
    )
    preflight_parser.add_argument(
        "--server-script",
        type=str,
        default=None,
        help="Optional path to server.py for auto-start",
    )
    preflight_parser.add_argument(
        "--db",
        dest="db_path",
        type=str,
        default=None,
        help="Optional SQLite DB path when auto-starting server.py",
    )
    preflight_parser.add_argument(
        "--tasks-json",
        type=str,
        default=None,
        help="Optional JSON array/object string or file path of tasks to split 60/40 via allocate-dag",
    )
    preflight_parser.add_argument(
        "--target-desktop-share",
        dest="target_desktop_share",
        type=float,
        default=default_share_env,
        help="Target Gemini Desktop App peer share ratio 0.0-1.0 (default: 0.60)",
    )
    preflight_parser.add_argument(
        "--apply",
        action="store_true",
        default=False,
        help="Persist allocated models to pending tasks on the Orchestrator server",
    )
    preflight_parser.add_argument(
        "-w",
        "--workspace",
        type=str,
        default=".",
        help="Workspace directory for Channel A desktop-ask command templates (default: .)",
    )
    preflight_parser.add_argument(
        "--driver",
        type=str,
        default="auto",
        choices=["auto", "macos_ax", "orca", "windows_uia", "linux_pwa", "linux_x11", "mock"],
        help="Desktop automation driver to probe (default: auto)",
    )
    preflight_parser.add_argument(
        "--target-os",
        "--os",
        dest="target_os",
        type=str,
        default="auto",
        choices=["auto", "darwin", "win32", "linux"],
        help="Target OS override for probe (default: auto)",
    )
    preflight_parser.add_argument(
        "--no-desktop",
        "--api-only",
        dest="no_desktop",
        action="store_true",
        default=False,
        help="Force pure AGY API / OpenCode execution mode even if Desktop App is ready",
    )
    preflight_parser.add_argument(
        "--target-opencode-share",
        dest="target_opencode_share",
        type=float,
        default=default_opencode_share_env,
        help=f"Target OpenCode Go channel share ratio 0.0-1.0 (default: {default_opencode_share_env:.2f})",
    )
    preflight_parser.add_argument(
        "--budget-mode",
        type=str,
        default="balanced",
        choices=list(_BUDGET_MODE_CHOICES),
        help=f"Routing optimization mode ({', '.join(_BUDGET_MODE_CHOICES)}; default: balanced)",
    )
    preflight_parser.add_argument(
        "--opencode-model",
        type=str,
        default=None,
        help="Preferred OpenCode Go model for eligible tasks (e.g. opencode-go/glm-5.4)",
    )
    pf_opencode_group = preflight_parser.add_mutually_exclusive_group()
    pf_opencode_group.add_argument(
        "--opencode-available",
        dest="opencode_available",
        action="store_const",
        const=True,
        default=None,
        help="Assume local OpenCode Go CLI channel is ready",
    )
    pf_opencode_group.add_argument(
        "--no-opencode",
        dest="no_opencode",
        action="store_true",
        default=False,
        help="Disable OpenCode Go CLI channel in preflight allocation",
    )
    preflight_parser.add_argument("--json", action="store_true", help="Output raw JSON response")
    preflight_parser.add_argument(
        "--format",
        choices=["text", "json"],
        default="text",
        help="Output format (text, json, default: text)",
    )

    args = parser.parse_args()
    client = OrchestratorClient(base_url=args.url)

    if args.command == "kill":
        res = client.kill_task(task_id=args.task, reason=args.reason)
        print(json.dumps(res, indent=2))
        if "error" in res:
            sys.exit(1)

    elif args.command == "update":
        conv_id, in_tokens, out_tokens, cache_tokens = auto_detect_tokens_and_conv(
            conv_id=args.conv_id,
            in_tok=args.input_tokens,
            out_tok=args.output_tokens,
            cache_tok=args.cache_tokens,
        )

        res = client.update_task(
            task_id=args.task,
            agent_type=args.agent,
            status=args.status,
            progress=args.progress,
            scope=args.scope,
            notes=args.notes,
            conv_id=conv_id,
            model=args.model,
            complexity=args.complexity,
            depends_on=args.depends_on,
            parallel_group=args.parallel_group,
            input_tokens=in_tokens,
            output_tokens=out_tokens,
            cache_tokens=cache_tokens,
            reasoning_effort=args.reasoning_effort,
        )
        print(json.dumps(res, indent=2))
        if "error" in res:
            sys.exit(1)

    elif args.command == "log":
        res = client.log(
            task_id=args.task,
            agent_type=args.agent,
            message=args.message,
            level=args.level,
        )
        print(json.dumps(res, indent=2))
        if "error" in res:
            sys.exit(1)

    elif args.command == "state":
        res = client.get_state()
        print(json.dumps(res, indent=2))
        if "error" in res:
            sys.exit(1)

    elif args.command == "reset":
        res = client.reset()
        print(json.dumps(res, indent=2))
        if "error" in res:
            sys.exit(1)

    elif args.command in ("models", "list-models", "model-list"):
        res = client.list_models()
        if "error" in res:
            print(json.dumps(res, indent=2))
            sys.exit(1)
        if args.format == "text" and not args.json:
            models = res.get("models", {})
            print(f"{'Model':<24} {'Tier':<18} {'Rates ($ in/out/cache per 1M)':<32} {'Reasoning Efforts':<28} {'Notes'}")
            print("-" * 130)
            for m_id, m_data in models.items():
                rates = m_data.get("rates", {})
                rate_str = f"{_fmt_rate(rates.get('in', 0))} / {_fmt_rate(rates.get('out', 0))} / {_fmt_rate(rates.get('cache', 0))}"
                efforts = "|".join(m_data.get("supported_reasoning_efforts", [])) or "None"
                note = ""
                if "neon" in m_id.lower():
                    note = "* #1 SWE Coding Agent | 95% cache savings"
                elif "helium" in m_id.lower() or "hydrogen" in m_id.lower():
                    note = ">40% fewer output tokens | 2x faster coding loops | 95% cache savings"
                elif "carbon" in m_id.lower():
                    note = "Frontier security & CB Stage 3"
                print(f"{m_id:<24} {m_data.get('tier', ''):<18} {rate_str:<32} {efforts:<28} {note}")
            print("\n3-Stage Circuit Breaker: Retry 0=Helium -> Retry 1=Helium(xhigh) -> Retry 2=Gemini 4 Neon(high) -> Retry 3+=Gemini 4 Carbon(high)")
            external_workers = res.get("external_workers", {})
            if external_workers:
                print("\n=== External Workers ===")
                for w_id, w_data in external_workers.items():
                    rates = w_data.get("rates", {})
                    rate_str = f"{_fmt_rate(rates.get('in', 0))} / {_fmt_rate(rates.get('out', 0))} / {_fmt_rate(rates.get('cache', 0))}"
                    mode = w_data.get("execution_mode", "desktop_bridge")
                    print(f"{w_id:<24} {w_data.get('tier', 'external_desktop'):<18} {rate_str:<32} mode={mode}")
            oc_models = res.get("opencode_models", {})
            discovered_oc = res.get("discovered_opencode_models") or {}
            if oc_models:
                totals = _resolve_allowance_totals(
                    totals_candidate=res.get("opencode_allowance_totals") or res.get("allowance_totals"),
                    per_model_dict=res.get("opencode_allowance"),
                    plan=res.get("opencode_plan") or res.get("plan"),
                    fallback_model_count=len(oc_models),
                )
                active_plan = totals["plan"]
                disc_count = (
                    len(discovered_oc)
                    if isinstance(discovered_oc, (dict, list))
                    else int(res.get("discovered_opencode_models_count", 0) or 0)
                )
                print("\n=== OpenCode Go CLI Channel ===")
                print(f"Default Model: {res.get('opencode_default_model', '-')} | Plan: {active_plan}")
                for m_id, m_data in oc_models.items():
                    rates = m_data.get("rates", {})
                    rate_str = f"{_fmt_rate(rates.get('in', 0))} / {_fmt_rate(rates.get('out', 0))} / {_fmt_rate(rates.get('cache', 0))}"
                    efforts = "|".join(m_data.get("supported_reasoning_efforts", [])) or "None"
                    usage = m_data.get("go_monthly_usage") or {}
                    allowance = (m_data.get("go_allowance") or {})
                    allow_usd = usage.get(active_plan, allowance.get("monthly_usd", m_data.get("go_allowance_usd", "-")))
                    print(
                        f"{m_id:<36} {rate_str:<32} efforts={efforts:<28} "
                        f"Go allowance=${allow_usd}"
                    )
                if isinstance(discovered_oc, dict) and discovered_oc:
                    print(f"\n=== Discovered OpenCode Models ({disc_count}) ===")
                    for m_id, m_data in discovered_oc.items():
                        rates = (m_data or {}).get("rates", {}) if isinstance(m_data, dict) else {}
                        rate_str = f"{_fmt_rate(rates.get('in', 0))} / {_fmt_rate(rates.get('out', 0))} / {_fmt_rate(rates.get('cache', 0))}"
                        efforts = "|".join((m_data or {}).get("supported_reasoning_efforts", [])) or "None"
                        print(f"{m_id:<36} {rate_str:<32} efforts={efforts:<28} discovered=True")
                print(
                    f"Go Allowance Summary: plan={active_plan} | total=${totals['total_monthly_usd']:.2f}/month "
                    f"across {totals['model_count']} curated models (discovered={disc_count}, "
                    f"default target share={_to_pct(totals['default_target_share'])}%)"
                )
        else:
            print(json.dumps(res, indent=2))

    elif args.command == "recommend":
        res = client.recommend_model(
            agent_type=args.agent,
            complexity=args.complexity,
            scope=args.scope,
            file_count=args.files,
            has_security_impact=args.security_impact,
            budget_mode=args.budget_mode,
            retry_count=args.retry_count,
            desktop_available=args.desktop_available,
            read_only=args.read_only,
            prefer_desktop=args.prefer_desktop,
            desktop_target_share=args.target_desktop_share,
            desktop_queue_busy=args.desktop_queue_busy,
            opencode_available=args.opencode_available,
            prefer_opencode=args.prefer_opencode,
            opencode_target_share=args.target_opencode_share,
            opencode_queue_busy=args.opencode_queue_busy,
            current_opencode_share=args.current_opencode_share,
            opencode_model=args.opencode_model,
        )
        if "error" in res:
            print(json.dumps(res, indent=2))
            sys.exit(1)
        if args.format == "text" and not args.json:
            rec = res.get("recommendation", {})
            print(f"Recommended Model: {rec.get('model', 'unknown')}")
            if rec.get("reasoning_effort"):
                print(f"Reasoning Effort:  {rec.get('reasoning_effort')}")
            print(f"Tier:              {rec.get('tier', 'unknown')}")
            if rec.get("execution_mode"):
                print(f"Execution Mode:    {rec.get('execution_mode')}")
            print(f"Cost Tier:         {rec.get('estimated_cost_tier', '-')}")
            print(f"Fallback Model:    {rec.get('fallback_model', '-')}")
            if str(rec.get("model", "")).lower() == "gemini-desktop-app":
                cur_raw = rec.get("desktop_share", rec.get("current_desktop_share", res.get("desktop_share", 0.0)))
                tgt_raw = rec.get("desktop_target_share", rec.get("target_desktop_share", args.target_desktop_share))
                cur_pct = _to_pct(cur_raw)
                tgt_pct = _to_pct(tgt_raw)
                fallback_m = rec.get("fallback_model", "-")
                allow_edits = bool(rec.get("allow_edits", rec.get("desktop_allow_edits", False)))
                print(
                    f"Desktop Share: current {cur_pct}% / target {tgt_pct}% | "
                    f"Fallback: {fallback_m} | Allow Edits: {allow_edits}"
                )
            if _is_opencode_channel_model(str(rec.get("model", ""))) or rec.get("execution_mode") == "opencode_cli":
                oc_tgt = rec.get("opencode_target_share", args.target_opencode_share)
                oc_cur = rec.get("current_opencode_share", args.current_opencode_share)
                oc_allow = rec.get("go_allowance_usd", "-")
                print(
                    f"OpenCode Go:   model={rec.get('model')} provider_model={rec.get('provider_model', '-')} "
                    f"share target={_to_pct(oc_tgt)}% current={'n/a' if oc_cur is None else f'{_to_pct(oc_cur)}%'} "
                    f"allowance=${oc_allow}"
                )
            if rec.get("rotated_from"):
                print(f"OpenCode Rotation: {rec.get('rotated_from')} -> {rec.get('model')} ({rec.get('rotation_reason') or 'auto'})")
            if rec.get("opencode_spillover_reason"):
                print(f"OpenCode Spillover: {rec.get('opencode_spillover_reason')}")
            if rec.get("circuit_breaker"):
                cb = rec["circuit_breaker"]
                cb_status = str(cb.get("status", "unknown")).lower()
                retries = cb.get("retries", cb.get("retry_count", 0))
                stage = cb.get("stage")
                if cb_status == "tripped":
                    s_lbl = f"Stage {stage if stage is not None else 3}/3 | "
                    print(f"Circuit Breaker:   TRIPPED ({s_lbl}retries: {retries}, escalated from: {cb.get('escalated_from', 'gemini-4-neon')})")
                elif cb_status == "escalated_neon":
                    s_lbl = f"Stage {stage if stage is not None else 2}/3 | "
                    print(
                        f"Circuit Breaker:   ESCALATED_NEON ({s_lbl}retry #{retries}, "
                        f"escalated from: {cb.get('escalated_from', 'gemini-4-helium')}, "
                        f"next trip: {cb.get('escalate_to', 'gemini-4-carbon')})"
                    )
                elif cb_status == "retrying":
                    s_lbl = f"Stage {stage if stage is not None else 1}/3 | "
                    print(f"Circuit Breaker:   RETRYING ({s_lbl}retry #{retries}, escalating to: {cb.get('escalate_to', 'gemini-4-neon')})")
                else:
                    s_lbl = f"Stage {stage if stage is not None else 0}/3 | "
                    print(f"Circuit Breaker:   {cb_status.upper()} ({s_lbl}retries: {retries}, escalate_to: {cb.get('escalate_to', 'gemini-4-neon')})")
            print(f"Rationale:         {rec.get('rationale', '')}")
        else:
            print(json.dumps(res, indent=2))

    elif args.command in ("allocate-dag", "allocate_dag"):
        res = client.allocate_dag(
            tasks=None,
            desktop_available=args.desktop_available,
            desktop_target_share=args.target_desktop_share,
            apply=args.apply,
            budget_mode=args.budget_mode,
            opencode_available=args.opencode_available,
            opencode_target_share=args.opencode_target_share,
            opencode_model=args.opencode_model,
        )
        if "error" in res:
            print(json.dumps(res, indent=2))
            sys.exit(1)
        if args.format == "text" and not args.json:
            allocs = res.get("allocations") or res.get("assignments") or res.get("tasks") or []
            summary = res.get("summary") or {}
            total_cnt = summary.get("total_tasks", len(allocs))
            desktop_cnt = summary.get(
                "desktop_tasks",
                summary.get(
                    "desktop_count",
                    sum(1 for a in allocs if "desktop" in str(a.get("assigned_model") or a.get("model") or "").lower()),
                ),
            )
            achieved_raw = summary.get(
                "achieved_desktop_share",
                summary.get(
                    "desktop_share",
                    res.get("achieved_desktop_share", (desktop_cnt / total_cnt) if total_cnt > 0 else 0.0),
                ),
            )
            target_raw = summary.get(
                "target_desktop_share",
                summary.get("desktop_target_share", res.get("desktop_target_share", args.target_desktop_share)),
            )
            achieved_pct = _to_pct(achieved_raw)
            target_pct = _to_pct(target_raw)
            pg_safe = summary.get("parallel_group_safe", summary.get("concurrency_safe", res.get("concurrency_safe", True)))
            desk_ready = summary.get("desktop_available", res.get("desktop_available"))
            oc_ready = summary.get("opencode_available", res.get("opencode_available"))
            oc_cnt = summary.get("opencode_tasks", sum(
                1 for a in allocs if str(a.get("execution_mode", "")).lower() == "opencode_cli"
                or _is_opencode_channel_model(str(a.get("assigned_model") or a.get("model") or ""))
            ))
            oc_achieved_pct = _to_pct(summary.get("achieved_opencode_share", res.get("achieved_opencode_share", 0.0)))
            oc_target_pct = _to_pct(summary.get("opencode_target_share", res.get("opencode_target_share", args.opencode_target_share)))

            print("=== DAG Multi-Model Peer Allocation ===")
            print(
                f"Desktop Ready: {desk_ready if desk_ready is not None else 'auto'} | "
                f"Achieved Desktop Share: {achieved_pct}% ({desktop_cnt}/{total_cnt} tasks) vs {target_pct}% target | "
                f"Parallel-Group Safety: {'SAFE' if pg_safe else 'CONFLICT'}"
            )
            print(
                f"OpenCode Ready: {oc_ready if oc_ready is not None else 'auto'} | "
                f"Achieved OpenCode Share: {oc_achieved_pct}% ({oc_cnt} API-fleet tasks) vs {oc_target_pct}% target"
            )
            if args.apply or summary.get("applied") or res.get("applied"):
                print("Applied:       True (persisted assigned models to pending tasks on server)")
            print()
            if not allocs:
                print("No pending tasks to allocate.")
            else:
                print(f"{'Task ID':<12} {'Agent':<20} {'Assigned Model':<22} {'Effort':<8} {'Group':<18} {'Concurrency':<14} {'Mode'}")
                print("-" * 112)
                for a in allocs:
                    tid = str(a.get("task_id", "-"))
                    agent = str(a.get("agent_type", "-"))
                    model = str(a.get("assigned_model") or a.get("model") or "-")
                    effort = str(a.get("reasoning_effort") or "-")
                    group = str(a.get("parallel_group") or "-")
                    mode = str(a.get("execution_mode") or ("desktop_bridge" if "desktop" in model.lower() else "api"))
                    safe_val = a.get("concurrency_safe", a.get("parallel_safe", True))
                    safety_note = a.get("concurrency_note") or ("SAFE" if safe_val else "SERIALIZED")
                    print(f"{tid:<12} {agent:<20} {model:<22} {effort:<8} {group:<18} {str(safety_note):<14} {mode}")
        else:
            print(json.dumps(res, indent=2))

    elif args.command in ("next-ready", "next_ready", "ready"):
        res = client.get_ready_tasks()
        if "error" in res:
            print(json.dumps(res, indent=2))
            sys.exit(1)
        if args.format == "text" and not args.json:
            ready = res.get("ready_tasks", [])
            blocked = res.get("blocked_tasks", [])
            print(f"=== Ready Tasks ({len(ready)}) ===")
            for t in ready:
                print(f"  [{t.get('task_id')}] agent={t.get('agent_type')} model={t.get('model')} group={t.get('parallel_group')} scope={t.get('scope', '')}")
            if res.get("can_fan_out"):
                print(f"  => Parallel Fan-Out Available: group={res.get('fan_out_group')}")
            print(f"\n=== Blocked Tasks ({len(blocked)}) ===")
            for t in blocked:
                print(f"  [{t.get('task_id')}] agent={t.get('agent_type')} waiting_for={','.join(t.get('waiting_for', []))}")
        else:
            print(json.dumps(res, indent=2))

    elif args.command in ("analytics", "model-analytics"):
        res = client.get_model_analytics()
        if "error" in res:
            print(json.dumps(res, indent=2))
            sys.exit(1)
        if args.format == "text" and not args.json:
            summary = res.get("summary", {})
            print("=== Model Analytics Summary ===")
            print(f"Total Spend:    ${summary.get('total_spend_usd', 0.0):.4f} ({summary.get('total_spend_vnd', 0):,} VND)")
            print(f"Total Saved:    ${summary.get('total_saved_usd', 0.0):.4f} ({summary.get('total_saved_vnd', 0):,} VND)")
            print(f"Most Used:      {summary.get('most_used_model', '-')}")
            print(f"Highest Cost:   {summary.get('highest_cost_model', '-')}")
            oc_jobs_summary = res.get("opencode_jobs_summary") or {}
            if oc_jobs_summary:
                print(
                    f"OpenCode Jobs:  {oc_jobs_summary.get('total', 0)} total | "
                    f"completed={oc_jobs_summary.get('completed', 0)} | "
                    f"cost=${oc_jobs_summary.get('total_cost_usd', 0.0):.4f} | "
                    f"saved=${oc_jobs_summary.get('total_saved_usd', 0.0):.4f}"
                )
            print("\n=== Per-Model Breakdown ===")
            models = res.get("models", {})
            for m_id, s in models.items():
                print(f"  {m_id:<22}: {s.get('task_count', 0):>3} tasks | {s.get('total_tokens', 0):>12,} tokens | Hit Rate: {s.get('cache_hit_rate', 0):>5.1f}% | Cost: ${s.get('cost_usd', 0.0):>9.4f}")
        else:
            print(json.dumps(res, indent=2))

    elif args.command in ("export", "audit-export", "export-audit"):
        res = client.export_audit(format=args.format, out_path=args.output)
        if isinstance(res, dict) and "error" in res:
            print(json.dumps(res, indent=2), file=sys.stderr)
            sys.exit(1)
        if not args.output:
            if isinstance(res, (dict, list)):
                print(json.dumps(res, indent=2))
            else:
                print(res)
        else:
            print(f"Audit report successfully exported to {args.output}")

    elif args.command in ("desktop-status", "desktop-doctor"):
        res = client.desktop_status(
            driver=args.driver,
            target_os=args.target_os,
            app_path=args.app_path,
        )
        if "error" in res:
            print(json.dumps(res, indent=2))
            sys.exit(1)
        if args.format == "text" and not args.json:
            d = res.get("desktop", res)
            print("=== Gemini Desktop Worker Status ===")
            print(f"OS Platform:   {d.get('os_platform', '-')}")
            print(f"Active Driver: {d.get('driver_name', '-')}")
            print(f"Ready:         {d.get('ready', False)}")
            print(f"App Detected:  {d.get('app_detected', False)}")
            print(f"App Name:      {d.get('app_name') or '-'}")
            print(f"App Path:      {d.get('app_path') or '-'}")
            print(f"Bundle ID:     {d.get('bundle_id') or '-'}")
            print(f"App Version:   {d.get('app_version') or '-'}")
            print(f"App Running:   {d.get('app_running', False)}")
            perms = d.get("permissions") or {}
            perm_str = ", ".join(f"{k}={v}" for k, v in perms.items()) if perms else "-"
            print(f"Permissions:   {perm_str}")
            print(f"Queue Depth:   {res.get('queue_depth', d.get('queue_depth', 0))}")
            print(f"Lock Busy:     {d.get('lock_busy', False)}")
            print(f"Quota Saved:   ${res.get('quota_saved_usd', 0.0):.4f} ({res.get('quota_saved_vnd', 0):,} VND)")
            print("Supported Modes: task (default), chat")
            if d.get("warnings"):
                print("Warnings:")
                for w in d["warnings"]:
                    print(f"  - {w}")
            if d.get("remediation_steps"):
                print("Setup / Remediation Hints:")
                for step in d["remediation_steps"]:
                    print(f"  * {step}")
        else:
            print(json.dumps(res, indent=2))

    elif args.command in ("desktop-dispatch", "desktop-ask"):
        parts: list[str] = []
        if args.prompt:
            parts.append(args.prompt)
        if args.prompt_file:
            try:
                with open(args.prompt_file, "r", encoding="utf-8") as f:
                    parts.append(f.read())
            except Exception as e:
                print(json.dumps({"error": f"Failed to read --prompt-file '{args.prompt_file}': {e}"}, indent=2))
                sys.exit(1)
        if args.context_file:
            for ctx_path in args.context_file:
                try:
                    with open(ctx_path, "r", encoding="utf-8") as f:
                        parts.append(f"--- CONTEXT FILE: {ctx_path} ---\n{f.read()}")
                except Exception as e:
                    print(json.dumps({"error": f"Failed to read --context-file '{ctx_path}': {e}"}, indent=2))
                    sys.exit(1)

        full_prompt = "\n\n".join(p for p in parts if p and p.strip())
        if not full_prompt.strip():
            print(json.dumps({"error": "Must provide --prompt, --prompt-file, or --context-file"}, indent=2))
            sys.exit(2)

        eff_mode = (args.mode or "task").strip().lower()
        if args.no_workspace or eff_mode == "chat":
            resolved_workspace = None
        elif args.workspace:
            resolved_workspace = os.path.abspath(os.path.expanduser(args.workspace))
        else:
            resolved_workspace = os.getcwd()

        metadata = {"agent_type": args.agent} if args.agent else None
        res = client.desktop_dispatch(
            prompt=full_prompt,
            task_id=args.task,
            driver=args.driver,
            timeout_sec=args.timeout,
            output_path=args.output,
            redact_secrets=not args.no_redact,
            strict_secrets=args.strict_secrets,
            restore_clipboard=not args.no_restore_clipboard,
            new_chat=not args.no_new_chat,
            async_mode=args.async_mode,
            target_os=args.target_os,
            app_path=args.app_path,
            metadata=metadata,
            mode=eff_mode,
            workspace_path=resolved_workspace,
            no_workspace=args.no_workspace,
            background=args.background,
            allow_edits=bool(args.allow_edits),
        )
        if "error" in res:
            print(json.dumps(res, indent=2))
            sys.exit(1)
        if args.format == "text" and not args.json:
            job = res.get("job", res)
            job_mode = job.get("mode") or eff_mode or "task"
            job_ws = job.get("workspace_path") if "workspace_path" in job else resolved_workspace
            ws_display = f"{job_ws} (attached)" if job_ws else "none"
            is_bg = bool(job.get("background", args.background))
            exec_display = "background (silent)" if is_bg else "foreground"
            is_edits = bool(job.get("allow_edits", args.allow_edits))
            print("=== Desktop Worker Dispatch ===")
            print(f"Job ID:            {job.get('job_id', '-')}")
            print(f"Status:            {job.get('status', res.get('status', '-'))}")
            print(f"Mode: {job_mode} | Workspace: {ws_display} | Allow Edits: {is_edits}")
            print(f"Execution: {exec_display}")
            print(f"Driver / OS:       {job.get('driver_used') or job.get('driver_name', '-')} ({job.get('os_platform', '-')})")
            print(f"Artifact Path:     {job.get('artifact_path') or '-'}")
            print(f"Duration:          {job.get('duration_ms', 0)} ms")
            saved_usd = job.get("estimated_saved_usd", 0.0)
            saved_vnd = job.get("estimated_saved_vnd", 0)
            print(f"AGY Quota Saved:   ${saved_usd:.4f} ({saved_vnd:,} VND)")
            redactions = job.get("redactions") or {}
            red_count = sum(redactions.values()) if isinstance(redactions, dict) else job.get("redaction_count", 0)
            print(f"Redactions:        {red_count}")
            if job.get("error") or job.get("error_message"):
                print(f"Error:             {job.get('error') or job.get('error_message')}")
            if job.get("summary_excerpt"):
                print(f"\n--- Summary Excerpt ---\n{job['summary_excerpt']}")
        else:
            print(json.dumps(res, indent=2))

    elif args.command == "desktop-jobs":
        res = client.desktop_jobs(
            job_id=args.job_id,
            status=args.status,
            limit=args.limit,
        )
        if "error" in res:
            print(json.dumps(res, indent=2))
            sys.exit(1)
        if args.format == "text" and not args.json:
            summary = res.get("summary", {})
            jobs = res.get("jobs", [])
            print(f"=== Desktop Jobs ({len(jobs)}) ===")
            if summary:
                print(
                    f"Total: {summary.get('total', len(jobs))} | "
                    f"Completed: {summary.get('completed', 0)} | "
                    f"Total Saved: ${summary.get('total_saved_usd', 0.0):.4f}"
                )
            for j in jobs:
                j_mode = j.get("mode") or "task"
                j_ws = j.get("workspace_path")
                j_ws_display = f"{j_ws} (attached)" if j_ws else "none"
                print(
                    f"  [{j.get('job_id', '-')}] status={j.get('status', '-')} "
                    f"Mode: {j_mode} | Workspace: {j_ws_display} "
                    f"driver={j.get('driver_name', '-')} task={j.get('task_id') or '-'} "
                    f"saved=${j.get('estimated_saved_usd', 0.0):.4f} "
                    f"artifact={j.get('artifact_path') or '-'}"
                )
        else:
            print(json.dumps(res, indent=2))

    elif args.command == "desktop-cancel":
        target_job_id = args.job_id or args.pos_job_id
        if not target_job_id:
            print(json.dumps({"error": "Missing job_id: provide --job-id or positional job_id"}, indent=2))
            sys.exit(2)
        res = client.desktop_cancel(job_id=target_job_id)
        if "error" in res:
            print(json.dumps(res, indent=2))
            sys.exit(1)
        if args.format == "text" and not args.json:
            job = res.get("job", res)
            print(f"Cancelled desktop job {job.get('job_id', target_job_id)}: status={job.get('status', 'cancelled')}")
        else:
            print(json.dumps(res, indent=2))

    elif args.command in ("opencode-status", "opencode-doctor"):
        res = client.opencode_status()
        if "error" in res:
            print(json.dumps(res, indent=2))
            sys.exit(1)
        if args.format == "text" and not args.json:
            oc = res.get("opencode", {}) or {}
            allow = res.get("allowance") or {}
            share = res.get("opencode_share") or {}
            metrics = res.get("metrics") or {}
            totals = _resolve_allowance_totals(
                totals_candidate=res.get("allowance_totals") or oc.get("allowance_totals"),
                per_model_dict=allow or oc.get("allowance"),
                plan=res.get("plan"),
                fallback_model_count=oc.get("models_count") or len(oc.get("supported_models") or []),
            )
            max_conc = int(oc.get("max_concurrency") or _default_opencode_concurrency())
            active_cnt = int(oc.get("active_count", 0) or 0)
            avail_slots = int(oc.get("available_slots", max(0, max_conc - active_cnt)))
            discovered_list = oc.get("discovered_models") or res.get("discovered_models") or []
            disc_count = int(
                oc.get("discovered_models_count")
                if oc.get("discovered_models_count") is not None
                else (len(discovered_list) if isinstance(discovered_list, (list, dict)) else 0)
            )
            print("=== OpenCode Go CLI Channel Status ===")
            print(f"Available:      {oc.get('available', False)}")
            print(f"Ready:          {oc.get('ready', False)}")
            print(f"Binary:         {oc.get('binary') or '-'}")
            print(f"Version:        {oc.get('version') or '-'}")
            print(f"Active Plan:    {totals['plan']}")
            print(
                f"Worker Pool:    {active_cnt}/{max_conc} active slots ({avail_slots} available) | "
                f"queue={res.get('queue_depth', metrics.get('jobs_queued', 0))} | "
                f"lock_busy={oc.get('lock_busy', False)}"
            )
            print(f"Queue Depth:    {res.get('queue_depth', metrics.get('jobs_queued', 0))}")
            print(f"Lock Busy:      {oc.get('lock_busy', False)}")
            print(f"Models:         {totals['model_count']} curated | {disc_count} discovered")
            local_build = _resolve_local_build_model_from_oc_info(oc, res)
            if local_build:
                print(f"Local Build: {local_build} ($0.00 token-saving priority for builder/implement)")
            print(f"Share Target:   {_to_pct(share.get('target_share', DEFAULT_OPENCODE_TARGET_SHARE))}% (current {_to_pct(share.get('current_share', 0.0))}%)")
            print(
                f"Jobs:           total={metrics.get('jobs_total', 0)} | queued={metrics.get('jobs_queued', 0)} | "
                f"running={metrics.get('jobs_running', 0)} | completed={metrics.get('jobs_completed', 0)} | failed={metrics.get('jobs_failed', 0)}"
            )
            print(
                f"Spend:          ${metrics.get('cost_usd', 0.0):.4f} ({metrics.get('cost_vnd', 0):,} VND) | "
                f"tokens={metrics.get('tokens_total', 0):,}"
            )
            print(
                f"Go Allowance:   plan={totals['plan']} | ${totals['total_monthly_usd']:.2f}/month across "
                f"{totals['model_count']} curated models | {disc_count} discovered "
                f"(target share {_to_pct(totals['default_target_share'])}%)"
            )
            monthly_spend = res.get("monthly_spend_by_model") or {}
            if isinstance(monthly_spend, dict):
                nonzero_spend = [(m, float(v or 0.0)) for m, v in monthly_spend.items() if float(v or 0.0) > 0.0]
                if nonzero_spend:
                    nonzero_spend.sort(key=lambda kv: kv[1], reverse=True)
                    top_str = ", ".join(f"{m}=${v:.4f}" for m, v in nonzero_spend[:5])
                    print(f"Monthly Spend:  {top_str}")
            for w in oc.get("warnings") or []:
                print(f"  Warning: {w}")
            for step in oc.get("remediation_steps") or []:
                print(f"  Hint: {step}")
        else:
            print(json.dumps(res, indent=2))

    elif args.command in ("opencode-dispatch", "opencode-ask"):
        parts: list[str] = []
        if args.prompt:
            parts.append(args.prompt)
        if args.prompt_file:
            try:
                with open(args.prompt_file, "r", encoding="utf-8") as f:
                    parts.append(f.read())
            except Exception as e:
                print(json.dumps({"error": f"Failed to read --prompt-file '{args.prompt_file}': {e}"}, indent=2))
                sys.exit(1)
        if args.context_file:
            for ctx_path in args.context_file:
                try:
                    with open(ctx_path, "r", encoding="utf-8") as f:
                        parts.append(f"--- CONTEXT FILE: {ctx_path} ---\n{f.read()}")
                except Exception as e:
                    print(json.dumps({"error": f"Failed to read --context-file '{ctx_path}': {e}"}, indent=2))
                    sys.exit(1)
        full_prompt = "\n\n".join(p for p in parts if p and p.strip())
        if not full_prompt.strip():
            print(json.dumps({"error": "Must provide --prompt, --prompt-file, or --context-file"}, indent=2))
            sys.exit(2)
        if args.no_workspace:
            resolved_workspace = None
        elif args.workspace:
            resolved_workspace = os.path.abspath(os.path.expanduser(args.workspace))
        else:
            resolved_workspace = os.getcwd()
        metadata = {"agent_type": args.agent} if args.agent else None
        res = client.opencode_dispatch(
            prompt=full_prompt,
            model=args.model,
            reasoning_effort=args.reasoning_effort,
            task_id=args.task,
            timeout_sec=args.timeout,
            output_path=args.output,
            redact_secrets=not args.no_redact,
            strict_secrets=args.strict_secrets,
            async_mode=args.async_mode,
            workspace_path=resolved_workspace,
            metadata=metadata,
            job_id=args.job_id,
        )
        if "error" in res:
            print(json.dumps(res, indent=2))
            sys.exit(1)
        if args.format == "text" and not args.json:
            job = res.get("job", res)
            print("=== OpenCode Go CLI Dispatch ===")
            print(f"Job ID:        {job.get('job_id', '-')}")
            print(f"Status:        {job.get('status', res.get('status', '-'))}")
            print(f"Model:         {job.get('model', args.model)} (effort={job.get('reasoning_effort') or '-'})")
            print(f"Provider:      {job.get('provider_model') or '-'}")
            print(f"Workspace:     {job.get('workspace_path') or 'none'}")
            print(f"Artifact:      {job.get('artifact_path') or '-'}")
            print(f"Duration:      {job.get('duration_ms', 0)} ms")
            print(f"Tokens:        in={job.get('input_tokens', 0)} out={job.get('output_tokens', 0)} cache={job.get('cache_tokens', 0)} total={job.get('total_tokens', 0)}")
            print(f"Cost:          ${job.get('cost_usd', 0.0):.4f} ({job.get('cost_vnd', 0):,} VND) multiplier={job.get('pricing_multiplier', 1.0)}")
            if job.get("failover_from_model"):
                print(
                    f"Failover:      {job.get('failover_from_model')} -> {job.get('model')} "
                    f"(reason={job.get('failover_reason') or 'transient'}, attempt={job.get('attempt_count', 2)})"
                )
            redactions = job.get("redactions") or {}
            print(f"Redactions:    {sum(redactions.values()) if isinstance(redactions, dict) else 0}")
            if job.get("error_message"):
                print(f"Error:         {job.get('error_message')}")
            if job.get("summary_excerpt"):
                print(f"\n--- Summary Excerpt ---\n{job['summary_excerpt']}")
        else:
            print(json.dumps(res, indent=2))

    elif args.command == "opencode-jobs":
        res = client.opencode_jobs(job_id=args.job_id, status=args.status, limit=args.limit)
        if "error" in res:
            print(json.dumps(res, indent=2))
            sys.exit(1)
        if args.format == "text" and not args.json:
            jobs = res.get("jobs", [])
            summary = res.get("summary", {})
            print(f"=== OpenCode CLI Jobs ({len(jobs)}) ===")
            if summary:
                print(
                    f"Total: {summary.get('total', len(jobs))} | queued={summary.get('queued', 0)} | "
                    f"running={summary.get('running', 0)} | completed={summary.get('completed', 0)} | "
                    f"failed={summary.get('failed', 0)} | cancelled={summary.get('cancelled', 0)} | "
                    f"cost=${summary.get('total_cost_usd', 0.0):.4f}"
                )
            for j in jobs:
                print(
                    f"  [{j.get('job_id', '-')}] status={j.get('status', '-')} model={j.get('model', '-')} "
                    f"effort={j.get('reasoning_effort') or '-'} task={j.get('task_id') or '-'} "
                    f"cost=${j.get('cost_usd', 0.0):.4f} tokens={j.get('total_tokens', 0)} artifact={j.get('artifact_path') or '-'}"
                )
        else:
            print(json.dumps(res, indent=2))

    elif args.command == "opencode-cancel":
        target_job_id = args.job_id or args.pos_job_id
        if not target_job_id:
            print(json.dumps({"error": "Missing job_id: provide --job-id or positional job_id"}, indent=2))
            sys.exit(2)
        res = client.opencode_cancel(job_id=target_job_id)
        if "error" in res:
            print(json.dumps(res, indent=2))
            sys.exit(1)
        if args.format == "text" and not args.json:
            job = res.get("job", res)
            print(f"Cancelled OpenCode job {job.get('job_id', target_job_id)}: status={job.get('status', 'cancelled')}")
        else:
            print(json.dumps(res, indent=2))

    elif args.command == "preflight":
        parsed_tasks = None
        if args.tasks_json:
            raw_spec = args.tasks_json
            try:
                if os.path.isfile(raw_spec):
                    with open(raw_spec, "r", encoding="utf-8") as f:
                        loaded = json.load(f)
                else:
                    loaded = json.loads(raw_spec)
                if isinstance(loaded, dict) and isinstance(loaded.get("tasks"), list):
                    parsed_tasks = loaded["tasks"]
                elif isinstance(loaded, list):
                    parsed_tasks = loaded
                else:
                    print(json.dumps({"error": "--tasks-json must decode to a JSON array or {\"tasks\": [...]}"}, indent=2))
                    sys.exit(2)
            except Exception as exc:
                print(json.dumps({"error": f"Invalid --tasks-json input: {exc}"}, indent=2))
                sys.exit(2)

        res = client.preflight(
            auto_start=args.auto_start,
            tasks=parsed_tasks,
            target_desktop_share=args.target_desktop_share,
            apply=args.apply,
            driver=args.driver,
            target_os=args.target_os,
            wait_timeout=args.wait_timeout,
            server_script=args.server_script,
            db_path=args.db_path,
            workspace=args.workspace,
            no_desktop=args.no_desktop,
            opencode_available=args.opencode_available,
            no_opencode=args.no_opencode,
            target_opencode_share=args.target_opencode_share,
            budget_mode=args.budget_mode,
            opencode_model=args.opencode_model,
        )
        if args.json or args.format == "json":
            print(json.dumps(res, indent=2))
        else:
            print(format_preflight_text(res))


if __name__ == "__main__":
    main()
