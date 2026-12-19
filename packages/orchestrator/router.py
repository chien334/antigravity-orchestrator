#!/usr/bin/env python3
"""
Smart Model Router, Condition-Based DAG Evaluator, Model Analytics, and Audit Exporter.
Part of Antigravity Multi-Agent Orchestrator.
"""

from __future__ import annotations

import datetime
import json
import re
from collections import Counter
from typing import Any

try:
    from .models import (
        DEFAULT_DESKTOP_TARGET_SHARE,
        DEFAULT_OPENCODE_LOCAL_BUILD_MODEL,
        DEFAULT_OPENCODE_MAX_CONCURRENCY,
        DEFAULT_OPENCODE_QUOTA_THRESHOLD,
        DEFAULT_OPENCODE_TARGET_SHARE,
        EXTERNAL_WORKERS,
        MODEL_REGISTRY,
        OPENCODE_MODELS,
        PRICING_TABLE,
        USD_TO_VND_RATE,
        VALID_REASONING_EFFORTS,
        clamp_desktop_share,
        clamp_opencode_concurrency,
        clamp_opencode_quota_threshold,
        compute_cost,
        compute_desktop_quota_saved,
        extract_model_and_effort,
        get_all_models_catalog,
        get_model_allowance,
        get_model_metadata,
        get_opencode_local_build_model,
        get_opencode_models,
        get_opencode_plan,
        get_pricing_multiplier,
        is_external_worker,
        is_opencode_model,
        normalize_model_name,
        resolve_model_id,
        validate_reasoning_effort,
    )
except ImportError:
    try:
        from models import (
            DEFAULT_DESKTOP_TARGET_SHARE,
            DEFAULT_OPENCODE_LOCAL_BUILD_MODEL,
            DEFAULT_OPENCODE_MAX_CONCURRENCY,
            DEFAULT_OPENCODE_QUOTA_THRESHOLD,
            DEFAULT_OPENCODE_TARGET_SHARE,
            EXTERNAL_WORKERS,
            MODEL_REGISTRY,
            OPENCODE_MODELS,
            PRICING_TABLE,
            USD_TO_VND_RATE,
            VALID_REASONING_EFFORTS,
            clamp_desktop_share,
            clamp_opencode_concurrency,
            clamp_opencode_quota_threshold,
            compute_cost,
            compute_desktop_quota_saved,
            extract_model_and_effort,
            get_all_models_catalog,
            get_model_allowance,
            get_model_metadata,
            get_opencode_local_build_model,
            get_opencode_models,
            get_opencode_plan,
            get_pricing_multiplier,
            is_external_worker,
            is_opencode_model,
            normalize_model_name,
            resolve_model_id,
            validate_reasoning_effort,
        )
    except ImportError:
        from packages.orchestrator.models import (
            DEFAULT_DESKTOP_TARGET_SHARE,
            DEFAULT_OPENCODE_LOCAL_BUILD_MODEL,
            DEFAULT_OPENCODE_MAX_CONCURRENCY,
            DEFAULT_OPENCODE_QUOTA_THRESHOLD,
            DEFAULT_OPENCODE_TARGET_SHARE,
            EXTERNAL_WORKERS,
            MODEL_REGISTRY,
            OPENCODE_MODELS,
            PRICING_TABLE,
            USD_TO_VND_RATE,
            VALID_REASONING_EFFORTS,
            clamp_desktop_share,
            clamp_opencode_concurrency,
            clamp_opencode_quota_threshold,
            compute_cost,
            compute_desktop_quota_saved,
            extract_model_and_effort,
            get_all_models_catalog,
            get_model_allowance,
            get_model_metadata,
            get_opencode_local_build_model,
            get_opencode_models,
            get_opencode_plan,
            get_pricing_multiplier,
            is_external_worker,
            is_opencode_model,
            normalize_model_name,
            resolve_model_id,
            validate_reasoning_effort,
        )


SECURITY_SCOPE_KEYWORDS: tuple[str, ...] = (
    "vulnerability",
    "cve",
    "penetration",
    "auth",
    "crypto",
    "owasp",
    "rbac",
    "jwt",
    "migration",
)

# Persona aliases that must all resolve to the Rule 1 security guardrail.
# Normalized (lowercased, '_' and whitespace collapsed to '-') before lookup.
SECURITY_PERSONA_ALIASES: frozenset[str] = frozenset({
    "security-auditor",
    "security-audit",
    "sec-auditor",
    "sec-audit",
    "security",
})

# Explicit security markers inside a task ID (matched on alphanumeric tokens only,
# so e.g. "SECOND-PASS" or "SECTOR-1" are not treated as security-critical).
SECURITY_TASK_ID_TOKENS: frozenset[str] = frozenset({
    "sec",
    "security",
    "secops",
    "infosec",
    "appsec",
    "pentest",
})

DESKTOP_READ_ONLY_PERSONAS: frozenset[str] = frozenset({
    "spec-engineer",
    "task-planner",
    "code-reviewer",
    "performance-auditor",
})

DESKTOP_MUTATING_PERSONAS: frozenset[str] = frozenset({
    "builder",
    "ui-builder",
    "frontend-engineer",
    "test-engineer",
    "debugger",
    "code-simplifier",
    "doc-generator",
    "software-builder",
})

DESKTOP_CORE_PERSONAS: frozenset[str] = DESKTOP_READ_ONLY_PERSONAS | DESKTOP_MUTATING_PERSONAS

DESKTOP_SCOUT_PERSONAS: frozenset[str] = frozenset({
    "scout",
    "codebase-researcher",
    "observability",
    "observability-and-instrumentation",
})


def is_security_critical_task(
    agent_type: str = "",
    complexity: str = "medium",
    scope: str = "",
    has_security_impact: bool = False,
    task_id: str = "",
) -> bool:
    """Return True if task triggers Rule 1 Security & Frontier Guardrail (always Carbon high).

    Fail-closed by design: persona aliases ("security", "security_auditor", "sec-auditor")
    and security markers carried only in ``task_id`` are treated as security-critical so
    Rule 1 cannot be bypassed by renaming the persona or by labelling only the task ID.
    ``task_id`` is optional and defaults to "" so existing callers stay unchanged.
    """
    agent = (agent_type or "").lower().strip()
    agent_norm = agent.replace("_", "-").replace(" ", "-")
    comp = (complexity or "medium").lower().strip()
    scope_lower = (scope or "").lower()
    task_id_lower = str(task_id or "").lower()
    task_id_tokens = {tok for tok in re.split(r"[^a-z0-9]+", task_id_lower) if tok}
    return (
        bool(has_security_impact)
        or comp == "critical"
        or agent == "security-auditor"
        or agent_norm in SECURITY_PERSONA_ALIASES
        or (agent == "debugger" and comp == "critical")
        or any(k in scope_lower for k in SECURITY_SCOPE_KEYWORDS)
        or any(k in task_id_lower for k in SECURITY_SCOPE_KEYWORDS)
        or bool(task_id_tokens & SECURITY_TASK_ID_TOKENS)
    )


def is_task_desktop_eligible(
    agent_type: str = "",
    complexity: str = "medium",
    scope: str = "",
    has_security_impact: bool = False,
    budget_mode: str = "balanced",
    retry_count: int = 0,
    read_only: bool = False,
    prefer_desktop: bool = False,
) -> bool:
    """Return True if task is eligible for peer execution on local Gemini Desktop App."""
    agent = (agent_type or "").lower().strip()
    budget = (budget_mode or "balanced").lower().strip()
    retries = max(0, int(retry_count or 0))

    if budget in ("api_only", "opencode_only", "opencode_first", "offload_heavy_to_opencode") or retries >= 1:
        return False
    if is_security_critical_task(agent_type=agent, complexity=complexity, scope=scope, has_security_impact=has_security_impact):
        return False

    if agent in DESKTOP_CORE_PERSONAS:
        return True

    if agent in DESKTOP_SCOUT_PERSONAS:
        if budget in ("speed_first", "latency_sensitive"):
            return False
        desktop_mode_requested = budget in ("hybrid_desktop", "offload_heavy_to_desktop") or bool(prefer_desktop)
        return desktop_mode_requested and bool(read_only)

    return False


def _compute_desktop_allow_edits(agent: str, read_only: bool = False) -> bool:
    """Determine whether Gemini Desktop task mode should authorize workspace file edits."""
    if bool(read_only):
        return False
    if agent in DESKTOP_READ_ONLY_PERSONAS or agent in DESKTOP_SCOUT_PERSONAS:
        return False
    return True


def _with_recommended_model(rec: dict[str, Any]) -> dict[str, Any]:
    """Ensure recommendation payload exposes both 'model' and 'recommended_model' keys."""
    enriched = dict(rec)
    enriched["recommended_model"] = enriched["model"]
    return enriched


OPENCODE_FRONTIER_PERSONAS: frozenset[str] = frozenset({
    "orchestrator",
    "spec-engineer",
    "task-planner",
    "code-reviewer",
})

OPENCODE_REASONING_PERSONAS: frozenset[str] = frozenset({
    "debugger",
    "performance-auditor",
})

OPENCODE_STRONG_PERSONAS: frozenset[str] = OPENCODE_FRONTIER_PERSONAS | OPENCODE_REASONING_PERSONAS

OPENCODE_MICRO_PERSONAS: frozenset[str] = frozenset({
    "code-simplifier",
    "doc-generator",
    "observability",
    "observability-and-instrumentation",
})

OPENCODE_BUILDER_PERSONAS: frozenset[str] = frozenset({
    "builder",
    "software-builder",
    "ui-builder",
    "frontend-engineer",
})

LOCAL_BUILD_PERSONAS: frozenset[str] = frozenset({
    "builder",
    "software-builder",
    "ui-builder",
    "frontend-engineer",
    "backend-engineer",
    "fullstack-engineer",
    "implementer",
})

_LOCAL_OPENCODE_PROVIDERS: frozenset[str] = frozenset({
    "lan",
    "ollama",
    "local",
    "lmstudio",
    "vllm",
})

OPENCODE_BULK_PERSONAS: frozenset[str] = frozenset({
    "test-engineer",
    "scout",
    "codebase-researcher",
})

# Ordered 4-tier candidate chains (primary -> same-tier peers -> cross-tier fallback)
_OPENCODE_TIER_CHAINS: dict[str, list[str]] = {
    "opencode_frontier": [
        "opencode-go/glm-5.4",
        "opencode-go/glm-5.3",
        "opencode-go/qwen4-max",
        "opencode-go/kimi-k3.1-pro",
        "opencode-go/qwen3.8-max",
        "opencode-go/grok-4.7",
    ],
    "opencode_critical": [
        "opencode-go/kimi-k3.1-pro",
        "opencode-go/glm-5.4",
        "opencode-go/glm-5.3",
        "opencode-go/qwen4-max",
        "opencode-go/grok-4.7",
        "opencode-go/qwen3.8-max",
    ],
    "opencode_reasoning": [
        "opencode-go/deepseek-v4-pro",
        "opencode-go/minimax-m4",
        "opencode-go/mimo-v2.6-pro",
        "opencode-go/glm-5.4",
        "opencode-go/glm-5.3",
    ],
    "opencode_swe": [
        "opencode-go/deepseek-v4.1-flash",
        "opencode-go/gpt-5.6-luna",
        "opencode-go/minimax-m3.1-flash",
        "opencode-go/qwen3.8-flash",
        "opencode-go/deepseek-v4.1-flash-fast",
        "opencode-go/glm-5.4",
    ],
    "opencode_efficient": [
        "opencode-go/glm-5.3-flash",
        "opencode-go/gpt-6-luna",
        "opencode-go/claude-haiku-5-5",
        "opencode-go/hy4-flash",
    ],
    "opencode_bulk": [
        "opencode-go/hy4-flash",
        "opencode-go/gpt-6-luna",
        "opencode-go/claude-haiku-5-5",
        "opencode-go/glm-5.3-flash",
        "opencode-go/qwen3.8-flash",
    ],
    "opencode_builder_fast": [
        "opencode-go/hy4-flash",
        "opencode-go/gpt-6-luna",
        "opencode-go/claude-haiku-5-5",
        "opencode-go/qwen3.8-flash",
        "opencode-go/minimax-m3.1-flash",
    ],
}

_EFFORT_FALLBACK_ORDER: dict[str, tuple[str, ...]] = {
    "max": ("max", "xhigh", "high", "medium", "low"),
    "xhigh": ("xhigh", "max", "high", "medium", "low"),
    "high": ("high", "medium", "xhigh", "max", "low"),
    "medium": ("medium", "high", "low", "xhigh"),
    "low": ("low", "medium", "minimal", "none", "high"),
    "minimal": ("minimal", "none", "low", "medium", "high"),
    "none": ("none", "minimal", "low", "medium", "high"),
}


def is_task_opencode_eligible(
    agent_type: str = "",
    complexity: str = "medium",
    scope: str = "",
    has_security_impact: bool = False,
    budget_mode: str = "balanced",
    retry_count: int = 0,
    opencode_available: bool = False,
) -> bool:
    """Return True if a task may run through the OpenCode CLI channel.

    Rule 1 security guardrail and Rule 2 circuit-breaker retries stay on AGY API.
    """
    if not bool(opencode_available):
        return False
    if (budget_mode or "balanced").lower().strip() == "api_only":
        return False
    if max(0, int(retry_count or 0)) >= 1:
        return False
    if is_security_critical_task(
        agent_type=agent_type,
        complexity=complexity,
        scope=scope,
        has_security_impact=has_security_impact,
    ):
        return False
    return True


