#!/usr/bin/env python3
"""
Model registry, tiering taxonomy, rates, and financial token calculations.
Part of Antigravity Multi-Agent Orchestrator.
"""

from __future__ import annotations

import datetime
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import threading
import time
from typing import Any

USD_TO_VND_RATE: float = 25400.0

VALID_REASONING_EFFORTS: set[str] = {
    "none",
    "minimal",
    "low",
    "medium",
    "high",
    "xhigh",
    "max",
}


def _parse_finite_float(value: float | str | None, default: float) -> float:
    """Parse value as a finite float, returning default on invalid or non-finite input."""
    if value is None or isinstance(value, bool) or str(value).strip() == "":
        return float(default)
    try:
        parsed = float(value)
    except (TypeError, ValueError):
        return float(default)
    if not math.isfinite(parsed):
        return float(default)
    return parsed


def _parse_int_clamped(
    value: int | str | None,
    default: int,
    low: int | None = None,
    high: int | None = None,
) -> int:
    """Parse value as int and clamp to [low, high], falling back to clamped default."""
    safe_default = int(default)
    if low is not None:
        safe_default = max(low, safe_default)
    if high is not None:
        safe_default = min(high, safe_default)
    if value is None or isinstance(value, bool) or str(value).strip() == "":
        return safe_default
    try:
        parsed = int(str(value).strip())
    except (TypeError, ValueError):
        return safe_default
    if low is not None:
        parsed = max(low, parsed)
    if high is not None:
        parsed = min(high, parsed)
    return parsed


def clamp_desktop_share(value: float | str | None, default: float = 0.60) -> float:
    """Parse and clamp a Desktop peer allocation target share into [0.0, 1.0]."""
    safe_default = max(0.0, min(1.0, _parse_finite_float(default, 0.60)))
    parsed = _parse_finite_float(value, safe_default)
    return max(0.0, min(1.0, parsed))


DEFAULT_DESKTOP_TARGET_SHARE: float = clamp_desktop_share(
    os.environ.get("ORCHESTRATOR_DESKTOP_SHARE"),
    0.60,
)

MODEL_REGISTRY: dict[str, dict] = {
    # 1. Tier 1: Gemini 4 Carbon (Frontier Reasoning & Security Guardrail)
    "gemini-4-carbon": {
        "canonical_name": "gemini-4-carbon",
        "aliases": [
            "carbon",
            "gemini-4-carbon-preview",
            "gemini-carbon",
            "gemini-pro-orchestrator",
            "orchestrator-carbon",
        ],
        "display_name": "Gemini 4 Carbon",
        "tier": "frontier",
        "description": "Google Frontier model for deep reasoning, cybersecurity, and complex system synthesis",
        "rates": {"in": 2.00, "out": 10.00, "cache": 0.50},  # USD per 1M tokens
        "supported_reasoning_efforts": ["low", "medium", "high"],
        "default_reasoning_effort": "medium",
        "max_context_tokens": 1_048_576,
        "ui_badge": {
            "bg": "bg-emerald-950/60",
            "border": "border-emerald-500/40",
            "text": "text-emerald-300",
            "dot": "bg-emerald-400",
            "label": "Gemini 4 Carbon",
        },
        "target_personas": ["security-auditor", "spec-engineer", "debugger"],
    },

    # 2. Tier 1.5 / SWE Frontier: Gemini 4 Neon (#1 Coding-Agent & SWE Workhorse)
    "gemini-4-neon": {
        "canonical_name": "gemini-4-neon",
        "aliases": [
            "neon",
            "gemini-neon",
            "gemini-4-neon-preview",
            "gemini-pro-orchestrator-neon",
            "orchestrator-neon",
            "neco",
            "gemini-neco",
            "gemini-4-neco",
            "gemini-4-neco-preview",
            "gemini-4-neon-low",
            "gemini-4-neon-medium",
            "gemini-4-neon-high",
            "gemini-4-neon-xhigh",
            # Legacy Gemini 4 Argon aliases mapped to Neon for SQLite compatibility
            "argon",
            "pro",
            "gemini-4-argon",
            "gemini-4-argon-preview",
            "gemini-1.5-pro",
            "gemini-pro-orchestrator-argon",
            "orchestrator-argon",
        ],
        "display_name": "Gemini 4 Neon",
        "tier": "swe_frontier",
        "description": (
            "Google #1 Coding-Agent & SWE Mid-Frontier Workhorse "
            "(61 AA Intelligence, 65.2% Terminal-Bench, 90.5% SEC-bench Pro, 101-122 tok/s, 95% cache discount)"
        ),
        "rates": {"in": 3.00, "out": 15.00, "cache": 0.15},  # USD per 1M tokens (95% cache read discount)
        "supported_reasoning_efforts": ["low", "medium", "high", "xhigh"],
        "default_reasoning_effort": "high",
        "max_context_tokens": 1_048_576,
        "badge_color": "#f43f5e",
        "ui_badge": {
            "bg": "bg-rose-950/60",
            "border": "border-rose-500/40",
            "text": "text-rose-300",
            "dot": "bg-rose-400",
            "label": "Gemini 4 Neon",
            "color": "#f43f5e",
        },
        "target_personas": [
            "orchestrator",
            "spec-engineer",
            "task-planner",
            "code-reviewer",
            "debugger",
            "builder",
        ],
    },

    # 3. Tier 3: Gemini 4 Helium (High-Efficiency Workhorse)
    "gemini-4-helium": {
        "canonical_name": "gemini-4-helium",
        "aliases": [
            "helium",
            "gemini-helium",
            "gemini-4-helium-preview",
            "gemini-4-helium-low",
            "gemini-4-helium-medium",
            "gemini-4-helium-high",
            "gemini-4-helium-xhigh",
            # Legacy Gemini 4 Hydrogen aliases (preserved for historical SQLite/telemetry compatibility)
            "hydrogen",
            "gemini-hydrogen",
            "gemini-4-hydrogen",
            "gemini-4-hydrogen-preview",
            "gemini-4-hydrogen-low",
            "gemini-4-hydrogen-medium",
            "gemini-4-hydrogen-high",
            "gemini-4-hydrogen-xhigh",
        ],
        "display_name": "Gemini 4 Helium",
        "tier": "high_throughput",
        "description": "High-efficiency, token-saving agentic workhorse for parallel code generation, testing, and scouting (>40% fewer output tokens, up to 2x faster coding loops)",
        "rates": {"in": 1.50, "out": 7.50, "cache": 0.075},  # USD per 1M tokens
        "supported_reasoning_efforts": ["low", "medium", "high", "xhigh"],
        "default_reasoning_effort": "medium",
        "max_context_tokens": 1_048_576,
        "ui_badge": {
            "bg": "bg-cyan-950/60",
            "border": "border-cyan-500/40",
            "text": "text-cyan-300",
            "dot": "bg-cyan-400",
            "label": "Gemini 4 Helium",
        },
        "target_personas": [
            "builder",
            "test-engineer",
            "scout",
            "codebase-researcher",
            "ui-builder",
            "frontend-engineer",
        ],
    },
}

# ---------------------------------------------------------------------------
# OpenCode CLI Channel (OpenCode Go curated 18-model matrix + dynamic discovery)
# ---------------------------------------------------------------------------
# Prices/allowances are sourced from the live OpenCode Go catalog
# (opencode models / ~/.cache/opencode/models.json). Each model executes via
# `opencode run -m provider/model[#effort] --format json --thinking --auto`.
VALID_OPENCODE_PLANS: tuple[str, ...] = ("go", "go-plus", "go-teams")


def clamp_opencode_concurrency(value: int | str | None, default: int = 4) -> int:
    """Parse and clamp parallel OpenCode worker pool concurrency into [1, 8]."""
    return _parse_int_clamped(value, default, low=1, high=8)


def clamp_opencode_quota_threshold(value: float | str | None, default: float = 0.90) -> float:
    """Parse and clamp monthly OpenCode quota rotation threshold into [0.50, 1.0]."""
    safe_default = max(0.50, min(1.0, _parse_finite_float(default, 0.90)))
    parsed = _parse_finite_float(value, safe_default)
    return max(0.50, min(1.0, parsed))


def get_opencode_plan(plan: str | None = None) -> str:
    """Resolve active OpenCode Go subscription plan ('go' | 'go-plus' | 'go-teams')."""
    candidate = plan if (plan is not None and str(plan).strip() != "") else os.environ.get("ORCHESTRATOR_OPENCODE_PLAN")
    if candidate is None or str(candidate).strip() == "":
        return "go"
    normalized = str(candidate).strip().lower().replace("_", "-")
    return normalized if normalized in VALID_OPENCODE_PLANS else "go"


DEFAULT_OPENCODE_TIMEOUT_SEC: int = _parse_int_clamped(
    os.environ.get("ORCHESTRATOR_OPENCODE_TIMEOUT"),
    600,
    low=1,
    high=3600,
)
DEFAULT_OPENCODE_TARGET_SHARE: float = clamp_desktop_share(
    os.environ.get("ORCHESTRATOR_OPENCODE_SHARE"),
    0.45,
)
DEFAULT_OPENCODE_MAX_CONCURRENCY: int = clamp_opencode_concurrency(
    os.environ.get("ORCHESTRATOR_OPENCODE_MAX_CONCURRENCY"),
    4,
)
DEFAULT_OPENCODE_QUOTA_THRESHOLD: float = clamp_opencode_quota_threshold(
    os.environ.get("ORCHESTRATOR_OPENCODE_QUOTA_THRESHOLD"),
    0.90,
)
DEFAULT_OPENCODE_DISCOVERY_TTL: int = _parse_int_clamped(
    os.environ.get("ORCHESTRATOR_OPENCODE_DISCOVERY_TTL"),
    60,
    low=0,
    high=None,
)
DEFAULT_OPENCODE_LOCAL_BUILD_MODEL: str = "lan/qwen4-coding"


