#!/usr/bin/env python3
"""
Comprehensive offline test suite for the OpenCode Go CLI Hybrid-Parallel channel.
Covers:
1. Curated 18-model OpenCode Go catalog, dynamic auto-discovery (TTL cache, collision safety),
   pricing, peak multipliers, aliases/effort parsing, no-variant mimo-v2.6-pro, plan allowance totals
2. Router eligibility guards, 4-tier task-profile model selection, 0.45 default share,
   4-pass quota & UTC 2x peak auto-rotation, allowance_exhausted spillover, parallel pool wave spread,
   Rule 1 security lock, and compute_model_analytics deduplication
3. opencode_worker helpers: JSONL parsing, command construction (empty-variant guard & shell rejection),
   secret redaction, artifact safety, 4-worker parallel pool concurrency & per-job cancel isolation,
   failure classification, and 1-shot transient failover
4. Live ephemeral server REST endpoints (/api/opencode/*, /api/router/*, /api/state, /api/models,
   /api/analytics/models, /api/audit/export), N-worker pool overlap, linked task sync + zero
   double-counting, monthly spend ledger, and secret policy
5. OrchestratorClient SDK and client.py CLI commands (4-mode preflight, offline probe,
   --task --agent --sync command templates, helium/hydrogen->inherit mapping, allowance totals text)
"""

from __future__ import annotations

import datetime
import io
import json
import os
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
ORCH_DIR = REPO_ROOT / "packages" / "orchestrator"

sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(ORCH_DIR))

import opencode_worker as ow
from client import OrchestratorClient, _map_api_model_to_invoke_subagent, format_preflight_text
from models import (
    DEFAULT_OPENCODE_MAX_CONCURRENCY,
    DEFAULT_OPENCODE_TARGET_SHARE,
    EXTERNAL_WORKERS,
    MODEL_REGISTRY,
    OPENCODE_MODELS,
    VALID_REASONING_EFFORTS,
    clear_opencode_discovery_cache,
    compute_cost,
    discover_opencode_models,
    extract_model_and_effort,
    get_all_models_catalog,
    get_model_allowance,
    get_opencode_allowance_summary,
    get_opencode_allowance_totals,
    get_opencode_models,
    get_pricing_multiplier,
    is_opencode_model,
    normalize_model_name,
    validate_reasoning_effort,
)
from router import (
    allocate_dag_models,
    compute_model_analytics,
    get_failover_candidates,
    is_task_opencode_eligible,
    recommend_model,
)
from server import GLOBAL_STORE, OrchestratorHandler, ThreadingHTTPServer

OFF_PEAK_UTC = datetime.datetime(2026, 12, 19, 12, 0, tzinfo=datetime.timezone.utc)  # Saturday 12:00 UTC
PEAK_UTC = datetime.datetime(2026, 12, 21, 7, 30, tzinfo=datetime.timezone.utc)       # Monday 07:30 UTC (2x DeepSeek)


def _sample_jsonl() -> str:
    events = [
        {"type": "step_start", "sessionID": "ses_test_001"},
        {"type": "reasoning", "part": {"text": "Plan the change"}},
        {"type": "text", "part": {"text": "Implemented and verified."}},
        {
            "type": "step_finish",
            "part": {
                "tokens": {
                    "input": 1000,
                    "output": 200,
                    "reasoning": 50,
                    "cache": {"read": 300, "write": 25},
                },
                "cost": 0.0012,
            },
        },
    ]
    return "\n".join(json.dumps(e) for e in events) + "\n"


def _usage_jsonl(input_tokens: int, output_tokens: int, cost_usd: float = 0.0) -> str:
    """Minimal JSONL stream with an exact step_finish usage payload (cache/reasoning = 0).

    Used by the failover/cancel accounting tests so attempt token counts are pinned to
    exact integers instead of the richer (and cached) `_sample_jsonl()` payload.
    """
    events = [
        {"type": "step_start", "sessionID": "ses_usage_001"},
        {"type": "text", "part": {"text": "Partial output."}},
        {
            "type": "step_finish",
            "part": {
                "tokens": {
                    "input": input_tokens,
                    "output": output_tokens,
                    "reasoning": 0,
                    "cache": {"read": 0, "write": 0},
                },
                "cost": cost_usd,
            },
        },
    ]
    return "\n".join(json.dumps(e) for e in events) + "\n"


class _FakePipe(io.BytesIO):
    """BytesIO that records its value before close() so tests can inspect stdin."""

    def __init__(self, initial: bytes = b"") -> None:
        super().__init__(initial)
        self.closed_value: bytes | None = None

    def close(self) -> None:
        if self.closed_value is None:
            try:
                self.closed_value = self.getvalue()
            except ValueError:
                self.closed_value = b""
        super().close()


class _FakeProc:
    instances: list["_FakeProc"] = []

    def __init__(
        self,
        cmd,
        stdin=None,
        stdout=None,
        stderr=None,
        cwd=None,
        env=None,
        stdout_bytes: bytes = b"",
        stderr_bytes: bytes = b"",
        rc: int = 0,
        **kwargs,
    ) -> None:
        self.cmd = list(cmd)
        self.stdin = _FakePipe()
        self.stdout = _FakePipe(stdout_bytes)
        self.stderr = _FakePipe(stderr_bytes)
        self.cwd = cwd
        self.env = env
        self._rc = rc
        self.terminated = False
        self.killed = False
        _FakeProc.instances.append(self)

    def poll(self):
        return self._rc

    def wait(self, timeout=None):
        return self._rc

    def terminate(self):
        self.terminated = True

    def kill(self):
        self.killed = True


class TestOpenCodeCatalogAndPricing(unittest.TestCase):
    """1. OpenCode Go catalog metadata, pricing, peak multipliers and effort validation."""

    def test_opencode_catalog_metadata(self):
        self.assertEqual(len(MODEL_REGISTRY), 3)
        self.assertEqual(len(OPENCODE_MODELS), 18)
        self.assertEqual(DEFAULT_OPENCODE_TARGET_SHARE, 0.45)
        self.assertEqual(DEFAULT_OPENCODE_MAX_CONCURRENCY, 4)
        catalog = get_all_models_catalog()
        self.assertEqual(len(catalog), 22)
        self.assertEqual(len(catalog), len(MODEL_REGISTRY) + len(OPENCODE_MODELS) + len(EXTERNAL_WORKERS))
        for key in OPENCODE_MODELS:
            self.assertIn(key, catalog)
            self.assertTrue(key.startswith("opencode-go/"))
            meta = OPENCODE_MODELS[key]
            self.assertEqual(meta["execution_mode"], "opencode_cli")
            self.assertEqual(meta["provider"], "opencode-go")
            self.assertEqual(meta["provider_model"], key)
            self.assertIn("go_allowance_usd", meta)
            self.assertIn("go_monthly_usage", meta)
            self.assertIn("supported_reasoning_efforts", meta)

        expected = {
            "opencode-go/glm-5.4": (200, {"in": 1.40, "out": 4.40, "cache": 0.26}, ["low", "high", "max"], "high"),
            "opencode-go/glm-5.3": (200, {"in": 1.40, "out": 4.40, "cache": 0.26}, ["low", "high", "max"], "high"),
            "opencode-go/kimi-k3.1-pro": (60, {"in": 2.00, "out": 10.00, "cache": 0.20}, ["low", "high", "max"], "max"),
            "opencode-go/qwen4-max": (100, {"in": 1.50, "out": 4.50, "cache": 0.075}, ["low", "high", "xhigh"], "high"),
            "opencode-go/qwen3.8-max": (60, {"in": 2.00, "out": 6.00, "cache": 0.25}, ["low", "medium", "xhigh"], "medium"),
            "opencode-go/grok-4.7": (60, {"in": 2.00, "out": 6.00, "cache": 0.50}, ["low", "medium", "high", "xhigh"], "high"),
            "opencode-go/deepseek-v4-pro": (15, {"in": 0.66, "out": 1.98, "cache": 0.022}, ["high", "max"], "high"),
            "opencode-go/minimax-m4": (60, {"in": 0.80, "out": 3.10, "cache": 0.05}, ["low", "medium", "high", "xhigh", "max"], "high"),
            "opencode-go/mimo-v2.6-pro": (60, {"in": 0.435, "out": 0.87, "cache": 0.003625}, [], None),
            "opencode-go/deepseek-v4.1-flash": (100, {"in": 0.15, "out": 0.60, "cache": 0.003}, ["low", "high", "max"], "high"),
            "opencode-go/deepseek-v4.1-flash-fast": (80, {"in": 0.30, "out": 1.20, "cache": 0.006}, ["low", "high", "max"], "high"),
            "opencode-go/gpt-5.6-luna": (100, {"in": 0.20, "out": 1.20, "cache": 0.02}, ["none", "low", "medium", "high", "xhigh", "max"], "high"),
            "opencode-go/minimax-m3.1-flash": (100, {"in": 0.15, "out": 0.60, "cache": 0.015}, ["low", "medium", "high", "xhigh", "max"], "high"),
            "opencode-go/qwen3.8-flash": (100, {"in": 0.15, "out": 0.47, "cache": 0.016}, ["low", "medium", "xhigh"], "medium"),
            "opencode-go/gpt-6-luna": (100, {"in": 0.10, "out": 0.50, "cache": 0.01}, ["none", "low", "medium", "high", "xhigh", "max"], "low"),
            "opencode-go/claude-haiku-5-5": (100, {"in": 0.10, "out": 0.50, "cache": 0.01}, ["low", "medium", "high", "xhigh", "max"], "low"),
            "opencode-go/glm-5.3-flash": (60, {"in": 0.15, "out": 0.50, "cache": 0.03}, ["low", "high", "max"], "low"),
            "opencode-go/hy4-flash": (100, {"in": 0.07, "out": 0.281, "cache": 0.003}, ["none", "high"], "high"),
        }
        self.assertEqual(set(expected), set(OPENCODE_MODELS))
        for model, (allowance, rates, efforts, default_effort) in expected.items():
            with self.subTest(model=model):
                meta = OPENCODE_MODELS[model]
                self.assertEqual(meta["go_allowance_usd"], allowance)
                self.assertEqual(meta["rates"], rates)
                self.assertEqual(meta["supported_reasoning_efforts"], efforts)
                self.assertEqual(meta["default_reasoning_effort"], default_effort)
                self.assertEqual(normalize_model_name(meta["aliases"][0]), model)

        allowance = get_opencode_allowance_summary()
        self.assertEqual(set(allowance), set(OPENCODE_MODELS))
        self.assertEqual(allowance["opencode-go/glm-5.4"]["go_allowance_usd"], 200)
        self.assertEqual(allowance["opencode-go/glm-5.3"]["go_allowance_usd"], 200)
        self.assertTrue(allowance["opencode-go/deepseek-v4-pro"]["has_peak_multiplier"])
        self.assertTrue(allowance["opencode-go/deepseek-v4.1-flash"]["has_peak_multiplier"])
        self.assertTrue(allowance["opencode-go/deepseek-v4.1-flash-fast"]["has_peak_multiplier"])
        self.assertFalse(allowance["opencode-go/glm-5.4"]["has_peak_multiplier"])

        totals_go = get_opencode_allowance_totals("go")
        totals_plus = get_opencode_allowance_totals("go-plus")
        totals_teams = get_opencode_allowance_totals("go-teams")
        self.assertEqual(totals_go["model_count"], 18)
        self.assertGreater(totals_go["total_monthly_usd"], 0.0)
        self.assertGreater(totals_plus["total_monthly_usd"], totals_go["total_monthly_usd"])
        self.assertGreater(totals_teams["total_monthly_usd"], totals_go["total_monthly_usd"])
        self.assertEqual(get_model_allowance("opencode-go/deepseek-v4-pro", plan="go"), 15.0)
        self.assertEqual(get_model_allowance("opencode-go/deepseek-v4-pro", plan="go-plus"), 60.0)
        self.assertEqual(get_model_allowance("opencode-go/deepseek-v4-pro", plan="go-teams"), 20.0)

    def test_compute_cost_peak_multipliers(self):
        off_peak = datetime.datetime(2026, 12, 19, 7, 30, tzinfo=datetime.timezone.utc)  # Saturday
        peak = datetime.datetime(2026, 12, 21, 7, 30, tzinfo=datetime.timezone.utc)      # Monday 06-10 UTC
        peak_early = datetime.datetime(2026, 12, 22, 1, 0, tzinfo=datetime.timezone.utc)  # Tuesday 01:00 UTC
        just_after_peak = datetime.datetime(2026, 12, 21, 10, 0, tzinfo=datetime.timezone.utc)
        just_before_peak = datetime.datetime(2026, 12, 21, 4, 0, tzinfo=datetime.timezone.utc)

        self.assertEqual(get_pricing_multiplier("opencode-go/deepseek-v4.1-flash", at_utc=off_peak), 1.0)
        self.assertEqual(get_pricing_multiplier("opencode-go/deepseek-v4.1-flash", at_utc=peak), 2.0)
        self.assertEqual(get_pricing_multiplier("opencode-go/deepseek-v4.1-flash", at_utc=peak_early), 2.0)
        self.assertEqual(get_pricing_multiplier("opencode-go/deepseek-v4.1-flash", at_utc=just_after_peak), 1.0)
        self.assertEqual(get_pricing_multiplier("opencode-go/deepseek-v4-pro", at_utc=just_before_peak), 1.0)
        self.assertEqual(get_pricing_multiplier("opencode-go/glm-5.3", at_utc=peak), 1.0)

        off_cost = compute_cost("opencode-go/deepseek-v4.1-flash", 1_000_000, 1_000_000, 0, at_utc=off_peak)
        self.assertEqual(off_cost["usd"], 0.75)
        self.assertNotIn("pricing_multiplier", off_cost)

        peak_cost = compute_cost("opencode-go/deepseek-v4.1-flash", 1_000_000, 1_000_000, 0, at_utc=peak)
        self.assertEqual(peak_cost["usd"], 1.5)
        self.assertEqual(peak_cost["pricing_multiplier"], 2)
        self.assertEqual(peak_cost["vnd"], round(1.5 * 25400))

        cached_cost = compute_cost("opencode-go/glm-5.3", 1_000_000, 1_000_000, 1_000_000, at_utc=peak)
        self.assertAlmostEqual(cached_cost["usd"], 6.06, places=2)  # 1.40 + 4.40 + 0.26
        self.assertGreater(cached_cost["saved_usd"], 0.0)

        pro_off = compute_cost("opencode-go/deepseek-v4-pro", 1_000_000, 0, 0, at_utc=off_peak)
        pro_peak = compute_cost("opencode-go/deepseek-v4-pro", 1_000_000, 0, 0, at_utc=peak)
        self.assertAlmostEqual(pro_off["usd"], 0.66, places=4)
        self.assertAlmostEqual(pro_peak["usd"], 1.32, places=4)

    def test_extract_suffix_and_effort_validation(self):
        self.assertEqual(extract_model_and_effort("opencode-go/kimi-k3.1-pro-max"), ("opencode-go/kimi-k3.1-pro", "max"))
        self.assertEqual(extract_model_and_effort("opencode-go/hy4-flash-none"), ("opencode-go/hy4-flash", "none"))
        self.assertEqual(extract_model_and_effort("opencode-go/glm-5.3-low", effort="max"), ("opencode-go/glm-5.3", "max"))
        self.assertEqual(extract_model_and_effort("glm-5.3"), ("opencode-go/glm-5.3", None))
        self.assertEqual(extract_model_and_effort("deepseek-v4.1-flash"), ("opencode-go/deepseek-v4.1-flash", None))

        self.assertIn("none", VALID_REASONING_EFFORTS)
        self.assertIn("max", VALID_REASONING_EFFORTS)
        self.assertIn("minimal", VALID_REASONING_EFFORTS)
        self.assertEqual(validate_reasoning_effort("opencode-go/hy4-flash", "none"), (True, "none"))
        self.assertEqual(validate_reasoning_effort("opencode-go/hy4-flash", "high"), (True, "high"))
        self.assertEqual(validate_reasoning_effort("opencode-go/hy4-flash", "low"), (False, None))
        self.assertEqual(validate_reasoning_effort("opencode-go/glm-5.3", "max"), (True, "max"))
        for bad in ("none", "medium", "xhigh"):
            self.assertEqual(validate_reasoning_effort("opencode-go/glm-5.3", bad), (False, None))
        self.assertEqual(validate_reasoning_effort("opencode-go/deepseek-v4-pro", "low"), (False, None))
        self.assertEqual(validate_reasoning_effort("opencode-go/deepseek-v4-pro", "high"), (True, "high"))
        self.assertEqual(validate_reasoning_effort("opencode-go/hy4-flash", None), (True, None))
        self.assertEqual(validate_reasoning_effort("opencode-go/hy4-flash", "ultra"), (False, None))
        self.assertEqual(validate_reasoning_effort("opencode-go/mimo-v2.6-pro", None), (True, None))
        self.assertEqual(validate_reasoning_effort("opencode-go/mimo-v2.6-pro", "high"), (False, None))

    def test_dynamic_discovery_ttl_cache_offline_fallback_and_collision_safety(self):
        clear_opencode_discovery_cache()
        try:
            with tempfile.TemporaryDirectory() as tmp:
                models_json = Path(tmp) / "models.json"
                models_json.write_text(
                    json.dumps({
                        "opencode-go": {
                            "models": {
                                "gemini-4-argon": {
                                    "name": "Gemini 4 Argon Custom",
                                    "cost": {"input": 1.60, "output": 5.00, "cache_read": 0.20},
                                    "limit": {"context": 256000, "output": 65536},
                                    "reasoning_options": [{"type": "effort", "values": ["low", "high"]}],
                                },
                            }
                        },
                        "ollama": {
                            "models": {
                                "qwen3-coder": {
                                    "name": "Local Qwen3 Coder",
                                    "limit": {"context": 65536, "output": 16384},
                                }
                            }
                        },
                    }),
                    encoding="utf-8",
                )
                stdout_text = "\n".join([
                    "# comment line",
                    "opencode-go/glm-5.4",
                    "\x1b[32mopencode-go/gemini-4-argon\x1b[0m",
                    "ollama/qwen3-coder",
                    "opencode-go/bad line with spaces",
                ])
                fake_proc = subprocess.CompletedProcess(
                    args=["/bin/sh", "models"], returncode=0, stdout=stdout_text, stderr=""
                )
                with mock.patch("models.subprocess.run", return_value=fake_proc) as run_mock, \
                     mock.patch("models._resolve_opencode_binary", return_value="/bin/sh"), \
                     mock.patch.dict(os.environ, {"ORCHESTRATOR_OPENCODE_DISCOVERY": "1", "ORCHESTRATOR_OPENCODE_DISCOVERY_TTL": "60"}):
                    first = discover_opencode_models(binary_path="/bin/sh", models_json_path=models_json)
                    second = discover_opencode_models(binary_path="/bin/sh", models_json_path=models_json)
                    self.assertEqual(run_mock.call_count, 1)  # TTL cache hit
                    third = discover_opencode_models(force_refresh=True, binary_path="/bin/sh", models_json_path=models_json)
                    self.assertEqual(run_mock.call_count, 2)

                self.assertNotIn("opencode-go/glm-5.4", first)  # curated omitted from discovered delta
                self.assertIn("opencode-go/gemini-4-argon", first)
                self.assertIn("ollama/qwen3-coder", first)
                self.assertEqual(set(first), set(second))
                self.assertEqual(set(first), set(third))
                self.assertEqual(first["opencode-go/gemini-4-argon"]["tier"], "opencode_frontier")
                self.assertEqual(first["opencode-go/gemini-4-argon"]["supported_reasoning_efforts"], ["low", "high"])
                self.assertEqual(first["ollama/qwen3-coder"]["rates"], {"in": 0.0, "out": 0.0, "cache": 0.0})
                self.assertEqual(first["ollama/qwen3-coder"]["supported_reasoning_efforts"], [])

                # Collision safety: bare 'gemini-4-argon' still aliases to AGY 'gemini-4-neon',
                # while 'opencode-go/gemini-4-argon' resolves to the discovered OpenCode model.
                with mock.patch("models.discover_opencode_models", return_value=first):
                    self.assertEqual(normalize_model_name("gemini-4-argon"), "gemini-4-neon")
                    self.assertEqual(normalize_model_name("opencode-go/gemini-4-argon"), "opencode-go/gemini-4-argon")
                    self.assertEqual(normalize_model_name("ollama/qwen3-coder"), "ollama/qwen3-coder")
                    self.assertFalse(is_opencode_model("gemini-4-argon"))
                    self.assertTrue(is_opencode_model("opencode-go/gemini-4-argon"))
                    self.assertTrue(is_opencode_model("ollama/qwen3-coder"))
                    merged_oc = get_opencode_models(include_discovered=True)
                    self.assertEqual(len(merged_oc), 20)
                    self.assertEqual(len(get_all_models_catalog(include_discovered=False)), 22)
                    self.assertEqual(len(get_all_models_catalog(include_discovered=True)), 24)

                # Offline / disabled / missing binary fallback
                clear_opencode_discovery_cache()
                with mock.patch.dict(os.environ, {"ORCHESTRATOR_OPENCODE_DISCOVERY": "0"}):
                    self.assertEqual(discover_opencode_models(binary_path="/bin/sh"), {})
                with mock.patch("models._resolve_opencode_binary", return_value=None):
                    self.assertEqual(discover_opencode_models(), {})
                with mock.patch("models._resolve_opencode_binary", return_value="/bin/sh"), \
                     mock.patch("models.subprocess.run", side_effect=OSError("offline")):
                    self.assertEqual(discover_opencode_models(force_refresh=True), {})
        finally:
            clear_opencode_discovery_cache()