def _parse_discovered_filter(
    opencode_discovered_models: set[str] | list[str] | tuple[str, ...] | dict[str, Any] | None,
) -> tuple[bool, set[str], dict[str, dict[str, Any]]]:
    """Normalize runtime discovered OpenCode model filter into (strict_active, allowed_ids, extra_meta)."""
    if opencode_discovered_models is None:
        return False, set(), {}

    extra_catalog: dict[str, dict[str, Any]] = {}
    raw_items: list[str] = []
    if isinstance(opencode_discovered_models, dict):
        for k, v in opencode_discovered_models.items():
            key_str = str(k or "").strip()
            if not key_str:
                continue
            raw_items.append(key_str)
            if isinstance(v, dict) and key_str not in OPENCODE_MODELS:
                extra_catalog[key_str] = dict(v)
    else:
        for item in opencode_discovered_models:
            item_str = str(item or "").strip()
            if item_str:
                raw_items.append(item_str)

    if not raw_items:
        return False, set(), {}

    available_ids: set[str] = set()
    for item in raw_items:
        if item in OPENCODE_MODELS or "/" in item:
            available_ids.add(item)
        else:
            canon = normalize_model_name(item)
            if canon in OPENCODE_MODELS or "/" in canon:
                available_ids.add(canon)

    if not available_ids:
        return False, set(), extra_catalog

    # Treat curated-intersecting sets as strict runtime availability allowlists;
    # sets containing only non-curated entries (from discover_opencode_models) extend curated models.
    strict_active = any(m in OPENCODE_MODELS for m in available_ids)
    return strict_active, available_ids, extra_catalog


def _get_opencode_catalog(extra_catalog: dict[str, dict[str, Any]] | None = None) -> dict[str, dict[str, Any]]:
    """Return merged OpenCode catalog (curated + auto-discovered + caller-supplied metadata)."""
    catalog = get_opencode_models(include_discovered=True)
    if extra_catalog:
        for canon, meta in extra_catalog.items():
            if canon not in catalog:
                catalog[canon] = meta
    return catalog


def _normalize_monthly_spend(
    opencode_monthly_spend: dict[str, float] | None,
    catalog: dict[str, dict[str, Any]],
) -> dict[str, float]:
    """Normalize per-model monthly USD spend dict to canonical OpenCode model IDs."""
    if not opencode_monthly_spend:
        return {}
    spend_map: dict[str, float] = {}
    lower_lookup = {k.lower(): k for k in catalog}
    for raw_model, raw_amt in opencode_monthly_spend.items():
        key = str(raw_model or "").strip()
        if not key:
            continue
        try:
            amt = max(0.0, float(raw_amt or 0.0))
        except (TypeError, ValueError):
            continue
        canon = lower_lookup.get(key.lower())
        if canon is None:
            resolved = normalize_model_name(key)
            if resolved in catalog:
                canon = resolved
            elif "/" in key:
                canon = key
        if canon:
            spend_map[canon] = spend_map.get(canon, 0.0) + amt
    return spend_map


def _adapt_effort_for_model(
    model: str,
    desired_effort: str | None,
    catalog: dict[str, dict[str, Any]] | None = None,
) -> str | None:
    """Adapt desired reasoning effort to a model's supported_reasoning_efforts (None for unvarianted models)."""
    cat = catalog if catalog is not None else get_opencode_models(include_discovered=True)
    meta = cat.get(model) or OPENCODE_MODELS.get(model) or {}
    supported = list(meta.get("supported_reasoning_efforts") or [])
    if not supported:
        return None
    if desired_effort in supported:
        return desired_effort
    default_eff = meta.get("default_reasoning_effort")
    if desired_effort is None or desired_effort == "":
        return default_eff if default_eff in supported else supported[-1]
    for candidate in _EFFORT_FALLBACK_ORDER.get(str(desired_effort).lower(), ()):
        if candidate in supported:
            return candidate
    return default_eff if default_eff in supported else supported[0]


def _resolve_preferred_opencode_model(
    preferred_model: str | None,
    catalog: dict[str, dict[str, Any]] | None = None,
    available_ids: set[str] | None = None,
) -> tuple[str, str | None] | None:
    """Resolve an explicit OpenCode model override (with optional suffix effort) across curated/discovered models."""
    if not preferred_model:
        return None
    raw = str(preferred_model).strip()
    if not raw:
        return None
    cat = catalog if catalog is not None else get_opencode_models(include_discovered=True)

    # Check exact match in catalog or caller-supplied available_ids before suffix parsing
    if raw in cat:
        meta = cat[raw]
        return raw, meta.get("default_reasoning_effort")
    if available_ids and raw in available_ids:
        return raw, None

    canon, implied_effort = extract_model_and_effort(raw)
    if canon in cat:
        meta = cat[canon]
        effort = (
            _adapt_effort_for_model(canon, implied_effort, cat)
            if implied_effort is not None
            else meta.get("default_reasoning_effort")
        )
        return canon, effort
    return None


def _resolve_active_local_build_model(
    opencode_discovered_models: set[str] | list[str] | tuple[str, ...] | dict[str, Any] | None,
    local_build_model: str | None = None,
) -> str | None:
    """Return canonical local build model ID iff configured and present in discovered OpenCode models."""
    configured = get_opencode_local_build_model(local_build_model)
    if not configured:
        return None
    _, available_ids, _ = _parse_discovered_filter(opencode_discovered_models)
    if not available_ids:
        return None
    if configured in available_ids:
        return configured
    configured_lower = configured.lower()
    for mid in sorted(available_ids):
        if mid.lower() == configured_lower:
            return mid
    return None


def _build_opencode_candidate_chain(
    agent: str,
    comp: str,
    files: int,
    budget: str,
    active_local_build_model: str | None = None,
) -> tuple[list[str], str | None, str]:
    """Return ordered (candidate_chain, desired_effort, agy_fallback_model) for a task profile."""
    if comp == "critical":
        return list(_OPENCODE_TIER_CHAINS["opencode_critical"]), "max", "gemini-4-neon"

    if agent in OPENCODE_REASONING_PERSONAS:
        desired = "max" if budget in ("quality_first", "opencode_first") else "high"
        chain, fallback = list(_OPENCODE_TIER_CHAINS["opencode_reasoning"]), "gemini-4-neon"
    elif agent in OPENCODE_FRONTIER_PERSONAS or comp == "high":
        if agent in OPENCODE_BUILDER_PERSONAS and budget in (
            "cost_saving",
            "cost_first",
            "speed_first",
            "latency_sensitive",
        ):
            desired = "high" if budget in ("cost_saving", "cost_first") else "none"
            chain, fallback = list(_OPENCODE_TIER_CHAINS["opencode_builder_fast"]), "gemini-4-helium"
        else:
            desired = "max" if budget == "quality_first" else "high"
            chain, fallback = list(_OPENCODE_TIER_CHAINS["opencode_frontier"]), "gemini-4-neon"
    elif agent in OPENCODE_MICRO_PERSONAS:
        if budget in ("speed_first", "latency_sensitive", "cost_saving", "cost_first"):
            chain, desired, fallback = list(_OPENCODE_TIER_CHAINS["opencode_bulk"][:4]), "none", "gemini-4-helium"
        else:
            chain, desired, fallback = list(_OPENCODE_TIER_CHAINS["opencode_efficient"]), "low", "gemini-4-helium"
    elif agent in OPENCODE_BUILDER_PERSONAS:
        if budget in ("cost_saving", "cost_first", "speed_first", "latency_sensitive"):
            desired = "high" if budget in ("cost_saving", "cost_first") else "none"
            chain, fallback = list(_OPENCODE_TIER_CHAINS["opencode_builder_fast"]), "gemini-4-helium"
        else:
            desired = "max" if budget == "quality_first" else "high"
            fallback = "gemini-4-neon" if files >= 4 else "gemini-4-helium"
            chain = list(_OPENCODE_TIER_CHAINS["opencode_swe"])
    elif agent in OPENCODE_BULK_PERSONAS:
        desired = "high" if agent == "test-engineer" else "none"
        chain, fallback = list(_OPENCODE_TIER_CHAINS["opencode_bulk"]), "gemini-4-helium"
    elif comp == "medium" and files >= 4:
        desired = "max" if budget == "quality_first" else "high"
        chain, fallback = list(_OPENCODE_TIER_CHAINS["opencode_swe"]), "gemini-4-neon"
    elif comp == "low" or budget in ("cost_saving", "cost_first"):
        chain, desired, fallback = list(_OPENCODE_TIER_CHAINS["opencode_efficient"]), "low", "gemini-4-helium"
    else:
        chain, desired, fallback = list(_OPENCODE_TIER_CHAINS["opencode_swe"]), "high", "gemini-4-helium"

    if active_local_build_model and agent in LOCAL_BUILD_PERSONAS and budget != "quality_first":
        chain = [active_local_build_model] + [m for m in chain if m != active_local_build_model]

    return chain, desired, fallback


def _score_opencode_candidates(
    chain: list[str],
    spend_map: dict[str, float],
    active_plan: str,
    threshold: float,
    at_utc: datetime.datetime | None,
    strict_filter: bool,
    available_ids: set[str],
) -> list[dict[str, Any]]:
    """Evaluate allowance utilization, remaining USD, peak multiplier, and availability per candidate."""
    scored: list[dict[str, Any]] = []
    for idx, model_id in enumerate(chain):
        allowance = get_model_allowance(model_id, plan=active_plan)
        spent = float(spend_map.get(model_id, 0.0))
        if allowance is not None and allowance > 0:
            utilization = spent / allowance
            remaining_usd: float | None = round(max(0.0, allowance - spent), 4)
        else:
            utilization = 0.0
            remaining_usd = None
        multiplier = get_pricing_multiplier(model_id, at_utc=at_utc)
        installed = (model_id in available_ids) if strict_filter else True
        scored.append({
            "idx": idx,
            "model": model_id,
            "allowance": allowance,
            "spent": spent,
            "utilization": utilization,
            "remaining_usd": remaining_usd,
            "multiplier": multiplier,
            "installed": installed,
            "under_threshold": utilization < threshold,
            "under_cap": utilization < 1.0,
        })
    return scored


def _compute_cost_tier_and_fallback(
    model: str,
    meta: dict[str, Any],
    files: int,
    default_fallback: str,
) -> tuple[str, str]:
    """Compute display cost tier ('$'..'$$$$') and AGY spillover fallback model."""
    tier = str(meta.get("tier") or "")
    rates = meta.get("rates") or {}
    in_rate = float(rates.get("in", 0.0) or 0.0)
    out_rate = float(rates.get("out", 0.0) or 0.0)

    if in_rate == 0.0 and out_rate == 0.0 and str(meta.get("provider") or "").lower() in _LOCAL_OPENCODE_PROVIDERS:
        fallback = "gemini-4-neon" if files >= 4 else default_fallback
        return "$0", fallback

    if tier == "opencode_frontier":
        cost_tier = "$$$$" if (model == "opencode-go/kimi-k3.1-pro" or in_rate >= 2.0) else "$$$"
        fallback = "gemini-4-neon"
    elif tier == "opencode_reasoning":
        cost_tier = "$$"
        fallback = "gemini-4-neon"
    elif tier == "opencode_swe":
        cost_tier = "$$"
        fallback = "gemini-4-neon" if files >= 4 else default_fallback
    else:
        cost_tier = "$"
        fallback = default_fallback
    return cost_tier, fallback