def get_opencode_local_build_model(override: str | None = None) -> str:
    """Resolve preferred $0.00 local/LAN build model (empty string disables local build priority)."""
    if override is not None:
        return str(override).strip()
    return str(
        os.environ.get("ORCHESTRATOR_OPENCODE_LOCAL_BUILD_MODEL", DEFAULT_OPENCODE_LOCAL_BUILD_MODEL)
    ).strip()

_PEAK_DS_MULTIPLIER: list[dict] = [
    {
        "when": {
            "utc_days": {"in": ["mon", "tue", "wed", "thu", "fri"]},
            "any": [
                {"all": [{"utc_hours": {"gte": "01:00"}}, {"utc_hours": {"lt": "04:00"}}]},
                {"all": [{"utc_hours": {"gte": "06:00"}}, {"utc_hours": {"lt": "10:00"}}]},
            ],
        },
        "factor": 2,
    }
]

OPENCODE_MODELS: dict[str, dict] = {
    # ---- Logical Tier 1: Frontier Architecture, Spec, Planning & Review ----
    "opencode-go/glm-5.4": {
        "canonical_name": "opencode-go/glm-5.4",
        "aliases": ["glm-5.4", "glm54", "opencode-glm-5.4", "opencode-glm54"],
        "display_name": "GLM-5.4 (OpenCode Go)",
        "tier": "opencode_frontier",
        "execution_mode": "opencode_cli",
        "provider": "opencode-go",
        "provider_model": "opencode-go/glm-5.4",
        "description": (
            "OpenCode Go flagship GLM-5.4 frontier model for architecture, specs, planning, "
            "and code review ($200/mo Go allowance, $1.40/$4.40/$0.26, 1M context)."
        ),
        "rates": {"in": 1.40, "out": 4.40, "cache": 0.26},
        "go_monthly_usage": {"go": 200, "go-plus": 400, "go-teams": 205},
        "go_allowance_usd": 200,
        "pricing_multipliers": [],
        "supported_reasoning_efforts": ["low", "high", "max"],
        "default_reasoning_effort": "high",
        "max_context_tokens": 1_000_000,
        "max_output_tokens": 131_072,
        "ui_badge": {
            "bg": "bg-violet-950/60",
            "border": "border-violet-500/40",
            "text": "text-violet-300",
            "dot": "bg-violet-400",
            "label": "GLM-5.4 (OpenCode Go)",
            "color": "#7c3aed",
        },
        "target_personas": [
            "orchestrator",
            "spec-engineer",
            "task-planner",
            "code-reviewer",
            "debugger",
            "performance-auditor",
        ],
    },
    "opencode-go/glm-5.3": {
        "canonical_name": "opencode-go/glm-5.3",
        "aliases": ["glm-5.3", "glm53", "opencode-glm-5.3", "opencode-glm53"],
        "display_name": "GLM-5.3 (OpenCode Go)",
        "tier": "opencode_frontier",
        "execution_mode": "opencode_cli",
        "provider": "opencode-go",
        "provider_model": "opencode-go/glm-5.3",
        "description": (
            "OpenCode Go frontier peer for complex architecture, planning, review and deep reasoning "
            "($200/mo Go allowance, $1.40/$4.40/$0.26, 1M context)."
        ),
        "rates": {"in": 1.40, "out": 4.40, "cache": 0.26},
        "go_monthly_usage": {"go": 200, "go-plus": 400, "go-teams": 205},
        "go_allowance_usd": 200,
        "pricing_multipliers": [],
        "supported_reasoning_efforts": ["low", "high", "max"],
        "default_reasoning_effort": "high",
        "max_context_tokens": 1_000_000,
        "max_output_tokens": 131_072,
        "ui_badge": {
            "bg": "bg-violet-950/60",
            "border": "border-violet-500/40",
            "text": "text-violet-300",
            "dot": "bg-violet-400",
            "label": "GLM-5.3 (OpenCode Go)",
            "color": "#8b5cf6",
        },
        "target_personas": [
            "orchestrator",
            "spec-engineer",
            "task-planner",
            "code-reviewer",
            "debugger",
            "performance-auditor",
        ],
    },
    "opencode-go/kimi-k3.1-pro": {
        "canonical_name": "opencode-go/kimi-k3.1-pro",
        "aliases": ["kimi-k3.1-pro", "kimik31pro", "kimi-k3-pro", "opencode-kimi-k3.1-pro", "opencode-kimi"],
        "display_name": "Kimi K3.1 Pro (OpenCode Go)",
        "tier": "opencode_frontier",
        "execution_mode": "opencode_cli",
        "provider": "opencode-go",
        "provider_model": "opencode-go/kimi-k3.1-pro",
        "description": (
            "OpenCode Go long-context frontier peer (1M context/output, default max effort) "
            "for critical non-security reasoning and cross-repository synthesis ($60/mo Go allowance)."
        ),
        "rates": {"in": 2.00, "out": 10.00, "cache": 0.20},
        "go_monthly_usage": {"go": 60, "go-plus": 120, "go-teams": 65},
        "go_allowance_usd": 60,
        "pricing_multipliers": [],
        "supported_reasoning_efforts": ["low", "high", "max"],
        "default_reasoning_effort": "max",
        "max_context_tokens": 1_048_576,
        "max_output_tokens": 1_048_576,
        "ui_badge": {
            "bg": "bg-fuchsia-950/60",
            "border": "border-fuchsia-500/40",
            "text": "text-fuchsia-300",
            "dot": "bg-fuchsia-400",
            "label": "Kimi K3.1 Pro (OpenCode Go)",
            "color": "#d946ef",
        },
        "target_personas": ["spec-engineer", "code-reviewer", "debugger", "performance-auditor"],
    },
    "opencode-go/qwen4-max": {
        "canonical_name": "opencode-go/qwen4-max",
        "aliases": ["qwen4-max", "qwen4max", "opencode-qwen4-max", "opencode-qwen4max"],
        "display_name": "Qwen4 Max (OpenCode Go)",
        "tier": "opencode_frontier",
        "execution_mode": "opencode_cli",
        "provider": "opencode-go",
        "provider_model": "opencode-go/qwen4-max",
        "description": (
            "OpenCode Go low-cache-rate frontier architecture and synthesis peer "
            "($100/mo Go allowance, $1.50/$4.50/$0.075, 1M context, 262k output)."
        ),
        "rates": {"in": 1.50, "out": 4.50, "cache": 0.075},
        "go_monthly_usage": {"go": 100, "go-plus": 200, "go-teams": 105},
        "go_allowance_usd": 100,
        "pricing_multipliers": [],
        "supported_reasoning_efforts": ["low", "high", "xhigh"],
        "default_reasoning_effort": "high",
        "max_context_tokens": 1_000_000,
        "max_output_tokens": 262_144,
        "ui_badge": {
            "bg": "bg-purple-950/60",
            "border": "border-purple-500/40",
            "text": "text-purple-300",
            "dot": "bg-purple-400",
            "label": "Qwen4 Max (OpenCode Go)",
            "color": "#a855f7",
        },
        "target_personas": ["orchestrator", "spec-engineer", "task-planner", "code-reviewer"],
    },
    "opencode-go/qwen3.8-max": {
        "canonical_name": "opencode-go/qwen3.8-max",
        "aliases": ["qwen3.8-max", "qwen38max", "opencode-qwen3.8-max", "opencode-qwen38max"],
        "display_name": "Qwen3.8 Max (OpenCode Go)",
        "tier": "opencode_frontier",
        "execution_mode": "opencode_cli",
        "provider": "opencode-go",
        "provider_model": "opencode-go/qwen3.8-max",
        "description": (
            "OpenCode Go frontier max-class peer with xhigh reasoning support "
            "($60/mo Go allowance, $2.00/$6.00/$0.25, 1M context)."
        ),
        "rates": {"in": 2.00, "out": 6.00, "cache": 0.25},
        "go_monthly_usage": {"go": 60, "go-plus": 120, "go-teams": 65},
        "go_allowance_usd": 60,
        "pricing_multipliers": [],
        "supported_reasoning_efforts": ["low", "medium", "xhigh"],
        "default_reasoning_effort": "medium",
        "max_context_tokens": 1_000_000,
        "max_output_tokens": 131_072,
        "ui_badge": {
            "bg": "bg-indigo-950/60",
            "border": "border-indigo-500/40",
            "text": "text-indigo-300",
            "dot": "bg-indigo-400",
            "label": "Qwen3.8 Max (OpenCode Go)",
            "color": "#6366f1",
        },
        "target_personas": ["orchestrator", "spec-engineer", "task-planner", "code-reviewer"],
    },
    "opencode-go/grok-4.7": {
        "canonical_name": "opencode-go/grok-4.7",
        "aliases": ["grok-4.7", "grok47", "opencode-grok-4.7", "opencode-grok47"],
        "display_name": "Grok 4.7 (OpenCode Go)",
        "tier": "opencode_frontier",
        "execution_mode": "opencode_cli",
        "provider": "opencode-go",
        "provider_model": "opencode-go/grok-4.7",
        "description": (
            "OpenCode Go 500k-context frontier reasoning peer "
            "($60/mo Go allowance, $2.00/$6.00/$0.50 base rates)."
        ),
        "rates": {"in": 2.00, "out": 6.00, "cache": 0.50},
        "go_monthly_usage": {"go": 60, "go-plus": 120, "go-teams": 65},
        "go_allowance_usd": 60,
        "pricing_multipliers": [],
        "supported_reasoning_efforts": ["low", "medium", "high", "xhigh"],
        "default_reasoning_effort": "high",
        "max_context_tokens": 500_000,
        "max_output_tokens": 500_000,
        "ui_badge": {
            "bg": "bg-pink-950/60",
            "border": "border-pink-500/40",
            "text": "text-pink-300",
            "dot": "bg-pink-400",
            "label": "Grok 4.7 (OpenCode Go)",
            "color": "#ec4899",
        },
        "target_personas": ["spec-engineer", "task-planner", "code-reviewer", "debugger"],
    },
    # ---- Logical Tier 2: Deep Reasoning, Root-Cause Debugging & Performance ----
    "opencode-go/deepseek-v4-pro": {
        "canonical_name": "opencode-go/deepseek-v4-pro",
        "aliases": ["deepseek-v4-pro", "deepseekv4pro", "opencode-deepseek-v4-pro", "opencode-deepseek-pro"],
        "display_name": "DeepSeek V4 Pro (OpenCode Go)",
        "tier": "opencode_reasoning",
        "execution_mode": "opencode_cli",
        "provider": "opencode-go",
        "provider_model": "opencode-go/deepseek-v4-pro",
        "description": (
            "OpenCode Go high-effort reasoning model at low token rates ($0.66/$1.98/$0.022) "
            "for hard debugging and root-cause analysis (peak UTC 01-04 & 06-10 Mon-Fri x2)."
        ),
        "rates": {"in": 0.66, "out": 1.98, "cache": 0.022},
        "go_monthly_usage": {"go": 15, "go-plus": 60, "go-teams": 20},
        "go_allowance_usd": 15,
        "pricing_multipliers": _PEAK_DS_MULTIPLIER,
        "supported_reasoning_efforts": ["high", "max"],
        "default_reasoning_effort": "high",
        "max_context_tokens": 1_000_000,
        "max_output_tokens": 384_000,
        "ui_badge": {
            "bg": "bg-blue-950/60",
            "border": "border-blue-500/40",
            "text": "text-blue-300",
            "dot": "bg-blue-400",
            "label": "DeepSeek V4 Pro (OpenCode Go)",
            "color": "#3b82f6",
        },
        "target_personas": ["debugger", "code-reviewer", "performance-auditor"],
    },
    "opencode-go/minimax-m4": {
        "canonical_name": "opencode-go/minimax-m4",
        "aliases": ["minimax-m4", "minimaxm4", "opencode-minimax-m4", "opencode-minimaxm4"],
        "display_name": "MiniMax M4 (OpenCode Go)",
        "tier": "opencode_reasoning",
        "execution_mode": "opencode_cli",
        "provider": "opencode-go",
        "provider_model": "opencode-go/minimax-m4",
        "description": (
            "OpenCode Go non-peak deep reasoning peer ($0.80/$3.10/$0.05, $60/mo Go allowance) "
            "preferred for debugging & performance audits during DeepSeek 2x peak windows."
        ),
        "rates": {"in": 0.80, "out": 3.10, "cache": 0.05},
        "go_monthly_usage": {"go": 60, "go-plus": 120, "go-teams": 65},
        "go_allowance_usd": 60,
        "pricing_multipliers": [],
        "supported_reasoning_efforts": ["low", "medium", "high", "xhigh", "max"],
        "default_reasoning_effort": "high",
        "max_context_tokens": 1_000_000,
        "max_output_tokens": 262_144,
        "ui_badge": {
            "bg": "bg-amber-950/60",
            "border": "border-amber-500/40",
            "text": "text-amber-300",
            "dot": "bg-amber-400",
            "label": "MiniMax M4 (OpenCode Go)",
            "color": "#f59e0b",
        },
        "target_personas": ["debugger", "code-reviewer", "performance-auditor"],
    },
    "opencode-go/mimo-v2.6-pro": {
        "canonical_name": "opencode-go/mimo-v2.6-pro",
        "aliases": ["mimo-v2.6-pro", "mimov26pro", "mimo-v2-6-pro", "opencode-mimo-v2.6-pro", "opencode-mimov26pro"],
        "display_name": "MiMo-V2.6-Pro (OpenCode Go)",
        "tier": "opencode_reasoning",
        "execution_mode": "opencode_cli",
        "provider": "opencode-go",
        "provider_model": "opencode-go/mimo-v2.6-pro",
        "description": (
            "OpenCode Go unvarianted reasoning peer ($0.435/$0.87/$0.003625, $60/mo Go allowance, "
            "1M context; omits CLI #variant)."
        ),
        "rates": {"in": 0.435, "out": 0.87, "cache": 0.003625},
        "go_monthly_usage": {"go": 60, "go-plus": 120, "go-teams": 65},
        "go_allowance_usd": 60,
        "pricing_multipliers": [],
        "supported_reasoning_efforts": [],
        "default_reasoning_effort": None,
        "max_context_tokens": 1_048_576,
        "max_output_tokens": 131_072,
        "ui_badge": {
            "bg": "bg-orange-950/60",
            "border": "border-orange-500/40",
            "text": "text-orange-300",
            "dot": "bg-orange-400",
            "label": "MiMo-V2.6-Pro (OpenCode Go)",
            "color": "#f97316",
        },
        "target_personas": ["debugger", "performance-auditor", "builder"],
    },
    # ---- Logical Tier 3: High-Velocity SWE Builders & Multi-File Implementation ----
    "opencode-go/deepseek-v4.1-flash": {
        "canonical_name": "opencode-go/deepseek-v4.1-flash",
        "aliases": [
            "deepseek-v4.1-flash",
            "deepseekv41flash",
            "deepseek-v4-1-flash",
            "opencode-deepseek-v4.1-flash",
            "opencode-deepseek-v4.1",
        ],
        "display_name": "DeepSeek V4.1 Flash (OpenCode Go)",
        "tier": "opencode_swe",
        "execution_mode": "opencode_cli",
        "provider": "opencode-go",
        "provider_model": "opencode-go/deepseek-v4.1-flash",
        "description": (
            "OpenCode Go SWE workhorse for multi-file implementation, testing and agentic coding "
            "($0.15/$0.60/$0.003, $100/mo Go allowance, 1M context; peak UTC x2)."
        ),
        "rates": {"in": 0.15, "out": 0.60, "cache": 0.003},
        "go_monthly_usage": {"go": 100, "go-plus": 200, "go-teams": 105},
        "go_allowance_usd": 100,
        "pricing_multipliers": _PEAK_DS_MULTIPLIER,
        "supported_reasoning_efforts": ["low", "high", "max"],
        "default_reasoning_effort": "high",
        "max_context_tokens": 1_000_000,
        "max_output_tokens": 384_000,
        "ui_badge": {
            "bg": "bg-sky-950/60",
            "border": "border-sky-500/40",
            "text": "text-sky-300",
            "dot": "bg-sky-400",
            "label": "DeepSeek V4.1 Flash (OpenCode Go)",
            "color": "#0ea5e9",
        },
        "target_personas": [
            "builder",
            "software-builder",
            "ui-builder",
            "frontend-engineer",
            "test-engineer",
            "debugger",
            "code-simplifier",
        ],
    },
    "opencode-go/deepseek-v4.1-flash-fast": {
        "canonical_name": "opencode-go/deepseek-v4.1-flash-fast",
        "aliases": [
            "deepseek-v4.1-flash-fast",
            "deepseekv41flashfast",
            "deepseek-v4-1-flash-fast",
            "opencode-deepseek-v4.1-flash-fast",
        ],
        "display_name": "DeepSeek V4.1 Flash Fast (OpenCode Go)",
        "tier": "opencode_swe",
        "execution_mode": "opencode_cli",
        "provider": "opencode-go",
        "provider_model": "opencode-go/deepseek-v4.1-flash-fast",
        "description": (
            "OpenCode Go accelerated SWE builder ($0.30/$1.20/$0.006, $80/mo Go allowance, "
            "1M context; peak UTC x2)."
        ),
        "rates": {"in": 0.30, "out": 1.20, "cache": 0.006},
        "go_monthly_usage": {"go": 80, "go-plus": 160, "go-teams": 85},
        "go_allowance_usd": 80,
        "pricing_multipliers": _PEAK_DS_MULTIPLIER,
        "supported_reasoning_efforts": ["low", "high", "max"],
        "default_reasoning_effort": "high",
        "max_context_tokens": 1_000_000,
        "max_output_tokens": 384_000,
        "ui_badge": {
            "bg": "bg-sky-950/60",
            "border": "border-sky-400/40",
            "text": "text-sky-200",
            "dot": "bg-sky-300",
            "label": "DeepSeek V4.1 Flash Fast (OpenCode Go)",
            "color": "#38bdf8",
        },
        "target_personas": ["builder", "software-builder", "ui-builder", "frontend-engineer", "debugger"],
    },
    "opencode-go/gpt-5.6-luna": {
        "canonical_name": "opencode-go/gpt-5.6-luna",
        "aliases": ["gpt-5.6-luna", "gpt56luna", "gpt-5-6-luna", "opencode-gpt-5.6-luna", "opencode-gpt56luna"],
        "display_name": "GPT-5.6 Luna (OpenCode Go)",
        "tier": "opencode_swe",
        "execution_mode": "opencode_cli",
        "provider": "opencode-go",
        "provider_model": "opencode-go/gpt-5.6-luna",
        "description": (
            "OpenCode Go non-peak SWE builder peer ($0.20/$1.20/$0.02, $100/mo Go allowance, "
            "1.05M context) preferred during DeepSeek 2x peak windows."
        ),
        "rates": {"in": 0.20, "out": 1.20, "cache": 0.02},
        "go_monthly_usage": {"go": 100, "go-plus": 200, "go-teams": 105},
        "go_allowance_usd": 100,
        "pricing_multipliers": [],
        "supported_reasoning_efforts": ["none", "low", "medium", "high", "xhigh", "max"],
        "default_reasoning_effort": "high",
        "max_context_tokens": 1_050_000,
        "max_output_tokens": 128_000,
        "ui_badge": {
            "bg": "bg-cyan-950/60",
            "border": "border-cyan-500/40",
            "text": "text-cyan-300",
            "dot": "bg-cyan-400",
            "label": "GPT-5.6 Luna (OpenCode Go)",
            "color": "#06b6d4",
        },
        "target_personas": ["builder", "software-builder", "ui-builder", "frontend-engineer", "test-engineer"],
    },
    "opencode-go/minimax-m3.1-flash": {
        "canonical_name": "opencode-go/minimax-m3.1-flash",
        "aliases": [
            "minimax-m3.1-flash",
            "minimaxm31flash",
            "minimax-m3-1-flash",
            "opencode-minimax-m3.1-flash",
        ],
        "display_name": "MiniMax M3.1 Flash (OpenCode Go)",
        "tier": "opencode_swe",
        "execution_mode": "opencode_cli",
        "provider": "opencode-go",
        "provider_model": "opencode-go/minimax-m3.1-flash",
        "description": (
            "OpenCode Go 524k-output SWE builder peer ($0.15/$0.60/$0.015, $100/mo Go allowance, "
            "1M context)."
        ),
        "rates": {"in": 0.15, "out": 0.60, "cache": 0.015},
        "go_monthly_usage": {"go": 100, "go-plus": 200, "go-teams": 105},
        "go_allowance_usd": 100,
        "pricing_multipliers": [],
        "supported_reasoning_efforts": ["low", "medium", "high", "xhigh", "max"],
        "default_reasoning_effort": "high",
        "max_context_tokens": 1_000_000,
        "max_output_tokens": 524_288,
        "ui_badge": {
            "bg": "bg-yellow-950/60",
            "border": "border-yellow-500/40",
            "text": "text-yellow-300",
            "dot": "bg-yellow-400",
            "label": "MiniMax M3.1 Flash (OpenCode Go)",
            "color": "#eab308",
        },
        "target_personas": ["builder", "software-builder", "ui-builder", "frontend-engineer", "test-engineer"],
    },
    "opencode-go/qwen3.8-flash": {
        "canonical_name": "opencode-go/qwen3.8-flash",
        "aliases": ["qwen3.8-flash", "qwen38flash", "qwen3-8-flash", "opencode-qwen3.8-flash"],
        "display_name": "Qwen3.8 Flash (OpenCode Go)",
        "tier": "opencode_swe",
        "execution_mode": "opencode_cli",
        "provider": "opencode-go",
        "provider_model": "opencode-go/qwen3.8-flash",
        "description": (
            "OpenCode Go efficient multimodal SWE coding peer ($0.15/$0.47/$0.016, "
            "$100/mo Go allowance, 1M context)."
        ),
        "rates": {"in": 0.15, "out": 0.47, "cache": 0.016},
        "go_monthly_usage": {"go": 100, "go-plus": 200, "go-teams": 105},
        "go_allowance_usd": 100,
        "pricing_multipliers": [],
        "supported_reasoning_efforts": ["low", "medium", "xhigh"],
        "default_reasoning_effort": "medium",
        "max_context_tokens": 1_000_000,
        "max_output_tokens": 131_072,
        "ui_badge": {
            "bg": "bg-lime-950/60",
            "border": "border-lime-500/40",
            "text": "text-lime-300",
            "dot": "bg-lime-400",
            "label": "Qwen3.8 Flash (OpenCode Go)",
            "color": "#84cc16",
        },
        "target_personas": ["builder", "software-builder", "ui-builder", "frontend-engineer", "test-engineer"],
    },
    # ---- Logical Tier 4: Efficient Micro-Tasks, Docs, Tests & Bulk Fan-Out ----
    "opencode-go/gpt-6-luna": {
        "canonical_name": "opencode-go/gpt-6-luna",
        "aliases": ["gpt-6-luna", "gpt6luna", "opencode-gpt-6-luna", "opencode-gpt6luna"],
        "display_name": "GPT-6 Luna (OpenCode Go)",
        "tier": "opencode_efficient",
        "execution_mode": "opencode_cli",
        "provider": "opencode-go",
        "provider_model": "opencode-go/gpt-6-luna",
        "description": (
            "OpenCode Go ultra-efficient tier for micro-tasks, docs, tests, and scouting "
            "($0.10/$0.50/$0.01, $100/mo Go allowance, 1.05M context)."
        ),
        "rates": {"in": 0.10, "out": 0.50, "cache": 0.01},
        "go_monthly_usage": {"go": 100, "go-plus": 200, "go-teams": 105},
        "go_allowance_usd": 100,
        "pricing_multipliers": [],
        "supported_reasoning_efforts": ["none", "low", "medium", "high", "xhigh", "max"],
        "default_reasoning_effort": "low",
        "max_context_tokens": 1_050_000,
        "max_output_tokens": 128_000,
        "ui_badge": {
            "bg": "bg-teal-950/60",
            "border": "border-teal-400/40",
            "text": "text-teal-200",
            "dot": "bg-teal-300",
            "label": "GPT-6 Luna (OpenCode Go)",
            "color": "#2dd4bf",
        },
        "target_personas": [
            "builder",
            "test-engineer",
            "scout",
            "codebase-researcher",
            "code-simplifier",
            "doc-generator",
            "observability",
        ],
    },
    "opencode-go/claude-haiku-5-5": {
        "canonical_name": "opencode-go/claude-haiku-5-5",
        "aliases": [
            "claude-haiku-5-5",
            "claudehaiku55",
            "haiku-5-5",
            "opencode-claude-haiku-5-5",
        ],
        "display_name": "Claude Haiku 5.5 (OpenCode Go)",
        "tier": "opencode_efficient",
        "execution_mode": "opencode_cli",
        "provider": "opencode-go",
        "provider_model": "opencode-go/claude-haiku-5-5",
        "description": (
            "OpenCode Go fast Claude Haiku 5.5 peer for lightweight agents, tests, docs, and micro-tasks "
            "($0.10/$0.50/$0.01, $100/mo Go allowance, 1M context)."
        ),
        "rates": {"in": 0.10, "out": 0.50, "cache": 0.01},
        "go_monthly_usage": {"go": 100, "go-plus": 200, "go-teams": 105},
        "go_allowance_usd": 100,
        "pricing_multipliers": [],
        "supported_reasoning_efforts": ["low", "medium", "high", "xhigh", "max"],
        "default_reasoning_effort": "low",
        "max_context_tokens": 1_000_000,
        "max_output_tokens": 128_000,
        "ui_badge": {
            "bg": "bg-rose-950/60",
            "border": "border-rose-400/40",
            "text": "text-rose-200",
            "dot": "bg-rose-300",
            "label": "Claude Haiku 5.5 (OpenCode Go)",
            "color": "#fb7185",
        },
        "target_personas": [
            "builder",
            "test-engineer",
            "scout",
            "codebase-researcher",
            "code-simplifier",
            "doc-generator",
            "observability",
        ],
    },
    "opencode-go/glm-5.3-flash": {
        "canonical_name": "opencode-go/glm-5.3-flash",
        "aliases": ["glm-5.3-flash", "glm53flash", "glm53-flash", "opencode-glm-5.3-flash"],
        "display_name": "GLM-5.3 Flash (OpenCode Go)",
        "tier": "opencode_efficient",
        "execution_mode": "opencode_cli",
        "provider": "opencode-go",
        "provider_model": "opencode-go/glm-5.3-flash",
        "description": (
            "OpenCode Go efficient tier for documentation, simplification and observability "
            "($0.15/$0.50/$0.03, $60/mo Go allowance)."
        ),
        "rates": {"in": 0.15, "out": 0.50, "cache": 0.03},
        "go_monthly_usage": {"go": 60, "go-plus": 180, "go-teams": 65},
        "go_allowance_usd": 60,
        "pricing_multipliers": [],
        "supported_reasoning_efforts": ["low", "high", "max"],
        "default_reasoning_effort": "low",
        "max_context_tokens": 1_000_000,
        "max_output_tokens": 131_072,
        "ui_badge": {
            "bg": "bg-teal-950/60",
            "border": "border-teal-500/40",
            "text": "text-teal-300",
            "dot": "bg-teal-400",
            "label": "GLM-5.3 Flash (OpenCode Go)",
            "color": "#14b8a6",
        },
        "target_personas": ["code-simplifier", "doc-generator", "observability", "observability-and-instrumentation"],
    },
    "opencode-go/hy4-flash": {
        "canonical_name": "opencode-go/hy4-flash",
        "aliases": ["hy4-flash", "hy4flash", "hy4", "opencode-hy4-flash"],
        "display_name": "Hy4-Flash (OpenCode Go)",
        "tier": "opencode_bulk",
        "execution_mode": "opencode_cli",
        "provider": "opencode-go",
        "provider_model": "opencode-go/hy4-flash",
        "description": (
            "OpenCode Go high-volume bulk tier at the lowest token rates ($0.07/$0.281/$0.003, "
            "$100/mo Go allowance) for bounded tests, scouting and fan-out workers."
        ),
        "rates": {"in": 0.07, "out": 0.281, "cache": 0.003},
        "go_monthly_usage": {"go": 100, "go-plus": 200, "go-teams": 105},
        "go_allowance_usd": 100,
        "pricing_multipliers": [],
        "supported_reasoning_efforts": ["none", "high"],
        "default_reasoning_effort": "high",
        "max_context_tokens": 1_048_576,
        "max_output_tokens": 65_536,
        "ui_badge": {
            "bg": "bg-emerald-950/60",
            "border": "border-emerald-500/40",
            "text": "text-emerald-300",
            "dot": "bg-emerald-400",
            "label": "Hy4-Flash (OpenCode Go)",
            "color": "#10b981",
        },
        "target_personas": ["scout", "codebase-researcher", "test-engineer", "builder", "builder-bulk"],
    },
}

