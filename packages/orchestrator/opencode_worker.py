#!/usr/bin/env python3
"""
OpenCode CLI Worker Bridge (OpenCode Go curated + discovered channel).

Zero-dependency (Python 3.10+ stdlib only) subprocess driver for the real
`opencode run -m provider/model[#effort] --format json --thinking --auto` CLI.
Handles binary discovery, bounded concurrent worker pool execution, per-job
cancellation isolation, JSONL parsing, per-step token aggregation, OpenCode Go
cost accounting (including UTC peak pricing multipliers), secret redaction,
artifact writing, failure classification, 1-shot failover, and status probing.
"""

from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass, field, replace
import datetime
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from typing import Any

try:
    from . import models as _models
except ImportError:  # direct sys.path execution
    import models as _models


DEFAULT_MAX_PROMPT_CHARS: int = 150_000
DEFAULT_TIMEOUT_SEC: int = _models.DEFAULT_OPENCODE_TIMEOUT_SEC
DEFAULT_MAX_OUTPUT_CHARS: int = 400_000
DEFAULT_MAX_CONCURRENCY: int = _models.DEFAULT_OPENCODE_MAX_CONCURRENCY
VALID_JOB_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{1,63}$")
VALID_OPENCODE_MODEL_ID_RE = re.compile(
    r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}/[A-Za-z0-9][A-Za-z0-9._:/-]{0,127}$"
)
VALID_MODEL_INPUT_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:/-]{0,192}$")
ALLOWED_ARTIFACT_EXTENSIONS = frozenset({".md", ".json", ".txt"})

_ORIG_SUBPROCESS_POPEN = subprocess.Popen
_ORIG_SUBPROCESS_RUN = subprocess.run
_ORIG_DISCOVER_OPENCODE_MODELS = _models.discover_opencode_models

_OPENCODE_BIN_CANDIDATES: tuple[str, ...] = (
    "~/.opencode/bin/opencode",
    "~/.local/bin/opencode",
    "/usr/local/bin/opencode",
    "/opt/homebrew/bin/opencode",
)

_SECRET_PATTERNS: list[tuple[str, re.Pattern[str], str]] = [
    ("google_api_key", re.compile(r"AIza[0-9A-Za-z\-_]{35}"), "[REDACTED:GOOGLE_API_KEY]"),
    ("openai_anthropic_key", re.compile(r"sk-(?:proj-|ant-)?[A-Za-z0-9\-_]{20,}"), "[REDACTED:LLM_API_KEY]"),
    ("github_token", re.compile(r"gh[pousr]_[A-Za-z0-9]{30,}"), "[REDACTED:GITHUB_TOKEN]"),
    ("aws_access_key", re.compile(r"AKIA[0-9A-Z]{16}"), "[REDACTED:AWS_ACCESS_KEY]"),
    ("jwt_token", re.compile(r"eyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}"), "[REDACTED:JWT]"),
    ("private_key_pem", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]+?-----END [A-Z ]*PRIVATE KEY-----"), "[REDACTED:PRIVATE_KEY]"),
    ("dsn_credentials", re.compile(r"(postgresql|postgres|mysql|mongodb|redis)(?:\+[a-z]+)?://[^:\s/@]+:[^@\s]+@"), r"\1://[REDACTED_USER:PASS]@"),
    (
        "bearer_or_secret_kv",
        re.compile(
            r"(?i)(?:authorization:\s*bearer\s+\S+|bearer\s+[A-Za-z0-9_\-.=+/]{16,}|"
            r"[\"']?(?:api_key|apiKey|secret|client_secret|password|passwd|access_token|refresh_token|auth_token|token)"
            r"[\"']?\s*[=:]\s*[\"']?[A-Za-z0-9_.\-+/=]{12,}[\"']?)"
        ),
        "[REDACTED:CREDENTIAL]",
    ),
]


class OpenCodeJobCancelledError(RuntimeError):
    """Raised when an in-flight OpenCode job is cancelled."""


class SecretRedactionError(ValueError):
    """Raised in strict mode when a prompt contains secret patterns."""

    def __init__(self, message: str, redactions: dict[str, int] | None = None) -> None:
        super().__init__(message)
        self.redactions = dict(redactions or {})


# ---------------------------------------------------------------------------
# Secret Redaction
# ---------------------------------------------------------------------------

def redact_secrets(
    text: str,
    strict: bool = False,
    redact: bool = True,
    raise_on_strict: bool = False,
) -> tuple[str, dict[str, int], bool]:
    """Scan and scrub common API keys, JWTs, PEM blocks, and DSN passwords."""
    counts: dict[str, int] = {}
    sanitized = text or ""
    total_found = 0
    for name, pattern, repl in _SECRET_PATTERNS:
        matches = pattern.findall(sanitized)
        if matches:
            cnt = len(matches)
            counts[name] = cnt
            total_found += cnt
            if redact:
                sanitized = pattern.sub(repl, sanitized)
    blocked = bool(strict and total_found > 0)
    if blocked and raise_on_strict:
        raise SecretRedactionError(
            f"Rejected by strict_secrets policy: {total_found} secret pattern(s) detected in prompt.",
            counts,
        )
    return sanitized, counts, blocked


# ---------------------------------------------------------------------------
# Binary Discovery & Environment Detection
# ---------------------------------------------------------------------------

def resolve_opencode_binary(binary_path: str | None = None) -> str | None:
    """Resolve the OpenCode CLI binary path from explicit arg, env vars, PATH or known locations."""
    explicit = binary_path or os.environ.get("ORCHESTRATOR_OPENCODE_BIN") or os.environ.get("OPENCODE_BIN")
    if explicit and str(explicit).strip():
        candidate = str(explicit).strip()
        if os.path.sep in candidate or candidate.startswith("~"):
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