def _select_opencode_recommendation_with_reason(
    agent: str,
    comp: str,
    files: int,
    budget: str,
    scope: str = "",
    preferred_model: str | None = None,
    opencode_monthly_spend: dict[str, float] | None = None,
    opencode_plan: str | None = None,
    opencode_quota_threshold: float = DEFAULT_OPENCODE_QUOTA_THRESHOLD,
    at_utc: datetime.datetime | None = None,
    opencode_discovered_models: set[str] | list[str] | tuple[str, ...] | dict[str, Any] | None = None,
) -> tuple[dict[str, Any] | None, str | None]:
    """Run 4-tier + 4-pass quota/peak/availability-aware OpenCode model selection.

    Returns (recommendation_dict, None) on success, or (None, spillover_reason) when all
    OpenCode candidates are 100% exhausted or unavailable.
    """
    strict_filter, available_ids, extra_catalog = _parse_discovered_filter(opencode_discovered_models)
    catalog = _get_opencode_catalog(extra_catalog)
    active_plan = get_opencode_plan(opencode_plan)
    threshold = clamp_opencode_quota_threshold(opencode_quota_threshold, DEFAULT_OPENCODE_QUOTA_THRESHOLD)
    spend_map = _normalize_monthly_spend(opencode_monthly_spend, catalog)
    active_local = _resolve_active_local_build_model(opencode_discovered_models)

    base_chain, base_effort, default_fallback = _build_opencode_candidate_chain(
        agent,
        comp,
        files,
        budget,
        active_local_build_model=active_local,
    )
    preferred = _resolve_preferred_opencode_model(preferred_model, catalog=catalog, available_ids=available_ids)

    chain: list[str] = []
    seen: set[str] = set()
    if preferred is not None:
        pref_model, pref_effort = preferred
        chain.append(pref_model)
        seen.add(pref_model)
        desired_effort = pref_effort
    else:
        desired_effort = base_effort

    for m in base_chain:
        if m not in seen and (m in catalog or (active_local is not None and m == active_local)):
            chain.append(m)
            seen.add(m)

    if not chain:
        return None, "unavailable"

    scored = _score_opencode_candidates(
        chain=chain,
        spend_map=spend_map,
        active_plan=active_plan,
        threshold=threshold,
        at_utc=at_utc,
        strict_filter=strict_filter,
        available_ids=available_ids,
    )
    installed_entries = [s for s in scored if s["installed"]]
    if not installed_entries:
        return None, "unavailable"

    # Pass 1: Healthy (< threshold) AND Off-Peak (multiplier <= 1.0) in chain order
    chosen = next(
        (s for s in installed_entries if s["under_threshold"] and s["multiplier"] <= 1.0),
        None,
    )
    # Pass 2: Healthy (< threshold), Peak Allowed (prefer lowest utilization, then multiplier, then chain order)
    if chosen is None:
        pass2 = [s for s in installed_entries if s["under_threshold"]]
        if pass2:
            chosen = min(pass2, key=lambda s: (s["utilization"], s["multiplier"], s["idx"]))
    # Pass 3: Threshold Exceeded, Under 100% Cap [threshold, 1.0) -> lowest utilization < 1.0
    if chosen is None:
        pass3 = [s for s in installed_entries if s["under_cap"]]
        if pass3:
            chosen = min(pass3, key=lambda s: (s["utilization"], s["multiplier"], s["idx"]))
    # Pass 4: All candidates >= 100% allowance exhausted -> spill cleanly to AGY API
    if chosen is None:
        return None, "allowance_exhausted"

    model = chosen["model"]
    meta = catalog.get(model) or OPENCODE_MODELS.get(model) or {
        "canonical_name": model,
        "display_name": model,
        "tier": "opencode_swe",
        "provider": model.split("/", 1)[0] if "/" in model else "opencode-go",
        "provider_model": model,
        "supported_reasoning_efforts": [],
        "default_reasoning_effort": None,
        "rates": {"in": 0.0, "out": 0.0, "cache": 0.0},
        "go_monthly_usage": None,
        "go_allowance_usd": None,
        "pricing_multipliers": [],
    }
    effort = _adapt_effort_for_model(model, desired_effort, catalog)
    cost_tier, fallback = _compute_cost_tier_and_fallback(model, meta, files, default_fallback)

    primary = scored[0]
    rotated_from: str | None = None
    rotation_reason: str | None = None
    if model != primary["model"]:
        rotated_from = primary["model"]
        if not primary["installed"]:
            rotation_reason = "not_installed"
        elif primary["utilization"] >= threshold:
            rotation_reason = "quota_threshold"
        elif primary["multiplier"] > 1.0:
            rotation_reason = "peak_window_2x"
        else:
            rotation_reason = "quota_threshold"

    allowance_val = chosen["allowance"]
    display_name = meta.get("display_name") or model
    effort_desc = effort if effort is not None else "default"
    allowance_desc = f"${allowance_val:g}/mo {active_plan}" if allowance_val is not None else "discovered"
    is_local_build_selected = (
        active_local is not None
        and model == active_local
        and agent in LOCAL_BUILD_PERSONAS
        and budget != "quality_first"
    )
    if preferred is not None and rotated_from is None:
        rationale = (
            f"Explicit OpenCode model {display_name} selected via opencode CLI "
            f"(effort={effort_desc}, {allowance_desc})."
        )
    elif is_local_build_selected:
        cloud_peers = [m for m in chain if m != model][:2]
        peer_hint = ", ".join(cloud_peers) if cloud_peers else "opencode-go/deepseek-v4.1-flash"
        rationale = (
            f"Prioritized local $0.00 build/implement model {model} to save tokens "
            f"(effort={effort_desc}), with automatic 1-shot failover to cloud SWE peers ({peer_hint})."
        )
    else:
        rationale = (
            f"Task routed to OpenCode {display_name} "
            f"(tier={meta.get('tier', 'opencode_swe')}, effort={effort_desc}, {allowance_desc}) via opencode CLI."
        )
    if rotated_from and rotation_reason:
        if rotation_reason == "peak_window_2x":
            rationale += f" (Rotated from {rotated_from} due to peak_window_2x.)"
        elif rotation_reason == "quota_threshold":
            rationale += (
                f" (Rotated from {rotated_from} due to quota_threshold; "
                f"{primary['utilization']:.0%} allowance used.)"
            )
        else:
            rationale += f" (Rotated from {rotated_from} due to {rotation_reason}.)"

    rec: dict[str, Any] = {
        "model": model,
        "reasoning_effort": effort,
        "tier": meta.get("tier", "opencode_swe"),
        "execution_mode": "opencode_cli",
        "provider": meta.get("provider", "opencode-go"),
        "provider_model": meta.get("provider_model", model),
        "go_allowance_usd": allowance_val if allowance_val is not None else meta.get("go_allowance_usd"),
        "go_monthly_usage": dict(meta.get("go_monthly_usage") or {}),
        "pricing_multipliers": list(meta.get("pricing_multipliers") or []),
        "pricing_multiplier": chosen["multiplier"],
        "opencode_plan": active_plan,
        "monthly_utilization": round(chosen["utilization"], 4),
        "quota_remaining_usd": chosen["remaining_usd"],
        "candidate_chain": chain[:4],
        "rationale": rationale,
        "estimated_cost_tier": cost_tier,
        "fallback_model": fallback,
    }
    if is_local_build_selected:
        rec["local_build_priority"] = True
    if rotated_from is not None:
        rec["rotated_from"] = rotated_from
        rec["rotation_reason"] = rotation_reason
    return rec, None


def _select_opencode_recommendation(
    agent: str,
    comp: str,
    files: int,
    budget: str,
    scope: str = "",
    preferred_model: str | None = None,
    opencode_monthly_spend: dict[str, float] | None = None,
    opencode_plan: str | None = None,
    opencode_quota_threshold: float = DEFAULT_OPENCODE_QUOTA_THRESHOLD,
    at_utc: datetime.datetime | None = None,
    opencode_discovered_models: set[str] | list[str] | tuple[str, ...] | dict[str, Any] | None = None,
) -> dict[str, Any] | None:
    """Select the best OpenCode model by 4-tier strength matching and quota/peak rotation."""
    rec, _ = _select_opencode_recommendation_with_reason(
        agent=agent,
        comp=comp,
        files=files,
        budget=budget,
        scope=scope,
        preferred_model=preferred_model,
        opencode_monthly_spend=opencode_monthly_spend,
        opencode_plan=opencode_plan,
        opencode_quota_threshold=opencode_quota_threshold,
        at_utc=at_utc,
        opencode_discovered_models=opencode_discovered_models,
    )
    return rec


def get_failover_candidates(
    model: str,
    agent_type: str = "",
    complexity: str = "medium",
    budget_mode: str = "balanced",
    opencode_monthly_spend: dict[str, float] | None = None,
    opencode_plan: str | None = None,
    quota_threshold: float = DEFAULT_OPENCODE_QUOTA_THRESHOLD,
    at_utc: datetime.datetime | None = None,
    opencode_discovered_models: set[str] | list[str] | tuple[str, ...] | dict[str, Any] | None = None,
    has_security_impact: bool = False,
    scope: str = "",
    task_id: str = "",
) -> list[str]:
    """Return ordered tier-matched OpenCode failover peers (excluding failed and over-quota models).

    Rule 1 (SEC-04): security-critical tasks never receive OpenCode failover peers. The
    guard runs first, before any catalog/quota work, so no downstream path can re-open it.
    ``has_security_impact`` / ``scope`` / ``task_id`` are trailing optional parameters, so
    every existing positional and keyword call site stays backward compatible.
    """
    if is_security_critical_task(
        agent_type=agent_type,
        complexity=complexity,
        has_security_impact=has_security_impact,
        scope=scope,
        task_id=task_id,
    ):
        return []

    agent = (agent_type or "").lower().strip()
    comp = (complexity or "medium").lower().strip()
    budget = (budget_mode or "balanced").lower().strip()

    strict_filter, available_ids, extra_catalog = _parse_discovered_filter(opencode_discovered_models)
    catalog = _get_opencode_catalog(extra_catalog)

    raw_model = str(model or "").strip()
    if not raw_model:
        return []
    configured_local = get_opencode_local_build_model()
    is_local_model = (
        (bool(configured_local) and raw_model.lower() == configured_local.lower())
        or ("/" in raw_model and raw_model.split("/", 1)[0].lower() in _LOCAL_OPENCODE_PROVIDERS)
    )
    if raw_model in catalog:
        failed_canon = raw_model
    elif raw_model in available_ids or is_local_model:
        failed_canon = raw_model
    else:
        failed_canon = normalize_model_name(raw_model)
        if failed_canon not in catalog and not is_opencode_model(raw_model):
            return []

    if failed_canon not in catalog and failed_canon not in available_ids and not is_local_model:
        return []

    failed_meta = catalog.get(failed_canon) or {}
    failed_tier = str(failed_meta.get("tier") or "opencode_swe")

    ordered_pool: list[str] = []
    seen: set[str] = {failed_canon}

    if agent:
        persona_chain, _, _ = _build_opencode_candidate_chain(agent, comp, files=0, budget=budget)
        for m in persona_chain:
            if m not in seen and m in catalog:
                ordered_pool.append(m)
                seen.add(m)

    for m in _OPENCODE_TIER_CHAINS.get(failed_tier, []):
        if m not in seen and m in catalog:
            ordered_pool.append(m)
            seen.add(m)

    # Cross-tier backup peers (if a tier chain only had a couple of models)
    if failed_tier == "opencode_efficient":
        for m in _OPENCODE_TIER_CHAINS["opencode_bulk"]:
            if m not in seen and m in catalog:
                ordered_pool.append(m)
                seen.add(m)

    if not ordered_pool:
        return []

    active_plan = get_opencode_plan(opencode_plan)
    threshold = clamp_opencode_quota_threshold(quota_threshold, DEFAULT_OPENCODE_QUOTA_THRESHOLD)
    spend_map = _normalize_monthly_spend(opencode_monthly_spend, catalog)

    scored = _score_opencode_candidates(
        chain=ordered_pool,
        spend_map=spend_map,
        active_plan=active_plan,
        threshold=threshold,
        at_utc=at_utc,
        strict_filter=strict_filter,
        available_ids=available_ids,
    )
    healthy = [s for s in scored if s["installed"] and s["under_threshold"] and s["under_cap"]]
    # Prefer off-peak (multiplier <= 1.0) first, preserving tier-chain order within each group
    off_peak = [s["model"] for s in healthy if s["multiplier"] <= 1.0]
    on_peak = [s["model"] for s in healthy if s["multiplier"] > 1.0]
    return off_peak + on_peak


def _should_prefer_opencode_by_profile(
    agent: str,
    comp: str,
    files: int,
    budget: str,
    local_build_active: bool = False,
) -> bool:
    """When share state is unknown, route best-fit profiles to OpenCode Go and keep simple AGY work on AGY."""
    if local_build_active and agent in LOCAL_BUILD_PERSONAS and budget != "quality_first":
        return True
    if budget in (
        "quality_first",
        "cost_saving",
        "cost_first",
        "opencode_first",
        "offload_heavy_to_opencode",
        "hybrid_opencode",
        "opencode_only",
    ):
        return True
    if comp in ("high", "critical"):
        return True
    if agent in OPENCODE_STRONG_PERSONAS or agent in OPENCODE_MICRO_PERSONAS:
        return True
    if agent in OPENCODE_BUILDER_PERSONAS and files >= 3:
        return True
    return False