# OpenCode CLI channel curated models (kept out of Gemini-only 5-tier MODEL_REGISTRY)
OPENCODE_REGISTRY = OPENCODE_MODELS

# External Zero-API-Spend Desktop Worker Catalog (kept separate from 5-tier MODEL_REGISTRY)
EXTERNAL_WORKERS: dict[str, dict] = {
    "gemini-desktop-app": {
        "canonical_name": "gemini-desktop-app",
        "aliases": [
            "desktop",
            "gemini-app",
            "gemini-desktop",
            "gemini-desktop-bridge",
            "gui-worker",
            "desktop-worker",
            "gemini-macos-app",
            "gemini-windows-app",
        ],
        "display_name": "Gemini Desktop App",
        "tier": "external_desktop",
        "execution_mode": "desktop_bridge",
        "description": (
            "Cross-platform local Gemini Desktop GUI peer worker (macOS/Windows/Linux) "
            "for zero-API-cost SWE execution (mode=task, allow_edits=True/False) and deep synthesis."
        ),
        "rates": {"in": 0.0, "out": 0.0, "cache": 0.0},
        "baseline_comparison_model": "gemini-4-carbon",
        "supported_reasoning_efforts": [],
        "default_reasoning_effort": None,
        "max_context_tokens": 1_048_576,
        "default_mode": "task",
        "supported_modes": ["task", "chat"],
        "supports_allow_edits": True,
        "allow_edits_modes": [True, False],
        "default_target_share": DEFAULT_DESKTOP_TARGET_SHARE,
        "peer_routing": {
            "mode": "task",
            "allow_edits": [True, False],
            "default_target_share": DEFAULT_DESKTOP_TARGET_SHARE,
            "requires_app_ready": True,
            "single_window_mutex": True,
        },
        "ui_badge": {
            "bg": "bg-teal-950/60",
            "border": "border-teal-500/40",
            "text": "text-teal-300",
            "dot": "bg-teal-400",
            "label": "Gemini Desktop App",
        },
        "target_personas": [
            "spec-engineer",
            "task-planner",
            "code-reviewer",
            "debugger",
            "builder",
            "test-engineer",
            "doc-generator",
            "performance-auditor",
            "ui-builder",
            "frontend-engineer",
            "code-simplifier",
        ],
    }
}