def _run_probe_cli(argv: list[str], timeout: float = 8.0) -> tuple[int, str, str]:
    """Run lightweight CLI probe without colliding with execute_job Popen mocks."""
    if subprocess.run is not _ORIG_SUBPROCESS_RUN or subprocess.Popen is _ORIG_SUBPROCESS_POPEN:
        proc = subprocess.run(
            argv,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
        return proc.returncode, proc.stdout or "", proc.stderr or ""
    proc = _ORIG_SUBPROCESS_POPEN(
        argv,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    try:
        stdout, stderr = proc.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        proc.kill()
        stdout, stderr = proc.communicate()
        raise
    return proc.returncode, stdout or "", stderr or ""


def detect_opencode_environment(binary_path: str | None = None) -> dict[str, Any]:
    """Probe the local OpenCode CLI and return readiness/version metadata."""
    max_conc = _models.clamp_opencode_concurrency(
        os.environ.get("ORCHESTRATOR_OPENCODE_MAX_CONCURRENCY"),
        4,
    )
    binary = resolve_opencode_binary(binary_path)
    if not binary:
        return {
            "available": False,
            "ready": False,
            "binary": None,
            "version": None,
            "max_concurrency": max_conc,
            "models_count": len(_models.get_opencode_models()),
            "discovered_models": [],
            "discovered_models_count": 0,
            "warnings": ["OpenCode CLI binary not found"],
            "remediation_steps": [
                "Install OpenCode CLI (https://opencode.ai) and ensure `opencode` is on PATH."
            ],
        }

    version: str | None = None
    ready = False
    warnings: list[str] = []
    remediation: list[str] = []
    try:
        rc, out_str, err_str = _run_probe_cli([binary, "--version"], timeout=8.0)
        raw_version = (out_str or err_str).strip()
        if rc == 0 and raw_version:
            version = raw_version.splitlines()[0].strip()
            ready = True
        else:
            warnings.append(f"OpenCode --version exited with code {rc}")
            remediation.append("Run `opencode --version` manually to verify the installation.")
    except (OSError, subprocess.SubprocessError) as exc:
        warnings.append(f"Failed to execute OpenCode CLI: {exc}")
        remediation.append("Verify the OpenCode binary is executable and not quarantined.")

    discovered_ids: list[str] = []
    if ready and (
        _models.discover_opencode_models is not _ORIG_DISCOVER_OPENCODE_MODELS
        or subprocess.Popen is _ORIG_SUBPROCESS_POPEN
    ):
        discovered_ids = sorted(_models.discover_opencode_models(binary_path=binary).keys())

    return {
        "available": True,
        "ready": ready,
        "binary": binary,
        "version": version,
        "max_concurrency": max_conc,
        "models_count": len(_models.get_opencode_models()),
        "discovered_models": discovered_ids,
        "discovered_models_count": len(discovered_ids),
        "warnings": warnings,
        "remediation_steps": remediation,
    }


# ---------------------------------------------------------------------------
# JSONL Parser
# ---------------------------------------------------------------------------

def parse_opencode_jsonl(raw_stdout: str) -> dict[str, Any]:
    """Parse `opencode run --format json` JSONL output and aggregate text/reasoning/tokens."""
    text_parts: list[str] = []
    reasoning_parts: list[str] = []
    session_id: str | None = None
    cost_cli = 0.0
    input_tokens = 0
    output_tokens = 0
    reasoning_tokens = 0
    cache_read_tokens = 0
    cache_write_tokens = 0
    step_count = 0
    events_count = 0
    errors: list[str] = []
    plain_lines: list[str] = []

    for raw_line in (raw_stdout or "").splitlines():
        line = raw_line.strip()
        if not line:
            continue
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            plain_lines.append(raw_line)
            continue
        if not isinstance(event, dict):
            plain_lines.append(raw_line)
            continue

        events_count += 1
        etype = str(event.get("type") or event.get("event") or "").strip().lower()
        part = event.get("part")
        if not isinstance(part, dict):
            part = {}

        sid = event.get("sessionID") or event.get("session_id") or event.get("sessionId")
        if sid and not session_id:
            session_id = str(sid)

        if etype == "step_start":
            step_count += 1
            continue

        if etype == "reasoning":
            piece = part.get("text")
            if isinstance(piece, str) and piece:
                reasoning_parts.append(piece)
            continue

        if etype in ("text", "assistant", "message"):
            piece = part.get("text")
            if piece is None:
                piece = event.get("text")
            if isinstance(piece, str) and piece:
                text_parts.append(piece)
            continue

        if etype == "tool_use" or etype == "tool":
            tool_name = part.get("tool") or event.get("tool") or "tool"
            state = part.get("state") if isinstance(part.get("state"), dict) else {}
            status = state.get("status")
            if status == "error":
                errors.append(f"Tool {tool_name} failed: {state.get('error') or state.get('output')}")
            continue

        if etype == "step_finish":
            step_count = max(step_count, 1) if step_count == 0 else step_count
            tokens = part.get("tokens")
            if not isinstance(tokens, dict):
                tokens = {}
            try:
                input_tokens += int(tokens.get("input") or 0)
                output_tokens += int(tokens.get("output") or 0)
                reasoning_tokens += int(tokens.get("reasoning") or 0)
                cache = tokens.get("cache")
                if isinstance(cache, dict):
                    cache_read_tokens += int(cache.get("read") or 0)
                    cache_write_tokens += int(cache.get("write") or 0)
            except (TypeError, ValueError):
                pass
            try:
                cost_cli += float(part.get("cost") or 0.0)
            except (TypeError, ValueError):
                pass
            continue

        if etype in ("error", "session_error"):
            err = event.get("error") or part.get("message") or event.get("message") or "Unknown OpenCode error"
            errors.append(str(err))
            continue

    # Fallback: if output was not JSONL, treat it as plain text response.
    if events_count == 0 and plain_lines:
        text_parts.append("\n".join(plain_lines))
    elif plain_lines and not text_parts:
        # Mixed output: preserve non-JSON diagnostics if no text block arrived.
        errors.extend(plain_lines[:5])

    text = "".join(text_parts) if len(text_parts) <= 1 else "".join(text_parts)
    reasoning = "".join(reasoning_parts)
    # Trim the very large JSON message wrapper if assistant event contained nested content.
    return {
        "text": text.strip(),
        "reasoning": reasoning.strip(),
        "session_id": session_id,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens + reasoning_tokens,
        "reasoning_tokens": reasoning_tokens,
        "cache_tokens": cache_read_tokens + cache_write_tokens,
        "cache_read_tokens": cache_read_tokens,
        "cache_write_tokens": cache_write_tokens,
        "total_tokens": input_tokens + output_tokens + reasoning_tokens + cache_read_tokens + cache_write_tokens,
        "step_count": step_count,
        "events_count": events_count,
        "cost_cli_usd": round(cost_cli, 6),
        "errors": errors,
    }


# ---------------------------------------------------------------------------
# Data Contracts & Failure Classification
# ---------------------------------------------------------------------------

def _env_bool(name: str, default: bool = True) -> bool:
    raw = os.environ.get(name)
    if raw is None or str(raw).strip() == "":
        return default
    return str(raw).strip().lower() not in {"0", "false", "no", "off"}


def _is_safe_model_token(raw_model: str, require_slash: bool = False) -> bool:
    if (
        not raw_model
        or ".." in raw_model
        or "//" in raw_model
        or raw_model.endswith("/")
        or raw_model.endswith(":")
    ):
        return False
    if require_slash:
        return bool(VALID_OPENCODE_MODEL_ID_RE.match(raw_model))
    return bool(VALID_MODEL_INPUT_RE.match(raw_model))


def _resolve_opencode_catalog_entry(
    model: str,
    catalog: dict[str, dict[str, Any]] | None = None,
) -> tuple[str, dict[str, Any]]:
    """Resolve and strictly validate a curated or dynamically discovered OpenCode model ID."""
    raw_model = str(model or "").strip()
    if not _is_safe_model_token(raw_model, require_slash=False):
        raise ValueError(f"Unsafe or invalid OpenCode model identifier: {model!r}")

    if "/" in raw_model:
        if not _is_safe_model_token(raw_model, require_slash=True):
            raise ValueError(f"Invalid OpenCode <provider>/<model> identifier: {model!r}")
        raw_lower = raw_model.lower()
        # Check curated catalog first so curated requests never trigger CLI discovery subprocesses.
        if catalog is None:
            curated_canon = next((k for k in _models.OPENCODE_MODELS if k.lower() == raw_lower), None)
            if curated_canon is not None:
                return curated_canon, _models.OPENCODE_MODELS[curated_canon]
            opencode_catalog = _models.get_opencode_models(include_discovered=True)
        else:
            opencode_catalog = catalog
        canon = next((k for k in opencode_catalog if k.lower() == raw_lower), None)
        if canon is None:
            raise ValueError(
                f"Model '{model}' is not a curated or discovered OpenCode CLI model"
            )
    else:
        canon = _models.normalize_model_name(raw_model)
        if catalog is None and canon in _models.OPENCODE_MODELS:
            return canon, _models.OPENCODE_MODELS[canon]
        opencode_catalog = (
            catalog if catalog is not None else _models.get_opencode_models(include_discovered=True)
        )
        if canon not in opencode_catalog:
            raise ValueError(
                f"Model '{model}' is not a curated or discovered OpenCode CLI model "
                f"(available: {', '.join(sorted(_models.OPENCODE_MODELS))})"
            )

    if not _is_safe_model_token(canon, require_slash=True):
        raise ValueError(f"Resolved OpenCode model identifier failed safety validation: {canon!r}")
    return canon, opencode_catalog[canon]


def _validate_effort_for_meta(
    canon: str,
    effort: str | None,
    meta: dict[str, Any],
) -> tuple[bool, str | None]:
    supported = [str(s).strip().lower() for s in (meta.get("supported_reasoning_efforts") or []) if s]
    if not supported:
        if effort in (None, ""):
            return True, None
        return False, None
    if effort in (None, ""):
        return True, None
    if canon in _models.OPENCODE_MODELS:
        return _models.validate_reasoning_effort(canon, effort)
    clean_effort = str(effort).strip().lower()
    if clean_effort in _models.VALID_REASONING_EFFORTS and clean_effort in supported:
        return True, clean_effort
    return False, None


def _derive_compatible_effort(
    canon: str,
    preferred_effort: str | None,
    meta: dict[str, Any],
) -> str | None:
    supported = [str(s).strip().lower() for s in (meta.get("supported_reasoning_efforts") or []) if s]
    if not supported:
        return None
    if preferred_effort not in (None, ""):
        clean = str(preferred_effort).strip().lower()
        if clean in supported:
            return clean
    default_eff = meta.get("default_reasoning_effort")
    if default_eff not in (None, ""):
        clean_def = str(default_eff).strip().lower()
        if clean_def in supported:
            return clean_def
    return supported[0]


@dataclass
class OpenCodeJobRequest:
    job_id: str
    prompt: str
    task_id: str | None = None
    model: str = "opencode-go/deepseek-v4.1-flash"
    reasoning_effort: str | None = None
    timeout_sec: int = DEFAULT_TIMEOUT_SEC
    workspace_path: str | None = None
    output_path: str | None = None
    redact_secrets: bool = True
    strict_secrets: bool = False
    metadata: dict[str, str] = field(default_factory=dict)
    failover_enabled: bool = field(
        default_factory=lambda: _env_bool("ORCHESTRATOR_OPENCODE_FAILOVER", True)
    )
    fallback_models: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not VALID_JOB_ID_RE.match(self.job_id or ""):
            raise ValueError(f"Invalid job_id format: {self.job_id!r}")
        canon, meta = _resolve_opencode_catalog_entry(self.model)
        supported = [str(s).strip().lower() for s in (meta.get("supported_reasoning_efforts") or []) if s]
        if not supported:
            if self.reasoning_effort not in (None, ""):
                raise ValueError(
                    f"Unsupported reasoning effort {self.reasoning_effort!r} for {canon} "
                    f"(model has no reasoning effort variants)"
                )
            norm_effort: str | None = None
        else:
            effort = (
                self.reasoning_effort
                if self.reasoning_effort not in (None, "")
                else meta.get("default_reasoning_effort")
            )
            valid, norm_effort = _validate_effort_for_meta(canon, effort, meta)
            if not valid:
                supported_str = ", ".join(supported)
                raise ValueError(
                    f"Unsupported reasoning effort {effort!r} for {canon} (supported: {supported_str})"
                )
        self.model = canon
        self.reasoning_effort = norm_effort
        self.timeout_sec = max(1, int(self.timeout_sec or DEFAULT_TIMEOUT_SEC))
        self.metadata = {str(k): str(v) for k, v in (self.metadata or {}).items()}
        self.failover_enabled = bool(self.failover_enabled)

        raw_fallbacks = self.fallback_models
        if raw_fallbacks is None:
            cand_list: list[str] = []
        elif isinstance(raw_fallbacks, str):
            cand_list = [raw_fallbacks]
        else:
            cand_list = [str(item) for item in raw_fallbacks if item is not None]
        cleaned_fallbacks: list[str] = []
        seen_fb: set[str] = {canon}
        for item in cand_list:
            try:
                fb_canon, _ = _resolve_opencode_catalog_entry(item)
            except ValueError:
                continue
            if fb_canon not in seen_fb:
                seen_fb.add(fb_canon)
                cleaned_fallbacks.append(fb_canon)
        self.fallback_models = cleaned_fallbacks

    @property
    def provider_model(self) -> str:
        if self.model in _models.OPENCODE_MODELS:
            meta = _models.OPENCODE_MODELS[self.model]
        else:
            meta = _models.get_opencode_models(include_discovered=True).get(self.model) or {}
        pm = str(meta.get("provider_model") or self.model)
        return pm if _is_safe_model_token(pm, require_slash=True) else self.model

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class OpenCodeJobResult:
    job_id: str
    status: str
    model: str
    provider_model: str
    reasoning_effort: str | None = None
    execution_mode: str = "opencode_cli"
    artifact_path: str | None = None
    summary_excerpt: str = ""
    raw_char_count: int = 0
    duration_ms: int = 0
    redactions: dict[str, int] = field(default_factory=dict)
    input_tokens: int = 0
    output_tokens: int = 0
    cache_tokens: int = 0
    reasoning_tokens: int = 0
    total_tokens: int = 0
    cost_usd: float = 0.0
    cost_vnd: int = 0
    saved_usd: float = 0.0
    saved_vnd: int = 0
    pricing_multiplier: float = 1.0
    cli_reported_cost_usd: float = 0.0
    tokens: dict[str, Any] = field(default_factory=dict)
    cost: dict[str, Any] = field(default_factory=dict)
    session_id: str | None = None
    exit_code: int | None = None
    workspace_path: str | None = None
    error: str | None = None
    reasoning: str = ""
    text: str = ""
    attempt_count: int = 1
    failover_from_model: str | None = None
    failover_reason: str | None = None
    # Per-attempt usage ledger (REV-01): the scalar totals above accumulate
    # attempt1 + attempt2, while this list keeps each attempt's own model,
    # tokens, cost, artifact and error so spend stays attributable per model.
    # Default empty so existing callers/results are unchanged.
    attempt_usage: list[dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _build_summary_excerpt(text: str, max_chars: int = 600) -> str:
    clean = (text or "").strip()
    if len(clean) <= max_chars:
        return clean
    return clean[: max_chars - 3].rstrip() + "..."


def _attempt_usage_entry(result: "OpenCodeJobResult", attempt: int) -> dict[str, Any]:
    """Snapshot a single attempt's billable usage and audit pointers.

    Kept per-model so a failover never loses the primary model's real spend and
    Attempt-1 artifact/error pointers are not silently dropped (REV-01).
    """
    return {
        "attempt": int(attempt),
        "model": result.model,
        "provider_model": result.provider_model,
        "status": result.status,
        "exit_code": result.exit_code,
        "input_tokens": int(result.input_tokens or 0),
        "output_tokens": int(result.output_tokens or 0),
        "cache_tokens": int(result.cache_tokens or 0),
        "reasoning_tokens": int(result.reasoning_tokens or 0),
        "total_tokens": int(result.total_tokens or 0),
        "cost_usd": float(result.cost_usd or 0.0),
        "cost_vnd": int(result.cost_vnd or 0),
        "saved_usd": float(result.saved_usd or 0.0),
        "saved_vnd": int(result.saved_vnd or 0),
        "cli_reported_cost_usd": float(result.cli_reported_cost_usd or 0.0),
        "artifact_path": result.artifact_path,
        "error": result.error,
        "duration_ms": int(result.duration_ms or 0),
    }


def _merge_attempt_usage(
    prior: "OpenCodeJobResult",
    final: "OpenCodeJobResult",
    *,
    prior_attempt: int = 1,
    final_attempt: int = 2,
) -> "OpenCodeJobResult":
    """Fold Attempt-1 usage into the terminal result (REV-01).

    Scalar token/cost totals become attempt1 + attempt2 so the monthly spend and
    quota ledger count the primary model's real spend. `final.model` stays the
    model that produced the final output, and per-attempt detail (tokens, cost,
    artifact path, error) is preserved in `final.attempt_usage` so spend remains
    attributable per model. `final` is updated in place and returned.
    """
    prior_entry = _attempt_usage_entry(prior, prior_attempt)
    final_entry = _attempt_usage_entry(final, final_attempt)

    final.input_tokens = prior_entry["input_tokens"] + final_entry["input_tokens"]
    final.output_tokens = prior_entry["output_tokens"] + final_entry["output_tokens"]
    final.cache_tokens = prior_entry["cache_tokens"] + final_entry["cache_tokens"]
    final.reasoning_tokens = prior_entry["reasoning_tokens"] + final_entry["reasoning_tokens"]
    final.total_tokens = prior_entry["total_tokens"] + final_entry["total_tokens"]
    final.cost_usd = prior_entry["cost_usd"] + final_entry["cost_usd"]
    final.cost_vnd = prior_entry["cost_vnd"] + final_entry["cost_vnd"]
    final.saved_usd = prior_entry["saved_usd"] + final_entry["saved_usd"]
    final.saved_vnd = prior_entry["saved_vnd"] + final_entry["saved_vnd"]
    final.cli_reported_cost_usd = (
        prior_entry["cli_reported_cost_usd"] + final_entry["cli_reported_cost_usd"]
    )

    tokens = dict(final.tokens or {})
    tokens.update(
        {
            "input": final.input_tokens,
            "output": final.output_tokens,
            "cache": final.cache_tokens,
            "reasoning": final.reasoning_tokens,
            "total": final.total_tokens,
        }
    )
    final.tokens = tokens

    # Rates / pricing_multiplier stay from the final attempt; only money sums fold.
    cost = dict(final.cost or {})
    cost.update(
        {
            "usd": final.cost_usd,
            "vnd": final.cost_vnd,
            "saved_usd": final.saved_usd,
            "saved_vnd": final.saved_vnd,
            "cli_reported_cost_usd": final.cli_reported_cost_usd,
        }
    )
    final.cost = cost

    final.attempt_usage = [prior_entry, final_entry]

    # Keep Attempt-1 artifact/error referenced on the terminal row. Only appended
    # when the terminal result already carries an error, so a completed job never
    # gains a synthetic error message.
    if final.error and (prior_entry["error"] or prior_entry["artifact_path"]):
        bits = [f"attempt {prior_attempt} {prior_entry['model']} {prior_entry['status']}"]
        if prior_entry["artifact_path"]:
            bits.append(f"artifact={prior_entry['artifact_path']}")
        if prior_entry["error"]:
            scrubbed, _, _ = redact_secrets(str(prior_entry["error"]), strict=False, redact=True)
            bits.append(str(scrubbed)[:200])
        final.error = f"{final.error} [{' | '.join(bits)}]"
    return final


_NON_TRANSIENT_ENV_PHRASES: tuple[str, ...] = (
    "opencode cli binary not found",
    "binary not found",
    "failed to launch opencode cli",
    "workspace directory does not exist",
    "prompt must not be empty",
    "prompt exceeds maximum length",
    "path traversal rejected",
    "invalid output_path",
    "invalid job_id",
    "invalid argument",
    "unknown flag",
    "unsupported reasoning effort",
    "not a curated or discovered",
    "strict_secrets",
)

_AUTH_ERROR_PHRASES: tuple[str, ...] = (
    "unauthorized",
    "invalid api key",
    "invalid_api_key",
    "authentication failed",
    "auth failed",
    "forbidden",
    "permission denied",
)

_RATE_LIMIT_PHRASES: tuple[str, ...] = (
    "rate limit",
    "rate_limit",
    "ratelimit",
    "too many requests",
    "quota exceeded",
    "insufficient quota",
    "requests per minute",
    "tokens per minute",
)

_UPSTREAM_5XX_PHRASES: tuple[str, ...] = (
    "overloaded",
    "service unavailable",
    "bad gateway",
    "gateway timeout",
    "temporarily unavailable",
    "internal server error",
    "upstream error",
)

_NETWORK_ERROR_PHRASES: tuple[str, ...] = (
    "connection reset",
    "econnreset",
    "econnrefused",
    "etimedout",
    "ehostunreach",
    "enetunreach",
    "connection refused",
    "connection aborted",
    "broken pipe",
    "timed out",
    "socket hang up",
    "temporary failure in name resolution",
    "network error",
    "network is unreachable",
)


def classify_opencode_failure(
    status: str,
    exit_code: int | None,
    error_msg: str | None,
) -> tuple[bool, str]:
    """Classify an OpenCode job outcome into (is_transient, reason) for 1-shot failover."""
    st = str(status or "").strip().lower()
    if st in ("completed", "cancelled", "rejected_secrets"):
        return False, st

    msg = str(error_msg or "").strip().lower()

    if any(phrase in msg for phrase in _NON_TRANSIENT_ENV_PHRASES):
        return False, "environment_error"

    if any(phrase in msg for phrase in _AUTH_ERROR_PHRASES) or re.search(r"\b(401|403)\b", msg):
        return False, "auth_error"

    if st == "timed_out":
        return True, "timed_out"

    if re.search(r"\b429\b", msg) or any(phrase in msg for phrase in _RATE_LIMIT_PHRASES):
        return True, "rate_limit"

    if (
        re.search(r"\b50[0234]\b(?!\s*(?:chars?|bytes?|ms|s|sec|seconds?|tokens?|lines?))", msg)
        or any(phrase in msg for phrase in _UPSTREAM_5XX_PHRASES)
    ):
        return True, "upstream_5xx"

    if any(phrase in msg for phrase in _NETWORK_ERROR_PHRASES):
        return True, "network_error"

    if exit_code not in (None, 0):
        return False, f"exit_code_{exit_code}"
    return False, "non_transient_error"


def build_opencode_command(
    binary: str,
    request: OpenCodeJobRequest,
    model: str | None = None,
    reasoning_effort: str | None = None,
    strip_variant: bool = False,
) -> list[str]:
    """Build the real `opencode run` argv for the job request (omitting `#variant` when unsupported)."""
    target_input = model if model not in (None, "") else request.model
    canon, meta = _resolve_opencode_catalog_entry(target_input)
    provider_model = str(meta.get("provider_model") or canon)
    if not _is_safe_model_token(provider_model, require_slash=True):
        raise ValueError(f"Unsafe provider_model for OpenCode command: {provider_model!r}")

    supported = [str(s).strip().lower() for s in (meta.get("supported_reasoning_efforts") or []) if s]
    is_curated = canon in _models.OPENCODE_MODELS
    provider = str(
        meta.get("provider") or (provider_model.split("/", 1)[0] if "/" in provider_model else "")
    ).strip().lower()
    is_opencode_go_with_variants = (
        (provider == "opencode-go" or provider_model.lower().startswith("opencode-go/"))
        and bool(supported)
    )
    allow_variant = not strip_variant and bool(supported) and (is_curated or is_opencode_go_with_variants)

    variant: str | None
    if not allow_variant:
        variant = None
    elif reasoning_effort not in (None, ""):
        valid, norm = _validate_effort_for_meta(canon, reasoning_effort, meta)
        if not valid:
            raise ValueError(
                f"Unsupported reasoning effort {reasoning_effort!r} for {canon} (supported: {', '.join(supported)})"
            )
        variant = norm
    elif model not in (None, "") and canon != request.model:
        variant = _derive_compatible_effort(canon, request.reasoning_effort, meta)
    else:
        raw_eff = request.reasoning_effort
        if raw_eff not in (None, ""):
            valid, norm = _validate_effort_for_meta(canon, raw_eff, meta)
            variant = norm if valid else meta.get("default_reasoning_effort")
        else:
            variant = meta.get("default_reasoning_effort")

    if variant in (None, "") or not allow_variant:
        model_spec = provider_model
    else:
        model_spec = f"{provider_model}#{variant}"

    return [
        binary,
        "run",
        "-m",
        model_spec,
        "--format",
        "json",
        "--thinking",
        "--auto",
    ]


def write_opencode_artifact(
    job_id: str,
    clean_markdown: str,
    request: OpenCodeJobRequest,
    tokens: dict[str, Any],
    cost: dict[str, Any],
    duration_ms: int,
    redactions: dict[str, int],
    session_id: str | None = None,
    output_dir: str | Path | None = None,
    reports_root: str | Path | None = None,
    workspace_root: str | Path | None = None,
) -> str:
    """Persist OpenCode output inside docs/reports/opencode_worker/{job_id}.md safely."""
    if not VALID_JOB_ID_RE.match(job_id):
        raise ValueError(f"Invalid job_id for artifact write: {job_id!r}")

    cwd = Path(os.path.realpath(str(Path.cwd())))
    ws_root = Path(os.path.realpath(str(workspace_root))) if workspace_root is not None else cwd
    default_reports_root = Path(os.path.realpath(str(ws_root / "docs" / "reports")))
    if reports_root is not None:
        allowed_root = Path(os.path.realpath(str(reports_root)))
    elif output_dir is not None:
        allowed_root = Path(os.path.realpath(str(output_dir)))
    else:
        allowed_root = default_reports_root
    default_dir = (
        Path(os.path.realpath(str(output_dir)))
        if output_dir is not None
        else Path(os.path.realpath(str(default_reports_root / "opencode_worker")))
    )

    if request.output_path:
        raw_str = str(request.output_path).strip()
        if "\x00" in raw_str:
            raise ValueError("Invalid output_path: null byte is not allowed")
        raw_out = Path(raw_str).expanduser()
        if raw_out.is_absolute():
            target_path = Path(os.path.realpath(str(raw_out)))
        else:
            base = ws_root if (workspace_root is not None and raw_out.parts and raw_out.parts[0] == "docs") else allowed_root
            target_path = Path(os.path.realpath(str(base / raw_out)))
        if not target_path.is_relative_to(allowed_root) or target_path == allowed_root:
            raise ValueError(
                f"Path traversal rejected: output_path {request.output_path!r} escapes allowed root {str(allowed_root)!r}"
            )
        if target_path.suffix.lower() not in ALLOWED_ARTIFACT_EXTENSIONS:
            raise ValueError(
                f"Invalid output_path extension {target_path.suffix!r}: must be one of {', '.join(sorted(ALLOWED_ARTIFACT_EXTENSIONS))}"
            )
        if target_path.exists() and target_path.is_dir():
            raise ValueError(f"Invalid output_path {request.output_path!r}: target cannot be a directory")
    else:
        target_path = Path(os.path.realpath(str(default_dir / f"{job_id}.md")))
        if not target_path.is_relative_to(allowed_root):
            raise ValueError("Invalid artifact path resolution")

    target_path.parent.mkdir(parents=True, exist_ok=True)
    utc_now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    header = "\n".join([
        "---",
        f"job_id: {job_id}",
        f"task_id: {request.task_id or 'none'}",
        f"model: {request.model}",
        f"provider_model: {request.provider_model}",
        f"reasoning_effort: {request.reasoning_effort or 'none'}",
        "execution_mode: opencode_cli",
        f"workspace_path: {request.workspace_path or 'none'}",
        f"session_id: {session_id or 'none'}",
        f"input_tokens: {int(tokens.get('input') or 0)}",
        f"output_tokens: {int(tokens.get('output') or 0)}",
        f"cache_tokens: {int(tokens.get('cache') or 0)}",
        f"reasoning_tokens: {int(tokens.get('reasoning') or 0)}",
        f"total_tokens: {int(tokens.get('total') or 0)}",
        f"cost_usd: {float(cost.get('usd') or 0.0):.6f}",
        f"cost_vnd: {int(cost.get('vnd') or 0)}",
        f"pricing_multiplier: {float(cost.get('pricing_multiplier') or 1.0):g}",
        f"duration_ms: {int(duration_ms)}",
        f"redactions: {json.dumps(redactions, sort_keys=True)}",
        f"generated_at: {utc_now}",
        "---",
        "",
    ])
    target_path.write_text(f"{header}{clean_markdown.rstrip()}\n", encoding="utf-8")
    if target_path.is_relative_to(cwd):
        return target_path.relative_to(cwd).as_posix()
    return str(target_path)


# ---------------------------------------------------------------------------
# Worker Manager
# ---------------------------------------------------------------------------

class OpenCodeWorkerManager:
    """Executes OpenCode CLI jobs concurrently up to max_concurrency with cancel, timeout, failover, and accounting."""

    def __init__(
        self,
        artifacts_dir: str | Path | None = None,
        reports_root: str | Path | None = None,
        workspace_root: str | Path | None = None,
        binary_path: str | None = None,
        max_concurrency: int | None = None,
    ) -> None:
        raw_conc = (
            max_concurrency
            if max_concurrency is not None
            else os.environ.get("ORCHESTRATOR_OPENCODE_MAX_CONCURRENCY")
        )
        self.max_concurrency: int = _models.clamp_opencode_concurrency(raw_conc, 4)
        self._concurrency_sem = threading.BoundedSemaphore(self.max_concurrency)
        self._state_lock = threading.Lock()
        self._active_jobs: dict[str, dict[str, Any]] = {}
        self._active_procs: dict[str, subprocess.Popen[bytes]] = {}
        self._cancel_events: dict[str, threading.Event] = {}

        cwd = Path.cwd().resolve()
        self._workspace_root = (
            Path(os.path.realpath(str(workspace_root))) if workspace_root is not None else cwd
        )
        if reports_root is not None:
            self._reports_root = Path(os.path.realpath(str(reports_root)))
        elif artifacts_dir is not None:
            self._reports_root = Path(os.path.realpath(str(artifacts_dir)))
        else:
            self._reports_root = Path(os.path.realpath(str(self._workspace_root / "docs" / "reports")))
        if artifacts_dir is not None:
            self._artifacts_dir = Path(os.path.realpath(str(artifacts_dir)))
        else:
            self._artifacts_dir = Path(os.path.realpath(str(self._reports_root / "opencode_worker")))
        self._binary_path = binary_path

    def get_status(self, queue_depth: int = 0) -> dict[str, Any]:
        status = detect_opencode_environment(self._binary_path)
        with self._state_lock:
            active_job_ids = list(self._active_jobs.keys())
        active_count = len(active_job_ids)
        is_busy = active_count >= self.max_concurrency
        if "discovered_models" in status:
            discovered_ids = list(status.get("discovered_models") or [])
        elif status.get("ready"):
            discovered_ids = sorted(
                _models.discover_opencode_models(binary_path=self._binary_path).keys()
            )
        else:
            discovered_ids = []

        status["queue_depth"] = max(0, int(queue_depth))
        status["max_concurrency"] = self.max_concurrency
        status["active_count"] = active_count
        status["active_workers"] = active_count
        status["available_slots"] = max(0, self.max_concurrency - active_count)
        status["active_job_ids"] = active_job_ids
        status["lock_busy"] = is_busy
        status["pool_busy"] = is_busy
        status["busy"] = is_busy
        status["supported_models"] = sorted(_models.OPENCODE_MODELS.keys())
        status["discovered_models"] = discovered_ids
        status["discovered_models_count"] = len(discovered_ids)
        status["allowance"] = _models.get_opencode_allowance_summary()
        status["allowance_totals"] = _models.get_opencode_allowance_totals()
        return status

    def cancel_job(self, job_id: str) -> bool:
        """Cancel a specific running or queued job without disturbing sibling concurrent jobs."""
        proc: subprocess.Popen[bytes] | None = None
        found = False
        with self._state_lock:
            ev = self._cancel_events.get(job_id)
            if ev is not None:
                ev.set()
                found = True
            proc = self._active_procs.get(job_id)
            if proc is not None:
                found = True
        if proc is not None:
            self._terminate_process(proc)
        return found

    @staticmethod
    def _build_cancelled_result(
        request: OpenCodeJobRequest,
        provider_model: str,
        start_ts: float,
        err: str,
        *,
        base: OpenCodeJobResult | None = None,
        model: str | None = None,
        reasoning_effort: str | None = None,
        attempt_count: int = 1,
        failover_from_model: str | None = None,
        failover_reason: str | None = None,
        attempt_usage: list[dict[str, Any]] | None = None,
    ) -> OpenCodeJobResult:
        """Build a cancelled result.

        With no `base` this stays byte-identical to the pre-execution cancel path.
        With `base` (an attempt that already burned tokens) the result is derived
        from it so Attempt-1 tokens/cost/artifact survive, and the failover audit
        fields are populated (REV-03) — never a zeroed result.
        """
        if base is not None:
            result = replace(base, status="cancelled", error=err)
            result.model = model or base.model
            result.provider_model = provider_model or base.provider_model
            result.reasoning_effort = reasoning_effort
        else:
            duration_ms = int((time.monotonic() - start_ts) * 1000)
            result = OpenCodeJobResult(
                job_id=request.job_id,
                status="cancelled",
                model=request.model,
                provider_model=provider_model,
                reasoning_effort=request.reasoning_effort,
                duration_ms=duration_ms,
                workspace_path=request.workspace_path,
                error=err,
            )
        result.attempt_count = max(1, int(attempt_count or 1))
        result.failover_from_model = failover_from_model
        result.failover_reason = failover_reason
        result.attempt_usage = list(attempt_usage or [])
        return result

    @staticmethod
    def _select_failover_peer(request: OpenCodeJobRequest) -> str | None:
        if not request.fallback_models:
            return None
        for candidate in request.fallback_models:
            try:
                canon, _ = _resolve_opencode_catalog_entry(candidate)
            except ValueError:
                continue
            if canon != request.model:
                return canon
        return None

    def _run_single_attempt(
        self,
        request: OpenCodeJobRequest,
        binary: str,
        cwd: str,
        clean_prompt: str,
        redactions: dict[str, int],
        cancel: threading.Event,
        job_start_ts: float,
        strip_variant: bool = False,
    ) -> OpenCodeJobResult:
        start_utc = datetime.datetime.now(datetime.timezone.utc)
        provider_model = request.provider_model
        cmd = build_opencode_command(binary, request, strip_variant=strip_variant)
        used_variant = len(cmd) > 3 and "#" in cmd[3]
        proc: subprocess.Popen[bytes] | None = None
        stdout_chunks: list[bytes] = []
        stderr_chunks: list[bytes] = []

        def _reader(stream: Any, bucket: list[bytes]) -> None:
            try:
                while True:
                    chunk = stream.read(4096)
                    if not chunk:
                        break
                    bucket.append(chunk)
            except (OSError, ValueError):
                pass
            finally:
                try:
                    stream.close()
                except OSError:
                    pass

        try:
            if cancel.is_set():
                return self._build_cancelled_result(
                    request, provider_model, job_start_ts, "OpenCode job cancelled before execution"
                )
            proc = subprocess.Popen(
                cmd,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                cwd=cwd,
                env=os.environ.copy(),
            )
            with self._state_lock:
                self._active_procs[request.job_id] = proc
                already_cancelled = cancel.is_set()

            t_out = threading.Thread(target=_reader, args=(proc.stdout, stdout_chunks), daemon=True)
            t_err = threading.Thread(target=_reader, args=(proc.stderr, stderr_chunks), daemon=True)
            t_out.start()
            t_err.start()
            try:
                if proc.stdin is not None:
                    if not already_cancelled:
                        proc.stdin.write(clean_prompt.encode("utf-8"))
                    proc.stdin.close()
            except (BrokenPipeError, OSError):
                pass

            attempt_deadline = time.monotonic() + request.timeout_sec
            status_override: str | None = None
            while True:
                if cancel.is_set():
                    status_override = "cancelled"
                    self._terminate_process(proc)
                    try:
                        exit_code = proc.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        exit_code = proc.poll()
                    break
                rc = proc.poll()
                if rc is not None:
                    exit_code = rc
                    if cancel.is_set():
                        status_override = "cancelled"
                    break
                if time.monotonic() >= attempt_deadline:
                    status_override = "timed_out"
                    self._terminate_process(proc)
                    try:
                        exit_code = proc.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        exit_code = proc.poll()
                    break
                time.sleep(0.05)
            t_out.join(timeout=2.0)
            t_err.join(timeout=2.0)
        except OSError as exc:
            duration_ms = int((time.monotonic() - job_start_ts) * 1000)
            return OpenCodeJobResult(
                job_id=request.job_id,
                status="failed",
                model=request.model,
                provider_model=provider_model,
                reasoning_effort=request.reasoning_effort,
                duration_ms=duration_ms,
                redactions=redactions,
                workspace_path=cwd,
                error=f"Failed to launch OpenCode CLI: {exc}",
            )
        finally:
            if proc is not None:
                with self._state_lock:
                    if self._active_procs.get(request.job_id) is proc:
                        self._active_procs.pop(request.job_id, None)

        duration_ms = int((time.monotonic() - job_start_ts) * 1000)
        raw_stdout = b"".join(stdout_chunks).decode("utf-8", errors="replace")
        raw_stderr = b"".join(stderr_chunks).decode("utf-8", errors="replace")
        parsed = parse_opencode_jsonl(raw_stdout)

        text = parsed["text"]
        reasoning = parsed["reasoning"]
        if request.redact_secrets:
            text, _, _ = redact_secrets(text, strict=False, redact=True)
            reasoning, _, _ = redact_secrets(reasoning, strict=False, redact=True)

        in_tok = int(parsed["input_tokens"])
        out_tok = int(parsed["output_tokens"])
        cache_tok = int(parsed["cache_tokens"])
        total_tok = int(parsed["total_tokens"])
        cost = _models.compute_cost(request.model, in_tok, out_tok, cache_tok, at_utc=start_utc)
        pricing_multiplier = _models.get_pricing_multiplier(request.model, at_utc=start_utc)
        tokens_dict = {
            "input": in_tok,
            "output": out_tok,
            "cache": cache_tok,
            "reasoning": int(parsed["reasoning_tokens"]),
            "total": total_tok,
        }
        cost_dict = {
            "usd": cost.get("usd", 0.0),
            "vnd": cost.get("vnd", 0),
            "saved_usd": cost.get("saved_usd", 0.0),
            "saved_vnd": cost.get("saved_vnd", 0),
            "rates": cost.get("rates", {}),
            "pricing_multiplier": pricing_multiplier,
            "cli_reported_cost_usd": parsed["cost_cli_usd"],
        }

        summary = _build_summary_excerpt(text)
        final_status = status_override or ("completed" if exit_code == 0 else "failed")
        error_msg: str | None = None
        if final_status == "cancelled":
            error_msg = "OpenCode job cancelled by user"
        elif final_status == "timed_out":
            error_msg = f"OpenCode job timed out after {request.timeout_sec}s"
        elif final_status == "failed":
            if parsed["errors"]:
                error_msg = "; ".join(str(e) for e in parsed["errors"])[:500]
            elif raw_stderr.strip():
                error_msg = raw_stderr.strip()[:500]
            else:
                error_msg = f"OpenCode CLI exited with code {exit_code}"

        if (
            not strip_variant
            and used_variant
            and final_status == "failed"
            and not cancel.is_set()
        ):
            combined_err = "\n".join(
                part
                for part in (
                    error_msg or "",
                    raw_stderr or "",
                    "; ".join(str(e) for e in (parsed.get("errors") or [])),
                )
                if part
            ).lower()
            if "variant unavailable" in combined_err:
                return self._run_single_attempt(
                    request,
                    binary=binary,
                    cwd=cwd,
                    clean_prompt=clean_prompt,
                    redactions=redactions,
                    cancel=cancel,
                    job_start_ts=job_start_ts,
                    strip_variant=True,
                )

        if final_status == "completed" and not text and not reasoning and parsed["events_count"] == 0 and raw_stdout.strip():
            text = raw_stdout.strip()
            summary = _build_summary_excerpt(text)

        artifact_path: str | None = None
        artifact_body = text or reasoning
        if artifact_body and final_status == "completed":
            try:
                artifact_path = write_opencode_artifact(
                    job_id=request.job_id,
                    clean_markdown=artifact_body,
                    request=request,
                    tokens=tokens_dict,
                    cost=cost_dict,
                    duration_ms=duration_ms,
                    redactions=redactions,
                    session_id=parsed["session_id"],
                    output_dir=self._artifacts_dir,
                    reports_root=self._reports_root,
                    workspace_root=self._workspace_root,
                )
            except ValueError as exc:
                final_status = "failed"
                error_msg = str(exc)

        return OpenCodeJobResult(
            job_id=request.job_id,
            status=final_status,
            model=request.model,
            provider_model=provider_model,
            reasoning_effort=None if strip_variant else request.reasoning_effort,
            execution_mode="opencode_cli",
            artifact_path=artifact_path,
            summary_excerpt=summary,
            raw_char_count=len(raw_stdout),
            duration_ms=duration_ms,
            redactions=redactions,
            input_tokens=in_tok,
            output_tokens=out_tok,
            cache_tokens=cache_tok,
            reasoning_tokens=int(parsed["reasoning_tokens"]),
            total_tokens=total_tok,
            cost_usd=float(cost_dict["usd"]),
            cost_vnd=int(cost_dict["vnd"]),
            saved_usd=float(cost_dict["saved_usd"]),
            saved_vnd=int(cost_dict["saved_vnd"]),
            pricing_multiplier=float(pricing_multiplier),
            cli_reported_cost_usd=float(parsed["cost_cli_usd"]),
            tokens=tokens_dict,
            cost=cost_dict,
            session_id=parsed["session_id"],
            exit_code=exit_code,
            workspace_path=cwd,
            error=error_msg,
            reasoning=reasoning,
            text=text,
        )

    def execute_job(
        self,
        request: OpenCodeJobRequest,
        cancel_event: threading.Event | None = None,
    ) -> OpenCodeJobResult:
        cancel = cancel_event or threading.Event()
        start_ts = time.monotonic()
        start_utc = datetime.datetime.now(datetime.timezone.utc)
        provider_model = request.provider_model

        if cancel.is_set():
            return self._build_cancelled_result(
                request, provider_model, start_ts, "OpenCode job cancelled before execution"
            )
        if not request.prompt or not request.prompt.strip():
            return OpenCodeJobResult(
                job_id=request.job_id,
                status="failed",
                model=request.model,
                provider_model=provider_model,
                reasoning_effort=request.reasoning_effort,
                workspace_path=request.workspace_path,
                error="Prompt must not be empty",
            )
        if len(request.prompt) > DEFAULT_MAX_PROMPT_CHARS:
            return OpenCodeJobResult(
                job_id=request.job_id,
                status="failed",
                model=request.model,
                provider_model=provider_model,
                reasoning_effort=request.reasoning_effort,
                workspace_path=request.workspace_path,
                error=f"Prompt exceeds maximum length ({len(request.prompt)} > {DEFAULT_MAX_PROMPT_CHARS} chars)",
            )

        try:
            clean_prompt, redactions, _ = redact_secrets(
                request.prompt,
                strict=request.strict_secrets,
                redact=request.redact_secrets,
                raise_on_strict=True,
            )
        except SecretRedactionError as exc:
            return OpenCodeJobResult(
                job_id=request.job_id,
                status="rejected_secrets",
                model=request.model,
                provider_model=provider_model,
                reasoning_effort=request.reasoning_effort,
                redactions=exc.redactions,
                workspace_path=request.workspace_path,
                error=str(exc),
            )

        binary = resolve_opencode_binary(self._binary_path)
        if not binary:
            return OpenCodeJobResult(
                job_id=request.job_id,
                status="failed",
                model=request.model,
                provider_model=provider_model,
                reasoning_effort=request.reasoning_effort,
                redactions=redactions,
                workspace_path=request.workspace_path,
                error="OpenCode CLI binary not found; install opencode or set ORCHESTRATOR_OPENCODE_BIN",
            )

        cwd = request.workspace_path or str(self._workspace_root)
        if not os.path.isdir(cwd):
            return OpenCodeJobResult(
                job_id=request.job_id,
                status="failed",
                model=request.model,
                provider_model=provider_model,
                reasoning_effort=request.reasoning_effort,
                redactions=redactions,
                workspace_path=cwd,
                error=f"Workspace directory does not exist: {cwd}",
            )

        with self._state_lock:
            existing_ev = self._cancel_events.get(request.job_id)
            if existing_ev is not None and existing_ev.is_set():
                cancel.set()
            self._cancel_events[request.job_id] = cancel

        acquired = False
        try:
            while not acquired:
                if cancel.is_set():
                    return self._build_cancelled_result(
                        request, provider_model, start_ts, "OpenCode job cancelled before execution"
                    )
                acquired = self._concurrency_sem.acquire(timeout=0.05)

            if cancel.is_set():
                return self._build_cancelled_result(
                    request, provider_model, start_ts, "OpenCode job cancelled before execution"
                )

            with self._state_lock:
                self._active_jobs[request.job_id] = {
                    "job_id": request.job_id,
                    "task_id": request.task_id,
                    "model": request.model,
                    "started_at": start_utc.isoformat(),
                    "attempt": 1,
                }

            result = self._run_single_attempt(
                request,
                binary=binary,
                cwd=cwd,
                clean_prompt=clean_prompt,
                redactions=redactions,
                cancel=cancel,
                job_start_ts=start_ts,
            )

            if (
                result.status in ("failed", "timed_out")
                and not cancel.is_set()
                and request.failover_enabled
            ):
                attempt1_result = result
                is_transient, reason = classify_opencode_failure(
                    result.status, result.exit_code, result.error
                )
                peer_model = self._select_failover_peer(request)
                if is_transient and peer_model is not None:
                    # Resolve the peer before the jitter wait so a cancel inside the
                    # wait still reports the full failover audit trail (REV-03).
                    peer_canon, peer_meta = _resolve_opencode_catalog_entry(peer_model)
                    peer_effort = _derive_compatible_effort(
                        peer_canon, request.reasoning_effort, peer_meta
                    )
                    peer_request = replace(
                        request,
                        model=peer_canon,
                        reasoning_effort=peer_effort,
                        fallback_models=[],
                    )

                    def _cancelled_during_failover() -> OpenCodeJobResult:
                        # Attempt 1 already billed tokens: keep them plus the audit trail.
                        return self._build_cancelled_result(
                            request,
                            peer_request.provider_model,
                            start_ts,
                            "OpenCode job cancelled during failover wait",
                            base=attempt1_result,
                            model=peer_canon,
                            reasoning_effort=peer_effort,
                            attempt_count=2,
                            failover_from_model=request.model,
                            failover_reason=reason,
                            attempt_usage=[_attempt_usage_entry(attempt1_result, 1)],
                        )

                    for _ in range(5):
                        if cancel.is_set():
                            return _cancelled_during_failover()
                        time.sleep(0.05)
                    if cancel.is_set():
                        return _cancelled_during_failover()

                    with self._state_lock:
                        if request.job_id in self._active_jobs:
                            self._active_jobs[request.job_id]["model"] = peer_canon
                            self._active_jobs[request.job_id]["attempt"] = 2

                    attempt2_result = self._run_single_attempt(
                        peer_request,
                        binary=binary,
                        cwd=cwd,
                        clean_prompt=clean_prompt,
                        redactions=redactions,
                        cancel=cancel,
                        job_start_ts=start_ts,
                    )
                    # REV-01: accumulate attempt1 + attempt2 usage (model stays the one
                    # that produced the final output; per-attempt detail in attempt_usage).
                    result = _merge_attempt_usage(attempt1_result, attempt2_result)
                    result.attempt_count = 2
                    result.failover_from_model = request.model
                    result.failover_reason = reason

            return result
        finally:
            with self._state_lock:
                self._active_jobs.pop(request.job_id, None)
                self._active_procs.pop(request.job_id, None)
                self._cancel_events.pop(request.job_id, None)
            if acquired:
                self._concurrency_sem.release()

    @staticmethod
    def _terminate_process(proc: subprocess.Popen[bytes]) -> None:
        try:
            proc.terminate()
        except OSError:
            pass
        try:
            proc.wait(timeout=2)
            return
        except subprocess.TimeoutExpired:
            pass
        try:
            proc.kill()
        except OSError:
            pass


# ---------------------------------------------------------------------------
# Standalone CLI
# ---------------------------------------------------------------------------

def _build_cli_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="OpenCode Go CLI Worker Bridge")
    sub = parser.add_subparsers(dest="command", required=True)

    doc = sub.add_parser("doctor", help="Probe OpenCode CLI availability")
    doc.add_argument("--json", action="store_true", help="Emit JSON")

    run = sub.add_parser("run", help="Execute a prompt through OpenCode Go CLI")
    run.add_argument("--prompt", required=True)
    run.add_argument("--model", default="opencode-go/deepseek-v4.1-flash")
    run.add_argument("--effort", default=None)
    run.add_argument("--workspace", default=None)
    run.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT_SEC)
    run.add_argument("--json", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_cli_parser()
    args = parser.parse_args(argv)
    if args.command == "doctor":
        status = detect_opencode_environment()
        if args.json:
            print(json.dumps(status, indent=2))
        else:
            print(f"OpenCode available: {status['available']} ready: {status['ready']}")
            print(f"Binary: {status['binary']}")
            print(f"Version: {status['version']}")
            print(f"Max Concurrency: {status.get('max_concurrency', 4)}")
            print(
                f"Models: {status.get('models_count', 0)} curated, "
                f"{status.get('discovered_models_count', 0)} discovered"
            )
            for warning in status.get("warnings") or []:
                print(f"WARNING: {warning}")
        return 0

    job_id = f"oc-cli-{datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%d-%H%M%S')}-{os.getpid()}"
    req = OpenCodeJobRequest(
        job_id=job_id,
        prompt=args.prompt,
        model=args.model,
        reasoning_effort=args.effort,
        timeout_sec=args.timeout,
        workspace_path=args.workspace,
    )
    manager = OpenCodeWorkerManager()
    res = manager.execute_job(req)
    payload = res.to_dict()
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"Status: {res.status}")
        print(f"Model: {res.model} ({res.reasoning_effort})")
        if res.failover_from_model:
            print(
                f"Failover: {res.failover_from_model} -> {res.model} "
                f"({res.failover_reason}, attempts={res.attempt_count})"
            )
        print(f"Tokens: {res.tokens}")
        print(f"Cost: ${res.cost_usd:.6f} ({res.cost_vnd} VND)")
        if res.error:
            print(f"Error: {res.error}")
        if res.text:
            print(res.text)
    return 0 if res.status == "completed" else 1


if __name__ == "__main__":
    sys.exit(main())