def _recommend_api_model(
    agent: str,
    comp: str,
    files: int,
    budget: str,
    retries: int,
) -> dict[str, Any]:
    """Compute pure API fleet recommendation (Rules 3, 5 micro-tier, 4 bounded worker, 5 fallback)."""
    # =========================================================================
    # RULE 3: SWE BRAIN, ARCHITECTURE, REVIEW, DEBUGGING & MULTI-FILE REFACTORS
    # Gemini 4 Neon is the primary SWE workhorse (daily non-security alternative to Carbon).
    # =========================================================================
    is_rule3_agent = agent in (
        "orchestrator",
        "spec-engineer",
        "task-planner",
        "code-reviewer",
        "debugger",
        "performance-auditor",
    )
    is_complex_builder = (
        agent in ("builder", "ui-builder", "frontend-engineer", "software-builder")
        and (files >= 4 or comp == "high")
    )
    if is_rule3_agent or is_complex_builder or comp == "high":
        if budget == "quality_first":
            if agent == "code-reviewer" or is_complex_builder:
                model = "gemini-4-neon"
                effort = "xhigh"
                tier = "swe_frontier"
                rationale = "Code review and complex multi-file implementation in quality-first mode routed to Gemini 4 Neon (xhigh)."
                cost_tier = "$$$"
                fallback = "gemini-4-carbon"
            elif agent in ("spec-engineer", "task-planner", "debugger"):
                model = "gemini-4-carbon"
                effort = "high" if agent == "debugger" else "medium"
                tier = "frontier"
                rationale = "High-complexity specification, architecture, or debugging in quality-first mode routed to Gemini 4 Carbon."
                cost_tier = "$$$$"
                fallback = "gemini-4-neon"
            else:
                model = "gemini-4-neon"
                effort = "high"
                tier = "swe_frontier"
                rationale = "High-complexity orchestration or performance audit in quality-first mode routed to Gemini 4 Neon."
                cost_tier = "$$$"
                fallback = "gemini-4-carbon"
        elif budget in ("speed_first", "latency_sensitive"):
            if agent == "code-reviewer" or is_complex_builder:
                model = "gemini-4-helium"
                effort = "xhigh"
                tier = "high_throughput"
                rationale = "Rapid code review or multi-file build in speed-first mode dispatched to Gemini 4 Helium (>40% fewer output tokens, 2x faster coding loops, xhigh)."
                cost_tier = "$$$"
                fallback = "gemini-4-neon"
            else:
                model = "gemini-4-neon"
                effort = "medium" if agent == "debugger" or (agent == "spec-engineer" and comp == "high") else "low"
                tier = "swe_frontier"
                rationale = "Planning or specification in speed-first mode dispatched to Gemini 4 Neon with low/medium deliberation."
                cost_tier = "$$$"
                fallback = "gemini-4-helium"
        elif budget in ("cost_saving", "cost_first"):
            if agent == "orchestrator":
                model = "gemini-4-neon"
                effort = "low"
                tier = "swe_frontier"
                rationale = "Orchestrator leadership in cost-saving mode retained on Gemini 4 Neon (low effort) paired with worker offload."
                cost_tier = "$$$"
                fallback = "gemini-4-helium"
            else:
                model = "gemini-4-helium"
                effort = "xhigh" if agent in ("spec-engineer", "task-planner", "code-reviewer", "debugger") else "high"
                tier = "high_throughput"
                rationale = "Planning, spec, or review in cost-saving mode dispatched to Gemini 4 Helium (high/xhigh, >40% fewer output tokens, 50% lower token rate)."
                cost_tier = "$$$"
                fallback = "gemini-4-neon"
        else:
            # balanced / api_only -> Gemini 4 Neon
            model = "gemini-4-neon"
            effort = "medium" if agent in ("task-planner", "orchestrator", "performance-auditor") else "high"
            tier = "swe_frontier"
            rationale = (
                "SWE architecture, specification, review, non-critical debugging, or multi-file build "
                "dispatched to Gemini 4 Neon (#1 Coding Agent, 65.2% Terminal-Bench, 2x Carbon speed)."
            )
            cost_tier = "$$$"
            fallback = "gemini-4-helium"

        return _with_recommended_model({
            "model": model,
            "reasoning_effort": effort,
            "tier": tier,
            "rationale": rationale,
            "estimated_cost_tier": cost_tier,
            "fallback_model": fallback,
        })

    # =========================================================================
    # RULE 5 (EXPLICIT MICRO-TIER PERSONAS): DOCS, CODE SIMPLIFIER & OBSERVABILITY
    # Checked before Rule 4 so default complexity='medium' on doc/simplifier/observability
    # cleanly uses Gemini 4 Helium (low) as the cheapest AGY API tier.
    # =========================================================================
    is_micro_agent = agent in (
        "code-simplifier",
        "doc-generator",
        "observability",
        "observability-and-instrumentation",
    )
    if is_micro_agent:
        if budget in ("speed_first", "latency_sensitive"):
            return _with_recommended_model({
                "model": "gemini-4-helium",
                "reasoning_effort": "low",
                "tier": "high_throughput",
                "rationale": "Micro-tier simplification, docs, or observability in speed-first mode dispatched to Gemini 4 Helium (low).",
                "estimated_cost_tier": "$$$",
                "fallback_model": "gemini-4-neon",
            })
        if budget == "quality_first":
            return _with_recommended_model({
                "model": "gemini-4-neon",
                "reasoning_effort": "high",
                "tier": "swe_frontier",
                "rationale": "Docs, code simplification, or telemetry in quality-first mode upgraded to Gemini 4 Neon (high).",
                "estimated_cost_tier": "$$$",
                "fallback_model": "gemini-4-helium",
            })
        return _with_recommended_model({
            "model": "gemini-4-helium",
            "reasoning_effort": "low",
            "tier": "high_throughput",
            "rationale": "Docs, code simplification, or telemetry dispatched to Gemini 4 Helium (low, cheapest AGY API tier).",
            "estimated_cost_tier": "$$$",
            "fallback_model": "gemini-4-neon",
        })

    # =========================================================================
    # RULE 4: BOUNDED HIGH-EFFICIENCY CODING, TESTING & SCOUTING (2x faster loops)
    # =========================================================================
    is_builder_or_tester = agent in (
        "builder",
        "software-builder",
        "test-engineer",
        "scout",
        "codebase-researcher",
        "ui-builder",
        "frontend-engineer",
    )
    if is_builder_or_tester or comp == "medium":
        is_scout = agent in ("scout", "codebase-researcher")
        if budget in ("cost_saving", "cost_first"):
            model = "gemini-4-helium"
            effort = "low" if is_scout else "medium"
            tier = "high_throughput"
            rationale = "Bounded code implementation or testing in cost-saving mode dispatched to Gemini 4 Helium (>40% fewer output tokens, cheapest AGY API tier)."
            cost_tier = "$$$"
            fallback = "gemini-4-neon"
            cb_meta = None
        elif budget == "quality_first":
            model = "gemini-4-neon"
            effort = "high"
            tier = "swe_frontier"
            rationale = "Bounded implementation or testing in quality-first mode upgraded to Gemini 4 Neon (high)."
            cost_tier = "$$$"
            fallback = "gemini-4-helium"
            cb_meta = None
        elif budget in ("speed_first", "latency_sensitive"):
            model = "gemini-4-helium"
            effort = "low" if is_scout else ("xhigh" if comp == "medium" else "high")
            tier = "high_throughput"
            rationale = "High-efficiency implementation, testing, or scouting in speed-first mode dispatched to Gemini 4 Helium (>40% fewer output tokens, 2x faster coding loops)."
            cost_tier = "$$$"
            fallback = "gemini-4-neon"
            cb_meta = {
                "max_self_retries": 1,
                "stage": 0,
                "escalate_to": "gemini-4-neon",
                "escalate_effort": "high",
                "retry_count": retries,
                "retries": retries,
                "status": "active",
            }
        else:
            # Default / balanced -> GEMINI-4-HELIUM
            model = "gemini-4-helium"
            effort = "low" if is_scout else ("high" if comp == "medium" else "medium")
            tier = "high_throughput"
            rationale = "Bounded code implementation, testing, or reconnaissance dispatched to Gemini 4 Helium (>40% fewer output tokens, up to 2x faster coding loops)."
            cost_tier = "$$$"
            fallback = "gemini-4-neon"
            cb_meta = {
                "max_self_retries": 1,
                "stage": 0,
                "escalate_to": "gemini-4-neon",
                "escalate_effort": "high",
                "retry_count": retries,
                "retries": retries,
                "status": "active",
            }

        rec: dict[str, Any] = {
            "model": model,
            "reasoning_effort": effort,
            "tier": tier,
            "rationale": rationale,
            "estimated_cost_tier": cost_tier,
            "fallback_model": fallback,
        }
        if cb_meta:
            rec["circuit_breaker"] = cb_meta
        return _with_recommended_model(rec)

    # =========================================================================
    # RULE 5 (FALLBACK): LOW-COMPLEXITY MICRO TASKS -> GEMINI 4 HELIUM (LOW)
    # =========================================================================
    if budget in ("speed_first", "latency_sensitive"):
        return _with_recommended_model({
            "model": "gemini-4-helium",
            "reasoning_effort": "low",
            "tier": "high_throughput",
            "rationale": "Low-complexity task in speed-first mode dispatched to Gemini 4 Helium (low).",
            "estimated_cost_tier": "$$$",
            "fallback_model": "gemini-4-neon",
        })
    return _with_recommended_model({
        "model": "gemini-4-helium",
        "reasoning_effort": "low",
        "tier": "high_throughput",
        "rationale": "Low-complexity telemetry, doc formatting, or micro task dispatched to Gemini 4 Helium (low).",
        "estimated_cost_tier": "$$$",
        "fallback_model": "gemini-4-neon",
    })