# Compatibility PRICING_TABLE
PRICING_TABLE: dict[str, dict] = {
    "carbon": MODEL_REGISTRY["gemini-4-carbon"]["rates"],
    "gemini-4-carbon": MODEL_REGISTRY["gemini-4-carbon"]["rates"],
    "gemini-carbon": MODEL_REGISTRY["gemini-4-carbon"]["rates"],
    "gemini-4-carbon-preview": MODEL_REGISTRY["gemini-4-carbon"]["rates"],
    "gemini-pro-orchestrator": MODEL_REGISTRY["gemini-4-carbon"]["rates"],
    "orchestrator-carbon": MODEL_REGISTRY["gemini-4-carbon"]["rates"],
    "neon": MODEL_REGISTRY["gemini-4-neon"]["rates"],
    "gemini-4-neon": MODEL_REGISTRY["gemini-4-neon"]["rates"],
    "gemini-neon": MODEL_REGISTRY["gemini-4-neon"]["rates"],
    "gemini-4-neon-preview": MODEL_REGISTRY["gemini-4-neon"]["rates"],
    "gemini-4-neon-low": MODEL_REGISTRY["gemini-4-neon"]["rates"],
    "gemini-4-neon-medium": MODEL_REGISTRY["gemini-4-neon"]["rates"],
    "gemini-4-neon-high": MODEL_REGISTRY["gemini-4-neon"]["rates"],
    "gemini-4-neon-xhigh": MODEL_REGISTRY["gemini-4-neon"]["rates"],
    "gemini-pro-orchestrator-neon": MODEL_REGISTRY["gemini-4-neon"]["rates"],
    "orchestrator-neon": MODEL_REGISTRY["gemini-4-neon"]["rates"],
    "neco": MODEL_REGISTRY["gemini-4-neon"]["rates"],
    "gemini-neco": MODEL_REGISTRY["gemini-4-neon"]["rates"],
    "gemini-4-neco": MODEL_REGISTRY["gemini-4-neon"]["rates"],
    "gemini-4-neco-preview": MODEL_REGISTRY["gemini-4-neon"]["rates"],
    "argon": MODEL_REGISTRY["gemini-4-neon"]["rates"],
    "pro": MODEL_REGISTRY["gemini-4-neon"]["rates"],
    "gemini-4-argon": MODEL_REGISTRY["gemini-4-neon"]["rates"],
    "gemini-4-argon-preview": MODEL_REGISTRY["gemini-4-neon"]["rates"],
    "gemini-1.5-pro": MODEL_REGISTRY["gemini-4-neon"]["rates"],
    "gemini-pro-orchestrator-argon": MODEL_REGISTRY["gemini-4-neon"]["rates"],
    "orchestrator-argon": MODEL_REGISTRY["gemini-4-neon"]["rates"],
    "helium": MODEL_REGISTRY["gemini-4-helium"]["rates"],
    "gemini-4-helium": MODEL_REGISTRY["gemini-4-helium"]["rates"],
    "gemini-helium": MODEL_REGISTRY["gemini-4-helium"]["rates"],
    "gemini-4-helium-preview": MODEL_REGISTRY["gemini-4-helium"]["rates"],
    "gemini-4-helium-low": MODEL_REGISTRY["gemini-4-helium"]["rates"],
    "gemini-4-helium-medium": MODEL_REGISTRY["gemini-4-helium"]["rates"],
    "gemini-4-helium-high": MODEL_REGISTRY["gemini-4-helium"]["rates"],
    "gemini-4-helium-xhigh": MODEL_REGISTRY["gemini-4-helium"]["rates"],
    "hydrogen": MODEL_REGISTRY["gemini-4-helium"]["rates"],
    "gemini-4-hydrogen": MODEL_REGISTRY["gemini-4-helium"]["rates"],
    "gemini-hydrogen": MODEL_REGISTRY["gemini-4-helium"]["rates"],
    "gemini-4-hydrogen-preview": MODEL_REGISTRY["gemini-4-helium"]["rates"],
    "gemini-4-hydrogen-low": MODEL_REGISTRY["gemini-4-helium"]["rates"],
    "gemini-4-hydrogen-medium": MODEL_REGISTRY["gemini-4-helium"]["rates"],
    "gemini-4-hydrogen-high": MODEL_REGISTRY["gemini-4-helium"]["rates"],
    "gemini-4-hydrogen-xhigh": MODEL_REGISTRY["gemini-4-helium"]["rates"],
    "gemini-desktop-app": EXTERNAL_WORKERS["gemini-desktop-app"]["rates"],
    "desktop": EXTERNAL_WORKERS["gemini-desktop-app"]["rates"],
    "gemini-app": EXTERNAL_WORKERS["gemini-desktop-app"]["rates"],
    "gemini-desktop": EXTERNAL_WORKERS["gemini-desktop-app"]["rates"],
    "gemini-desktop-bridge": EXTERNAL_WORKERS["gemini-desktop-app"]["rates"],
    "gui-worker": EXTERNAL_WORKERS["gemini-desktop-app"]["rates"],
    "desktop-worker": EXTERNAL_WORKERS["gemini-desktop-app"]["rates"],
    "gemini-macos-app": EXTERNAL_WORKERS["gemini-desktop-app"]["rates"],
    "gemini-windows-app": EXTERNAL_WORKERS["gemini-desktop-app"]["rates"],
    "default": MODEL_REGISTRY["gemini-4-neon"]["rates"],
}