class TestOpenCodeRouter(unittest.TestCase):
    """2. Router eligibility guards, model selection, spillover and DAG allocation."""

    def test_eligibility_guards(self):
        self.assertFalse(is_task_opencode_eligible(agent_type="builder", opencode_available=False))
        self.assertTrue(is_task_opencode_eligible(agent_type="builder", opencode_available=True))
        self.assertFalse(is_task_opencode_eligible(agent_type="builder", opencode_available=True, budget_mode="api_only"))
        self.assertFalse(is_task_opencode_eligible(agent_type="builder", opencode_available=True, retry_count=1))
        self.assertFalse(is_task_opencode_eligible(
            agent_type="builder", complexity="critical", has_security_impact=True, opencode_available=True
        ))
        self.assertFalse(is_task_opencode_eligible(agent_type="security-auditor", opencode_available=True))

    def test_recommend_model_selection_profiles(self):
        cases = [
            # Rule 1 security/critical guardrail always locks to Carbon high
            ({"agent_type": "spec-engineer", "complexity": "critical"}, "gemini-4-carbon", "high"),
            ({"agent_type": "spec-engineer", "complexity": "high", "budget_mode": "quality_first"}, "opencode-go/glm-5.4", "max"),
            ({"agent_type": "task-planner", "complexity": "high"}, "opencode-go/glm-5.4", "high"),
            ({"agent_type": "code-reviewer", "complexity": "medium"}, "opencode-go/glm-5.4", "high"),
            ({"agent_type": "debugger", "complexity": "high"}, "opencode-go/deepseek-v4-pro", "high"),
            ({"agent_type": "performance-auditor", "complexity": "high"}, "opencode-go/deepseek-v4-pro", "high"),
            ({"agent_type": "builder", "complexity": "medium", "file_count": 3}, "opencode-go/deepseek-v4.1-flash", "high"),
            ({"agent_type": "builder", "complexity": "medium", "file_count": 5}, "opencode-go/deepseek-v4.1-flash", "high"),
            ({"agent_type": "builder", "complexity": "medium", "budget_mode": "cost_saving"}, "opencode-go/hy4-flash", "high"),
            ({"agent_type": "test-engineer", "complexity": "medium", "prefer_opencode": True}, "opencode-go/hy4-flash", "high"),
            ({"agent_type": "scout", "complexity": "low", "prefer_opencode": True}, "opencode-go/hy4-flash", "none"),
            ({"agent_type": "code-simplifier", "complexity": "low"}, "opencode-go/glm-5.3-flash", "low"),
            ({"agent_type": "doc-generator", "complexity": "low", "budget_mode": "speed_first"}, "opencode-go/hy4-flash", "none"),
        ]
        for kwargs, expected_model, expected_effort in cases:
            with self.subTest(kwargs=kwargs):
                rec = recommend_model(
                    desktop_available=False, opencode_available=True, at_utc=OFF_PEAK_UTC, **kwargs
                )["recommendation"]
                self.assertEqual(rec["model"], expected_model)
                self.assertEqual(rec["reasoning_effort"], expected_effort)
                if expected_model.startswith("opencode-go/"):
                    self.assertEqual(rec["execution_mode"], "opencode_cli")
                    self.assertEqual(rec["provider"], "opencode-go")
                    self.assertEqual(rec["provider_model"], expected_model)
                    self.assertIsNotNone(rec["go_allowance_usd"])
                    self.assertIn(rec["tier"], {"opencode_frontier", "opencode_reasoning", "opencode_swe", "opencode_efficient", "opencode_bulk"})
                else:
                    self.assertNotEqual(rec.get("execution_mode"), "opencode_cli")
                    self.assertEqual(rec["tier"], "frontier")

        # Explicit model override with suffix effort
        rec_forced = recommend_model(
            agent_type="builder",
            complexity="medium",
            desktop_available=False,
            opencode_available=True,
            prefer_opencode=True,
            opencode_model="opencode-go/glm-5.3-max",
            at_utc=OFF_PEAK_UTC,
        )["recommendation"]
        self.assertEqual(rec_forced["model"], "opencode-go/glm-5.3")
        self.assertEqual(rec_forced["reasoning_effort"], "max")

    def test_recommend_model_spillover_and_security_guards(self):
        base = dict(agent_type="spec-engineer", complexity="high", desktop_available=False, opencode_available=True, at_utc=OFF_PEAK_UTC)
        rec = recommend_model(**base)["recommendation"]
        self.assertEqual(rec["model"], "opencode-go/glm-5.4")

        rec_busy = recommend_model(opencode_queue_busy=True, **base)["recommendation"]
        self.assertEqual(rec_busy["model"], "gemini-4-neon")
        self.assertEqual(rec_busy["opencode_spillover_reason"], "queue_busy")

        rec_reached = recommend_model(current_opencode_share=0.50, **base)["recommendation"]
        self.assertEqual(rec_reached["model"], "gemini-4-neon")
        self.assertEqual(rec_reached["opencode_spillover_reason"], "target_share_reached")

        rec_zero = recommend_model(opencode_target_share=0.0, **base)["recommendation"]
        self.assertEqual(rec_zero["model"], "gemini-4-neon")
        self.assertEqual(rec_zero["opencode_spillover_reason"], "target_share_zero")

        rec_balanced = recommend_model(
            agent_type="builder", complexity="medium", desktop_available=False, opencode_available=True, at_utc=OFF_PEAK_UTC,
        )["recommendation"]
        self.assertEqual(rec_balanced["model"], "gemini-4-helium")
        self.assertEqual(rec_balanced["opencode_spillover_reason"], "profile_balanced_agy")

        rec_sec = recommend_model(
            agent_type="security-auditor", complexity="critical", has_security_impact=True,
            desktop_available=False, opencode_available=True, budget_mode="opencode_only",
            prefer_opencode=True, opencode_model="opencode-go/glm-5.4", at_utc=OFF_PEAK_UTC,
        )["recommendation"]
        self.assertEqual(rec_sec["model"], "gemini-4-carbon")
        self.assertEqual(rec_sec["reasoning_effort"], "high")
        self.assertEqual(get_failover_candidates("opencode-go/glm-5.4", agent_type="security-auditor"), [])

        rec_retry = recommend_model(
            agent_type="builder", complexity="medium", retry_count=2,
            desktop_available=False, opencode_available=True, at_utc=OFF_PEAK_UTC,
        )["recommendation"]
        self.assertEqual(rec_retry["model"], "gemini-4-neon")

    def test_allocate_dag_models_opencode_share_and_forced(self):
        tasks = [
            {"task_id": "OC-BLD", "agent_type": "builder", "complexity": "medium", "file_count": 5, "parallel_group": "W1"},
            {"task_id": "OC-BLD-2", "agent_type": "builder", "complexity": "medium", "file_count": 4, "parallel_group": "W1"},
            {"task_id": "OC-TEST", "agent_type": "test-engineer", "complexity": "medium", "parallel_group": "W1"},
            {"task_id": "OC-SEC", "agent_type": "security-auditor", "complexity": "critical"},
        ]
        res_default = allocate_dag_models(
            tasks,
            desktop_available=False,
            opencode_available=True,
            at_utc=OFF_PEAK_UTC,
        )
        self.assertEqual(res_default["status"], "ok")
        self.assertEqual(res_default["opencode_target_share"], 0.45)

        res = allocate_dag_models(
            tasks,
            desktop_available=False,
            opencode_available=True,
            opencode_target_share=0.35,
            opencode_model=None,
            at_utc=OFF_PEAK_UTC,
        )
        self.assertEqual(res["status"], "ok")
        self.assertEqual(res["opencode_target_share"], 0.35)
        self.assertEqual(res["desktop_task_count"], 0)
        self.assertIn("achieved_opencode_share", res)
        by_id = {a["task_id"]: a for a in res["allocations"]}
        oc_alloc = by_id["OC-BLD"]
        self.assertEqual(oc_alloc["execution_mode"], "opencode_cli")
        self.assertEqual(oc_alloc["provider"], "opencode-go")
        self.assertTrue(str(oc_alloc["provider_model"]).startswith("opencode-go/"))
        self.assertTrue(oc_alloc["concurrency_safe"])
        self.assertIn("SAFE (pool", oc_alloc["concurrency_note"])
        self.assertIsNotNone(oc_alloc["go_allowance_usd"])
        self.assertEqual(by_id["OC-SEC"]["execution_mode"], "api")
        self.assertEqual(by_id["OC-SEC"]["model"], "gemini-4-carbon")

        forced = allocate_dag_models(
            tasks,
            desktop_available=False,
            opencode_available=True,
            budget_mode="opencode_only",
            opencode_model="opencode-go/glm-5.3",
            at_utc=OFF_PEAK_UTC,
        )
        f_by_id = {a["task_id"]: a for a in forced["allocations"]}
        self.assertEqual(f_by_id["OC-BLD"]["execution_mode"], "opencode_cli")
        self.assertEqual(f_by_id["OC-BLD"]["model"], "opencode-go/glm-5.3")
        self.assertEqual(f_by_id["OC-TEST"]["execution_mode"], "opencode_cli")
        self.assertEqual(f_by_id["OC-SEC"]["execution_mode"], "api")

        disabled = allocate_dag_models(tasks, desktop_available=False, opencode_available=False, at_utc=OFF_PEAK_UTC)
        for a in disabled["allocations"]:
            self.assertEqual(a["execution_mode"], "api")
            self.assertFalse(str(a["model"]).startswith("opencode-go/"))

    def test_quota_4pass_and_peak_window_rotation(self):
        # 1. Peak UTC 2x window rotates DeepSeek builders/debuggers to non-peak peers
        rec_bld_peak = recommend_model(
            agent_type="builder", complexity="medium", file_count=5,
            desktop_available=False, opencode_available=True, at_utc=PEAK_UTC,
        )["recommendation"]
        self.assertEqual(rec_bld_peak["model"], "opencode-go/gpt-5.6-luna")
        self.assertEqual(rec_bld_peak["rotated_from"], "opencode-go/deepseek-v4.1-flash")
        self.assertEqual(rec_bld_peak["rotation_reason"], "peak_window_2x")

        rec_dbg_peak = recommend_model(
            agent_type="debugger", complexity="high",
            desktop_available=False, opencode_available=True, at_utc=PEAK_UTC,
        )["recommendation"]
        self.assertEqual(rec_dbg_peak["model"], "opencode-go/minimax-m4")
        self.assertEqual(rec_dbg_peak["rotated_from"], "opencode-go/deepseek-v4-pro")
        self.assertEqual(rec_dbg_peak["rotation_reason"], "peak_window_2x")

        # 2. >= 90% threshold rotation on 'go' ($180/$200 = 90%), vs 'go-plus' ($180/$400 = 45%)
        spend_90 = {"opencode-go/glm-5.4": 180.0}
        rec_rot_go = recommend_model(
            agent_type="spec-engineer", complexity="high",
            desktop_available=False, opencode_available=True,
            opencode_monthly_spend=spend_90, opencode_plan="go",
            opencode_quota_threshold=0.90, at_utc=OFF_PEAK_UTC,
        )["recommendation"]
        self.assertEqual(rec_rot_go["model"], "opencode-go/glm-5.3")
        self.assertEqual(rec_rot_go["rotated_from"], "opencode-go/glm-5.4")
        self.assertEqual(rec_rot_go["rotation_reason"], "quota_threshold")

        rec_plus = recommend_model(
            agent_type="spec-engineer", complexity="high",
            desktop_available=False, opencode_available=True,
            opencode_monthly_spend=spend_90, opencode_plan="go-plus",
            opencode_quota_threshold=0.90, at_utc=OFF_PEAK_UTC,
        )["recommendation"]
        self.assertEqual(rec_plus["model"], "opencode-go/glm-5.4")
        self.assertNotIn("rotated_from", rec_plus)

        # 3. Pass 3: all tier peers in [0.90, 1.0) -> pick lowest utilization < 1.0
        spend_pass3 = {
            "opencode-go/glm-5.4": 196.0,       # 98%
            "opencode-go/glm-5.3": 190.0,       # 95%
            "opencode-go/qwen4-max": 92.0,      # 92% (lowest)
            "opencode-go/kimi-k3.1-pro": 58.0,  # 96.7%
            "opencode-go/qwen3.8-max": 58.0,    # 96.7%
            "opencode-go/grok-4.7": 58.0,       # 96.7%
        }
        rec_p3 = recommend_model(
            agent_type="spec-engineer", complexity="high",
            desktop_available=False, opencode_available=True,
            opencode_monthly_spend=spend_pass3, opencode_plan="go",
            opencode_quota_threshold=0.90, at_utc=OFF_PEAK_UTC,
        )["recommendation"]
        self.assertEqual(rec_p3["model"], "opencode-go/qwen4-max")

        # 4. Pass 4: all candidates >= 100% exhausted -> spillover to AGY API with allowance_exhausted
        spend_exhausted = {
            "opencode-go/glm-5.4": 200.0,
            "opencode-go/glm-5.3": 200.0,
            "opencode-go/qwen4-max": 100.0,
            "opencode-go/kimi-k3.1-pro": 60.0,
            "opencode-go/qwen3.8-max": 60.0,
            "opencode-go/grok-4.7": 60.0,
        }
        rec_p4 = recommend_model(
            agent_type="spec-engineer", complexity="high",
            desktop_available=False, opencode_available=True,
            opencode_monthly_spend=spend_exhausted, opencode_plan="go",
            at_utc=OFF_PEAK_UTC,
        )["recommendation"]
        self.assertEqual(rec_p4["model"], "gemini-4-neon")
        self.assertEqual(rec_p4["opencode_spillover_reason"], "allowance_exhausted")

        # Failover candidates respect quota and peak order
        peers = get_failover_candidates(
            "opencode-go/deepseek-v4.1-flash",
            agent_type="builder",
            opencode_monthly_spend={"opencode-go/gpt-5.6-luna": 95.0},
            opencode_plan="go",
            at_utc=PEAK_UTC,
        )
        self.assertNotIn("opencode-go/deepseek-v4.1-flash", peers)
        self.assertNotIn("opencode-go/gpt-5.6-luna", peers)
        self.assertEqual(peers[0], "opencode-go/minimax-m3.1-flash")

    def test_local_qwen4_coding_build_priority_failover_and_guardrails(self):
        """Local $0.00 lan/qwen4-coding discovery, build priority, guardrails, failover, disable switch, and preflight text."""
        clear_opencode_discovery_cache()
        try:
            with tempfile.TemporaryDirectory() as tmp:
                models_json = Path(tmp) / "models.json"
                models_json.write_text(
                    json.dumps({
                        "lan": {
                            "models": {
                                "qwen4-coding": {
                                    "name": "Qwen4 Coding LAN",
                                    "limit": {"context": 131072, "output": 32768},
                                }
                            }
                        }
                    }),
                    encoding="utf-8",
                )
                fake_proc = subprocess.CompletedProcess(
                    args=["/bin/sh", "models"],
                    returncode=0,
                    stdout="opencode-go/deepseek-v4.1-flash\nlan/qwen4-coding\n",
                    stderr="",
                )
                with mock.patch("models.subprocess.run", return_value=fake_proc), \
                     mock.patch("models._resolve_opencode_binary", return_value="/bin/sh"), \
                     mock.patch.dict(os.environ, {"ORCHESTRATOR_OPENCODE_DISCOVERY": "1", "ORCHESTRATOR_OPENCODE_DISCOVERY_TTL": "60"}):
                    discovered = discover_opencode_models(
                        force_refresh=True, binary_path="/bin/sh", models_json_path=models_json
                    )

            # 1. Discovery classification for lan/qwen4-coding
            self.assertIn("lan/qwen4-coding", discovered)
            meta = discovered["lan/qwen4-coding"]
            self.assertEqual(meta["tier"], "opencode_swe")
            self.assertEqual(meta["rates"], {"in": 0.0, "out": 0.0, "cache": 0.0})
            self.assertEqual(meta["supported_reasoning_efforts"], [])
            self.assertIsNone(meta["default_reasoning_effort"])
            for persona in (
                "builder",
                "software-builder",
                "ui-builder",
                "frontend-engineer",
                "backend-engineer",
                "fullstack-engineer",
                "implementer",
            ):
                self.assertIn(persona, meta["target_personas"])

            # 2. recommend_model prioritizes lan/qwen4-coding for build/implement personas (even file_count=1)
            with mock.patch("models.discover_opencode_models", return_value=discovered), \
                 mock.patch.dict(os.environ, {"ORCHESTRATOR_OPENCODE_LOCAL_BUILD_MODEL": "lan/qwen4-coding"}):
                for persona, fcount in (
                    ("builder", 1),
                    ("implementer", 1),
                    ("backend-engineer", 2),
                    ("fullstack-engineer", 4),
                ):
                    with self.subTest(persona=persona, file_count=fcount):
                        rec = recommend_model(
                            agent_type=persona,
                            complexity="medium",
                            file_count=fcount,
                            desktop_available=False,
                            opencode_available=True,
                            opencode_discovered_models=discovered,
                            at_utc=OFF_PEAK_UTC,
                        )["recommendation"]
                        self.assertEqual(rec["model"], "lan/qwen4-coding")
                        self.assertEqual(rec["estimated_cost_tier"], "$0")
                        self.assertIsNone(rec["reasoning_effort"])
                        self.assertTrue(rec.get("local_build_priority"))
                        self.assertEqual(rec["execution_mode"], "opencode_cli")

                # 3. budget_mode="quality_first" bypasses local lan/qwen4-coding for frontier cloud models
                rec_qf = recommend_model(
                    agent_type="builder",
                    complexity="high",
                    file_count=5,
                    budget_mode="quality_first",
                    desktop_available=False,
                    opencode_available=True,
                    opencode_discovered_models=discovered,
                    at_utc=OFF_PEAK_UTC,
                )["recommendation"]
                self.assertNotEqual(rec_qf["model"], "lan/qwen4-coding")
                self.assertTrue(str(rec_qf["model"]).startswith("opencode-go/"))
                self.assertEqual(rec_qf["tier"], "opencode_frontier")
                self.assertFalse(rec_qf.get("local_build_priority", False))

                # 4. Rule 1 (security-auditor, has_security_impact=True, complexity="critical") locked to gemini-4-carbon
                for sec_kwargs in (
                    {"agent_type": "security-auditor", "complexity": "medium"},
                    {"agent_type": "builder", "complexity": "medium", "has_security_impact": True},
                    {"agent_type": "builder", "complexity": "critical"},
                ):
                    with self.subTest(rule1=sec_kwargs):
                        rec_sec = recommend_model(
                            desktop_available=False,
                            opencode_available=True,
                            opencode_discovered_models=discovered,
                            at_utc=OFF_PEAK_UTC,
                            **sec_kwargs,
                        )["recommendation"]
                        self.assertEqual(rec_sec["model"], "gemini-4-carbon")
                        self.assertEqual(rec_sec["reasoning_effort"], "high")
                        self.assertNotEqual(rec_sec.get("execution_mode"), "opencode_cli")

                # Rule 2 (retry_count=1) stays on AGY API gemini-4-helium xhigh (never lan/qwen4-coding)
                rec_retry1 = recommend_model(
                    agent_type="builder",
                    complexity="medium",
                    file_count=1,
                    retry_count=1,
                    desktop_available=False,
                    opencode_available=True,
                    opencode_discovered_models=discovered,
                    at_utc=OFF_PEAK_UTC,
                )["recommendation"]
                self.assertEqual(rec_retry1["model"], "gemini-4-helium")
                self.assertEqual(rec_retry1["reasoning_effort"], "xhigh")

                # 5. get_failover_candidates("lan/qwen4-coding", ...) returns cloud SWE peers excluding lan/qwen4-coding
                failover_off_peak = get_failover_candidates(
                    "lan/qwen4-coding",
                    agent_type="builder",
                    at_utc=OFF_PEAK_UTC,
                )
                self.assertNotIn("lan/qwen4-coding", failover_off_peak)
                self.assertIn("opencode-go/deepseek-v4.1-flash", failover_off_peak)
                self.assertIn("opencode-go/gpt-5.6-luna", failover_off_peak)
                self.assertEqual(failover_off_peak[0], "opencode-go/deepseek-v4.1-flash")

                failover_peak = get_failover_candidates(
                    "lan/qwen4-coding",
                    agent_type="builder",
                    at_utc=PEAK_UTC,
                )
                self.assertNotIn("lan/qwen4-coding", failover_peak)
                self.assertEqual(failover_peak[0], "opencode-go/gpt-5.6-luna")

            # 6. Setting ORCHESTRATOR_OPENCODE_LOCAL_BUILD_MODEL="" disables local priority cleanly
            with mock.patch("models.discover_opencode_models", return_value=discovered), \
                 mock.patch.dict(os.environ, {"ORCHESTRATOR_OPENCODE_LOCAL_BUILD_MODEL": ""}):
                rec_disabled = recommend_model(
                    agent_type="builder",
                    complexity="medium",
                    file_count=5,
                    desktop_available=False,
                    opencode_available=True,
                    opencode_discovered_models=discovered,
                    at_utc=OFF_PEAK_UTC,
                )["recommendation"]
                self.assertEqual(rec_disabled["model"], "opencode-go/deepseek-v4.1-flash")
                self.assertFalse(rec_disabled.get("local_build_priority", False))

                rec_disabled_small = recommend_model(
                    agent_type="builder",
                    complexity="medium",
                    file_count=1,
                    desktop_available=False,
                    opencode_available=True,
                    opencode_discovered_models=discovered,
                    at_utc=OFF_PEAK_UTC,
                )["recommendation"]
                self.assertEqual(rec_disabled_small["model"], "gemini-4-helium")

            # 7. format_preflight_text() displays Local Build Priority: lan/qwen4-coding ($0.00) when active
            preflight_payload = {
                "execution_mode": "HYBRID_OPENCODE",
                "desktop_ready": False,
                "opencode_ready": True,
                "workspace": ".",
                "opencode_local_build_model": "lan/qwen4-coding",
                "opencode": {
                    "ready": True,
                    "max_concurrency": 4,
                    "plan": "go",
                    "local_build_model": "lan/qwen4-coding",
                    "discovered_models": ["lan/qwen4-coding"],
                },
                "directives": {},
            }
            text_active = format_preflight_text(preflight_payload)
            self.assertIn("Local Build Priority: lan/qwen4-coding ($0.00)", text_active)
            self.assertIn("--model lan/qwen4-coding", text_active)

            preflight_inactive = dict(preflight_payload, opencode_local_build_model=None, opencode={"ready": True, "max_concurrency": 4, "plan": "go"})
            with mock.patch.dict(os.environ, {"ORCHESTRATOR_OPENCODE_LOCAL_BUILD_MODEL": ""}):
                text_inactive = format_preflight_text(preflight_inactive)
            self.assertNotIn("Local Build Priority:", text_inactive)
        finally:
            clear_opencode_discovery_cache()

    def test_compute_model_analytics_dedup_and_active_models(self):
        tasks = [
            {
                "task_id": "T-SYNCED",
                "agent_type": "builder",
                "model": "opencode-go/deepseek-v4.1-flash",
                "tokens": {"input": 1000, "output": 200, "cache": 100, "total": 1300},
                "cost": {"usd": 0.0005, "vnd": 13, "saved_usd": 0.0001, "saved_vnd": 3},
            }
        ]
        opencode_jobs = [
            {
                "job_id": "oc-j-synced",
                "task_id": "T-SYNCED",
                "model": "opencode-go/deepseek-v4.1-flash",
                "status": "completed",
                "synced_to_task": 1,
                "tokens": {"input": 1000, "output": 200, "cache": 100, "total": 1300},
                "cost": {"usd": 0.0005, "vnd": 13, "saved_usd": 0.0001, "saved_vnd": 3},
            },
            {
                "job_id": "oc-j-unlinked",
                "task_id": None,
                "model": "opencode-go/glm-5.4",
                "status": "completed",
                "synced_to_task": 0,
                "attempt_count": 2,
                "failover_from_model": "opencode-go/kimi-k3.1-pro",
                "failover_reason": "rate_limit",
                "tokens": {"input": 2000, "output": 500, "cache": 0, "total": 2500},
                "cost": {"usd": 0.005, "vnd": 127, "saved_usd": 0.0, "saved_vnd": 0},
            },
        ]
        analytics = compute_model_analytics(tasks, opencode_jobs=opencode_jobs)
        ds_stat = analytics["models"]["opencode-go/deepseek-v4.1-flash"]
        glm_stat = analytics["models"]["opencode-go/glm-5.4"]
        # Synced job counts job_count=1 but task_count=1 and tokens=1300 (NO double-counting!)
        self.assertEqual(ds_stat["task_count"], 1)
        self.assertEqual(ds_stat["job_count"], 1)
        self.assertEqual(ds_stat["total_tokens"], 1300)
        # Unlinked job increments task_count=1, job_count=1, failover_count=1
        self.assertEqual(glm_stat["task_count"], 1)
        self.assertEqual(glm_stat["job_count"], 1)
        self.assertEqual(glm_stat["failover_count"], 1)
        self.assertEqual(glm_stat["total_tokens"], 2500)
        self.assertEqual(analytics["summary"]["most_used_model"], "opencode-go/glm-5.4")
        self.assertEqual(analytics["summary"]["highest_cost_model"], "opencode-go/glm-5.4")
        self.assertEqual(analytics["summary"]["opencode_failover_count"], 1)

        # OpenCode-only jobs (tasks == []) still populate most_used_model & highest_cost_model
        oc_only = compute_model_analytics([], opencode_jobs=[opencode_jobs[1]])
        self.assertEqual(oc_only["summary"]["most_used_model"], "opencode-go/glm-5.4")
        self.assertEqual(oc_only["summary"]["highest_cost_model"], "opencode-go/glm-5.4")