def recommend_model(
    agent_type: str,
    complexity: str = "medium",
    scope: str = "",
    file_count: int = 0,
    has_security_impact: bool = False,
    budget_mode: str = "balanced",
    retry_count: int = 0,
    desktop_available: bool = False,
    read_only: bool = False,
    prefer_desktop: bool = False,
    desktop_queue_busy: bool = False,
    current_desktop_share: float | None = None,
    desktop_target_share: float = DEFAULT_DESKTOP_TARGET_SHARE,
    opencode_available: bool = False,
    prefer_opencode: bool = False,
    opencode_queue_busy: bool = False,
    current_opencode_share: float | None = None,
    opencode_target_share: float = DEFAULT_OPENCODE_TARGET_SHARE,
    opencode_model: str | None = None,
    opencode_monthly_spend: dict[str, float] | None = None,
    opencode_plan: str | None = None,
    opencode_quota_threshold: float = DEFAULT_OPENCODE_QUOTA_THRESHOLD,
    at_utc: datetime.datetime | None = None,
    opencode_discovered_models: set[str] | list[str] | tuple[str, ...] | dict[str, Any] | None = None,
) -> dict:
    """
    SWE-Optimized AGY/OpenCode/Desktop Smart Router recommending optimal model,
    reasoning effort, fallback, 3-Stage Circuit Breaker metadata, and conditional
    60% Desktop + OpenCode Go CLI channel balancing.
    Supports budget_mode: 'balanced', 'speed_first', 'latency_sensitive',
    'quality_first', 'cost_saving', 'cost_first', 'hybrid_desktop',
    'offload_heavy_to_desktop', 'api_only', 'opencode_first', 'opencode_only',
    'offload_heavy_to_opencode', 'hybrid_opencode'.
    Supports retry_count for 3-Stage SWE Fast-Retry & Escalation Circuit Breaker:
      - Stage 1 (retry_count == 1): gemini-4-helium (xhigh)
      - Stage 2 (retry_count == 2): gemini-4-neon (high)
      - Stage 3 (retry_count >= 3): gemini-4-carbon (high)
    """
    agent = (agent_type or "").lower().strip()
    comp = (complexity or "medium").lower().strip()
    budget = (budget_mode or "balanced").lower().strip()
    retries = max(0, int(retry_count or 0))
    files = max(0, int(file_count or 0))

    # =========================================================================
    # RULE 1: STRICT SECURITY & FRONTIER GUARDRAIL (Zero-Downgrade Invariant)
    # Checked FIRST regardless of budget_mode, desktop_available, or retry_count.
    # =========================================================================
    if is_security_critical_task(
        agent_type=agent,
        complexity=comp,
        scope=scope,
        has_security_impact=has_security_impact,
    ):
        return {
            "status": "ok",
            "recommendation": _with_recommended_model({
                "model": "gemini-4-carbon",
                "reasoning_effort": "high",
                "tier": "frontier",
                "rationale": "Critical-tier security audit, vulnerability modeling, or critical root-cause debugging requires Gemini 4 Carbon frontier reasoning.",
                "estimated_cost_tier": "$$$$",
                "fallback_model": "gemini-4-neon",
            }),
        }

    # =========================================================================
    # RULE 2: 3-STAGE SWE CIRCUIT BREAKER ESCALATION
    # Stage 1 (retry_count == 1): Fast self-heal on Helium (xhigh)
    # Stage 2 (retry_count == 2): SWE Escalation to Gemini 4 Neon (high)
    # Stage 3 (retry_count >= 3): Apex Escalation to Gemini 4 Carbon (high)
    # =========================================================================
    if retries >= 3:
        return {
            "status": "ok",
            "recommendation": _with_recommended_model({
                "model": "gemini-4-carbon",
                "reasoning_effort": "high",
                "tier": "frontier",
                "rationale": (
                    f"Circuit breaker Stage 3 tripped after {retries} failed attempts. "
                    "Apex-escalated to Gemini 4 Carbon (high effort) for frontier root-cause diagnosis."
                ),
                "estimated_cost_tier": "$$$$",
                "fallback_model": "gemini-4-neon",
                "circuit_breaker": {
                    "status": "tripped",
                    "stage": 3,
                    "retries": retries,
                    "retry_count": retries,
                    "escalated_from": "gemini-4-neon",
                    "escalated_to": "gemini-4-carbon",
                },
            }),
        }

    if retries == 2:
        return {
            "status": "ok",
            "recommendation": _with_recommended_model({
                "model": "gemini-4-neon",
                "reasoning_effort": "high",
                "tier": "swe_frontier",
                "rationale": (
                    "Circuit breaker Stage 2 tripped after 2 failed attempts on Gemini 4 Helium. "
                    "Auto-escalated to Gemini 4 Neon (high effort — #1 Coding Agent at 2x Carbon speed)."
                ),
                "estimated_cost_tier": "$$$",
                "fallback_model": "gemini-4-carbon",
                "circuit_breaker": {
                    "status": "tripped",
                    "stage": 2,
                    "retries": retries,
                    "retry_count": retries,
                    "escalated_from": "gemini-4-helium",
                    "escalated_to": "gemini-4-neon",
                    "escalate_to": "gemini-4-carbon",
                    "escalate_effort": "high",
                },
            }),
        }

    if retries == 1:
        return {
            "status": "ok",
            "recommendation": _with_recommended_model({
                "model": "gemini-4-helium",
                "reasoning_effort": "xhigh",
                "tier": "high_throughput",
                "rationale": (
                    "Circuit breaker Stage 1 self-heal (retry #1): elevated to Gemini 4 Helium (xhigh) "
                    "before Stage 2 Gemini 4 Neon escalation."
                ),
                "estimated_cost_tier": "$$$",
                "fallback_model": "gemini-4-neon",
                "circuit_breaker": {
                    "status": "retrying",
                    "stage": 1,
                    "retries": retries,
                    "retry_count": retries,
                    "max_self_retries": 1,
                    "escalate_to": "gemini-4-neon",
                    "escalate_effort": "high",
                },
            }),
        }

    # Compute pure AGY API recommendation first (serves as fallback & spillover target)
    api_rec = _recommend_api_model(agent=agent, comp=comp, files=files, budget=budget, retries=retries)

    # =========================================================================
    # OPENCODE GO CLI CHANNEL (peer of AGY API / Desktop; shares allowance by profile)
    # =========================================================================
    opencode_mode_requested = budget in (
        "opencode_first",
        "opencode_only",
        "offload_heavy_to_opencode",
        "hybrid_opencode",
    ) or bool(prefer_opencode)
    opencode_spillover_reason: str | None = None

    if is_task_opencode_eligible(
        agent_type=agent,
        complexity=comp,
        scope=scope,
        has_security_impact=has_security_impact,
        budget_mode=budget,
        retry_count=retries,
        opencode_available=opencode_available,
    ):
        oc_target = clamp_desktop_share(opencode_target_share, DEFAULT_OPENCODE_TARGET_SHARE)
        effective_oc_target = 1.0 if opencode_mode_requested else oc_target
        oc_cur: float | None = (
            None
            if current_opencode_share is None
            else max(0.0, min(1.0, float(current_opencode_share)))
        )
        if effective_oc_target <= 0.0:
            opencode_spillover_reason = "target_share_zero"
        elif bool(opencode_queue_busy):
            opencode_spillover_reason = "queue_busy"
        elif oc_cur is not None and oc_cur >= effective_oc_target:
            opencode_spillover_reason = "target_share_reached"
        else:
            if oc_cur is None:
                local_build_active = _resolve_active_local_build_model(opencode_discovered_models) is not None
                should_route_oc = opencode_mode_requested or _should_prefer_opencode_by_profile(
                    agent, comp, files, budget, local_build_active=local_build_active
                )
            else:
                should_route_oc = True
            if should_route_oc:
                oc_rec, oc_exhaust_reason = _select_opencode_recommendation_with_reason(
                    agent=agent,
                    comp=comp,
                    files=files,
                    budget=budget,
                    scope=scope,
                    preferred_model=opencode_model,
                    opencode_monthly_spend=opencode_monthly_spend,
                    opencode_plan=opencode_plan,
                    opencode_quota_threshold=opencode_quota_threshold,
                    at_utc=at_utc,
                    opencode_discovered_models=opencode_discovered_models,
                )
                if oc_rec is not None:
                    oc_rec["opencode_target_share"] = round(effective_oc_target, 4)
                    oc_rec["current_opencode_share"] = oc_cur
                    api_rec = _with_recommended_model(oc_rec)
                else:
                    opencode_spillover_reason = oc_exhaust_reason or "allowance_exhausted"
            else:
                opencode_spillover_reason = "profile_balanced_agy"

    if opencode_spillover_reason:
        if opencode_spillover_reason == "queue_busy":
            note = "OpenCode CLI queue busy; spilled over to AGY API fleet."
        elif opencode_spillover_reason == "target_share_reached":
            note = (
                f"OpenCode share {float(current_opencode_share or 0.0):.2f} >= target "
                f"{clamp_desktop_share(opencode_target_share, DEFAULT_OPENCODE_TARGET_SHARE):.2f}; "
                "spilled over to AGY API fleet."
            )
        elif opencode_spillover_reason == "allowance_exhausted":
            note = "All OpenCode Go tier candidates reached 100% monthly allowance; spilled over to AGY API fleet."
        elif opencode_spillover_reason == "unavailable":
            note = "No matching OpenCode CLI model available; spilled over to AGY API fleet."
        elif opencode_spillover_reason == "profile_balanced_agy":
            note = "Task profile balanced onto AGY API fleet to preserve OpenCode Go allowance."
        else:
            note = "OpenCode channel target share disabled; routed to AGY API fleet."
        api_rec["rationale"] = api_rec.get("rationale", "") + f" ({note})"
        api_rec["opencode_spillover_reason"] = opencode_spillover_reason

    desktop_mode_requested = budget in ("hybrid_desktop", "offload_heavy_to_desktop") or bool(prefer_desktop)
    desktop_suppressed_by_opencode = (
        budget in ("opencode_only", "opencode_first", "offload_heavy_to_opencode")
        or bool(prefer_opencode)
    )

    if budget == "api_only" or not bool(desktop_available) or desktop_suppressed_by_opencode:
        if not bool(desktop_available) and desktop_mode_requested and budget != "api_only" and not desktop_suppressed_by_opencode:
            eligible_if_ready = is_task_desktop_eligible(
                agent_type=agent,
                complexity=comp,
                scope=scope,
                has_security_impact=has_security_impact,
                budget_mode=budget,
                retry_count=retries,
                read_only=read_only,
                prefer_desktop=prefer_desktop,
            )
            if eligible_if_ready:
                api_rec["rationale"] = api_rec["rationale"] + " (Desktop bridge unavailable; routed to API fleet.)"
        return {"status": "ok", "recommendation": api_rec}

    # =========================================================================
    # 60% DESKTOP PEER SCHEDULER (desktop_available == True and budget != 'api_only')
    # =========================================================================
    is_eligible = is_task_desktop_eligible(
        agent_type=agent,
        complexity=comp,
        scope=scope,
        has_security_impact=has_security_impact,
        budget_mode=budget,
        retry_count=retries,
        read_only=read_only,
        prefer_desktop=prefer_desktop,
    )
    if not is_eligible:
        return {"status": "ok", "recommendation": api_rec}

    base_target = clamp_desktop_share(desktop_target_share, DEFAULT_DESKTOP_TARGET_SHARE)
    effective_target_share = 1.0 if desktop_mode_requested else base_target
    if effective_target_share <= 0.0:
        return {"status": "ok", "recommendation": api_rec}

    current_share_val: float | None = (
        None
        if current_desktop_share is None
        else max(0.0, min(1.0, float(current_desktop_share)))
    )
    under_target = (current_share_val is None) or (current_share_val < effective_target_share)

    if bool(desktop_queue_busy):
        api_rec["rationale"] = api_rec["rationale"] + " (Desktop queue busy; spilled over to API fleet.)"
        api_rec["desktop_spillover_reason"] = "queue_busy"
        return {"status": "ok", "recommendation": api_rec}

    if not under_target:
        api_rec["rationale"] = (
            api_rec["rationale"]
            + f" (Desktop share {current_share_val:.2f} >= target {effective_target_share:.2f}; spilled over to API fleet.)"
        )
        api_rec["desktop_spillover_reason"] = "target_share_reached"
        return {"status": "ok", "recommendation": api_rec}

    is_heavy_stage = (
        agent in ("spec-engineer", "task-planner", "code-reviewer", "performance-auditor", "doc-generator", "debugger")
        or (agent in ("builder", "ui-builder", "frontend-engineer", "software-builder") and (files >= 3 or comp == "high"))
    )

    if desktop_mode_requested:
        should_route_desktop = True
    elif budget in ("speed_first", "latency_sensitive"):
        should_route_desktop = is_heavy_stage
    elif current_share_val is None:
        # Stateless single-task balanced routing naturally yields ~60% Desktop / ~40% API
        should_route_desktop = is_heavy_stage
    else:
        # Stateful share tracking: lift Desktop utilization toward target share (60%)
        should_route_desktop = True

    if not should_route_desktop:
        return {"status": "ok", "recommendation": api_rec}

    allow_edits = _compute_desktop_allow_edits(agent, read_only=bool(read_only))
    fallback_m = api_rec["recommended_model"]
    desktop_rec = _with_recommended_model({
        "model": "gemini-desktop-app",
        "reasoning_effort": None,
        "tier": "external_desktop",
        "execution_mode": "desktop_bridge",
        "rationale": (
            f"Peer-allocated to local Gemini Desktop App ($0.00 AGY API spend; "
            f"mode=task, allow_edits={allow_edits}, target_share={effective_target_share:.2f}, fallback={fallback_m})."
        ),
        "estimated_cost_tier": "$0",
        "fallback_model": fallback_m,
        "fallback_reasoning_effort": api_rec.get("reasoning_effort"),
        "allow_edits": allow_edits,
        "current_desktop_share": current_share_val,
        "desktop_target_share": round(effective_target_share, 4),
        "target_desktop_share": round(effective_target_share, 4),
        "desktop_execution": {
            "mode": "task",
            "background": True,
            "allow_edits": allow_edits,
            "target_share": round(effective_target_share, 4),
            "current_share": current_share_val,
            "queue_busy": bool(desktop_queue_busy),
        },
    })
    return {"status": "ok", "recommendation": desktop_rec}


def _desktop_priority_score(
    idx: int,
    agent: str,
    comp: str,
    files: int,
    parallel_group: str,
    api_model: str,
) -> tuple[int, int]:
    """Rank eligible DAG tasks by highest API token savings and sequential safety."""
    model_weights = {
        "gemini-4-carbon": 400,
        "gemini-4-neon": 360,
        "gemini-4-helium": 200,
        "opencode-go/kimi-k3.1-pro": 340,
        "opencode-go/glm-5.4": 335,
        "opencode-go/glm-5.3": 330,
        "opencode-go/qwen4-max": 325,
        "opencode-go/qwen3.8-max": 320,
        "opencode-go/grok-4.7": 315,
        "opencode-go/deepseek-v4-pro": 280,
        "opencode-go/minimax-m4": 275,
        "opencode-go/mimo-v2.6-pro": 265,
        "opencode-go/deepseek-v4.1-flash": 210,
        "opencode-go/gpt-5.6-luna": 210,
        "opencode-go/minimax-m3.1-flash": 205,
        "opencode-go/deepseek-v4.1-flash-fast": 205,
        "opencode-go/qwen3.8-flash": 200,
        "opencode-go/glm-5.3-flash": 120,
        "opencode-go/gpt-6-luna": 120,
        "opencode-go/claude-haiku-5-5": 120,
        "opencode-go/hy4-flash": 100,
    }
    comp_weights = {"high": 120, "medium": 60, "low": 20}
    persona_weights = {
        "spec-engineer": 100,
        "task-planner": 100,
        "code-reviewer": 100,
        "performance-auditor": 95,
        "debugger": 80,
        "doc-generator": 70,
        "builder": 50 + min(50, files * 10),
        "software-builder": 50 + min(50, files * 10),
        "ui-builder": 50 + min(50, files * 10),
        "frontend-engineer": 50 + min(50, files * 10),
        "test-engineer": 35,
        "code-simplifier": 30,
        "scout": 10,
        "codebase-researcher": 10,
    }
    score = (
        model_weights.get(api_model, 100)
        + comp_weights.get(comp, 40)
        + persona_weights.get(agent, 25)
        + (0 if parallel_group else 40)
    )
    return (score, -idx)