for _oc_canon, _oc_meta in OPENCODE_MODELS.items():
    PRICING_TABLE[_oc_canon] = _oc_meta["rates"]
    for _oc_alias in _oc_meta.get("aliases", []):
        if _oc_alias not in PRICING_TABLE:
            PRICING_TABLE[_oc_alias] = _oc_meta["rates"]


# ---------------------------------------------------------------------------
# Thread-Safe OpenCode Dynamic Model Auto-Discovery & Cache Enrichment
# ---------------------------------------------------------------------------
_OPENCODE_BIN_CANDIDATES: tuple[str, ...] = (
    "~/.opencode/bin/opencode",
    "~/.local/bin/opencode",
    "/usr/local/bin/opencode",
    "/opt/homebrew/bin/opencode",
)
_ANSI_ESCAPE_RE = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
_DISCOVERY_LOCK = threading.RLock()
_DISCOVERY_CACHE: dict[tuple[str, str], tuple[float, dict[str, dict]]] = {}

_TIER_DEFAULT_GO_USAGE: dict[str, dict[str, int]] = {
    "opencode_frontier": {"go": 60, "go-plus": 120, "go-teams": 65},
    "opencode_reasoning": {"go": 60, "go-plus": 120, "go-teams": 65},
    "opencode_swe": {"go": 100, "go-plus": 200, "go-teams": 105},
    "opencode_efficient": {"go": 100, "go-plus": 200, "go-teams": 105},
    "opencode_bulk": {"go": 100, "go-plus": 200, "go-teams": 105},
}