class TestOpenCodeWorkerUnit(unittest.TestCase):
    """3. Worker JSONL parsing, command construction, redaction, artifacts and mocked execution."""

    def test_parse_opencode_jsonl(self):
        parsed = ow.parse_opencode_jsonl(_sample_jsonl())
        self.assertEqual(parsed["text"], "Implemented and verified.")
        self.assertEqual(parsed["reasoning"], "Plan the change")
        self.assertEqual(parsed["session_id"], "ses_test_001")
        self.assertEqual(parsed["input_tokens"], 1000)
        self.assertEqual(parsed["output_tokens"], 250)  # 200 output + 50 reasoning
        self.assertEqual(parsed["reasoning_tokens"], 50)
        self.assertEqual(parsed["cache_tokens"], 325)
        self.assertEqual(parsed["cache_read_tokens"], 300)
        self.assertEqual(parsed["cache_write_tokens"], 25)
        self.assertEqual(parsed["total_tokens"], 1000 + 200 + 50 + 300 + 25)
        self.assertEqual(parsed["step_count"], 1)
        self.assertEqual(parsed["events_count"], 4)
        self.assertEqual(parsed["cost_cli_usd"], 0.0012)
        self.assertEqual(parsed["errors"], [])

        plain = ow.parse_opencode_jsonl("line one\nline two\n")
        self.assertEqual(plain["events_count"], 0)
        self.assertEqual(plain["text"], "line one\nline two")

        with_errors = ow.parse_opencode_jsonl(
            json.dumps({"type": "error", "error": "session failed"}) + "\n"
            + json.dumps({"type": "tool", "part": {"tool": "edit", "state": {"status": "error", "error": "denied"}}}) + "\n"
        )
        self.assertTrue(any("session failed" in e for e in with_errors["errors"]))
        self.assertTrue(any("edit" in e for e in with_errors["errors"]))

    def test_build_command_and_request_validation(self):
        req = ow.OpenCodeJobRequest(job_id="oc-cmd-1", prompt="hello", model="opencode-go/hy4-flash", reasoning_effort="none")
        cmd = ow.build_opencode_command("/usr/bin/opencode", req)
        self.assertEqual(
            cmd,
            ["/usr/bin/opencode", "run", "-m", "opencode-go/hy4-flash#none", "--format", "json", "--thinking", "--auto"],
        )
        req_default = ow.OpenCodeJobRequest(job_id="oc-cmd-2", prompt="hello", model="opencode-go/glm-5.3")
        self.assertEqual(req_default.reasoning_effort, "high")
        self.assertEqual(req_default.provider_model, "opencode-go/glm-5.3")
        self.assertIn("opencode-go/glm-5.3#high", ow.build_opencode_command("/bin/opencode", req_default))

        for bad_id in ("", "a", "../bad id", "oc/../../x"):
            with self.assertRaises(ValueError):
                ow.OpenCodeJobRequest(job_id=bad_id, prompt="x", model="opencode-go/glm-5.3")
        with self.assertRaises(ValueError):
            ow.OpenCodeJobRequest(job_id="oc-bad-model", prompt="x", model="gemini-4-neon")
        with self.assertRaises(ValueError):
            ow.OpenCodeJobRequest(job_id="oc-bad-effort", prompt="x", model="opencode-go/hy4-flash", reasoning_effort="low")
        with self.assertRaises(ValueError):
            ow.OpenCodeJobRequest(job_id="oc-bad-effort-2", prompt="x", model="opencode-go/glm-5.3", reasoning_effort="none")

        # Empty-variant model (mimo-v2.6-pro) omits #variant completely (never #None)
        req_mimo = ow.OpenCodeJobRequest(job_id="oc-mimo-1", prompt="hello", model="opencode-go/mimo-v2.6-pro")
        self.assertIsNone(req_mimo.reasoning_effort)
        cmd_mimo = ow.build_opencode_command("/bin/opencode", req_mimo)
        self.assertEqual(cmd_mimo[3], "opencode-go/mimo-v2.6-pro")
        self.assertNotIn("#", cmd_mimo[3])
        with self.assertRaises(ValueError):
            ow.OpenCodeJobRequest(
                job_id="oc-mimo-bad", prompt="hello", model="opencode-go/mimo-v2.6-pro", reasoning_effort="high"
            )

        # Shell metacharacter rejection
        for unsafe_model in (
            "opencode-go/glm-5.4;rm -rf /",
            "opencode-go/glm-5.4$(whoami)",
            "opencode-go/glm-5.4`id`",
            "opencode-go/a..b",
            "opencode-go/bad model",
        ):
            with self.subTest(unsafe_model=unsafe_model):
                with self.assertRaises(ValueError):
                    ow.OpenCodeJobRequest(job_id="oc-unsafe-1", prompt="x", model=unsafe_model)

        # Dynamically discovered model execution acceptance
        discovered = {
            "opencode-go/gemini-4-argon": {
                "canonical_name": "opencode-go/gemini-4-argon",
                "execution_mode": "opencode_cli",
                "discovered": True,
                "provider": "opencode-go",
                "provider_model": "opencode-go/gemini-4-argon",
                "rates": {"in": 1.6, "out": 5.0, "cache": 0.2},
                "go_monthly_usage": {"go": 100, "go-plus": 200, "go-teams": 105},
                "go_allowance_usd": 100,
                "supported_reasoning_efforts": ["low", "high"],
                "default_reasoning_effort": "high",
            }
        }
        with mock.patch("models.discover_opencode_models", return_value=discovered):
            req_dyn = ow.OpenCodeJobRequest(job_id="oc-dyn-1", prompt="hello", model="opencode-go/gemini-4-argon")
            self.assertEqual(req_dyn.model, "opencode-go/gemini-4-argon")
            self.assertEqual(req_dyn.reasoning_effort, "high")
            cmd_dyn = ow.build_opencode_command("/bin/opencode", req_dyn)
            self.assertIn("opencode-go/gemini-4-argon#high", cmd_dyn)

    def test_secret_redaction_modes(self):
        token = "ghp_" + "AbCdEf1234567890" * 2 + "AbCdEf1234"
        prompt = f"Use this token {token} to call GitHub"
        sanitized, counts, blocked = ow.redact_secrets(prompt, strict=False, redact=True)
        self.assertNotIn(token, sanitized)
        self.assertIn("[REDACTED:GITHUB_TOKEN]", sanitized)
        self.assertGreaterEqual(counts.get("github_token", 0), 1)
        self.assertFalse(blocked)

        sanitized2, _counts2, blocked_strict = ow.redact_secrets(prompt, strict=True, redact=True)
        self.assertTrue(blocked_strict)
        self.assertNotIn(token, sanitized2)

        with self.assertRaises(ow.SecretRedactionError) as ctx:
            ow.redact_secrets(prompt, strict=True, redact=True, raise_on_strict=True)
        self.assertIn("strict_secrets", str(ctx.exception))
        self.assertGreaterEqual(sum(ctx.exception.redactions.values()), 1)

        kept, _counts3, blocked_no_redact = ow.redact_secrets(prompt, strict=True, redact=False)
        self.assertEqual(kept, prompt)
        self.assertTrue(blocked_no_redact)

    def test_write_artifact_and_path_traversal_rejection(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            reports_root = ws / "docs" / "reports"
            out_dir = reports_root / "opencode_worker"
            req = ow.OpenCodeJobRequest(
                job_id="oc-art-1",
                prompt="hello",
                model="opencode-go/glm-5.3",
                task_id="TASK-OC",
                reasoning_effort="high",
            )
            tokens = {"input": 10, "output": 20, "cache": 5, "reasoning": 3, "total": 38}
            cost = {"usd": 0.001, "vnd": 25, "pricing_multiplier": 1.0}
            written = ow.write_opencode_artifact(
                "oc-art-1", "## Output\nAll good.", req, tokens, cost, 123, {"github_token": 1},
                session_id="ses_art", output_dir=out_dir, reports_root=reports_root, workspace_root=ws,
            )
            written_path = Path(written)
            if not written_path.is_absolute():
                written_path = Path.cwd() / written_path
            self.assertTrue(written_path.exists())
            content = written_path.read_text(encoding="utf-8")
            self.assertIn("job_id: oc-art-1", content)
            self.assertIn("task_id: TASK-OC", content)
            self.assertIn("model: opencode-go/glm-5.3", content)
            self.assertIn("execution_mode: opencode_cli", content)
            self.assertIn("## Output", content)

            # Relative docs/reports output path is accepted
            req_rel = ow.OpenCodeJobRequest(
                job_id="oc-art-2", prompt="hello", model="opencode-go/glm-5.3",
                output_path="docs/reports/custom/report.md",
            )
            rel_out = ow.write_opencode_artifact(
                "oc-art-2", "Body", req_rel, tokens, cost, 5, {},
                output_dir=out_dir, reports_root=reports_root, workspace_root=ws,
            )
            self.assertTrue((ws / "docs" / "reports" / "custom" / "report.md").exists())
            self.assertTrue(str(rel_out).endswith("report.md"))

            for bad_path in ("../escape.md", "../../etc/passwd.md", "docs/reports/../../escape.md"):
                bad_req = ow.OpenCodeJobRequest(
                    job_id="oc-art-bad", prompt="hello", model="opencode-go/glm-5.3", output_path=bad_path,
                )
                with self.subTest(bad_path=bad_path):
                    with self.assertRaises(ValueError):
                        ow.write_opencode_artifact(
                            "oc-art-bad", "Body", bad_req, tokens, cost, 5, {},
                            output_dir=out_dir, reports_root=reports_root, workspace_root=ws,
                        )

            req_ext = ow.OpenCodeJobRequest(
                job_id="oc-art-ext", prompt="hello", model="opencode-go/glm-5.3",
                output_path="docs/reports/evil.exe",
            )
            with self.assertRaises(ValueError):
                ow.write_opencode_artifact(
                    "oc-art-ext", "Body", req_ext, tokens, cost, 5, {},
                    output_dir=out_dir, reports_root=reports_root, workspace_root=ws,
                )
            with self.assertRaises(ValueError):
                ow.write_opencode_artifact(
                    "bad id", "Body", req, tokens, cost, 5, {},
                    output_dir=out_dir, reports_root=reports_root, workspace_root=ws,
                )

    def test_execute_job_mocked_subprocess_redaction_cancel_and_missing_binary(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            out_dir = ws / "docs" / "reports" / "opencode_worker"
            manager = ow.OpenCodeWorkerManager(artifacts_dir=out_dir, workspace_root=ws, binary_path="/bin/sh")
            req = ow.OpenCodeJobRequest(
                job_id="oc-exec-1",
                prompt="Reply with OK",
                model="opencode-go/hy4-flash",
                reasoning_effort="none",
                workspace_path=str(ws),
            )
            _FakeProc.instances.clear()
            fake = _FakeProc(["ignored"], stdout_bytes=_sample_jsonl().encode("utf-8"), rc=0)
            with mock.patch.object(ow.subprocess, "Popen", return_value=fake) as popen_mock:
                result = manager.execute_job(req)
            self.assertEqual(popen_mock.call_count, 1)
            self.assertEqual(result.status, "completed")
            self.assertEqual(result.model, "opencode-go/hy4-flash")
            self.assertEqual(result.provider_model, "opencode-go/hy4-flash")
            self.assertEqual(result.reasoning_effort, "none")
            self.assertEqual(result.input_tokens, 1000)
            self.assertEqual(result.output_tokens, 250)
            self.assertEqual(result.cache_tokens, 325)
            self.assertEqual(result.total_tokens, 1575)
            self.assertGreater(result.cost_usd, 0.0)
            self.assertIn(result.pricing_multiplier, (1.0, 2.0))
            self.assertEqual(result.summary_excerpt, "Implemented and verified.")
            self.assertEqual(result.session_id, "ses_test_001")
            self.assertEqual(result.exit_code, 0)
            self.assertIsNotNone(result.artifact_path)
            artifact = Path(result.artifact_path)
            if not artifact.is_absolute():
                artifact = Path.cwd() / artifact
            self.assertTrue(artifact.exists())
            launched_cmd = popen_mock.call_args[0][0]
            self.assertEqual(launched_cmd[0], os.path.realpath("/bin/sh"))
            self.assertEqual(launched_cmd[1], "run")
            self.assertIn("-m", launched_cmd)
            self.assertIn("opencode-go/hy4-flash#none", launched_cmd)
            self.assertIn("--format", launched_cmd)
            self.assertEqual(launched_cmd[launched_cmd.index("--format") + 1], "json")
            self.assertIn("--thinking", launched_cmd)
            self.assertIn("--auto", launched_cmd)
            self.assertEqual(fake.stdin.closed_value, b"Reply with OK")

            # Secret prompt is redacted before reaching stdin; output redaction captured in result.
            token = "ghp_" + "ZzYyXx1234567890" * 2 + "ZzYyXx1234"
            req_secret = ow.OpenCodeJobRequest(
                job_id="oc-exec-secret",
                prompt=f"Token: {token}",
                model="opencode-go/glm-5.3",
                workspace_path=str(ws),
            )
            fake_secret = _FakeProc(["ignored"], stdout_bytes=_sample_jsonl().encode("utf-8"), rc=0)
            with mock.patch.object(ow.subprocess, "Popen", return_value=fake_secret):
                res_secret = manager.execute_job(req_secret)
            self.assertEqual(res_secret.status, "completed")
            self.assertNotIn(token.encode("utf-8"), fake_secret.stdin.closed_value or b"")
            self.assertIn(b"[REDACTED:GITHUB_TOKEN]", fake_secret.stdin.closed_value or b"")
            self.assertEqual(res_secret.redactions.get("github_token"), 1)

            req_strict = ow.OpenCodeJobRequest(
                job_id="oc-exec-strict",
                prompt=f"Token: {token}",
                model="opencode-go/glm-5.3",
                strict_secrets=True,
                workspace_path=str(ws),
            )
            with mock.patch.object(ow.subprocess, "Popen") as popen_strict:
                res_strict = manager.execute_job(req_strict)
            self.assertEqual(res_strict.status, "rejected_secrets")
            self.assertIn("strict_secrets", res_strict.error or "")
            self.assertEqual(popen_strict.call_count, 0)

            # Cancelled before execution
            cancel_ev = threading.Event()
            cancel_ev.set()
            res_cancel = manager.execute_job(req, cancel_event=cancel_ev)
            self.assertEqual(res_cancel.status, "cancelled")
            self.assertIn("cancelled", (res_cancel.error or "").lower())

            # Missing binary
            missing_mgr = ow.OpenCodeWorkerManager(artifacts_dir=out_dir, workspace_root=ws, binary_path="/nonexistent/opencode-xyz")
            res_missing = missing_mgr.execute_job(req)
            self.assertEqual(res_missing.status, "failed")
            self.assertIn("not found", (res_missing.error or "").lower())

    def test_worker_status_probe(self):
        with tempfile.TemporaryDirectory() as tmp:
            manager = ow.OpenCodeWorkerManager(artifacts_dir=Path(tmp) / "out", workspace_root=tmp, binary_path="/bin/sh")
            status = manager.get_status(queue_depth=3)
            self.assertIn("ready", status)
            self.assertEqual(status["queue_depth"], 3)
            self.assertEqual(status["max_concurrency"], 4)
            self.assertEqual(status["active_count"], 0)
            self.assertEqual(status["available_slots"], 4)
            self.assertFalse(status["lock_busy"])
            self.assertFalse(status["pool_busy"])
            self.assertEqual(len(status["supported_models"]), 18)
            self.assertEqual(set(status["supported_models"]), set(OPENCODE_MODELS))
            self.assertEqual(set(status["allowance"]), set(OPENCODE_MODELS))
            self.assertEqual(status["allowance_totals"]["model_count"], 18)

    def test_worker_pool_4_concurrent_overlap_and_per_job_cancel_isolation(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            out_dir = ws / "docs" / "reports" / "opencode_worker"
            manager = ow.OpenCodeWorkerManager(
                artifacts_dir=out_dir, workspace_root=ws, binary_path="/bin/sh", max_concurrency=4
            )
            # Deterministic 2/4 vs 4/4 saturation check + 4-way concurrent execution
            barrier = threading.Barrier(4, timeout=4.0)
            release_all = threading.Event()
            active_counter = {"cur": 0, "max": 0}
            snap_lock = threading.Lock()

            class _BarrierProc(_FakeProc):
                def __init__(self, cmd, **kwargs):
                    super().__init__(cmd, stdout_bytes=_sample_jsonl().encode("utf-8"), rc=0, **kwargs)
                    self._done_ev = threading.Event()
                    self._rc_val = None

                def poll(self):
                    return self._rc_val

                def wait(self, timeout=None):
                    self._done_ev.wait(timeout=timeout)
                    return self._rc_val

                def terminate(self):
                    super().terminate()
                    self._rc_val = -15
                    self._done_ev.set()

                def kill(self):
                    super().kill()
                    self._rc_val = -9
                    self._done_ev.set()

            def _popen_barrier(cmd, **kwargs):
                proc = _BarrierProc(cmd, **kwargs)

                def _run():
                    with snap_lock:
                        active_counter["cur"] += 1
                        active_counter["max"] = max(active_counter["max"], active_counter["cur"])
                    try:
                        barrier.wait()
                    except threading.BrokenBarrierError:
                        pass
                    release_all.wait(timeout=4.0)
                    with snap_lock:
                        active_counter["cur"] -= 1
                    proc._rc_val = 0
                    proc._done_ev.set()

                threading.Thread(target=_run, daemon=True).start()
                return proc

            results: dict[str, ow.OpenCodeJobResult] = {}

            def _worker(idx: int):
                req = ow.OpenCodeJobRequest(
                    job_id=f"oc-pool-{idx}",
                    prompt=f"Parallel job {idx}",
                    model="opencode-go/hy4-flash",
                    workspace_path=str(ws),
                )
                results[req.job_id] = manager.execute_job(req)

            with mock.patch.object(ow.subprocess, "Popen", side_effect=_popen_barrier):
                first_two = [threading.Thread(target=_worker, args=(i,)) for i in range(2)]
                for t in first_two:
                    t.start()
                deadline = time.monotonic() + 3.0
                while time.monotonic() < deadline and manager.get_status()["active_count"] < 2:
                    time.sleep(0.01)
                status_at_2 = manager.get_status()

                next_two = [threading.Thread(target=_worker, args=(i,)) for i in range(2, 4)]
                for t in next_two:
                    t.start()
                deadline = time.monotonic() + 3.0
                while time.monotonic() < deadline and manager.get_status()["active_count"] < 4:
                    time.sleep(0.01)
                status_at_4 = manager.get_status()
                release_all.set()

                for t in first_two + next_two:
                    t.join(timeout=5.0)

            self.assertEqual(len(results), 4)
            self.assertEqual(active_counter["max"], 4)
            self.assertTrue(all(r.status == "completed" for r in results.values()))
            self.assertEqual(status_at_2["active_count"], 2)
            self.assertFalse(status_at_2["lock_busy"])
            self.assertEqual(status_at_2["available_slots"], 2)
            self.assertEqual(status_at_4["active_count"], 4)
            self.assertTrue(status_at_4["lock_busy"])
            self.assertEqual(status_at_4["available_slots"], 0)

            # Per-job cancel isolation: cancelling oc-iso-1 leaves oc-iso-0/2/3 completed cleanly
            iso_results: dict[str, ow.OpenCodeJobResult] = {}
            all_started = threading.Barrier(4, timeout=3.0)
            release_survivors = threading.Event()

            class _IsoProc(_FakeProc):
                def __init__(self, cmd, **kwargs):
                    super().__init__(cmd, stdout_bytes=_sample_jsonl().encode("utf-8"), rc=0, **kwargs)
                    self._rc_val = None
                    self._ev = threading.Event()

                def poll(self):
                    return self._rc_val

                def wait(self, timeout=None):
                    self._ev.wait(timeout=timeout)
                    return self._rc_val

                def terminate(self):
                    super().terminate()
                    self._rc_val = -15
                    self._ev.set()

                def kill(self):
                    super().kill()
                    self._rc_val = -9
                    self._ev.set()

            def _popen_iso(cmd, **kwargs):
                proc = _IsoProc(cmd, **kwargs)

                def _drive():
                    try:
                        all_started.wait()
                    except threading.BrokenBarrierError:
                        pass
                    release_survivors.wait(timeout=3.0)
                    if not proc.terminated and not proc.killed:
                        proc._rc_val = 0
                        proc._ev.set()

                threading.Thread(target=_drive, daemon=True).start()
                return proc

            def _run_iso(idx: int):
                req = ow.OpenCodeJobRequest(
                    job_id=f"oc-iso-{idx}",
                    prompt=f"Iso {idx}",
                    model="opencode-go/hy4-flash",
                    workspace_path=str(ws),
                )
                iso_results[req.job_id] = manager.execute_job(req)

            with mock.patch.object(ow.subprocess, "Popen", side_effect=_popen_iso):
                threads = [threading.Thread(target=_run_iso, args=(i,)) for i in range(4)]
                for t in threads:
                    t.start()
                deadline = time.monotonic() + 3.0
                while time.monotonic() < deadline and manager.get_status()["active_count"] < 4:
                    time.sleep(0.01)
                self.assertTrue(manager.cancel_job("oc-iso-1"))
                release_survivors.set()
                for t in threads:
                    t.join(timeout=5.0)

            self.assertEqual(iso_results["oc-iso-1"].status, "cancelled")
            for idx in (0, 2, 3):
                self.assertEqual(iso_results[f"oc-iso-{idx}"].status, "completed")

    def test_failure_classification_and_one_shot_transient_failover(self):
        # Classify transient vs non-transient failures
        self.assertEqual(ow.classify_opencode_failure("timed_out", None, "OpenCode job timed out"), (True, "timed_out"))
        self.assertEqual(ow.classify_opencode_failure("failed", 1, "HTTP 429 Too Many Requests"), (True, "rate_limit"))
        self.assertEqual(ow.classify_opencode_failure("failed", 1, "HTTP 503 Service Unavailable"), (True, "upstream_5xx"))
        self.assertEqual(ow.classify_opencode_failure("failed", 1, "ECONNRESET connection reset"), (True, "network_error"))
        self.assertEqual(ow.classify_opencode_failure("failed", 1, "HTTP 401 Unauthorized invalid api key"), (False, "auth_error"))
        self.assertEqual(ow.classify_opencode_failure("rejected_secrets", None, "strict_secrets"), (False, "rejected_secrets"))
        self.assertEqual(ow.classify_opencode_failure("cancelled", None, "cancelled by user"), (False, "cancelled"))

        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            out_dir = ws / "docs" / "reports" / "opencode_worker"
            manager = ow.OpenCodeWorkerManager(artifacts_dir=out_dir, workspace_root=ws, binary_path="/bin/sh")

            # 1. Transient 429 on deepseek-v4-pro fails over 1 shot to unvarianted mimo-v2.6-pro
            req_429 = ow.OpenCodeJobRequest(
                job_id="oc-fo-429",
                prompt="Diagnose root cause",
                model="opencode-go/deepseek-v4-pro",
                reasoning_effort="high",
                workspace_path=str(ws),
                failover_enabled=True,
                fallback_models=["opencode-go/mimo-v2.6-pro", "opencode-go/minimax-m4"],
            )
            p1 = _FakeProc(["ignored"], stderr_bytes=b"HTTP 429 rate limit exceeded", rc=1)
            p2 = _FakeProc(["ignored"], stdout_bytes=_sample_jsonl().encode("utf-8"), rc=0)
            with mock.patch.object(ow.subprocess, "Popen", side_effect=[p1, p2]) as popen_mock:
                res_429 = manager.execute_job(req_429)
            self.assertEqual(popen_mock.call_count, 2)
            self.assertEqual(res_429.status, "completed")
            self.assertEqual(res_429.attempt_count, 2)
            self.assertEqual(res_429.failover_from_model, "opencode-go/deepseek-v4-pro")
            self.assertEqual(res_429.failover_reason, "rate_limit")
            self.assertEqual(res_429.model, "opencode-go/mimo-v2.6-pro")
            self.assertIsNone(res_429.reasoning_effort)
            # Second command omits #variant cleanly
            second_cmd = popen_mock.call_args_list[1][0][0]
            self.assertIn("opencode-go/mimo-v2.6-pro", second_cmd)
            self.assertNotIn("#", second_cmd[second_cmd.index("-m") + 1])

            # 2. Timeout failover + 1-shot cap (if Attempt 2 also 503 fails, still attempt_count == 2)
            class _TimeoutProc(_FakeProc):
                def poll(self):
                    return None if not self.terminated else -15

            req_to = ow.OpenCodeJobRequest(
                job_id="oc-fo-503",
                prompt="Build module",
                model="opencode-go/glm-5.4",
                timeout_sec=1,
                workspace_path=str(ws),
                failover_enabled=True,
                fallback_models=["opencode-go/glm-5.3", "opencode-go/qwen4-max"],
            )
            p_to = _TimeoutProc(["ignored"], rc=0)
            p_503 = _FakeProc(["ignored"], stderr_bytes=b"503 Service Unavailable", rc=1)
            with mock.patch.object(ow.subprocess, "Popen", side_effect=[p_to, p_503]) as popen_cap, \
                 mock.patch.object(ow.time, "monotonic", side_effect=[0.0, 0.0, 0.0, 2.0, 2.1, 2.2, 2.3, 2.4]):
                res_to = manager.execute_job(req_to)
            self.assertEqual(popen_cap.call_count, 2)
            self.assertEqual(res_to.status, "failed")
            self.assertEqual(res_to.attempt_count, 2)
            self.assertEqual(res_to.failover_from_model, "opencode-go/glm-5.4")
            self.assertEqual(res_to.failover_reason, "timed_out")
            self.assertEqual(res_to.model, "opencode-go/glm-5.3")

            # 3. Non-transient 401 never fails over
            req_401 = ow.OpenCodeJobRequest(
                job_id="oc-no-fo-401",
                prompt="Hello",
                model="opencode-go/glm-5.4",
                workspace_path=str(ws),
                failover_enabled=True,
                fallback_models=["opencode-go/glm-5.3"],
            )
            p_401 = _FakeProc(["ignored"], stderr_bytes=b"401 Unauthorized: invalid api key", rc=1)
            with mock.patch.object(ow.subprocess, "Popen", return_value=p_401) as popen_401:
                res_401 = manager.execute_job(req_401)
            self.assertEqual(popen_401.call_count, 1)
            self.assertEqual(res_401.status, "failed")
            self.assertEqual(res_401.attempt_count, 1)
            self.assertIsNone(res_401.failover_from_model)
            self.assertIsNone(res_401.failover_reason)

            # 4. rejected_secrets & cancelled never fail over
            tok = "ghp_" + "AbCdEf1234567890" * 2 + "AbCdEf1234"
            req_sec = ow.OpenCodeJobRequest(
                job_id="oc-no-fo-sec",
                prompt=f"Secret {tok}",
                model="opencode-go/glm-5.4",
                strict_secrets=True,
                workspace_path=str(ws),
                fallback_models=["opencode-go/glm-5.3"],
            )
            with mock.patch.object(ow.subprocess, "Popen") as popen_sec:
                res_sec = manager.execute_job(req_sec)
            self.assertEqual(popen_sec.call_count, 0)
            self.assertEqual(res_sec.status, "rejected_secrets")
            self.assertEqual(res_sec.attempt_count, 1)
            self.assertIsNone(res_sec.failover_from_model)

            cancel_ev = threading.Event()
            cancel_ev.set()
            res_can = manager.execute_job(req_401, cancel_event=cancel_ev)
            self.assertEqual(res_can.status, "cancelled")
            self.assertEqual(res_can.attempt_count, 1)
            self.assertIsNone(res_can.failover_from_model)

    def test_failover_preserves_attempt1_tokens_and_cost(self):
        """REV-01: a 1-shot failover must accumulate attempt-1 + attempt-2 tokens/cost.

        Attempt 1 (primary, HTTP 429) billed 1000 in / 500 out and attempt 2 (peer) billed the
        same, so the terminal result must report 2000 in / 1000 out and the summed cost, keep
        the peer as `model`, and expose both attempts in `attempt_usage`. Without the fix the
        result is attempt-2 only (1000 / 500) with an empty `attempt_usage`, which silently
        under-counts the primary model in the quota ledger.
        """
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            out_dir = ws / "docs" / "reports" / "opencode_worker"
            manager = ow.OpenCodeWorkerManager(artifacts_dir=out_dir, workspace_root=ws, binary_path="/bin/sh")
            req = ow.OpenCodeJobRequest(
                job_id="oc-fo-usage",
                prompt="Diagnose root cause",
                model="opencode-go/deepseek-v4-pro",
                reasoning_effort="high",
                workspace_path=str(ws),
                failover_enabled=True,
                fallback_models=["opencode-go/mimo-v2.6-pro"],
            )
            p1 = _FakeProc(
                ["ignored"],
                stdout_bytes=_usage_jsonl(1000, 500, 0.0024).encode("utf-8"),
                stderr_bytes=b"HTTP 429 rate limit exceeded",
                rc=1,
            )
            p2 = _FakeProc(["ignored"], stdout_bytes=_usage_jsonl(1000, 500, 0.0024).encode("utf-8"), rc=0)

            # sleep is stubbed to keep the 5 x 0.05s failover jitter out of the suite runtime;
            # the pricing multiplier is pinned so the cost assertions stay deterministic.
            with mock.patch.object(ow.subprocess, "Popen", side_effect=[p1, p2]) as popen_mock, \
                 mock.patch.object(ow.time, "sleep", return_value=None), \
                 mock.patch("models.get_pricing_multiplier", return_value=1.0):
                res = manager.execute_job(req)

            self.assertEqual(popen_mock.call_count, 2)
            self.assertEqual(res.status, "completed")

            # Scalar totals are attempt1 + attempt2 (never last-attempt-only).
            self.assertEqual(res.input_tokens, 2000)
            self.assertEqual(res.output_tokens, 1000)
            self.assertEqual(res.cache_tokens, 0)
            self.assertEqual(res.reasoning_tokens, 0)
            self.assertEqual(res.total_tokens, 3000)
            self.assertEqual(
                res.tokens,
                {"input": 2000, "output": 1000, "cache": 0, "reasoning": 0, "total": 3000},
            )

            # Cost = attempt1 (deepseek-v4-pro $0.66/$1.98) + attempt2 (mimo-v2.6-pro $0.435/$0.87)
            self.assertEqual(len(res.attempt_usage), 2)
            a1, a2 = res.attempt_usage
            self.assertEqual(a1["cost_usd"], 0.0016)
            self.assertEqual(a2["cost_usd"], 0.0009)
            self.assertEqual(res.cost_usd, 0.0025)
            self.assertEqual(res.cost_usd, a1["cost_usd"] + a2["cost_usd"])
            self.assertEqual(res.cost["usd"], 0.0025)
            self.assertAlmostEqual(res.cli_reported_cost_usd, 0.0048, places=9)

            # Audit trail: final model is the peer, both attempts stay attributable per model.
            self.assertEqual(res.model, "opencode-go/mimo-v2.6-pro")
            self.assertEqual(res.attempt_count, 2)
            self.assertEqual(res.failover_from_model, "opencode-go/deepseek-v4-pro")
            self.assertEqual(res.failover_reason, "rate_limit")
            self.assertEqual(
                (a1["attempt"], a1["model"], a1["status"]),
                (1, "opencode-go/deepseek-v4-pro", "failed"),
            )
            self.assertEqual((a1["input_tokens"], a1["output_tokens"], a1["total_tokens"]), (1000, 500, 1500))
            self.assertIn("429", a1["error"] or "")
            self.assertEqual(
                (a2["attempt"], a2["model"], a2["status"]),
                (2, "opencode-go/mimo-v2.6-pro", "completed"),
            )
            self.assertEqual((a2["input_tokens"], a2["output_tokens"], a2["total_tokens"]), (1000, 500, 1500))
            self.assertIsNone(a2["error"])
            self.assertTrue(res.artifact_path)

    def test_cancel_during_failover_jitter_preserves_audit_trail_and_attempt1_usage(self):
        """REV-03: cancelling inside the pre-attempt-2 window keeps attempt-1 usage + audit trail.

        Attempt 1 already billed 1000 in / 500 out before the rate-limit classification picked
        a peer, so the cancelled result must keep those tokens/cost and report attempt_count 2
        with `failover_from_model` set. Without the fix a zeroed synthetic result is returned
        (0 tokens, attempt_count 1, no failover fields) and the spend disappears.
        """
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            out_dir = ws / "docs" / "reports" / "opencode_worker"
            manager = ow.OpenCodeWorkerManager(artifacts_dir=out_dir, workspace_root=ws, binary_path="/bin/sh")
            req = ow.OpenCodeJobRequest(
                job_id="oc-fo-cancel",
                prompt="Diagnose root cause",
                model="opencode-go/deepseek-v4-pro",
                reasoning_effort="high",
                workspace_path=str(ws),
                failover_enabled=True,
                fallback_models=["opencode-go/mimo-v2.6-pro"],
            )
            cancel_ev = threading.Event()
            p1 = _FakeProc(
                ["ignored"],
                stdout_bytes=_usage_jsonl(1000, 500, 0.0024).encode("utf-8"),
                stderr_bytes=b"HTTP 429 rate limit exceeded",
                rc=1,
            )
            p2 = _FakeProc(["ignored"], stdout_bytes=_usage_jsonl(1000, 500, 0.0024).encode("utf-8"), rc=0)

            def _cancel_during_jitter(_secs):
                cancel_ev.set()  # the cancel lands inside the failover jitter window

            with mock.patch.object(ow.subprocess, "Popen", side_effect=[p1, p2]) as popen_mock, \
                 mock.patch.object(ow.time, "sleep", side_effect=_cancel_during_jitter), \
                 mock.patch("models.get_pricing_multiplier", return_value=1.0):
                res = manager.execute_job(req, cancel_event=cancel_ev)

            self.assertEqual(popen_mock.call_count, 1)  # attempt 2 is never spawned
            self.assertEqual(res.status, "cancelled")
            self.assertEqual(res.input_tokens, 1000)
            self.assertEqual(res.output_tokens, 500)
            self.assertEqual(res.total_tokens, 1500)
            self.assertEqual(
                res.tokens,
                {"input": 1000, "output": 500, "cache": 0, "reasoning": 0, "total": 1500},
            )
            self.assertEqual(res.cost_usd, 0.0016)  # attempt-1 spend preserved, not zeroed
            self.assertEqual(res.attempt_count, 2)
            self.assertEqual(res.failover_from_model, "opencode-go/deepseek-v4-pro")
            self.assertEqual(res.failover_reason, "rate_limit")
            self.assertEqual(res.model, "opencode-go/mimo-v2.6-pro")
            self.assertEqual(len(res.attempt_usage), 1)
            a1 = res.attempt_usage[0]
            self.assertEqual(
                (a1["attempt"], a1["model"], a1["status"]),
                (1, "opencode-go/deepseek-v4-pro", "failed"),
            )
            self.assertEqual((a1["input_tokens"], a1["output_tokens"], a1["total_tokens"]), (1000, 500, 1500))
            self.assertEqual(a1["cost_usd"], 0.0016)
            self.assertIn("cancel", (res.error or "").lower())


class _StubOpenCodeManager:
    """Deterministic in-process stand-in for OpenCodeWorkerManager used by server/CLI tests."""

    def __init__(self, wait_on_cancel: bool = False) -> None:
        self.wait_on_cancel = wait_on_cancel
        self.captured_requests = []
        self.calls = []
        self._lock = threading.Lock()

    def get_status(self, queue_depth: int = 0) -> dict:
        return {
            "available": True,
            "ready": True,
            "binary": "/usr/local/bin/opencode",
            "version": "opencode v9.9.9-test",
            "max_concurrency": 4,
            "active_count": 0,
            "available_slots": 4,
            "active_job_ids": [],
            "models_count": len(OPENCODE_MODELS),
            "discovered_models": [],
            "discovered_models_count": 0,
            "queue_depth": queue_depth,
            "lock_busy": False,
            "pool_busy": False,
            "warnings": [],
            "remediation_steps": [],
            "supported_models": sorted(OPENCODE_MODELS.keys()),
            "allowance": get_opencode_allowance_summary(),
            "allowance_totals": get_opencode_allowance_totals(),
        }

    def execute_job(self, request, cancel_event=None):
        with self._lock:
            self.captured_requests.append(request)
            self.calls.append(request.job_id)
        if self.wait_on_cancel:
            deadline = time.monotonic() + 5.0
            while time.monotonic() < deadline:
                if cancel_event is not None and cancel_event.is_set():
                    return ow.OpenCodeJobResult(
                        job_id=request.job_id,
                        status="cancelled",
                        model=request.model,
                        provider_model=request.provider_model,
                        reasoning_effort=request.reasoning_effort,
                        execution_mode="opencode_cli",
                        duration_ms=25,
                        workspace_path=request.workspace_path,
                        error="OpenCode job cancelled by user",
                    )
                time.sleep(0.02)
            return ow.OpenCodeJobResult(
                job_id=request.job_id,
                status="timed_out",
                model=request.model,
                provider_model=request.provider_model,
                reasoning_effort=request.reasoning_effort,
                execution_mode="opencode_cli",
                duration_ms=5000,
                workspace_path=request.workspace_path,
                error="Stub timed out waiting for cancel",
            )

        return ow.OpenCodeJobResult(
            job_id=request.job_id,
            status="completed",
            model=request.model,
            provider_model=request.provider_model,
            reasoning_effort=request.reasoning_effort,
            execution_mode="opencode_cli",
            artifact_path="docs/reports/opencode_worker/stub.md",
            summary_excerpt="Stub OpenCode output OK",
            raw_char_count=23,
            duration_ms=42,
            input_tokens=1000,
            output_tokens=200,
            cache_tokens=100,
            reasoning_tokens=50,
            total_tokens=1350,
            cost_usd=0.0003,
            cost_vnd=8,
            saved_usd=0.0001,
            saved_vnd=3,
            pricing_multiplier=1.0,
            cli_reported_cost_usd=0.0003,
            tokens={"input": 1000, "output": 200, "cache": 100, "reasoning": 50, "total": 1350},
            cost={
                "usd": 0.0003,
                "vnd": 8,
                "saved_usd": 0.0001,
                "saved_vnd": 3,
                "pricing_multiplier": 1.0,
            },
            session_id="ses_stub",
            exit_code=0,
            workspace_path=request.workspace_path,
            error=None,
            reasoning="",
            text="Stub OpenCode output OK",
        )


class TestOpenCodeServerRESTAndCLI(unittest.TestCase):
    """4. Ephemeral server REST endpoints, FIFO dispatch/cancel, SDK and CLI."""

    @classmethod
    def setUpClass(cls):
        cls.temp_dir = tempfile.TemporaryDirectory()
        cls.db_path = os.path.join(cls.temp_dir.name, "opencode_server_test.db")
        cls.env_patcher = mock.patch.dict(
            os.environ,
            {"ORCHESTRATOR_WORKSPACE": cls.temp_dir.name},
            clear=False,
        )
        cls.env_patcher.start()

        cls.original_db = GLOBAL_STORE.db_path
        cls.original_ws = GLOBAL_STORE._explicit_workspace_root
        cls.original_mgr = GLOBAL_STORE._opencode_manager
        GLOBAL_STORE.db_path = cls.db_path
        GLOBAL_STORE.workspace_root = cls.temp_dir.name
        GLOBAL_STORE._opencode_manager = None
        GLOBAL_STORE._init_db()
        GLOBAL_STORE.reset()

        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), OrchestratorHandler)
        cls.port = cls.server.server_address[1]
        cls.base_url = f"http://127.0.0.1:{cls.port}"
        cls.server_thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.server_thread.start()
        time.sleep(0.1)

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.server_thread.join(timeout=2.0)
        GLOBAL_STORE.reset()
        GLOBAL_STORE.db_path = cls.original_db
        GLOBAL_STORE.workspace_root = cls.original_ws
        GLOBAL_STORE._opencode_manager = cls.original_mgr
        cls.env_patcher.stop()
        cls.temp_dir.cleanup()

    def setUp(self):
        GLOBAL_STORE.reset()
        GLOBAL_STORE._opencode_manager = None
        GLOBAL_STORE._opencode_status_cache_ts = 0.0
        GLOBAL_STORE._opencode_status_cache_val = None

    def _request(self, method: str, path: str, payload=None, headers=None):
        data = json.dumps(payload).encode("utf-8") if payload is not None else None
        req_headers = {"Content-Type": "application/json"} if payload is not None else {}
        if headers:
            req_headers.update(headers)
        req = urllib.request.Request(f"{self.base_url}{path}", data=data, headers=req_headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                ct = resp.headers.get("Content-Type", "")
                raw = resp.read().decode("utf-8")
                body = json.loads(raw) if "application/json" in ct else raw
                return resp.status, ct, body
        except urllib.error.HTTPError as err:
            try:
                ct = err.headers.get("Content-Type", "")
                raw = err.read().decode("utf-8", errors="replace")
                body = json.loads(raw) if "application/json" in ct and raw else raw
                return err.code, ct, body
            finally:
                err.close()

    def _wait_job(self, job_id: str, expected_statuses, timeout: float = 6.0) -> dict:
        deadline = time.monotonic() + timeout
        last = None
        while time.monotonic() < deadline:
            last = GLOBAL_STORE.get_opencode_job(job_id)
            if last and last.get("status") in expected_statuses:
                return last
            time.sleep(0.02)
        self.fail(f"Job {job_id} did not reach {expected_statuses}; last={last}")

    def _wait_until(self, predicate, timeout: float = 6.0, what: str = "condition") -> None:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if predicate():
                return
            time.sleep(0.02)
        self.fail(f"Timed out waiting for {what}")

    def test_status_models_router_and_allocate_endpoints(self):
        stub = _StubOpenCodeManager()
        with mock.patch.object(GLOBAL_STORE, "_get_opencode_manager", return_value=stub), \
             mock.patch("router.get_pricing_multiplier", return_value=1.0):
            st, _, status = self._request("GET", "/api/opencode/status")
            self.assertEqual(st, 200)
            self.assertEqual(status["status"], "ok")
            self.assertTrue(status["opencode"]["ready"])
            self.assertTrue(status["opencode"]["available"])
            self.assertEqual(status["opencode"]["models_count"], 18)
            self.assertEqual(status["opencode"]["max_concurrency"], 4)
            self.assertEqual(status["opencode_share"]["target_share"], 0.45)
            self.assertEqual(status["allowance_totals"]["model_count"], 18)
            self.assertGreater(status["allowance_totals"]["total_monthly_usd"], 0.0)
            self.assertEqual(set(status["allowance"]), set(OPENCODE_MODELS))
            self.assertIn("jobs_total", status["metrics"])
            self.assertIn("cost_usd", status["metrics"])
            self.assertEqual(status["workspace_root"], os.path.realpath(self.temp_dir.name))

            st, _, models_res = self._request("GET", "/api/models")
            self.assertEqual(st, 200)
            self.assertEqual(len(models_res["models"]), 3)
            self.assertEqual(len(models_res["opencode_models"]), 18)
            self.assertEqual(models_res["opencode_default_model"], "opencode-go/deepseek-v4.1-flash")
            self.assertEqual(models_res["opencode_allowance_totals"]["model_count"], 18)
            self.assertEqual(set(models_res["opencode_allowance"]), set(OPENCODE_MODELS))

            # Explicit OpenCode routing via /api/router/recommend
            st, _, rec = self._request("POST", "/api/router/recommend", {
                "agent_type": "spec-engineer",
                "complexity": "high",
                "desktop_available": False,
                "opencode_available": True,
            })
            self.assertEqual(st, 200)
            self.assertEqual(rec["recommendation"]["model"], "opencode-go/glm-5.4")
            self.assertEqual(rec["recommendation"]["execution_mode"], "opencode_cli")
            self.assertEqual(rec["opencode_routing_context"]["detection_source"], "explicit")
            self.assertTrue(rec["opencode_routing_context"]["opencode_available"])

            st, _, rec_busy = self._request("POST", "/api/router/recommend", {
                "agent_type": "spec-engineer",
                "complexity": "high",
                "desktop_available": False,
                "opencode_available": True,
                "opencode_queue_busy": True,
            })
            self.assertEqual(st, 200)
            self.assertEqual(rec_busy["recommendation"]["model"], "gemini-4-neon")
            self.assertEqual(rec_busy["recommendation"]["opencode_spillover_reason"], "queue_busy")

            # /api/router/allocate-dag apply=True persists OpenCode allocations
            st, _, alloc = self._request("POST", "/api/router/allocate-dag", {
                "tasks": [
                    {"task_id": "API-OC-BLD", "agent_type": "builder", "complexity": "medium", "file_count": 5},
                    {"task_id": "API-OC-TEST", "agent_type": "test-engineer", "complexity": "medium"},
                    {"task_id": "API-OC-SEC", "agent_type": "security-auditor", "complexity": "critical"},
                ],
                "desktop_available": False,
                "opencode_available": True,
                "opencode_target_share": 0.35,
                "budget_mode": "opencode_only",
                "apply": True,
            })
            self.assertEqual(st, 200)
            self.assertEqual(alloc["status"], "ok")
            self.assertTrue(alloc["applied"])
            self.assertEqual(alloc["applied_count"], 3)
            by_id = {a["task_id"]: a for a in alloc["allocations"]}
            self.assertEqual(by_id["API-OC-BLD"]["execution_mode"], "opencode_cli")
            self.assertEqual(by_id["API-OC-BLD"]["provider"], "opencode-go")
            self.assertEqual(by_id["API-OC-BLD"]["model"], "opencode-go/deepseek-v4.1-flash")
            self.assertIsNotNone(by_id["API-OC-BLD"]["go_allowance_usd"])
            self.assertEqual(by_id["API-OC-TEST"]["model"], "opencode-go/hy4-flash")
            self.assertEqual(by_id["API-OC-SEC"]["execution_mode"], "api")
            self.assertEqual(by_id["API-OC-SEC"]["model"], "gemini-4-carbon")
            self.assertIn("opencode_share", alloc)

            st, _, state = self._request("GET", "/api/state")
            self.assertEqual(st, 200)
            tasks_by_id = {t["task_id"]: t for t in state["tasks"]}
            self.assertEqual(tasks_by_id["API-OC-BLD"]["model"], "opencode-go/deepseek-v4.1-flash")
            self.assertEqual(state["opencode"]["opencode_share"]["opencode_tasks"], 2)

    def test_dispatch_redaction_jobs_state_analytics_audit(self):
        stub = _StubOpenCodeManager()
        with mock.patch.object(GLOBAL_STORE, "_get_opencode_manager", return_value=stub):
            # Async dispatch defaults to hy4-flash default effort=high
            st, _, disp = self._request("POST", "/api/opencode/dispatch", {
                "prompt": "Say OK",
                "model": "opencode-go/hy4-flash",
                "job_id": "oc-api-1",
                "task_id": "TASK-OC-1",
                "workspace_path": self.temp_dir.name,
            })
            self.assertEqual(st, 202)
            self.assertEqual(disp["status"], "queued")
            self.assertEqual(disp["job"]["job_id"], "oc-api-1")
            self.assertEqual(disp["job"]["reasoning_effort"], "high")
            self.assertEqual(disp["job"]["provider_model"], "opencode-go/hy4-flash")
            done = self._wait_job("oc-api-1", {"completed"})
            self.assertEqual(done["status"], "completed")
            self.assertEqual(done["execution_mode"], "opencode_cli")
            self.assertEqual(done["tokens"]["total"], 1350)
            self.assertEqual(done["cost_usd"], 0.0003)
            self.assertEqual(done["artifact_path"], "docs/reports/opencode_worker/stub.md")
            self.assertEqual(done["summary_excerpt"], "Stub OpenCode output OK")
            self.assertEqual(done["task_id"], "TASK-OC-1")

            st, _, jobs_res = self._request("GET", "/api/opencode/jobs?status=completed&limit=10")
            self.assertEqual(st, 200)
            self.assertEqual(jobs_res["status"], "ok")
            self.assertTrue(any(j["job_id"] == "oc-api-1" for j in jobs_res["jobs"]))
            self.assertGreaterEqual(jobs_res["summary"]["total"], 1)
            self.assertGreaterEqual(jobs_res["summary"]["completed"], 1)
            self.assertGreater(jobs_res["summary"]["total_cost_usd"], 0.0)

            st, _, job_res = self._request("GET", "/api/opencode/jobs/oc-api-1")
            self.assertEqual(st, 200)
            self.assertEqual(job_res["job"]["job_id"], "oc-api-1")

            st, _, state = self._request("GET", "/api/state")
            self.assertEqual(st, 200)
            self.assertTrue(any(j["job_id"] == "oc-api-1" for j in state["opencode_jobs"]))
            self.assertGreaterEqual(state["metrics"]["opencode_jobs_total"], 1)
            self.assertGreaterEqual(state["metrics"]["opencode_jobs_completed"], 1)
            self.assertGreater(state["metrics"]["opencode_cost_usd"], 0.0)
            self.assertGreater(state["metrics"]["opencode_tokens_total"], 0)
            self.assertIn("opencode_jobs_failed", state["metrics"])
            self.assertIn("opencode_share", state["opencode"])

            st, _, analytics = self._request("GET", "/api/analytics/models")
            self.assertEqual(st, 200)
            self.assertGreaterEqual(analytics["summary"]["opencode_jobs_count"], 1)
            self.assertGreater(analytics["summary"]["opencode_cost_usd"], 0.0)
            self.assertIn("opencode-go/hy4-flash", analytics["models"])
            self.assertGreaterEqual(analytics["models"]["opencode-go/hy4-flash"]["job_count"], 1)
            self.assertIn("opencode_share", analytics)

            st, _, audit_json = self._request("GET", "/api/audit/export?format=json")
            self.assertEqual(st, 200)
            self.assertGreaterEqual(audit_json["opencode_jobs_count"], 1)
            self.assertTrue(any(j["job_id"] == "oc-api-1" for j in audit_json["opencode_jobs"]))
            st, ct, audit_md = self._request("GET", "/api/audit/export?format=markdown")
            self.assertEqual(st, 200)
            self.assertIn("text/markdown", ct)
            self.assertIn("OpenCode Go CLI Execution Ledger", audit_md)
            self.assertIn("oc-api-1", audit_md)

            # Strict secrets policy rejects and never invokes worker
            token = "ghp_" + "QwErTy1234567890" * 2 + "QwErTy1234"
            calls_before = len(stub.calls)
            st, _, rejected = self._request("POST", "/api/opencode/dispatch", {
                "prompt": f"Deploy with {token}",
                "model": "opencode-go/glm-5.3",
                "job_id": "oc-api-reject",
                "strict_secrets": True,
                "redact_secrets": True,
            })
            self.assertEqual(st, 200)
            self.assertEqual(rejected["status"], "rejected_secrets")
            self.assertEqual(rejected["job"]["status"], "rejected_secrets")
            self.assertGreaterEqual(rejected["job"]["redaction_count"], 1)
            self.assertEqual(len(stub.calls), calls_before)

            # Normal mode redacts before the request reaches the worker; sync dispatch returns 200
            st, _, sync_res = self._request("POST", "/api/opencode/dispatch", {
                "prompt": f"Token: {token}",
                "model": "opencode-go/glm-5.3",
                "reasoning_effort": "max",
                "job_id": "oc-api-sync",
                "async_mode": False,
                "redact_secrets": True,
            })
            self.assertEqual(st, 200)
            self.assertEqual(sync_res["status"], "ok")
            self.assertEqual(sync_res["job"]["status"], "completed")
            self.assertEqual(sync_res["job"]["reasoning_effort"], "max")
            self.assertGreaterEqual(sync_res["job"]["redaction_count"], 1)
            sent = [r for r in stub.captured_requests if r.job_id == "oc-api-sync"][0]
            self.assertNotIn(token, sent.prompt)
            self.assertIn("[REDACTED:GITHUB_TOKEN]", sent.prompt)

            # Validation errors
            for payload in (
                {"prompt": ""},
                {"prompt": "x", "model": "opencode-go/not-a-model"},
                {"prompt": "x", "model": "opencode-go/hy4-flash", "reasoning_effort": "low"},
                {"prompt": "x", "model": "opencode-go/glm-5.3", "timeout_sec": 0},
                {"prompt": "x", "model": "opencode-go/glm-5.3", "timeout_sec": 9999},
                {"prompt": "x", "model": "opencode-go/glm-5.3", "output_path": "../escape.md"},
                {"prompt": "x", "model": "opencode-go/glm-5.3", "workspace_path": "/"},
                {"prompt": "x", "model": "opencode-go/glm-5.3", "job_id": "bad id!"},
            ):
                with self.subTest(payload=payload):
                    st, _, err = self._request("POST", "/api/opencode/dispatch", payload)
                    self.assertEqual(st, 400)
                    self.assertIn("error", err)

    def test_cancel_endpoints_and_access_guards(self):
        stub = _StubOpenCodeManager(wait_on_cancel=True)
        with mock.patch.object(GLOBAL_STORE, "_get_opencode_manager", return_value=stub):
            st, _, disp = self._request("POST", "/api/opencode/dispatch", {
                "prompt": "Long running job",
                "model": "opencode-go/glm-5.3",
                "job_id": "oc-cancel-1",
            })
            self.assertEqual(st, 202)
            self._wait_job("oc-cancel-1", {"running", "queued"})
            self._wait_job("oc-cancel-1", {"running"})
            st, _, cancel_res = self._request("POST", "/api/opencode/cancel", {"job_id": "oc-cancel-1"})
            self.assertEqual(st, 200)
            self.assertEqual(cancel_res["status"], "ok")
            self.assertEqual(cancel_res["job"]["status"], "cancelled")
            self._wait_job("oc-cancel-1", {"cancelled"})

            st, _, disp2 = self._request("POST", "/api/opencode/dispatch", {
                "prompt": "Second long running job",
                "model": "opencode-go/hy4-flash",
                "job_id": "oc-cancel-2",
            })
            self.assertEqual(st, 202)
            self._wait_job("oc-cancel-2", {"running"})
            st, _, cancel_res2 = self._request("POST", "/api/opencode/jobs/oc-cancel-2/cancel", {})
            self.assertEqual(st, 200)
            self.assertEqual(cancel_res2["job"]["status"], "cancelled")
            self._wait_job("oc-cancel-2", {"cancelled"})

            st, _, missing = self._request("POST", "/api/opencode/cancel", {"job_id": "oc-does-not-exist"})
            self.assertEqual(st, 404)
            self.assertIn("error", missing)
            st, _, missing_job = self._request("GET", "/api/opencode/jobs/oc-does-not-exist")
            self.assertEqual(st, 404)

            # Content-Type guard
            req_no_ct = urllib.request.Request(
                f"{self.base_url}/api/opencode/dispatch",
                data=json.dumps({"prompt": "x"}).encode("utf-8"),
                headers={"Content-Type": "text/plain"},
                method="POST",
            )
            with self.assertRaises(urllib.error.HTTPError) as ctx:
                urllib.request.urlopen(req_no_ct, timeout=5)
            self.assertEqual(ctx.exception.code, 415)
            ctx.exception.close()

            # Cross-origin guard
            st, _, forbidden = self._request(
                "POST", "/api/opencode/dispatch",
                {"prompt": "x"},
                headers={"Origin": "https://evil.example"},
            )
            self.assertEqual(st, 403)
            self.assertIn("error", forbidden)

    def test_sdk_and_cli_opencode_integration(self):
        # SDK flow with a controllable worker so status/jobs/cancel are all exercised.
        stub_wait = _StubOpenCodeManager(wait_on_cancel=True)
        with mock.patch.object(GLOBAL_STORE, "_get_opencode_manager", return_value=stub_wait):
            client = OrchestratorClient(base_url=self.base_url)
            status = client.opencode_status()
            self.assertEqual(status["status"], "ok")
            self.assertTrue(status["opencode"]["ready"])

            disp = client.opencode_dispatch(
                prompt="SDK pending job",
                model="opencode-go/glm-5.3",
                reasoning_effort="max",
                task_id="SDK-OC-1",
                job_id="oc-sdk-cancel",
                workspace_path=self.temp_dir.name,
                async_mode=True,
            )
            self.assertEqual(disp["status"], "queued")
            self._wait_job("oc-sdk-cancel", {"running"})
            jobs = client.opencode_jobs(job_id="oc-sdk-cancel")
            self.assertEqual(jobs["status"], "ok")
            self.assertEqual(jobs["jobs"][0]["job_id"], "oc-sdk-cancel")
            cancel = client.opencode_cancel("oc-sdk-cancel")
            self.assertEqual(cancel["status"], "ok")
            self.assertEqual(cancel["job"]["status"], "cancelled")

        # Completed SDK dispatch + allocate_dag + 3-channel preflight directives
        stub_fast = _StubOpenCodeManager()
        offline_desktop = {
            "status": "ok",
            "desktop": {
                "ready": False,
                "app_detected": False,
                "driver_name": "mock",
                "permissions": {"accessibility": "denied", "screen_lock": "unlocked"},
                "warnings": [],
            },
            "desktop_share": {"desktop_ready": False, "target_share": 0.60, "current_share": 0.0, "eligible_tasks": 0},
        }
        with mock.patch.object(GLOBAL_STORE, "_get_opencode_manager", return_value=stub_fast), \
             mock.patch.object(GLOBAL_STORE, "get_desktop_status", return_value=offline_desktop):
            client = OrchestratorClient(base_url=self.base_url)
            sync = client.opencode_dispatch(
                prompt="SDK sync job",
                model="opencode-go/glm-5.3-flash",
                job_id="oc-sdk-sync",
                async_mode=False,
                workspace_path=self.temp_dir.name,
            )
            self.assertEqual(sync["status"], "ok")
            self.assertEqual(sync["job"]["status"], "completed")
            self.assertEqual(sync["job"]["model"], "opencode-go/glm-5.3-flash")

            alloc = client.allocate_dag(
                tasks=[{"task_id": "SDK-ALLOC-1", "agent_type": "test-engineer", "complexity": "medium"}],
                desktop_available=False,
                opencode_available=True,
                opencode_model="opencode-go/hy4-flash",
                budget_mode="opencode_only",
            )
            self.assertEqual(alloc["status"], "ok")
            self.assertEqual(alloc["allocations"][0]["model"], "opencode-go/hy4-flash")
            self.assertEqual(alloc["allocations"][0]["execution_mode"], "opencode_cli")

            pf = client.preflight(
                auto_start=False,
                workspace=".",
                no_desktop=True,
                opencode_available=True,
                target_opencode_share=0.45,
            )
            self.assertEqual(pf["status"], "ok")
            self.assertEqual(pf["execution_mode"], "HYBRID_OPENCODE")
            self.assertTrue(pf["opencode_ready"])
            self.assertIsNotNone(pf["directives"]["channel_c"])
            self.assertEqual(pf["directives"]["channel_c"]["engine"], "opencode_cli")
            self.assertEqual(pf["directives"]["channel_c"]["target_share"], 0.45)
            pf_text = format_preflight_text(pf)
            self.assertIn("CHANNEL C", pf_text)
            self.assertIn("opencode", pf_text.lower())

        # CLI subprocess commands
        cli_path = str(ORCH_DIR / "client.py")
        stub_cli = _StubOpenCodeManager(wait_on_cancel=True)
        with mock.patch.object(GLOBAL_STORE, "_get_opencode_manager", return_value=stub_cli):
            proc_status = subprocess.run(
                [sys.executable, cli_path, "--url", self.base_url, "opencode-status", "--json"],
                capture_output=True, text=True, check=True,
            )
            status_json = json.loads(proc_status.stdout)
            self.assertEqual(status_json["status"], "ok")
            self.assertTrue(status_json["opencode"]["ready"])

            proc_disp = subprocess.run(
                [
                    sys.executable, cli_path, "--url", self.base_url, "opencode-dispatch",
                    "--prompt", "CLI async prompt",
                    "--model", "opencode-go/glm-5.3",
                    "--reasoning-effort", "max",
                    "--job-id", "oc-cli-cancel",
                    "--json",
                ],
                capture_output=True, text=True, check=True,
            )
            disp_json = json.loads(proc_disp.stdout)
            self.assertEqual(disp_json["status"], "queued")
            self.assertEqual(disp_json["job"]["job_id"], "oc-cli-cancel")
            self._wait_job("oc-cli-cancel", {"running"})

            proc_cancel = subprocess.run(
                [
                    sys.executable, cli_path, "--url", self.base_url, "opencode-cancel",
                    "--job-id", "oc-cli-cancel", "--json",
                ],
                capture_output=True, text=True, check=True,
            )
            cancel_json = json.loads(proc_cancel.stdout)
            self.assertEqual(cancel_json["status"], "ok")
            self.assertEqual(cancel_json["job"]["status"], "cancelled")

            proc_jobs = subprocess.run(
                [
                    sys.executable, cli_path, "--url", self.base_url, "opencode-jobs",
                    "--job-id", "oc-cli-cancel", "--json",
                ],
                capture_output=True, text=True, check=True,
            )
            jobs_json = json.loads(proc_jobs.stdout)
            self.assertEqual(jobs_json["status"], "ok")
            self.assertTrue(any(j["job_id"] == "oc-cli-cancel" for j in jobs_json["jobs"]))

        # Router/CLI flags with OpenCode enabled -> expected model; sync CLI dispatch completes
        stub_cli2 = _StubOpenCodeManager()
        with mock.patch.object(GLOBAL_STORE, "_get_opencode_manager", return_value=stub_cli2):
            proc_rec = subprocess.run(
                [
                    sys.executable, cli_path, "--url", self.base_url, "recommend",
                    "--agent", "spec-engineer", "--complexity", "high",
                    "--no-desktop", "--opencode-available", "--json",
                ],
                capture_output=True, text=True, check=True,
            )
            rec_json = json.loads(proc_rec.stdout)
            self.assertEqual(rec_json["recommendation"]["model"], "opencode-go/glm-5.4")
            self.assertEqual(rec_json["recommendation"]["execution_mode"], "opencode_cli")

            proc_sync = subprocess.run(
                [
                    sys.executable, cli_path, "--url", self.base_url, "opencode-dispatch",
                    "--prompt", "CLI sync prompt",
                    "--model", "opencode-go/hy4-flash",
                    "--reasoning-effort", "none",
                    "--job-id", "oc-cli-sync",
                    "--no-workspace", "--sync", "--json",
                ],
                capture_output=True, text=True, check=True,
            )
            sync_json = json.loads(proc_sync.stdout)
            self.assertEqual(sync_json["status"], "ok")
            self.assertEqual(sync_json["job"]["status"], "completed")
            self.assertEqual(sync_json["job"]["reasoning_effort"], "none")

            proc_models = subprocess.run(
                [sys.executable, cli_path, "--url", self.base_url, "models", "--json"],
                capture_output=True, text=True, check=True,
            )
            models_json = json.loads(proc_models.stdout)
            self.assertIn("opencode_models", models_json)
            self.assertEqual(len(models_json["opencode_models"]), 18)
            self.assertEqual(models_json["opencode_default_model"], "opencode-go/deepseek-v4.1-flash")

            # Non-zero allowance summary text output in models and opencode-status
            proc_models_txt = subprocess.run(
                [sys.executable, cli_path, "--url", self.base_url, "models", "--format", "text"],
                capture_output=True, text=True, check=True,
            )
            self.assertIn("18 curated models", proc_models_txt.stdout)
            self.assertNotIn("$0.00/month", proc_models_txt.stdout)

            proc_status_txt = subprocess.run(
                [sys.executable, cli_path, "--url", self.base_url, "opencode-status", "--format", "text"],
                capture_output=True, text=True, check=True,
            )
            self.assertIn("18 curated models", proc_status_txt.stdout)
            self.assertNotIn("$0.00/month", proc_status_txt.stdout)
            self.assertIn("0/4 active slots", proc_status_txt.stdout)

    def test_server_parallel_pool_overlap_and_cancel_isolation(self):
        class _ConcurrentStub(_StubOpenCodeManager):
            def __init__(self):
                super().__init__()
                self.barrier = threading.Barrier(2, timeout=4.0)
                self.cur = 0
                self.max_seen = 0

            def execute_job(self, request, cancel_event=None):
                with self._lock:
                    self.cur += 1
                    self.max_seen = max(self.max_seen, self.cur)
                try:
                    self.barrier.wait()
                except threading.BrokenBarrierError:
                    pass
                time.sleep(0.05)
                with self._lock:
                    self.cur -= 1
                return super().execute_job(request, cancel_event=cancel_event)

        stub = _ConcurrentStub()
        with mock.patch.object(GLOBAL_STORE, "_get_opencode_manager", return_value=stub):
            st1, _, _ = self._request("POST", "/api/opencode/dispatch", {
                "prompt": "Overlap 1",
                "model": "opencode-go/hy4-flash",
                "job_id": "oc-srv-ov-1",
                "workspace_path": self.temp_dir.name,
            })
            st2, _, _ = self._request("POST", "/api/opencode/dispatch", {
                "prompt": "Overlap 2",
                "model": "opencode-go/gpt-6-luna",
                "job_id": "oc-srv-ov-2",
                "workspace_path": self.temp_dir.name,
            })
            self.assertEqual(st1, 202)
            self.assertEqual(st2, 202)
            done1 = self._wait_job("oc-srv-ov-1", {"completed"})
            done2 = self._wait_job("oc-srv-ov-2", {"completed"})
            self.assertEqual(done1["status"], "completed")
            self.assertEqual(done2["status"], "completed")
            self.assertGreaterEqual(stub.max_seen, 2)

        # Cancel 1 running job while sibling job completes
        class _SelectiveCancelStub(_StubOpenCodeManager):
            def __init__(self):
                super().__init__()
                self.started = threading.Barrier(2, timeout=4.0)
                self.release = threading.Event()

            def execute_job(self, request, cancel_event=None):
                try:
                    self.started.wait()
                except threading.BrokenBarrierError:
                    pass
                if request.job_id == "oc-srv-can-1":
                    deadline = time.monotonic() + 4.0
                    while time.monotonic() < deadline:
                        if cancel_event is not None and cancel_event.is_set():
                            return ow.OpenCodeJobResult(
                                job_id=request.job_id,
                                status="cancelled",
                                model=request.model,
                                provider_model=request.provider_model,
                                reasoning_effort=request.reasoning_effort,
                                error="Cancelled by test",
                            )
                        time.sleep(0.02)
                self.release.wait(timeout=4.0)
                return super().execute_job(request, cancel_event=cancel_event)

        can_stub = _SelectiveCancelStub()
        with mock.patch.object(GLOBAL_STORE, "_get_opencode_manager", return_value=can_stub):
            self._request("POST", "/api/opencode/dispatch", {
                "prompt": "Cancel target",
                "model": "opencode-go/hy4-flash",
                "job_id": "oc-srv-can-1",
                "workspace_path": self.temp_dir.name,
            })
            self._request("POST", "/api/opencode/dispatch", {
                "prompt": "Survivor",
                "model": "opencode-go/hy4-flash",
                "job_id": "oc-srv-can-2",
                "workspace_path": self.temp_dir.name,
            })
            self._wait_job("oc-srv-can-1", {"running"})
            self._wait_job("oc-srv-can-2", {"running"})
            st_c, _, _ = self._request("POST", "/api/opencode/cancel", {"job_id": "oc-srv-can-1"})
            self.assertEqual(st_c, 200)
            can_stub.release.set()
            r1 = self._wait_job("oc-srv-can-1", {"cancelled"})
            r2 = self._wait_job("oc-srv-can-2", {"completed"})
            self.assertEqual(r1["status"], "cancelled")
            self.assertEqual(r2["status"], "completed")

    def test_linked_task_sync_zero_double_count_and_monthly_spend(self):
        class _FailoverAwareStub(_StubOpenCodeManager):
            def execute_job(self, request, cancel_event=None):
                res = super().execute_job(request, cancel_event=cancel_event)
                if request.job_id == "oc-link-failover":
                    res.model = "opencode-go/glm-5.3"
                    res.provider_model = "opencode-go/glm-5.3"
                    res.attempt_count = 2
                    res.failover_from_model = request.model
                    res.failover_reason = "rate_limit"
                elif request.job_id == "oc-link-fail":
                    res.status = "failed"
                    res.error = "Execution failed"
                    res.artifact_path = None
                return res

        sub_q = GLOBAL_STORE.subscribe()
        try:
            GLOBAL_STORE.upsert_task(
                task_id="LINKED-OC-1",
                agent_type="builder",
                status="pending",
                progress=0,
                model="opencode-go/glm-5.4",
                complexity="medium",
                scope="Sync test",
            )
            GLOBAL_STORE.upsert_task(
                task_id="LINKED-OC-FAIL",
                agent_type="builder",
                status="pending",
                progress=0,
                model="opencode-go/glm-5.4",
                complexity="medium",
                scope="Fail sync test",
            )
            # Drain initial upsert SSE events
            while not sub_q.empty():
                sub_q.get_nowait()

            stub = _FailoverAwareStub()
            with mock.patch.object(GLOBAL_STORE, "_get_opencode_manager", return_value=stub):
                # 1. Linked task completion + failover fields
                st, _, sync_done = self._request("POST", "/api/opencode/dispatch", {
                    "prompt": "Run linked task",
                    "model": "opencode-go/glm-5.4",
                    "task_id": "LINKED-OC-1",
                    "job_id": "oc-link-failover",
                    "async_mode": False,
                    "workspace_path": self.temp_dir.name,
                })
                self.assertEqual(st, 200)
                self.assertEqual(sync_done["job"]["synced_to_task"], 1)
                self.assertEqual(sync_done["job"]["attempt_count"], 2)
                self.assertEqual(sync_done["job"]["failover_from_model"], "opencode-go/glm-5.4")
                self.assertEqual(sync_done["job"]["failover_reason"], "rate_limit")
                self.assertEqual(sync_done["job"]["model"], "opencode-go/glm-5.3")

                # Collect SSE events and confirm "task_update" (NOT "task_updated")
                sse_events = []
                while not sub_q.empty():
                    sse_events.append(sub_q.get_nowait())
                self.assertTrue(any("event: task_update\n" in ev for ev in sse_events))
                self.assertFalse(any("event: task_updated\n" in ev for ev in sse_events))

                st, _, state1 = self._request("GET", "/api/state")
                self.assertEqual(st, 200)
                t_map = {t["task_id"]: t for t in state1["tasks"]}
                linked_task = t_map["LINKED-OC-1"]
                self.assertEqual(linked_task["status"], "completed")
                self.assertEqual(linked_task["progress"], 100)
                self.assertEqual(linked_task["model"], "opencode-go/glm-5.3")
                self.assertEqual(linked_task["tokens"]["total"], 1350)
                self.assertIn("[opencode:oc-link-failover ->", linked_task["notes"])

                # Zero double-counting in metrics & analytics!
                # tasks table tracks input+output+cache = 1000+200+100 = 1300 (not 2600)
                self.assertEqual(state1["metrics"]["grand_total_tokens"], 1300)
                self.assertEqual(state1["metrics"]["opencode_tokens_total"], 1350)

                # 2. Unlinked job (task_id absent from tasks table) -> synced_to_task == 0, folded once
                st_u, _, unlinked = self._request("POST", "/api/opencode/dispatch", {
                    "prompt": "Run unlinked job",
                    "model": "opencode-go/hy4-flash",
                    "task_id": "ADHOC-NO-ROW",
                    "job_id": "oc-unlinked-1",
                    "async_mode": False,
                    "workspace_path": self.temp_dir.name,
                })
                self.assertEqual(st_u, 200)
                self.assertEqual(unlinked["job"]["synced_to_task"], 0)

                st, _, state2 = self._request("GET", "/api/state")
                self.assertEqual(st, 200)
                self.assertNotIn("ADHOC-NO-ROW", {t["task_id"] for t in state2["tasks"]})
                self.assertEqual(state2["metrics"]["grand_total_tokens"], 2600)
                self.assertEqual(state2["metrics"]["opencode_tokens_total"], 2700)

                st, _, analytics = self._request("GET", "/api/analytics/models")
                self.assertEqual(st, 200)
                self.assertNotEqual(analytics["summary"]["most_used_model"], "None")
                self.assertNotEqual(analytics["summary"]["highest_cost_model"], "None")
                self.assertEqual(analytics["models"]["opencode-go/glm-5.3"]["total_tokens"], 1350)
                self.assertEqual(analytics["models"]["opencode-go/hy4-flash"]["total_tokens"], 1350)

                # 3. Linked task failure transition
                st_f, _, fail_res = self._request("POST", "/api/opencode/dispatch", {
                    "prompt": "Fail linked",
                    "model": "opencode-go/glm-5.4",
                    "task_id": "LINKED-OC-FAIL",
                    "job_id": "oc-link-fail",
                    "async_mode": False,
                    "workspace_path": self.temp_dir.name,
                })
                self.assertEqual(st_f, 200)
                self.assertEqual(fail_res["job"]["status"], "failed")
                st, _, state3 = self._request("GET", "/api/state")
                t_fail = {t["task_id"]: t for t in state3["tasks"]}["LINKED-OC-FAIL"]
                self.assertEqual(t_fail["status"], "failed")

                # Monthly spend ledger tracks spend
                spend = GLOBAL_STORE.get_opencode_monthly_spend(plan="go")
                self.assertGreater(spend["spend_by_model"].get("opencode-go/glm-5.3", 0.0), 0.0)
                self.assertGreater(spend["spend_by_model"].get("opencode-go/hy4-flash", 0.0), 0.0)
        finally:
            GLOBAL_STORE.unsubscribe(sub_q)

    def test_cancel_running_linked_job_transfers_partial_tokens_once(self):
        """REV-02: cancelling a RUNNING linked job must move its tokens exactly once.

        The worker is still producing tokens when the cancel lands, so `synced_to_task` /
        `tokens_synced_to_task` must stay 0 until the terminal path actually transfers them.
        Fleet KPIs must then show the 1600 tokens once (no loss, no double count).
        """
        class _BlockingCancelStub(_StubOpenCodeManager):
            """Blocks until released, then reports the partial usage a cancelled job produced."""

            def __init__(self):
                super().__init__()
                self.started = threading.Event()
                self.release = threading.Event()

            def execute_job(self, request, cancel_event=None):
                with self._lock:
                    self.captured_requests.append(request)
                    self.calls.append(request.job_id)
                self.started.set()
                self.release.wait(timeout=10.0)
                return ow.OpenCodeJobResult(
                    job_id=request.job_id,
                    status="cancelled",
                    model=request.model,
                    provider_model=request.provider_model,
                    reasoning_effort=request.reasoning_effort,
                    execution_mode="opencode_cli",
                    duration_ms=25,
                    workspace_path=request.workspace_path,
                    error="Cancelled by test",
                    input_tokens=1000,
                    output_tokens=500,
                    cache_tokens=100,
                    reasoning_tokens=0,
                    total_tokens=1600,
                    cost_usd=0.0024,
                    cost_vnd=61,
                    saved_usd=0.0005,
                    saved_vnd=13,
                    pricing_multiplier=1.0,
                    cli_reported_cost_usd=0.0024,
                    tokens={"input": 1000, "output": 500, "cache": 100, "reasoning": 0, "total": 1600},
                    cost={"usd": 0.0024, "vnd": 61, "saved_usd": 0.0005, "saved_vnd": 13},
                    session_id="ses_cancel",
                    exit_code=0,
                )

        GLOBAL_STORE.upsert_task(
            task_id="REV02-T1",
            agent_type="builder",
            status="pending",
            progress=0,
            model="opencode-go/hy4-flash",
            complexity="medium",
            scope="Cancel while running",
        )
        stub = _BlockingCancelStub()
        with mock.patch.object(GLOBAL_STORE, "_get_opencode_manager", return_value=stub):
            GLOBAL_STORE.enqueue_opencode_job({
                "prompt": "Cancel me while running",
                "model": "opencode-go/hy4-flash",
                "task_id": "REV02-T1",
                "job_id": "oc-rev02-cancel",
                "async_mode": True,
                "workspace_path": self.temp_dir.name,
                "failover_enabled": False,
            })
            self.assertTrue(stub.started.wait(5.0), "worker never started the job")
            self._wait_job("oc-rev02-cancel", {"running"})

            GLOBAL_STORE.cancel_opencode_job("oc-rev02-cancel")
            mid = GLOBAL_STORE.get_opencode_job("oc-rev02-cancel")
            self.assertEqual(mid["status"], "cancelled")
            # Tokens have not moved yet, so neither flag may be set.
            self.assertEqual(mid["synced_to_task"], 0)
            self.assertEqual(mid["tokens_synced_to_task"], 0)
            mid_task = {t["task_id"]: t for t in GLOBAL_STORE.get_state()["tasks"]}["REV02-T1"]
            self.assertEqual(mid_task["status"], "cancelled")
            self.assertEqual(mid_task["tokens"]["total"], 0)

            stub.release.set()
            self._wait_until(
                lambda: (GLOBAL_STORE.get_opencode_job("oc-rev02-cancel") or {}).get("synced_to_task") == 1,
                what="terminal token transfer",
            )

        job = GLOBAL_STORE.get_opencode_job("oc-rev02-cancel")
        state = GLOBAL_STORE.get_state()
        task = {t["task_id"]: t for t in state["tasks"]}["REV02-T1"]
        metrics = state["metrics"]
        analytics = compute_model_analytics(state["tasks"], opencode_jobs=state["opencode_jobs"])
        model_total = sum(s["total_tokens"] for s in analytics["models"].values())

        self.assertEqual(job["status"], "cancelled")
        self.assertEqual(job["total_tokens"], 1600)
        self.assertEqual(job["synced_to_task"], 1)
        self.assertEqual(job["tokens_synced_to_task"], 1)
        self.assertEqual(task["status"], "cancelled")
        self.assertEqual(
            (task["tokens"]["input"], task["tokens"]["output"], task["tokens"]["cache"], task["tokens"]["total"]),
            (1000, 500, 100, 1600),
        )
        # Neither lost (0) nor double counted (3200).
        self.assertEqual(metrics["grand_total_tokens"], 1600)
        self.assertEqual(metrics["opencode_tokens_total"], 1600)
        self.assertEqual(metrics["opencode_jobs_running"], 0)
        self.assertEqual(model_total, 1600)

    def test_worker_loop_unexpected_error_marks_job_failed_and_frees_slot(self):
        """REV-12: an unexpected exception must not leak active state or wedge the pool.

        A forced failure inside the terminal DB block must still leave active_count at 0, mark
        the row `failed` (never stuck at `running`), keep the worker thread alive, and let a
        follow-up job complete.
        """
        GLOBAL_STORE.upsert_task(
            task_id="REV12-T1",
            agent_type="builder",
            status="pending",
            progress=0,
            model="opencode-go/hy4-flash",
            complexity="medium",
            scope="Forced worker error",
        )
        sub_q = GLOBAL_STORE.subscribe()
        orig_sync = GLOBAL_STORE._sync_linked_task_conn

        def flaky_sync(conn, **kwargs):
            if str(kwargs.get("job_status") or "").lower() in ("completed", "failed", "cancelled"):
                raise RuntimeError("forced terminal DB failure")
            return orig_sync(conn, **kwargs)

        stub = _StubOpenCodeManager()
        try:
            with mock.patch.object(GLOBAL_STORE, "_get_opencode_manager", return_value=stub):
                GLOBAL_STORE._sync_linked_task_conn = flaky_sync
                try:
                    GLOBAL_STORE.enqueue_opencode_job({
                        "prompt": "Boom",
                        "model": "opencode-go/hy4-flash",
                        "task_id": "REV12-T1",
                        "job_id": "oc-rev12-boom",
                        "async_mode": True,
                        "workspace_path": self.temp_dir.name,
                        "failover_enabled": False,
                    })
                    self._wait_job("oc-rev12-boom", {"failed"})
                finally:
                    GLOBAL_STORE.__dict__.pop("_sync_linked_task_conn", None)

                boom = GLOBAL_STORE.get_opencode_job("oc-rev12-boom")
                state = GLOBAL_STORE.get_state()
                sse_events = []
                while not sub_q.empty():
                    sse_events.append(sub_q.get_nowait())

                self.assertEqual(boom["status"], "failed")
                self.assertIn("forced terminal DB failure", boom["error_message"] or "")
                self.assertEqual(len(GLOBAL_STORE._opencode_active_jobs), 0)
                self.assertEqual(state["opencode"]["active_count"], 0)
                self.assertEqual(state["metrics"]["opencode_jobs_running"], 0)
                self.assertTrue(
                    any(t.is_alive() for t in GLOBAL_STORE._opencode_worker_threads),
                    "worker thread died on the unexpected error",
                )
                self.assertTrue(any(
                    log["level"] == "error" and "oc-rev12-boom" in log["message"] for log in state["logs"]
                ))
                self.assertTrue(any("event: opencode_job_failed" in ev for ev in sse_events))

                # The channel is still usable: a follow-up job completes normally.
                GLOBAL_STORE.enqueue_opencode_job({
                    "prompt": "After boom",
                    "model": "opencode-go/hy4-flash",
                    "job_id": "oc-rev12-after",
                    "async_mode": True,
                    "workspace_path": self.temp_dir.name,
                    "failover_enabled": False,
                })
                after = self._wait_job("oc-rev12-after", {"completed"})
                self.assertEqual(after["status"], "completed")
                self.assertEqual(len(GLOBAL_STORE._opencode_active_jobs), 0)
        finally:
            GLOBAL_STORE.__dict__.pop("_sync_linked_task_conn", None)
            GLOBAL_STORE.unsubscribe(sub_q)

    def test_preflight_4_modes_offline_probe_commands_and_cli_totals(self):
        # Verify helium -> inherit mapping (and legacy hydrogen -> inherit backward compatibility)
        self.assertEqual(_map_api_model_to_invoke_subagent("gemini-4-helium"), "inherit")
        self.assertEqual(_map_api_model_to_invoke_subagent("gemini-4-hydrogen"), "inherit")
        self.assertEqual(_map_api_model_to_invoke_subagent("gemini-4-neon"), "pro")
        self.assertEqual(_map_api_model_to_invoke_subagent("gemini-4-carbon"), "pro")

        stub = _StubOpenCodeManager()
        ready_desktop = {
            "status": "ok",
            "desktop": {
                "ready": True,
                "app_detected": True,
                "driver_name": "mock",
                "permissions": {"accessibility": "granted", "screen_lock": "unlocked"},
                "warnings": [],
            },
            "desktop_share": {"desktop_ready": True, "target_share": 0.60, "current_share": 0.0, "eligible_tasks": 0},
        }
        offline_desktop = {
            "status": "ok",
            "desktop": {
                "ready": False,
                "app_detected": False,
                "driver_name": "mock",
                "permissions": {"accessibility": "denied", "screen_lock": "unlocked"},
                "warnings": [],
            },
            "desktop_share": {"desktop_ready": False, "target_share": 0.60, "current_share": 0.0, "eligible_tasks": 0},
        }
        broken_oc_status = {
            "available": True,
            "ready": False,
            "binary": "/usr/local/bin/opencode",
            "version": None,
            "max_concurrency": 4,
            "models_count": 18,
            "queue_depth": 0,
            "lock_busy": False,
            "warnings": ["OpenCode --version failed"],
            "remediation_steps": [],
            "supported_models": sorted(OPENCODE_MODELS.keys()),
            "allowance": get_opencode_allowance_summary(),
            "allowance_totals": get_opencode_allowance_totals(),
        }

        client = OrchestratorClient(base_url=self.base_url)

        # Mode 1: TRIPLE_CHANNEL (desktop_ready=True, opencode_ready=True)
        with mock.patch.object(GLOBAL_STORE, "_get_opencode_manager", return_value=stub), \
             mock.patch.object(GLOBAL_STORE, "get_desktop_status", return_value=ready_desktop):
            pf_triple = client.preflight(auto_start=False, workspace=".")
            self.assertEqual(pf_triple["execution_mode"], "TRIPLE_CHANNEL")
            self.assertTrue(pf_triple["desktop_ready"])
            self.assertTrue(pf_triple["opencode_ready"])

        # Mode 2: HYBRID_60_DESKTOP (desktop_ready=True, opencode broken available=True/ready=False)
        with mock.patch.object(stub, "get_status", return_value=broken_oc_status), \
             mock.patch.object(GLOBAL_STORE, "_get_opencode_manager", return_value=stub), \
             mock.patch.object(GLOBAL_STORE, "get_desktop_status", return_value=ready_desktop):
            pf_desk = client.preflight(auto_start=False, workspace=".")
            self.assertEqual(pf_desk["execution_mode"], "HYBRID_60_DESKTOP")
            self.assertTrue(pf_desk["desktop_ready"])
            self.assertFalse(pf_desk["opencode_ready"])

        # Mode 3: HYBRID_OPENCODE + --task --agent --sync command templates + helium->inherit
        # 4 tasks * 0.45 share = round(1.8) = 2 Channel C slots (PF-MIMO + PF-OC-1), 2 Channel B slots
        tasks = [
            {"task_id": "PF-OC-1", "agent_type": "builder", "complexity": "medium", "file_count": 5},
            {"task_id": "PF-MIMO", "agent_type": "debugger", "complexity": "high", "opencode_model": "opencode-go/mimo-v2.6-pro"},
            {"task_id": "PF-AGY-H", "agent_type": "builder", "complexity": "medium", "file_count": 1},
            {"task_id": "PF-AGY-T", "agent_type": "test-engineer", "complexity": "low"},
        ]
        with mock.patch.object(GLOBAL_STORE, "_get_opencode_manager", return_value=stub), \
             mock.patch.object(GLOBAL_STORE, "get_desktop_status", return_value=offline_desktop), \
             mock.patch("router.get_pricing_multiplier", return_value=1.0):
            pf_oc = client.preflight(auto_start=False, workspace=".", tasks=tasks)
            self.assertEqual(pf_oc["execution_mode"], "HYBRID_OPENCODE")
            self.assertFalse(pf_oc["desktop_ready"])
            self.assertTrue(pf_oc["opencode_ready"])
            self.assertEqual(pf_oc["target_opencode_share"], 0.45)

            oc_by_id = {t["task_id"]: t for t in pf_oc["opencode_tasks"]}
            self.assertIn("PF-OC-1", oc_by_id)
            cmd_1 = oc_by_id["PF-OC-1"]["suggested_command"]
            self.assertIn("--task PF-OC-1", cmd_1)
            self.assertIn("--agent builder", cmd_1)
            self.assertIn("--sync", cmd_1)
            self.assertIn("--reasoning-effort", cmd_1)

            cmd_mimo = oc_by_id["PF-MIMO"]["suggested_command"]
            self.assertIn("--task PF-MIMO", cmd_mimo)
            self.assertIn("--model opencode-go/mimo-v2.6-pro", cmd_mimo)
            self.assertIn("--sync", cmd_mimo)
            self.assertNotIn("--reasoning-effort", cmd_mimo)

            ch_b_by_id = {t["task_id"]: t for t in pf_oc["channel_b_tasks"]}
            self.assertEqual(ch_b_by_id["PF-AGY-H"]["model"], "gemini-4-helium")
            self.assertEqual(ch_b_by_id["PF-AGY-H"]["invoke_subagent_model"], "inherit")

            # Mode 4a: budget_mode="api_only" forces API_ONLY_100
            pf_api_budget = client.preflight(auto_start=False, workspace=".", budget_mode="api_only")
            self.assertEqual(pf_api_budget["execution_mode"], "API_ONLY_100")
            self.assertFalse(pf_api_budget["opencode_ready"])

            # Mode 4b: no_opencode=True with offline desktop -> API_ONLY_100
            pf_no_oc = client.preflight(auto_start=False, workspace=".", no_opencode=True)
            self.assertEqual(pf_no_oc["execution_mode"], "API_ONLY_100")
            self.assertFalse(pf_no_oc["opencode_ready"])

        # Offline probe when server is unreachable
        dead_client = OrchestratorClient(base_url="http://127.0.0.1:1")
        fake_env = {
            "available": True,
            "ready": True,
            "binary": "/usr/local/bin/opencode",
            "version": "opencode v2.6.4",
            "max_concurrency": 4,
            "models_count": 18,
            "allowance": get_opencode_allowance_summary(),
            "allowance_totals": get_opencode_allowance_totals(),
        }
        with mock.patch("opencode_worker.detect_opencode_environment", return_value=fake_env):
            pf_offline_oc = dead_client.preflight(auto_start=False, workspace=".", no_opencode=False)
            self.assertFalse(pf_offline_oc["server_reachable"])
            self.assertTrue(pf_offline_oc["opencode_ready"])
            self.assertEqual(pf_offline_oc["execution_mode"], "HYBRID_OPENCODE")

            pf_offline_api = dead_client.preflight(auto_start=False, workspace=".", no_opencode=True)
            self.assertFalse(pf_offline_api["opencode_ready"])
            self.assertEqual(pf_offline_api["execution_mode"], "API_ONLY_100")

    def test_security_hardening_host_token_and_rule1_carbon_lock(self):
        """SEC-01/SEC-03/SEC-04: DNS rebinding Host guard, loopback token auth, and Rule 1 Carbon lock."""
        from http.client import HTTPConnection

        # 1. SEC-01: Non-loopback Host header rejected with 403 (DNS rebinding guard)
        conn = HTTPConnection("127.0.0.1", self.port, timeout=5)
        try:
            conn.request("GET", "/api/state", headers={"Host": "evil.example:8484"})
            resp = conn.getresponse()
            body = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(resp.status, 403)
            self.assertIn("Host", body.get("error", ""))
        finally:
            conn.close()

        # 2. SEC-03: Configured ORCHESTRATOR_API_TOKEN enforced even on loopback
        test_token = "sec03-test-token-9f8e7d6c"
        with mock.patch.dict(os.environ, {"ORCHESTRATOR_API_TOKEN": test_token}, clear=False):
            st_no_tok, _, err_body = self._request("GET", "/api/state")
            self.assertIn(st_no_tok, (401, 403))
            self.assertIn("error", err_body)

            # OrchestratorClient with matching api_token succeeds (200)
            authed_client = OrchestratorClient(base_url=self.base_url, api_token=test_token)
            state = authed_client.get_state()
            self.assertNotIn("error", state)
            self.assertIn("tasks", state)
            self.assertIn("metrics", state)

            st_ok, _, ok_body = self._request(
                "GET",
                "/api/state",
                headers={"Authorization": f"Bearer {test_token}"},
            )
            self.assertEqual(st_ok, 200)
            self.assertIn("tasks", ok_body)

        # 3. SEC-04: Rule 1 Carbon Security Lock on OpenCode dispatch & failover
        stub = _StubOpenCodeManager()
        with mock.patch.object(GLOBAL_STORE, "_get_opencode_manager", return_value=stub):
            # 3a. Direct dispatch with agent_type="security-auditor" -> 403
            st_sec_agent, _, err_agent = self._request("POST", "/api/opencode/dispatch", {
                "prompt": "Audit authentication middleware",
                "model": "opencode-go/glm-5.3",
                "agent_type": "security-auditor",
                "job_id": "oc-sec-direct-1",
                "workspace_path": self.temp_dir.name,
            })
            self.assertEqual(st_sec_agent, 403)
            self.assertIn("Rule 1 Carbon Security Lock", err_agent.get("error", ""))
            self.assertEqual(len(stub.calls), 0)

            # 3b. Dispatch linked to a security task row -> 403 even with benign agent_type
            st_reg, _, _ = self._request("POST", "/api/tasks", {
                "task_id": "TASK-SEC-LOCK-01",
                "agent_type": "security-auditor",
                "complexity": "critical",
                "scope": "Auth and crypto review",
                "status": "pending",
            })
            self.assertEqual(st_reg, 200)

            st_sec_linked, _, err_linked = self._request("POST", "/api/opencode/dispatch", {
                "prompt": "Inspect linked task",
                "model": "opencode-go/glm-5.3",
                "agent_type": "builder",
                "task_id": "TASK-SEC-LOCK-01",
                "job_id": "oc-sec-linked-1",
                "workspace_path": self.temp_dir.name,
            })
            self.assertEqual(st_sec_linked, 403)
            self.assertIn("Rule 1 Carbon Security Lock", err_linked.get("error", ""))
            self.assertEqual(len(stub.calls), 0)

        # 3c. Router failover guard returns [] for security-auditor or has_security_impact=True
        self.assertEqual(
            get_failover_candidates(
                "opencode-go/deepseek-v4.1-flash",
                agent_type="security-auditor",
                at_utc=OFF_PEAK_UTC,
            ),
            [],
        )
        self.assertEqual(
            get_failover_candidates(
                "opencode-go/deepseek-v4.1-flash",
                agent_type="builder",
                has_security_impact=True,
                at_utc=OFF_PEAK_UTC,
            ),
            [],
        )
        self.assertTrue(
            len(
                get_failover_candidates(
                    "opencode-go/deepseek-v4.1-flash",
                    agent_type="builder",
                    has_security_impact=False,
                    at_utc=OFF_PEAK_UTC,
                )
            )
            > 0
        )


if __name__ == "__main__":
    unittest.main()