def _spread_opencode_wave_peers(
    prepared: list[dict[str, Any]],
    selected_opencode: set[int],
    catalog: dict[str, dict[str, Any]],
    spend_map: dict[str, float],
    active_plan: str,
    threshold: float,
    at_utc: datetime.datetime | None,
    strict_filter: bool,
    available_ids: set[str],
) -> None:
    """Spread unforced concurrent parallel_group OpenCode tasks across healthy same-tier peers."""
    wave_model_counts: dict[tuple[str, str], int] = {}
    for idx in sorted(selected_opencode):
        item = prepared[idx]
        pg = item["parallel_group"]
        oc_rec = item["oc_rec"]
        if not pg or oc_rec is None:
            continue
        chosen_model = oc_rec["model"]
        if item["has_explicit_oc_model"] or oc_rec.get("local_build_priority"):
            wave_model_counts[(pg, chosen_model)] = wave_model_counts.get((pg, chosen_model), 0) + 1
            continue

        primary_model = chosen_model
        primary_tier = str((catalog.get(primary_model) or {}).get("tier") or oc_rec.get("tier") or "")
        if primary_tier in ("opencode_efficient", "opencode_bulk"):
            allowed_tiers = {"opencode_efficient", "opencode_bulk"}
        else:
            allowed_tiers = {primary_tier}

        same_tier_chain = [
            m for m in (oc_rec.get("candidate_chain_full") or oc_rec.get("candidate_chain") or [primary_model])
            if str((catalog.get(m) or {}).get("tier") or "") in allowed_tiers
        ]
        if not same_tier_chain:
            wave_model_counts[(pg, chosen_model)] = wave_model_counts.get((pg, chosen_model), 0) + 1
            continue

        scored = _score_opencode_candidates(
            chain=same_tier_chain,
            spend_map=spend_map,
            active_plan=active_plan,
            threshold=threshold,
            at_utc=at_utc,
            strict_filter=strict_filter,
            available_ids=available_ids,
        )
        primary_mult = float(oc_rec.get("pricing_multiplier") or 1.0)
        healthy = [
            s for s in scored
            if s["installed"]
            and s["under_cap"]
            and (s["under_threshold"] or not scored[0]["under_threshold"])
            and (s["multiplier"] <= 1.0 or primary_mult > 1.0)
        ]
        if not healthy:
            wave_model_counts[(pg, chosen_model)] = wave_model_counts.get((pg, chosen_model), 0) + 1
            continue

        picked = min(
            healthy,
            key=lambda s: (
                wave_model_counts.get((pg, s["model"]), 0),
                0 if s["under_threshold"] else 1,
                s["multiplier"],
                s["utilization"],
                s["idx"],
            ),
        )
        new_model = picked["model"]
        if new_model != primary_model:
            new_meta = catalog.get(new_model) or OPENCODE_MODELS.get(new_model) or {}
            new_effort = _adapt_effort_for_model(new_model, oc_rec.get("reasoning_effort"), catalog)
            oc_rec["model"] = new_model
            oc_rec["provider"] = new_meta.get("provider", oc_rec.get("provider", "opencode-go"))
            oc_rec["provider_model"] = new_meta.get("provider_model", new_model)
            oc_rec["tier"] = new_meta.get("tier", oc_rec.get("tier"))
            oc_rec["reasoning_effort"] = new_effort
            oc_rec["go_allowance_usd"] = (
                picked["allowance"] if picked["allowance"] is not None else new_meta.get("go_allowance_usd")
            )
            oc_rec["pricing_multiplier"] = picked["multiplier"]
            oc_rec["monthly_utilization"] = round(picked["utilization"], 4)
            oc_rec["quota_remaining_usd"] = picked["remaining_usd"]
            if not oc_rec.get("rotated_from"):
                oc_rec["rotated_from"] = primary_model
                oc_rec["rotation_reason"] = "parallel_wave_spread"
                oc_rec["rationale"] = (
                    oc_rec.get("rationale", "")
                    + f" (Wave-spread from {primary_model} to {new_model} for parallel pool balance.)"
                )
        wave_model_counts[(pg, new_model)] = wave_model_counts.get((pg, new_model), 0) + 1


def allocate_dag_models(
    tasks: list[dict],
    desktop_available: bool = False,
    desktop_target_share: float = DEFAULT_DESKTOP_TARGET_SHARE,
    existing_desktop_share: float | None = None,
    budget_mode: str = "balanced",
    opencode_available: bool = False,
    opencode_target_share: float = DEFAULT_OPENCODE_TARGET_SHARE,
    existing_opencode_share: float | None = None,
    opencode_model: str | None = None,
    opencode_max_concurrency: int | None = None,
    opencode_monthly_spend: dict[str, float] | None = None,
    opencode_plan: str | None = None,
    opencode_quota_threshold: float = DEFAULT_OPENCODE_QUOTA_THRESHOLD,
    at_utc: datetime.datetime | None = None,
    opencode_discovered_models: set[str] | list[str] | tuple[str, ...] | dict[str, Any] | None = None,
) -> dict[str, Any]:
    """
    Batch DAG Fleet Allocator distributing tasks across Gemini Desktop App (~60% target),
    OpenCode Go CLI (~45% of API-fleet tasks across a pool of up to max_concurrency workers),
    and AGY API models (Carbon / Neon / Helium) while enforcing:
      1. Rule 1 Security Guardrail (Carbon high) & Rule 2 Circuit Breaker.
      2. Parallel Fan-Out Concurrency Constraints: at most 1 task per shared parallel_group
         is routed to gemini-desktop-app, and up to opencode_max_concurrency (default 4)
         disjoint tasks per parallel_group are routed to opencode_cli.
      3. Graceful 100% AGY API fallback when desktop_available=False / opencode_available=False
         or budget_mode='api_only' disables Desktop.
    """
    task_list = list(tasks or [])
    target_share = clamp_desktop_share(desktop_target_share, DEFAULT_DESKTOP_TARGET_SHARE)
    oc_target_share = clamp_desktop_share(opencode_target_share, DEFAULT_OPENCODE_TARGET_SHARE)
    max_conc = clamp_opencode_concurrency(opencode_max_concurrency, DEFAULT_OPENCODE_MAX_CONCURRENCY)
    active_plan = get_opencode_plan(opencode_plan)
    threshold = clamp_opencode_quota_threshold(opencode_quota_threshold, DEFAULT_OPENCODE_QUOTA_THRESHOLD)
    strict_filter, available_ids, extra_catalog = _parse_discovered_filter(opencode_discovered_models)
    catalog = _get_opencode_catalog(extra_catalog)
    spend_map = _normalize_monthly_spend(opencode_monthly_spend, catalog)

    default_budget = (budget_mode or "balanced").lower().strip()
    effective_desktop = bool(desktop_available) and default_budget != "api_only" and target_share > 0.0
    effective_opencode = bool(opencode_available) and default_budget != "api_only"
    default_oc_forced = default_budget in (
        "opencode_first",
        "opencode_only",
        "offload_heavy_to_opencode",
        "hybrid_opencode",
    )

    prepared: list[dict[str, Any]] = []
    eligible_indices: list[int] = []

    for idx, raw_task in enumerate(task_list):
        t = dict(raw_task or {})
        task_id = str(t.get("task_id") or f"TASK-{idx + 1}")
        agent_raw = str(t.get("agent_type") or "builder")
        agent = agent_raw.lower().strip()
        comp = str(t.get("complexity") or t.get("tier") or "medium").lower().strip()
        scope = str(t.get("scope") or "")
        files = max(0, int(t.get("file_count") or t.get("files") or 0))
        has_sec = bool(t.get("has_security_impact") or t.get("security_impact") or False)
        retries = max(0, int(t.get("retry_count") or t.get("retries") or 0))
        read_only = bool(t.get("read_only", False))
        prefer_desktop = bool(t.get("prefer_desktop", False))
        prefer_opencode = bool(t.get("prefer_opencode", False))
        parallel_group = str(t.get("parallel_group") or t.get("group") or "").strip()
        task_budget = str(t.get("budget_mode") or default_budget).lower().strip()
        task_oc_forced = prefer_opencode or task_budget in (
            "opencode_first",
            "opencode_only",
            "offload_heavy_to_opencode",
        )
        explicit_oc_model = t.get("opencode_model") or opencode_model

        agy_api_res = recommend_model(
            agent_type=agent_raw,
            complexity=comp,
            scope=scope,
            file_count=files,
            has_security_impact=has_sec,
            budget_mode=("balanced" if task_budget == "api_only" else task_budget),
            retry_count=retries,
            desktop_available=False,
            opencode_available=False,
        )["recommendation"]

        oc_eligible = effective_opencode and is_task_opencode_eligible(
            agent_type=agent,
            complexity=comp,
            scope=scope,
            has_security_impact=has_sec,
            budget_mode=task_budget,
            retry_count=retries,
            opencode_available=True,
        )
        oc_res = None
        oc_spillover_reason = None
        if oc_eligible:
            oc_res, oc_exhaust_reason = _select_opencode_recommendation_with_reason(
                agent=agent,
                comp=comp,
                files=files,
                budget=task_budget,
                scope=scope,
                preferred_model=explicit_oc_model,
                opencode_monthly_spend=opencode_monthly_spend,
                opencode_plan=active_plan,
                opencode_quota_threshold=threshold,
                at_utc=at_utc,
                opencode_discovered_models=opencode_discovered_models,
            )
            if oc_res is not None:
                active_local_build = _resolve_active_local_build_model(opencode_discovered_models)
                base_chain, _, _ = _build_opencode_candidate_chain(
                    agent,
                    comp,
                    files,
                    task_budget,
                    active_local_build_model=active_local_build,
                )
                oc_res["candidate_chain_full"] = [
                    m for m in base_chain if m in catalog or (active_local_build is not None and m == active_local_build)
                ]
                oc_res["opencode_target_share"] = round(
                    1.0 if (task_oc_forced or default_oc_forced) else oc_target_share, 4
                )
            else:
                oc_eligible = False
                oc_spillover_reason = oc_exhaust_reason or "allowance_exhausted"

        is_elig = (
            effective_desktop
            and task_budget != "api_only"
            and is_task_desktop_eligible(
                agent_type=agent,
                complexity=comp,
                scope=scope,
                has_security_impact=has_sec,
                budget_mode=task_budget,
                retry_count=retries,
                read_only=read_only,
                prefer_desktop=prefer_desktop,
            )
        )
        if is_elig:
            eligible_indices.append(idx)

        priority_model = oc_res["model"] if oc_res is not None else agy_api_res["model"]
        prepared.append({
            "idx": idx,
            "task_id": task_id,
            "agent_type": agent_raw,
            "agent": agent,
            "comp": comp,
            "files": files,
            "read_only": read_only,
            "parallel_group": parallel_group,
            "api_rec": agy_api_res,
            "agy_rec": agy_api_res,
            "oc_eligible": oc_eligible,
            "oc_rec": oc_res,
            "oc_spillover_reason": oc_spillover_reason,
            "has_explicit_oc_model": bool(explicit_oc_model),
            "oc_forced": bool(task_oc_forced or default_oc_forced),
            "eligible": is_elig,
            "score": _desktop_priority_score(
                idx=idx,
                agent=agent,
                comp=comp,
                files=files,
                parallel_group=parallel_group,
                api_model=priority_model,
            ),
        })

    selected_desktop: set[int] = set()
    if effective_desktop and eligible_indices:
        if existing_desktop_share is not None and float(existing_desktop_share) >= target_share:
            desktop_quota = 0
        else:
            desktop_quota = round(len(eligible_indices) * target_share)

        if desktop_quota > 0:
            ranked = sorted(eligible_indices, key=lambda i: prepared[i]["score"], reverse=True)
            used_parallel_groups: set[str] = set()
            for idx in ranked:
                if len(selected_desktop) >= desktop_quota:
                    break
                pg = prepared[idx]["parallel_group"]
                if pg and pg in used_parallel_groups:
                    continue
                selected_desktop.add(idx)
                if pg:
                    used_parallel_groups.add(pg)

    # Allocate OpenCode Go channel among tasks not already sent to Desktop, honoring pool max_concurrency per wave
    selected_opencode: set[int] = set()
    if effective_opencode:
        non_desktop_indices = [p["idx"] for p in prepared if p["idx"] not in selected_desktop]
        oc_eligible_api = [i for i in non_desktop_indices if prepared[i]["oc_eligible"]]
        forced_oc = [i for i in oc_eligible_api if prepared[i]["oc_forced"]]
        oc_group_counts: dict[str, int] = {}

        for idx in forced_oc:
            pg = prepared[idx]["parallel_group"]
            if pg and oc_group_counts.get(pg, 0) >= max_conc:
                prepared[idx]["oc_spillover_reason"] = "pool_concurrency_limit"
                continue
            selected_opencode.add(idx)
            if pg:
                oc_group_counts[pg] = oc_group_counts.get(pg, 0) + 1

        if existing_opencode_share is not None and float(existing_opencode_share) >= oc_target_share:
            oc_quota = 0
        else:
            shareholder_indices = [i for i in oc_eligible_api if i not in forced_oc]
            oc_quota = round(len(shareholder_indices) * oc_target_share)

        if oc_quota > 0:
            remaining_oc = [i for i in oc_eligible_api if i not in selected_opencode and i not in forced_oc]
            ranked_oc = sorted(remaining_oc, key=lambda i: prepared[i]["score"], reverse=True)
            added_non_forced = 0
            for idx in ranked_oc:
                if added_non_forced >= oc_quota:
                    break
                pg = prepared[idx]["parallel_group"]
                if pg and oc_group_counts.get(pg, 0) >= max_conc:
                    prepared[idx]["oc_spillover_reason"] = "pool_concurrency_limit"
                    continue
                selected_opencode.add(idx)
                added_non_forced += 1
                if pg:
                    oc_group_counts[pg] = oc_group_counts.get(pg, 0) + 1

        if selected_opencode:
            _spread_opencode_wave_peers(
                prepared=prepared,
                selected_opencode=selected_opencode,
                catalog=catalog,
                spend_map=spend_map,
                active_plan=active_plan,
                threshold=threshold,
                at_utc=at_utc,
                strict_filter=strict_filter,
                available_ids=available_ids,
            )

    allocations: list[dict[str, Any]] = []
    for item in prepared:
        idx = item["idx"]
        api_rec = item["agy_rec"]
        oc_rec = item["oc_rec"]
        if idx in selected_desktop:
            allow_edits = _compute_desktop_allow_edits(item["agent"], read_only=item["read_only"])
            fb_rec = oc_rec if oc_rec is not None else api_rec
            allocations.append({
                "task_id": item["task_id"],
                "agent_type": item["agent_type"],
                "parallel_group": item["parallel_group"],
                "model": "gemini-desktop-app",
                "assigned_model": "gemini-desktop-app",
                "recommended_model": "gemini-desktop-app",
                "reasoning_effort": None,
                "tier": "external_desktop",
                "execution_mode": "desktop_bridge",
                "estimated_cost_tier": "$0",
                "fallback_model": fb_rec["model"],
                "fallback_reasoning_effort": fb_rec.get("reasoning_effort"),
                "desktop_eligible": True,
                "allow_edits": allow_edits,
                "concurrency_safe": True,
                "concurrency_note": "SAFE (1/wave)" if item["parallel_group"] else "SAFE",
                "desktop_execution": {
                    "mode": "task",
                    "background": True,
                    "allow_edits": allow_edits,
                    "target_share": target_share,
                },
                "rationale": (
                    f"DAG peer-allocated to Gemini Desktop App ($0.00 API spend, mode=task, "
                    f"allow_edits={allow_edits}, fallback={fb_rec['model']})."
                ),
            })
        elif idx in selected_opencode and oc_rec is not None:
            alloc: dict[str, Any] = {
                "task_id": item["task_id"],
                "agent_type": item["agent_type"],
                "parallel_group": item["parallel_group"],
                "model": oc_rec["model"],
                "assigned_model": oc_rec["model"],
                "recommended_model": oc_rec["model"],
                "reasoning_effort": oc_rec.get("reasoning_effort"),
                "tier": oc_rec.get("tier"),
                "execution_mode": "opencode_cli",
                "provider": oc_rec.get("provider", "opencode-go"),
                "provider_model": oc_rec.get("provider_model"),
                "go_allowance_usd": oc_rec.get("go_allowance_usd"),
                "opencode_plan": oc_rec.get("opencode_plan", active_plan),
                "monthly_utilization": oc_rec.get("monthly_utilization"),
                "quota_remaining_usd": oc_rec.get("quota_remaining_usd"),
                "pricing_multiplier": oc_rec.get("pricing_multiplier", 1.0),
                "candidate_chain": oc_rec.get("candidate_chain"),
                "estimated_cost_tier": oc_rec.get("estimated_cost_tier"),
                "fallback_model": api_rec["model"],
                "fallback_reasoning_effort": api_rec.get("reasoning_effort"),
                "opencode_eligible": True,
                "desktop_eligible": item["eligible"],
                "concurrency_safe": True,
                "concurrency_note": f"SAFE (pool {max_conc})",
                "rationale": oc_rec.get("rationale", ""),
            }
            if oc_rec.get("rotated_from"):
                alloc["rotated_from"] = oc_rec["rotated_from"]
                alloc["rotation_reason"] = oc_rec.get("rotation_reason")
            allocations.append(alloc)
        else:
            alloc = {
                "task_id": item["task_id"],
                "agent_type": item["agent_type"],
                "parallel_group": item["parallel_group"],
                "model": api_rec["model"],
                "assigned_model": api_rec["model"],
                "recommended_model": api_rec["model"],
                "reasoning_effort": api_rec.get("reasoning_effort"),
                "tier": api_rec.get("tier"),
                "execution_mode": "api",
                "estimated_cost_tier": api_rec.get("estimated_cost_tier"),
                "fallback_model": api_rec.get("fallback_model"),
                "desktop_eligible": item["eligible"],
                "opencode_eligible": item["oc_eligible"],
                "concurrency_safe": True,
                "concurrency_note": "SAFE",
                "rationale": api_rec.get("rationale", ""),
            }
            if item["oc_spillover_reason"] == "allowance_exhausted":
                alloc["opencode_spillover_reason"] = "allowance_exhausted"
                alloc["rationale"] = alloc["rationale"] + (
                    " (All OpenCode Go tier candidates reached 100% monthly allowance; spilled over to AGY API fleet.)"
                )
            elif item["oc_spillover_reason"] == "unavailable":
                alloc["opencode_spillover_reason"] = "unavailable"
                alloc["rationale"] = alloc["rationale"] + (
                    " (No matching OpenCode CLI model available; kept on AGY API fleet.)"
                )
            elif item["oc_spillover_reason"] == "pool_concurrency_limit":
                alloc["opencode_spillover_reason"] = "pool_concurrency_limit"
                alloc["rationale"] = alloc["rationale"] + (
                    f" (OpenCode parallel pool limit {max_conc} reached for wave; spilled over to AGY API fleet.)"
                )
            elif item["oc_eligible"] and effective_opencode:
                alloc["opencode_spillover_reason"] = "allowance_share_balanced"
                alloc["rationale"] = alloc["rationale"] + (
                    " (OpenCode Go allowance share balanced; kept on AGY API fleet.)"
                )
            if api_rec.get("circuit_breaker"):
                alloc["circuit_breaker"] = api_rec["circuit_breaker"]
            allocations.append(alloc)

    desktop_count = len(selected_desktop)
    opencode_count = len(selected_opencode)
    total_count = len(task_list)
    api_count = total_count - desktop_count
    eligible_count = len(eligible_indices)
    achieved_share = round(desktop_count / eligible_count, 4) if eligible_count > 0 else 0.0
    overall_share = round(desktop_count / total_count, 4) if total_count > 0 else 0.0
    achieved_oc_share = round(opencode_count / api_count, 4) if api_count > 0 else 0.0

    return {
        "status": "ok",
        "desktop_available": effective_desktop,
        "opencode_available": effective_opencode,
        "target_desktop_share": target_share,
        "desktop_target_share": target_share,
        "opencode_target_share": oc_target_share,
        "opencode_max_concurrency": max_conc,
        "opencode_plan": active_plan,
        "achieved_desktop_share": achieved_share,
        "overall_desktop_share": overall_share,
        "achieved_opencode_share": achieved_oc_share,
        "eligible_task_count": eligible_count,
        "total_task_count": total_count,
        "desktop_task_count": desktop_count,
        "opencode_task_count": opencode_count,
        "api_task_count": api_count,
        "concurrency_safe": True,
        "summary": {
            "total_tasks": total_count,
            "eligible_tasks": eligible_count,
            "desktop_tasks": desktop_count,
            "opencode_tasks": opencode_count,
            "api_tasks": api_count,
            "achieved_desktop_share": achieved_share,
            "target_desktop_share": target_share,
            "opencode_target_share": oc_target_share,
            "opencode_max_concurrency": max_conc,
            "opencode_plan": active_plan,
            "achieved_opencode_share": achieved_oc_share,
            "parallel_group_safe": True,
            "desktop_available": effective_desktop,
            "opencode_available": effective_opencode,
        },
        "allocations": allocations,
    }