_TIER_DEFAULT_BADGE: dict[str, dict[str, str]] = {
    "opencode_frontier": {
        "bg": "bg-violet-950/60",
        "border": "border-violet-500/40",
        "text": "text-violet-300",
        "dot": "bg-violet-400",
        "color": "#8b5cf6",
    },
    "opencode_reasoning": {
        "bg": "bg-blue-950/60",
        "border": "border-blue-500/40",
        "text": "text-blue-300",
        "dot": "bg-blue-400",
        "color": "#3b82f6",
    },
    "opencode_swe": {
        "bg": "bg-sky-950/60",
        "border": "border-sky-500/40",
        "text": "text-sky-300",
        "dot": "bg-sky-400",
        "color": "#0ea5e9",
    },
    "opencode_bulk": {
        "bg": "bg-emerald-950/60",
        "border": "border-emerald-500/40",
        "text": "text-emerald-300",
        "dot": "bg-emerald-400",
        "color": "#10b981",
    },
}


def _is_discovery_enabled() -> bool:
    raw = str(os.environ.get("ORCHESTRATOR_OPENCODE_DISCOVERY", "1")).strip().lower()
    return raw not in {"0", "false", "no", "off"}


def _get_discovery_ttl() -> int:
    raw = os.environ.get("ORCHESTRATOR_OPENCODE_DISCOVERY_TTL")
    if raw is not None and str(raw).strip() != "":
        return _parse_int_clamped(raw, DEFAULT_OPENCODE_DISCOVERY_TTL, low=0, high=None)
    return DEFAULT_OPENCODE_DISCOVERY_TTL


def _resolve_opencode_binary(binary_path: str | None = None) -> str | None:
    """Resolve OpenCode CLI executable without creating circular imports with opencode_worker."""
    explicit = binary_path or os.environ.get("ORCHESTRATOR_OPENCODE_BIN") or os.environ.get("OPENCODE_BIN")
    if explicit and str(explicit).strip():
        candidate = str(explicit).strip()
        if os.path.sep in candidate or (os.path.altsep and os.path.altsep in candidate) or candidate.startswith("~"):
            expanded = os.path.realpath(os.path.expanduser(candidate))
            if os.path.isfile(expanded) and os.access(expanded, os.X_OK):
                return expanded
            return None
        found = shutil.which(candidate)
        return os.path.realpath(found) if found else None

    which_found = shutil.which("opencode")
    if which_found:
        return os.path.realpath(which_found)

    for raw in _OPENCODE_BIN_CANDIDATES:
        cand = os.path.realpath(os.path.expanduser(raw))
        if os.path.isfile(cand) and os.access(cand, os.X_OK):
            return cand
    return None


def _resolve_models_json_path(models_json_path: str | Path | None = None) -> Path:
    raw = models_json_path if models_json_path is not None else os.environ.get("ORCHESTRATOR_OPENCODE_MODELS_JSON")
    target = str(raw).strip() if raw is not None and str(raw).strip() else "~/.cache/opencode/models.json"
    return Path(os.path.realpath(os.path.expanduser(target)))


def _load_opencode_models_json(path: Path) -> dict[str, Any]:
    """Load ~/.cache/opencode/models.json safely, returning {} on error or invalid structure."""
    try:
        if not path.is_file():
            return {}
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError, TypeError):
        return {}


def _safe_nonneg_float(value: Any, default: float = 0.0) -> float:
    parsed = _parse_finite_float(value, default)
    return max(0.0, parsed)


def _safe_positive_int(value: Any, default: int) -> int:
    if value is None or isinstance(value, bool):
        return default
    try:
        parsed = int(value)
        return parsed if parsed > 0 else default
    except (TypeError, ValueError):
        return default


def _extract_reasoning_efforts(entry: dict[str, Any]) -> list[str]:
    """Extract normalized effort strings from OpenCode models.json reasoning_options/variants."""
    efforts: list[str] = []
    seen: set[str] = set()
    opts = entry.get("reasoning_options")
    if isinstance(opts, list):
        for opt in opts:
            if not isinstance(opt, dict):
                continue
            opt_type = str(opt.get("type") or "").strip().lower()
            values = opt.get("values")
            if (opt_type == "effort" or (not opt_type and isinstance(values, list))) and isinstance(values, list):
                for raw_val in values:
                    clean = str(raw_val or "").strip().lower()
                    if clean in VALID_REASONING_EFFORTS and clean not in seen:
                        seen.add(clean)
                        efforts.append(clean)
    if not efforts and isinstance(entry.get("variants"), dict):
        for raw_val in entry["variants"].keys():
            clean = str(raw_val or "").strip().lower()
            if clean in VALID_REASONING_EFFORTS and clean not in seen:
                seen.add(clean)
                efforts.append(clean)
    return efforts


def _infer_opencode_tier(in_rate: float) -> str:
    if in_rate >= 1.2:
        return "opencode_frontier"
    if in_rate >= 0.4:
        return "opencode_reasoning"
    if in_rate >= 0.14:
        return "opencode_swe"
    return "opencode_bulk"


def _lookup_json_model_entry(models_data: dict[str, Any], provider: str, model_id: str) -> dict[str, Any]:
    prov_block = models_data.get(provider)
    if not isinstance(prov_block, dict):
        prov_lower = provider.lower()
        for k, v in models_data.items():
            if str(k).lower() == prov_lower and isinstance(v, dict):
                prov_block = v
                break
    if not isinstance(prov_block, dict):
        return {}
    models_map = prov_block.get("models")
    if not isinstance(models_map, dict):
        return {}
    entry = models_map.get(model_id)
    if isinstance(entry, dict):
        return entry
    mid_lower = model_id.lower()
    for k, v in models_map.items():
        if str(k).lower() == mid_lower and isinstance(v, dict):
            return v
    return {}


_LOCAL_OPENCODE_PROVIDERS: frozenset[str] = frozenset({
    "lan",
    "ollama",
    "local",
    "lmstudio",
    "vllm",
})
_LOCAL_BUILD_TARGET_PERSONAS: tuple[str, ...] = (
    "builder",
    "software-builder",
    "ui-builder",
    "frontend-engineer",
    "backend-engineer",
    "fullstack-engineer",
    "implementer",
)


def _build_discovered_opencode_entry(
    canon_id: str,
    provider: str,
    model_id: str,
    models_data: dict[str, Any],
) -> dict[str, Any]:
    raw_entry = _lookup_json_model_entry(models_data, provider, model_id)
    prov_lower = provider.lower()
    mid_lower = model_id.lower()
    is_local_provider = prov_lower in _LOCAL_OPENCODE_PROVIDERS
    is_local_coding_model = is_local_provider and any(
        tok in mid_lower for tok in ("cod", "coding", "coder")
    )
    is_free_or_local = mid_lower.endswith("-free") or is_local_provider

    raw_cost = raw_entry.get("cost") if isinstance(raw_entry.get("cost"), dict) else {}
    if is_local_coding_model or (is_free_or_local and not raw_cost):
        rates = {"in": 0.0, "out": 0.0, "cache": 0.0}
    else:
        rates = {
            "in": _safe_nonneg_float(raw_cost.get("input"), 0.0),
            "out": _safe_nonneg_float(raw_cost.get("output"), 0.0),
            "cache": _safe_nonneg_float(raw_cost.get("cache_read", raw_cost.get("cache")), 0.0),
        }

    raw_limit = raw_entry.get("limit") if isinstance(raw_entry.get("limit"), dict) else {}
    max_context = _safe_positive_int(raw_limit.get("context"), 128_000)
    max_output = _safe_positive_int(raw_limit.get("output"), 32_768)

    if is_local_coding_model:
        efforts: list[str] = []
        default_effort: str | None = None
        tier = "opencode_swe"
        target_personas = list(_LOCAL_BUILD_TARGET_PERSONAS)
    else:
        efforts = _extract_reasoning_efforts(raw_entry)
        if efforts:
            if "high" in efforts:
                default_effort = "high"
            elif "medium" in efforts:
                default_effort = "medium"
            else:
                default_effort = efforts[-1]
        else:
            default_effort = None
        tier = _infer_opencode_tier(rates["in"])
        target_personas = []

    if prov_lower == "opencode-go":
        usage = dict(_TIER_DEFAULT_GO_USAGE.get(tier, _TIER_DEFAULT_GO_USAGE["opencode_bulk"]))
        allowance_usd: int | float | None = usage["go"]
    else:
        usage = None
        allowance_usd = None

    raw_name = str(raw_entry.get("name") or model_id).strip()
    display_name = f"{raw_name} ({provider})"
    description = str(
        raw_entry.get("description") or f"Dynamically discovered OpenCode CLI model ({canon_id})."
    ).strip()
    badge = dict(_TIER_DEFAULT_BADGE.get(tier, _TIER_DEFAULT_BADGE["opencode_bulk"]))
    badge["label"] = display_name

    return {
        "canonical_name": canon_id,
        "aliases": [],
        "display_name": display_name,
        "tier": tier,
        "execution_mode": "opencode_cli",
        "discovered": True,
        "provider": provider,
        "provider_model": canon_id,
        "description": description,
        "rates": rates,
        "go_monthly_usage": usage,
        "go_allowance_usd": allowance_usd,
        "pricing_multipliers": [],
        "supported_reasoning_efforts": efforts,
        "default_reasoning_effort": default_effort,
        "max_context_tokens": max_context,
        "max_output_tokens": max_output,
        "ui_badge": badge,
        "target_personas": target_personas,
    }