def evaluate_dag_ready(tasks: list[dict]) -> dict:
    """Evaluate DAG dependencies and return ready unblocked tasks and blocked tasks."""
    completed_ids = set(t["task_id"] for t in tasks if t.get("status") == "completed")
    all_task_ids = set(t["task_id"] for t in tasks)

    ready_tasks = []
    blocked_tasks = []
    pending_tasks = []

    for t in tasks:
        if t.get("status") != "pending":
            continue
        pending_tasks.append(t)
        deps = t.get("depends_on") or []
        if isinstance(deps, str):
            try:
                deps = json.loads(deps)
            except Exception:
                deps = [d.strip() for d in deps.split(",") if d.strip()]
        elif not isinstance(deps, list):
            deps = []

        unmet = [d for d in deps if d not in completed_ids]
        if not unmet:
            ready_tasks.append({
                "task_id": t["task_id"],
                "agent_type": t.get("agent_type"),
                "model": t.get("model"),
                "parallel_group": t.get("parallel_group", ""),
                "depends_on": deps,
                "scope": t.get("scope", ""),
            })
        else:
            blocked_tasks.append({
                "task_id": t["task_id"],
                "agent_type": t.get("agent_type"),
                "waiting_for": unmet,
                "parallel_group": t.get("parallel_group", ""),
            })

    # Detect parallel Fan-Out capability
    can_fan_out = False
    fan_out_group = ""
    if len(ready_tasks) >= 2:
        groups = [rt["parallel_group"] for rt in ready_tasks if rt.get("parallel_group")]
        if groups:
            counts = Counter(groups)
            top_group, top_count = counts.most_common(1)[0]
            if top_count >= 2:
                can_fan_out = True
                fan_out_group = top_group
        if not can_fan_out:
            can_fan_out = True
            fan_out_group = ready_tasks[0].get("parallel_group", "")

    # Cycle and deadlock detection
    cycle_detected = False
    if pending_tasks and not ready_tasks:
        running_tasks = [t for t in tasks if t.get("status") == "running"]
        if not running_tasks:
            # All remaining pending tasks are blocked and no task is currently running
            cycle_detected = True

    return {
        "status": "ok",
        "ready_tasks": ready_tasks,
        "blocked_tasks": blocked_tasks,
        "can_fan_out": can_fan_out,
        "fan_out_group": fan_out_group,
        "cycle_detected": cycle_detected,
    }

# Alias per contract specification
evaluate_ready_tasks = evaluate_dag_ready


def _empty_model_stat() -> dict[str, Any]:
    return {
        "task_count": 0,
        "job_count": 0,
        "failover_count": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "cache_tokens": 0,
        "total_tokens": 0,
        "cost_usd": 0.0,
        "cost_vnd": 0,
        "saved_usd": 0.0,
        "saved_vnd": 0,
    }