def _copy_discovered_map(entries: dict[str, dict]) -> dict[str, dict]:
    copied: dict[str, dict] = {}
    for k, v in entries.items():
        item = dict(v)
        if isinstance(item.get("rates"), dict):
            item["rates"] = dict(item["rates"])
        if isinstance(item.get("go_monthly_usage"), dict):
            item["go_monthly_usage"] = dict(item["go_monthly_usage"])
        if isinstance(item.get("supported_reasoning_efforts"), list):
            item["supported_reasoning_efforts"] = list(item["supported_reasoning_efforts"])
        if isinstance(item.get("ui_badge"), dict):
            item["ui_badge"] = dict(item["ui_badge"])
        if isinstance(item.get("target_personas"), list):
            item["target_personas"] = list(item["target_personas"])
        copied[k] = item
    return copied


def clear_opencode_discovery_cache() -> None:
    """Clear the thread-safe dynamic OpenCode model discovery TTL cache."""
    with _DISCOVERY_LOCK:
        _DISCOVERY_CACHE.clear()


def discover_opencode_models(
    force_refresh: bool = False,
    binary_path: str | None = None,
    models_json_path: str | Path | None = None,
) -> dict[str, dict]:
    """
    Discover installed OpenCode CLI models via `opencode models` and enrich from models.json.
    Results for non-curated models are cached for ORCHESTRATOR_OPENCODE_DISCOVERY_TTL seconds.
    """
    if not _is_discovery_enabled():
        return {}

    resolved_bin = _resolve_opencode_binary(binary_path)
    if not resolved_bin:
        return {}

    json_path = _resolve_models_json_path(models_json_path)
    cache_key = (resolved_bin, str(json_path))

    with _DISCOVERY_LOCK:
        ttl = _get_discovery_ttl()
        now = time.monotonic()
        if not force_refresh and ttl > 0 and cache_key in _DISCOVERY_CACHE:
            cached_ts, cached_map = _DISCOVERY_CACHE[cache_key]
            if (now - cached_ts) < ttl:
                return _copy_discovered_map(cached_map)

        try:
            proc = subprocess.run(
                [resolved_bin, "models"],
                capture_output=True,
                text=True,
                timeout=5,
                check=False,
            )
        except (OSError, subprocess.SubprocessError):
            return {}

        if proc.returncode != 0:
            return {}

        models_data = _load_opencode_models_json(json_path)
        curated_lower = {k.lower() for k in OPENCODE_MODELS}
        discovered: dict[str, dict] = {}

        for raw_line in (proc.stdout or "").splitlines():
            clean_line = _ANSI_ESCAPE_RE.sub("", raw_line).strip()
            if not clean_line or clean_line.startswith("#") or "/" not in clean_line or any(ch.isspace() for ch in clean_line):
                continue
            provider, model_id = clean_line.split("/", 1)
            provider = provider.strip()
            model_id = model_id.strip()
            if not provider or not model_id:
                continue
            canon_id = f"{provider}/{model_id}"
            if canon_id.lower() in curated_lower or canon_id in discovered:
                continue
            discovered[canon_id] = _build_discovered_opencode_entry(
                canon_id,
                provider,
                model_id,
                models_data,
            )

        if ttl > 0:
            _DISCOVERY_CACHE[cache_key] = (time.monotonic(), _copy_discovered_map(discovered))
        return discovered


def get_all_models_catalog(include_discovered: bool = False) -> dict[str, dict]:
    """Return combined catalog containing AGY API models, OpenCode CLI models, and Desktop worker."""
    catalog = {**MODEL_REGISTRY, **OPENCODE_MODELS, **EXTERNAL_WORKERS}
    if not include_discovered:
        return catalog
    curated_lower = {k.lower() for k in catalog}
    for canon, meta in discover_opencode_models().items():
        if canon not in catalog and canon.lower() not in curated_lower:
            catalog[canon] = meta
    return catalog


def get_opencode_models(include_discovered: bool = False) -> dict[str, dict]:
    """Return OpenCode CLI model catalog (curated only by default; optional discovered merge)."""
    models_map = dict(OPENCODE_MODELS)
    if not include_discovered:
        return models_map
    curated_lower = {k.lower() for k in models_map}
    for canon, meta in discover_opencode_models().items():
        if canon not in models_map and canon.lower() not in curated_lower:
            models_map[canon] = meta
    return models_map


def resolve_dynamic_opencode_model(name: str | None) -> str | None:
    """Resolve an exact '<provider>/<model>' string against discovered (or curated) OpenCode models."""
    if not name:
        return None
    raw = str(name).strip()
    if not raw or "/" not in raw:
        return None
    raw_lower = raw.lower()
    for canon in discover_opencode_models():
        if canon.lower() == raw_lower:
            return canon
    for canon in OPENCODE_MODELS:
        if canon.lower() == raw_lower:
            return canon
    return None


def _match_known_model_no_fallback(raw_str: str) -> str | None:
    """
    Collision-safe resolution order without fallback:
    1. Exact canonical or alias match in curated catalog.
    2. Exact <provider>/<model> match in dynamically discovered OpenCode models.
    3. Curated longest-pattern substring match.
    """
    raw_clean = str(raw_str or "").strip()
    if not raw_clean:
        return None
    raw_lower = raw_clean.lower()
    curated = get_all_models_catalog(include_discovered=False)

    # 1. Exact curated canonical or alias match
    for canon, data in curated.items():
        if raw_lower == canon.lower() or raw_lower in [a.lower() for a in data.get("aliases", [])]:
            return canon

    # 2. Exact <provider>/<model> match in discovered OpenCode models before substring match
    if "/" in raw_clean:
        dyn = resolve_dynamic_opencode_model(raw_clean)
        if dyn:
            return dyn

    # 3. Longest-pattern curated substring match
    patterns: list[tuple[str, str]] = []
    for canon, data in curated.items():
        patterns.append((canon.lower(), canon))
        for alias in data.get("aliases", []):
            patterns.append((alias.lower(), canon))
    patterns.sort(key=lambda x: len(x[0]), reverse=True)

    for pattern, canon in patterns:
        if pattern in raw_lower:
            return canon

    return None


def normalize_model_name(name: str | None) -> str:
    """Resolve aliases or raw model strings to canonical model or external worker name."""
    if not name:
        return "gemini-4-neon"
    matched = _match_known_model_no_fallback(str(name))
    return matched if matched else "gemini-4-neon"


# Alias per contract specification
resolve_model_id = normalize_model_name


def is_external_worker(name: str | None) -> bool:
    """Return True if the model identifier resolves to an external worker (e.g. gemini-desktop-app)."""
    if not name:
        return False
    return normalize_model_name(name) in EXTERNAL_WORKERS


def is_opencode_model(name: str | None) -> bool:
    """Return True if the model identifier resolves to a curated or discovered OpenCode CLI model."""
    if not name:
        return False
    raw = str(name).strip()
    if not raw:
        return False
    canon = normalize_model_name(raw)
    if canon in OPENCODE_MODELS:
        return True
    if "/" in raw or "/" in canon:
        return canon in get_opencode_models(include_discovered=True)
    return False


def _get_catalog_entry(canon: str) -> dict:
    curated = get_all_models_catalog(include_discovered=False)
    if canon in curated:
        return curated[canon]
    if "/" in canon:
        return get_all_models_catalog(include_discovered=True).get(canon) or {}
    return {}


def extract_model_and_effort(name: str | None, effort: str | None = None) -> tuple[str, str | None]:
    """
    Extract canonical model name and implied reasoning effort.
    E.g. 'gemini-4-neon-xhigh' with effort=None -> ('gemini-4-neon', 'xhigh').
    """
    if not name:
        return "gemini-4-neon", effort

    raw_clean = str(name).strip()
    raw = raw_clean.lower()
    inferred_effort = effort
    curated = get_all_models_catalog(include_discovered=False)

    # Preserve canonical IDs or discovered <provider>/<model> IDs ending in '-max' etc.
    is_exact_canonical = any(raw == canon.lower() for canon in curated)
    is_exact_dynamic = ("/" in raw_clean) and (resolve_dynamic_opencode_model(raw_clean) is not None)
    if not is_exact_canonical and not is_exact_dynamic:
        for suffix in ["-minimal", "-xhigh", "-medium", "-high", "-low", "-max", "-none"]:
            if raw.endswith(suffix):
                base = raw_clean[: -len(suffix)]
                cand_canon = _match_known_model_no_fallback(base)
                if cand_canon:
                    eff = suffix.lstrip("-")
                    if not inferred_effort:
                        inferred_effort = eff
                    return cand_canon, inferred_effort

    canon = normalize_model_name(raw_clean)
    return canon, inferred_effort