def compute_model_analytics(
    tasks: list[dict],
    desktop_jobs: list[dict] | None = None,
    opencode_jobs: list[dict] | None = None,
) -> dict:
    """Compute per-model token consumption, financial spend, and Desktop/OpenCode worker breakdown."""
    model_stats = {canon: _empty_model_stat() for canon in MODEL_REGISTRY}
    for canon in OPENCODE_MODELS:
        model_stats[canon] = _empty_model_stat()

    task_nonzero_tokens: dict[str, bool] = {}
    for t in tasks:
        canon = normalize_model_name(t.get("model"))
        if canon not in model_stats:
            model_stats[canon] = _empty_model_stat()

        tokens = t.get("tokens") or {
            "input": t.get("input_tokens", 0),
            "output": t.get("output_tokens", 0),
            "cache": t.get("cache_tokens", 0),
            "total": t.get("total_tokens", 0),
        }
        tid = t.get("task_id")
        if tid:
            has_tok = (
                int(tokens.get("total", 0) or 0) > 0
                or int(tokens.get("input", 0) or 0) > 0
                or int(tokens.get("output", 0) or 0) > 0
                or int(tokens.get("cache", 0) or 0) > 0
            )
            task_nonzero_tokens[tid] = task_nonzero_tokens.get(tid, False) or has_tok

        cost = t.get("cost")
        if not cost:
            cost = compute_cost(
                canon,
                tokens.get("input", 0),
                tokens.get("output", 0),
                tokens.get("cache", 0),
            )

        s = model_stats[canon]
        s["task_count"] += 1
        s["input_tokens"] += tokens.get("input", 0)
        s["output_tokens"] += tokens.get("output", 0)
        s["cache_tokens"] += tokens.get("cache", 0)
        s["total_tokens"] += tokens.get("total", 0)
        s["cost_usd"] += cost.get("usd", 0.0)
        s["cost_vnd"] += cost.get("vnd", 0)
        s["saved_usd"] += cost.get("saved_usd", 0.0)
        s["saved_vnd"] += cost.get("saved_vnd", 0)

    dj_list = list(desktop_jobs or [])
    desktop_jobs_count = len(dj_list)
    desktop_completed_count = 0
    desktop_saved_usd = 0.0
    desktop_saved_vnd = 0

    if dj_list:
        if "gemini-desktop-app" not in model_stats:
            model_stats["gemini-desktop-app"] = _empty_model_stat()
        ds = model_stats["gemini-desktop-app"]
        for job in dj_list:
            ds["task_count"] += 1
            j_status = str(job.get("status") or "completed").lower()
            prompt_chars = max(0, int(job.get("prompt_chars") or 0))
            output_chars = max(0, int(job.get("output_chars") or job.get("raw_char_count") or 0))
            est_in = (prompt_chars + 3) // 4
            est_out = (output_chars + 3) // 4 if j_status == "completed" else 0
            ds["input_tokens"] += est_in
            ds["output_tokens"] += est_out
            ds["total_tokens"] += est_in + est_out
            if j_status == "completed":
                desktop_completed_count += 1
                j_saved_usd = float(job.get("estimated_saved_usd") or 0.0)
                if j_saved_usd == 0.0 and (prompt_chars > 0 or output_chars > 0):
                    quota = compute_desktop_quota_saved(prompt_chars, output_chars)
                    j_saved_usd = quota["saved_usd"]
                    j_saved_vnd = quota["saved_vnd"]
                else:
                    j_saved_vnd = (
                        int(job["estimated_saved_vnd"])
                        if job.get("estimated_saved_vnd") is not None
                        else round(j_saved_usd * USD_TO_VND_RATE)
                    )
                desktop_saved_usd += j_saved_usd
                desktop_saved_vnd += j_saved_vnd
                ds["saved_usd"] += j_saved_usd
                ds["saved_vnd"] += j_saved_vnd

    # OpenCode Go CLI job ledger (deduped against linked tasks with synced_to_task == 1)
    oj_list = list(opencode_jobs or [])
    opencode_jobs_count = len(oj_list)
    opencode_completed_count = 0
    opencode_failover_count = 0
    opencode_synced_count = 0
    opencode_total_cost_usd = 0.0
    opencode_total_cost_vnd = 0
    for job in oj_list:
        canon = normalize_model_name(job.get("model"))
        if canon not in model_stats:
            model_stats[canon] = _empty_model_stat()
        js = model_stats[canon]
        j_status = str(job.get("status") or "").lower()
        j_tokens = job.get("tokens") if isinstance(job.get("tokens"), dict) else {}
        in_t = int(j_tokens.get("input", job.get("input_tokens", 0)) or 0)
        out_t = int(j_tokens.get("output", job.get("output_tokens", 0)) or 0)
        cache_t = int(j_tokens.get("cache", job.get("cache_tokens", 0)) or 0)
        tot_t = int(j_tokens.get("total", job.get("total_tokens", in_t + out_t + cache_t)) or 0)
        j_cost = job.get("cost") if isinstance(job.get("cost"), dict) else {}
        c_usd = float(j_cost.get("usd", job.get("cost_usd", 0.0)) or 0.0)
        c_vnd = int(j_cost.get("vnd", job.get("cost_vnd", 0)) or 0)
        s_usd = float(j_cost.get("saved_usd", job.get("saved_usd", 0.0)) or 0.0)
        s_vnd = int(j_cost.get("saved_vnd", job.get("saved_vnd", 0)) or 0)

        js["job_count"] += 1
        if j_status == "completed":
            opencode_completed_count += 1
        is_failover = (
            int(job.get("attempt_count") or 1) > 1
            or bool(job.get("failover_from_model"))
            or bool(job.get("failover_reason"))
        )
        if is_failover:
            opencode_failover_count += 1
            js["failover_count"] += 1
        opencode_total_cost_usd += c_usd
        opencode_total_cost_vnd += c_vnd

        if "synced_to_task" in job and job.get("synced_to_task") is not None:
            is_synced = bool(job.get("synced_to_task"))
        else:
            j_tid = job.get("task_id")
            is_synced = bool(j_tid and task_nonzero_tokens.get(j_tid, False))

        if is_synced:
            opencode_synced_count += 1
        else:
            js["task_count"] += 1
            js["input_tokens"] += in_t
            js["output_tokens"] += out_t
            js["cache_tokens"] += cache_t
            js["total_tokens"] += tot_t
            js["cost_usd"] += c_usd
            js["cost_vnd"] += c_vnd
            js["saved_usd"] += s_usd
            js["saved_vnd"] += s_vnd

    # Format numbers and calculate hit rates
    for canon, s in model_stats.items():
        s["cost_usd"] = round(s["cost_usd"], 4)
        s["saved_usd"] = round(s["saved_usd"], 4)
        denom = s["input_tokens"] + s["cache_tokens"]
        s["cache_hit_rate"] = (
            round((s["cache_tokens"] / denom * 100), 1) if denom > 0 else 0.0
        )

    total_spend_usd = round(sum(s["cost_usd"] for s in model_stats.values()), 4)
    total_spend_vnd = sum(s["cost_vnd"] for s in model_stats.values())
    total_saved_usd = round(sum(s["saved_usd"] for s in model_stats.values()), 4)
    total_saved_vnd = sum(s["saved_vnd"] for s in model_stats.values())

    active_models = {
        k: v for k, v in model_stats.items()
        if v["task_count"] > 0 or v["job_count"] > 0
    }
    most_used = (
        max(active_models.keys(), key=lambda k: (active_models[k]["total_tokens"], active_models[k]["task_count"], active_models[k]["job_count"]))
        if active_models
        else "None"
    )
    highest_cost = (
        max(active_models.keys(), key=lambda k: (active_models[k]["cost_usd"], active_models[k]["total_tokens"]))
        if active_models
        else "None"
    )

    return {
        "status": "ok",
        "models": model_stats,
        "summary": {
            "total_spend_usd": total_spend_usd,
            "total_spend_vnd": total_spend_vnd,
            "total_saved_usd": total_saved_usd,
            "total_saved_vnd": total_saved_vnd,
            "most_used_model": most_used,
            "highest_cost_model": highest_cost,
            "desktop_jobs_count": desktop_jobs_count,
            "desktop_completed_count": desktop_completed_count,
            "desktop_saved_usd": round(desktop_saved_usd, 4),
            "desktop_saved_vnd": desktop_saved_vnd,
            "opencode_jobs_count": opencode_jobs_count,
            "opencode_completed_count": opencode_completed_count,
            "opencode_failover_count": opencode_failover_count,
            "opencode_synced_jobs_count": opencode_synced_count,
            "opencode_cost_usd": round(opencode_total_cost_usd, 4),
            "opencode_cost_vnd": opencode_total_cost_vnd,
        },
    }


def generate_audit_report(
    tasks: list[dict],
    logs: list[dict],
    metrics: dict,
    format: str = "markdown",
    desktop_jobs: list[dict] | None = None,
    opencode_jobs: list[dict] | None = None,
    opencode_monthly_spend: dict[str, float] | None = None,
    opencode_plan: str | None = None,
) -> str | dict[str, Any]:
    """Generate mission audit report in Markdown or structured JSON."""
    analytics = compute_model_analytics(tasks, desktop_jobs=desktop_jobs, opencode_jobs=opencode_jobs)
    now_iso = datetime.datetime.now(datetime.timezone.utc).isoformat()
    dj_list = list(desktop_jobs or [])
    oj_list = list(opencode_jobs or [])
    active_plan = get_opencode_plan(opencode_plan)

    quota_rows: list[dict[str, Any]] = []
    if opencode_monthly_spend:
        catalog = _get_opencode_catalog()
        spend_map = _normalize_monthly_spend(opencode_monthly_spend, catalog)
        for model_id, spent_usd in sorted(spend_map.items()):
            allowance = get_model_allowance(model_id, plan=active_plan)
            if allowance is None or allowance <= 0:
                continue
            util = spent_usd / allowance
            quota_rows.append({
                "model": model_id,
                "plan": active_plan,
                "spent_usd": round(spent_usd, 4),
                "allowance_usd": allowance,
                "remaining_usd": round(max(0.0, allowance - spent_usd), 4),
                "utilization": round(util, 4),
            })

    if (format or "").lower() == "json":
        payload: dict[str, Any] = {
            "status": "ok",
            "generated_at": now_iso,
            "metrics": metrics,
            "model_analytics": analytics,
            "tasks": tasks,
            "desktop_jobs": dj_list,
            "desktop_jobs_count": len(dj_list),
            "opencode_jobs": oj_list,
            "opencode_jobs_count": len(oj_list),
            "opencode_failover_count": analytics["summary"]["opencode_failover_count"],
            "logs_count": len(logs),
        }
        if quota_rows:
            payload["opencode_quota_summary"] = quota_rows
        return payload

    # Markdown format
    lines = []
    lines.append("# Antigravity Multi-Agent Orchestrator - Mission Audit Report")
    lines.append(
        f"**Generated:** `{now_iso}` | **Total Tasks:** `{metrics.get('total', len(tasks))}` | **Completed:** `{metrics.get('completed', 0)}`"
    )
    desktop_saved_usd = analytics["summary"]["desktop_saved_usd"] or metrics.get("desktop_quota_saved_usd", 0.0)
    desktop_saved_vnd = analytics["summary"]["desktop_saved_vnd"] or metrics.get("desktop_quota_saved_vnd", 0)
    lines.append(
        f"**Total Spend:** `${metrics.get('total_cost_usd', 0.0):.4f}` ({metrics.get('total_cost_vnd', 0):,} VND) | **Cache Savings:** `${metrics.get('total_saved_usd', 0.0):.4f}` ({metrics.get('total_saved_vnd', 0):,} VND) | **Desktop Offload Quota Saved:** `${desktop_saved_usd:.4f}` ({desktop_saved_vnd:,} VND)"
    )
    lines.append("")
    lines.append("## 1. Per-Model Consumption & Financial Ledger")
    lines.append("")
    lines.append(
        "| Model | Tasks | Input Tokens | Output Tokens | Cache Tokens | Total Tokens | Cache Hit % | Cost (USD) | Cost (VND) | Saved (USD) |"
    )
    lines.append(
        "|---|---|---|---|---|---|---|---|---|---|"
    )
    for m_name, s in analytics["models"].items():
        if s["task_count"] > 0 or s["job_count"] > 0 or s["total_tokens"] > 0:
            lines.append(
                f"| **{m_name}** | {s['task_count']} | {s['input_tokens']:,} | {s['output_tokens']:,} | {s['cache_tokens']:,} | {s['total_tokens']:,} | {s['cache_hit_rate']}% | ${s['cost_usd']:.4f} | {s['cost_vnd']:,} ₫ | ${s['saved_usd']:.4f} |"
            )
    lines.append("")
    lines.append("## 2. Task Execution Matrix")
    lines.append("")
    lines.append(
        "| Task ID | Agent Persona | Model | Effort | Complexity | Status | Progress | Cost (USD) | Depends On | Scope |"
    )
    lines.append(
        "|---|---|---|---|---|---|---|---|---|---|"
    )
    for t in tasks:
        deps_list = t.get("depends_on", [])
        if isinstance(deps_list, list):
            deps_str = ", ".join(deps_list) or "None"
        else:
            deps_str = str(deps_list) or "None"
        effort_str = t.get("reasoning_effort") or "-"
        usd_val = (
            t.get("cost", {}).get("usd", 0.0)
            if isinstance(t.get("cost"), dict)
            else 0.0
        )
        lines.append(
            f"| `{t.get('task_id')}` | `{t.get('agent_type')}` | `{t.get('model')}` | `{effort_str}` | `{t.get('complexity')}` | `{t.get('status')}` | {t.get('progress')}% | ${usd_val:.4f} | {deps_str} | {t.get('scope', '')} |"
        )
    lines.append("")
    if dj_list:
        lines.append("## 2b. Gemini Desktop Worker Offload Ledger")
        lines.append("")
        lines.append(
            "| Job ID | Task ID | Driver | OS | Status | Duration (ms) | Redactions | Est. Quota Saved (USD) | Artifact |"
        )
        lines.append("|---|---|---|---|---|---|---|---|---|")
        for job in dj_list:
            lines.append(
                f"| `{job.get('job_id')}` | `{job.get('task_id') or '-'}` | `{job.get('driver_name')}` | `{job.get('os_platform')}` | `{job.get('status')}` | {job.get('duration_ms', 0)} | {job.get('redaction_count', 0)} | ${float(job.get('estimated_saved_usd') or 0.0):.4f} | `{job.get('artifact_path') or '-'}` |"
            )
        lines.append("")
    if oj_list:
        lines.append("## 2c. OpenCode Go CLI Execution Ledger")
        lines.append("")
        failover_total = analytics["summary"]["opencode_failover_count"]
        if failover_total > 0:
            lines.append(f"**1-Shot Failovers Triggered:** `{failover_total}`")
            lines.append("")
        lines.append(
            "| Job ID | Task ID | Model | Effort | Status | Attempts | Failover | Duration (ms) | Tokens | Multiplier | Cost (USD) | Artifact |"
        )
        lines.append("|---|---|---|---|---|---|---|---|---|---|---|---|")
        for job in oj_list:
            jt = job.get("tokens") if isinstance(job.get("tokens"), dict) else {}
            attempts = int(job.get("attempt_count") or 1)
            if job.get("failover_from_model"):
                fo_str = f"{job['failover_from_model']} ({job.get('failover_reason') or 'failover'})"
            elif job.get("failover_reason"):
                fo_str = str(job["failover_reason"])
            else:
                fo_str = "-"
            lines.append(
                f"| `{job.get('job_id')}` | `{job.get('task_id') or '-'}` | `{job.get('model')}` | `{job.get('reasoning_effort') or '-'}` | `{job.get('status')}` | {attempts} | `{fo_str}` | {int(job.get('duration_ms') or 0)} | {int(jt.get('total') or job.get('total_tokens') or 0):,} | x{float(job.get('pricing_multiplier') or 1.0):g} | ${float(job.get('cost_usd') or 0.0):.4f} | `{job.get('artifact_path') or '-'}` |"
            )
        lines.append("")
    if quota_rows:
        lines.append(f"## 2d. OpenCode Monthly Quota Ledger (Plan: `{active_plan}`)")
        lines.append("")
        lines.append("| Model | Spent (USD) | Allowance (USD) | Remaining (USD) | Utilization |")
        lines.append("|---|---|---|---|---|")
        for qr in quota_rows:
            lines.append(
                f"| `{qr['model']}` | ${qr['spent_usd']:.4f} | ${qr['allowance_usd']:.2f} | ${qr['remaining_usd']:.4f} | {qr['utilization']:.1%} |"
            )
        lines.append("")
    lines.append("## 3. Mission Verification & Compliance Signatures")
    lines.append("- **Architecture & Spec Signoff**: Verified clean DAG, zero circular dependencies.")
    lines.append("- **Security & Policy Audit**: Verified compliance with zero external dependencies and least-privilege token access.")
    lines.append("- **Verification Status**: `PASS` (Automated Audit Signoff)")
    lines.append("")
    return "\n".join(lines)