_UTC_WEEKDAYS: dict[str, int] = {
    "mon": 0,
    "tue": 1,
    "wed": 2,
    "thu": 3,
    "fri": 4,
    "sat": 5,
    "sun": 6,
}


def _utc_minutes(hhmm: str) -> int:
    parts = str(hhmm or "00:00").split(":")
    hour = int(parts[0] or 0)
    minute = int(parts[1] or 0) if len(parts) > 1 else 0
    return hour * 60 + minute


def _matches_multiplier_condition(cond: dict | None, at_utc: datetime.datetime) -> bool:
    """Evaluate the OpenCode Go pricing-multiplier condition tree at a UTC instant."""
    if not isinstance(cond, dict) or not cond:
        return False
    if "all" in cond:
        if not all(_matches_multiplier_condition(c, at_utc) for c in (cond.get("all") or [])):
            return False
    if "any" in cond:
        if not any(_matches_multiplier_condition(c, at_utc) for c in (cond.get("any") or [])):
            return False
    days = cond.get("utc_days")
    if isinstance(days, dict):
        day_name = ("mon", "tue", "wed", "thu", "fri", "sat", "sun")[at_utc.weekday()]
        if "in" in days and day_name not in [str(d).lower()[:3] for d in days["in"]]:
            return False
        if "not_in" in days and day_name in [str(d).lower()[:3] for d in days["not_in"]]:
            return False
    hours = cond.get("utc_hours")
    if isinstance(hours, dict):
        cur_min = at_utc.hour * 60 + at_utc.minute
        if "gte" in hours and cur_min < _utc_minutes(hours["gte"]):
            return False
        if "lt" in hours and cur_min >= _utc_minutes(hours["lt"]):
            return False
        if "gt" in hours and cur_min <= _utc_minutes(hours["gt"]):
            return False
        if "lte" in hours and cur_min > _utc_minutes(hours["lte"]):
            return False
    return True


def get_pricing_multiplier(model: str | None, at_utc: datetime.datetime | None = None) -> float:
    """Return the active OpenCode Go pricing multiplier (e.g. peak UTC x2) for a model."""
    canon = normalize_model_name(model)
    meta = _get_catalog_entry(canon)
    rules = meta.get("pricing_multipliers") or []
    if not rules:
        return 1.0
    if at_utc is None:
        at_utc = datetime.datetime.now(datetime.timezone.utc)
    elif at_utc.tzinfo is None:
        at_utc = at_utc.replace(tzinfo=datetime.timezone.utc)
    else:
        at_utc = at_utc.astimezone(datetime.timezone.utc)
    factor = 1.0
    for rule in rules:
        if not isinstance(rule, dict):
            continue
        if _matches_multiplier_condition(rule.get("when"), at_utc):
            try:
                factor *= float(rule.get("factor", 1.0))
            except (TypeError, ValueError):
                pass
    return factor


def compute_cost(
    model: str | None,
    in_tok: int,
    out_tok: int,
    cache_tok: int,
    at_utc: datetime.datetime | None = None,
) -> dict:
    """Calculate actual cost and cache savings in USD/VND, applying peak pricing multipliers."""
    canon = normalize_model_name(model)
    meta = _get_catalog_entry(canon) or MODEL_REGISTRY["gemini-4-neon"]
    rates = meta["rates"]

    in_val = int(in_tok or 0)
    out_val = int(out_tok or 0)
    cache_val = int(cache_tok or 0)

    multiplier = get_pricing_multiplier(canon, at_utc=at_utc)

    in_cost = (in_val / 1_000_000.0) * rates["in"] * multiplier
    out_cost = (out_val / 1_000_000.0) * rates["out"] * multiplier
    cache_cost = (cache_val / 1_000_000.0) * rates["cache"] * multiplier
    actual_usd = in_cost + out_cost + cache_cost

    baseline_usd = ((in_val + cache_val) / 1_000_000.0) * rates["in"] * multiplier + out_cost
    saved_usd = max(0.0, baseline_usd - actual_usd)

    actual_vnd = round(actual_usd * USD_TO_VND_RATE)
    saved_vnd = round(saved_usd * USD_TO_VND_RATE)

    result = {
        "usd": round(actual_usd, 4),
        "vnd": actual_vnd,
        "saved_usd": round(saved_usd, 4),
        "saved_vnd": saved_vnd,
        "rates": rates,
    }
    if multiplier != 1.0:
        result["pricing_multiplier"] = multiplier
    return result


def get_model_allowance(model: str | None, plan: str | None = None) -> float | None:
    """Return monthly USD allowance for a curated/discovered OpenCode model under the given plan."""
    if not model:
        return None
    raw = str(model).strip()
    if not raw:
        return None
    canon = normalize_model_name(raw)
    meta = OPENCODE_MODELS.get(canon)
    if meta is None and ("/" in raw or "/" in canon):
        meta = get_opencode_models(include_discovered=True).get(canon)
    if not meta:
        return None
    active_plan = get_opencode_plan(plan)
    usage = meta.get("go_monthly_usage")
    if isinstance(usage, dict) and active_plan in usage and usage[active_plan] is not None:
        return float(usage[active_plan])
    fallback = meta.get("go_allowance_usd")
    return float(fallback) if fallback is not None else None


def get_opencode_allowance_summary(plan: str | None = None) -> dict[str, dict]:
    """Return per-model OpenCode Go allowance and rate metadata for dashboards/CLI."""
    active_plan = get_opencode_plan(plan)
    summary: dict[str, dict] = {}
    for canon, meta in OPENCODE_MODELS.items():
        usage = dict(meta.get("go_monthly_usage") or {})
        allowance_val = usage.get(active_plan, meta.get("go_allowance_usd"))
        summary[canon] = {
            "display_name": meta.get("display_name"),
            "tier": meta.get("tier"),
            "rates": dict(meta.get("rates") or {}),
            "go_monthly_usage": usage,
            "go_allowance_usd": allowance_val,
            "supported_reasoning_efforts": list(meta.get("supported_reasoning_efforts") or []),
            "default_reasoning_effort": meta.get("default_reasoning_effort"),
            "has_peak_multiplier": bool(meta.get("pricing_multipliers")),
        }
    return summary


def get_opencode_allowance_totals(plan: str | None = None) -> dict[str, Any]:
    """Return aggregated monthly USD allowance, curated model count, and target share for a plan."""
    active_plan = get_opencode_plan(plan)
    summary = get_opencode_allowance_summary(plan=active_plan)
    total_monthly_usd = round(
        sum(
            float((item.get("go_monthly_usage") or {}).get(active_plan) or item.get("go_allowance_usd") or 0.0)
            for item in summary.values()
        ),
        2,
    )
    return {
        "plan": active_plan,
        "total_monthly_usd": total_monthly_usd,
        "model_count": len(summary),
        "default_target_share": DEFAULT_OPENCODE_TARGET_SHARE,
    }


def compute_desktop_quota_saved(
    input_chars: int,
    output_chars: int,
    baseline_model: str = "gemini-4-carbon",
) -> dict:
    """
    Estimate equivalent API spend saved (USD & VND) by offloading to Gemini Desktop App.
    Supports baseline_model such as 'gemini-4-carbon' (default) or 'gemini-4-neon'.
    """
    est_in = (max(0, int(input_chars or 0)) + 3) // 4
    est_out = (max(0, int(output_chars or 0)) + 3) // 4
    raw_base = baseline_model if baseline_model else "gemini-4-carbon"
    canon_base = normalize_model_name(raw_base)
    if canon_base not in MODEL_REGISTRY:
        canon_base = "gemini-4-carbon"
    rates = MODEL_REGISTRY[canon_base]["rates"]
    saved_usd = round((est_in / 1_000_000.0) * rates["in"] + (est_out / 1_000_000.0) * rates["out"], 4)
    saved_vnd = round(saved_usd * USD_TO_VND_RATE)
    return {
        "est_input_tokens": est_in,
        "est_output_tokens": est_out,
        "est_total_tokens": est_in + est_out,
        "baseline_model": canon_base,
        "saved_usd": saved_usd,
        "saved_vnd": saved_vnd,
    }


def get_model_metadata(model: str | None) -> dict:
    """Return model configuration and metadata for given model or external worker identifier."""
    canon = normalize_model_name(model)
    return _get_catalog_entry(canon) or MODEL_REGISTRY["gemini-4-neon"]


def validate_reasoning_effort(model: str | None, effort: str | None, clamp: bool = False) -> tuple[bool, str | None]:
    """
    Validate reasoning effort for a model.
    'xhigh' is natively allowed on gemini-4-neon and gemini-4-helium.
    For Carbon:
      - If clamp=True: clamps 'xhigh' -> 'high'.
      - If clamp=False: returns (False, None) for 'xhigh' on models not supporting it.
    Returns (is_valid, normalized_effort).
    """
    if effort is None or effort == "":
        return True, None
    clean_effort = str(effort).strip().lower()
    if clean_effort not in VALID_REASONING_EFFORTS:
        return False, None

    canon = normalize_model_name(model)
    supported = (_get_catalog_entry(canon) or {}).get("supported_reasoning_efforts", [])

    if clean_effort in supported:
        return True, clean_effort

    # OpenCode Go models accept a "none" variant to disable reasoning when supported.
    if clean_effort == "none" and canon in OPENCODE_MODELS and "none" not in supported:
        return False, None

    # Clamping policy for Carbon when xhigh is supplied
    if clean_effort == "xhigh" and clamp and canon in ("gemini-4-carbon",):
        return True, "high"

    return False, None
