#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Engine generalization: the --provider contract, provider discovery, the
routerai-* preset renames in the generated overrides file, and the shared
validation rules (R1 / R8 / R9) wired at report and apply time.

Stdlib unittest only (no pytest). Run from the repo root:

    python -m unittest discover -s tests/provider-monitor -v
"""

import contextlib
import io
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[2]
                       / "skills" / "provider-monitor" / "scripts"))

import provider_monitor as rm  # noqa: E402

SKILL = Path(__file__).resolve().parents[2] / "skills" / "provider-monitor"
PROVIDERS = SKILL / "providers"
OVERRIDES = (PROVIDERS / "routerai" / "overrides"
             / "opencode-model-router.overrides.jsonc")

TOTAL_RE = "^    // (\\d+\\.\\d\\d) \u20bd per 1M tokens"
PRESET_RE = '^    "([^"]+)": \\{$'


def make_cfg(**overrides):
    cfg = {
        "preset_provider": "routerai",
        "active_mode": "quality",
        "overrides_filename": "opencode-model-router.overrides.jsonc",
        "tier_order": ["fast", "medium", "heavy"],
        "display_vendor_order": [],
        "pool_ceiling_rub": 500,
        "matrix_cap_rub": 500,
        "tier_ceiling_rub": {"heavy": 1000},
        "monitored_dims": ["input", "output", "sum"],
        "source_url": "https://routerai.ru/api/v1/models",
    }
    cfg.update(overrides)
    return cfg


def make_preset(name, sums=None, requested="~z-ai/glm-flash-latest",
                statuses=None):
    """A Preset whose tiers are all ok unless `statuses` overrides a tier."""
    sums = sums or {"fast": 10.0, "medium": 20.0, "heavy": 40.0}
    statuses = statuses or {}
    preset = rm.Preset(name)
    for tier in ("fast", "medium", "heavy"):
        status = statuses.get(tier, "ok")
        preset.tiers[tier] = {
            "requested": requested,
            "resolved_id": None if status != "ok" else requested.strip("~"),
            "status": status,
            "sum": sums.get(tier) if status == "ok" else None,
            "effort": "low",
            "reason": None if status == "ok" else "not stored in this snapshot",
        }
        if status != "ok":
            preset.unresolved.append(tier)
    if all(preset.tiers[t]["status"] == "ok" for t in ("fast", "medium", "heavy")):
        preset.total = sum(preset.tiers[t]["sum"]
                           for t in ("fast", "medium", "heavy"))
    return preset


def preset_totals(text):
    """{preset name: total cost} parsed from the per-preset header comments."""
    totals = {}
    pending = None
    for line in text.splitlines():
        m = re.match(TOTAL_RE, line)
        if m:
            pending = float(m.group(1))
            continue
        m = re.match(PRESET_RE, line)
        if m and pending is not None:
            totals[m.group(1)] = pending
            pending = None
    return totals


class _FakeCon(object):
    def execute(self, sql, params=()):
        return self

    def fetchall(self):
        return []

    def close(self):
        pass


class GeneratedOverridesTests(unittest.TestCase):
    """The regenerated overrides file carries routerai-* preset names."""

    @classmethod
    def setUpClass(cls):
        cls.text = OVERRIDES.read_text(encoding="utf-8")
        cls.data = json.loads(rm.strip_jsonc(cls.text))

    def test_every_preset_carries_the_provider_prefix(self):
        self.assertTrue(self.data["presets"])
        for name in self.data["presets"]:
            self.assertTrue(name.startswith("routerai-"),
                            "preset %r lacks the routerai- prefix" % name)

    def test_active_preset_is_renamed_and_cheapest(self):
        active = self.data["activePreset"]
        self.assertTrue(active.startswith("routerai-"), active)
        self.assertIn(active, self.data["presets"])
        totals = preset_totals(self.text)
        self.assertIn(active, totals)
        self.assertEqual(totals[active], min(totals.values()),
                         "activePreset %r is not the cheapest preset" % active)

    def test_carried_manual_block_is_gone(self):
        self.assertNotIn("opencode-ember-glm-minimax", self.text)
        self.assertNotIn("opencode-go/", self.text)


class ProviderContractTests(unittest.TestCase):
    """--provider is a global flag defaulting to routerai; packs are
    discovered through providers/*/manifest.json; the id anchors paths."""

    def test_flag_defaults_to_routerai(self):
        args = rm.build_parser().parse_args(["report"])
        self.assertEqual(args.provider, "routerai")

    def test_manifest_discovery_finds_both_packs(self):
        known = rm.discover_providers()
        self.assertEqual(known.get("routerai"), PROVIDERS / "routerai")
        self.assertEqual(known.get("opencode-go"), PROVIDERS / "opencode-go")

    def test_routerai_resolves_and_anchors_paths(self):
        paths, error = rm.resolve_provider("routerai")
        self.assertIsNone(error)
        self.assertEqual(paths.id, "routerai")
        self.assertEqual(paths.config, PROVIDERS / "routerai" / "config.json")
        self.assertEqual(paths.pools, PROVIDERS / "routerai" / "pools.yml")
        self.assertEqual(paths.db, PROVIDERS / "routerai" / "data" / "prices.db")
        self.assertEqual(paths.reports, PROVIDERS / "routerai" / "reports")
        self.assertEqual(paths.overrides, PROVIDERS / "routerai" / "overrides")

    def test_active_provider_defaults_to_routerai(self):
        self.assertEqual(rm.active_provider().id, "routerai")

    def test_unknown_provider_exits_nonzero_with_stderr_error(self):
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            rc = rm.main(["--provider", "nosuch", "tiers"])
        self.assertNotEqual(rc, 0)
        self.assertIn("unknown provider", err.getvalue())
        self.assertIn("nosuch", err.getvalue())


class ValidationRuleTests(unittest.TestCase):
    """The shared rule runner with the routerai rule set (R1, R8, R9)."""

    def test_routerai_rule_set_is_wired(self):
        self.assertEqual(rm.RULE_SETS["routerai"], ["R1", "R8", "R9"])
        for rule_id in rm.RULE_SETS["routerai"]:
            self.assertIn(rule_id, rm.RULES)

    def test_clean_preset_passes_all_rules(self):
        cfg = make_cfg()
        presets = [make_preset("routerai-x",
                               {"fast": 17.18, "medium": 33.15, "heavy": 86.72})]
        self.assertEqual(rm.run_validation("routerai", cfg, presets), [])

    def test_r9_allows_equal_fast_and_medium(self):
        # The deepseek-flash-pro shape: fast == medium == min is fine.
        cfg = make_cfg()
        presets = [make_preset("routerai-x",
                               {"fast": 33.15, "medium": 33.15, "heavy": 86.72})]
        self.assertEqual(rm.run_validation("routerai", cfg, presets), [])

    def test_r1_missing_model_is_reported(self):
        cfg = make_cfg()
        presets = [make_preset("routerai-x", statuses={"heavy": "unresolved"})]
        out = rm.run_validation("routerai", cfg, presets)
        self.assertTrue([m for m in out if m.startswith("R1:")], out)
        self.assertIn("not in the current snapshot", " ".join(out))

    def test_r8_non_monotonic_metric_is_reported(self):
        cfg = make_cfg()
        presets = [make_preset("routerai-x",
                               {"fast": 30.0, "medium": 20.0, "heavy": 40.0})]
        out = rm.run_validation("routerai", cfg, presets)
        self.assertTrue([m for m in out if m.startswith("R8:")], out)

    def test_r9_fast_above_minimum_is_reported(self):
        cfg = make_cfg()
        presets = [make_preset("routerai-x",
                               {"fast": 20.0, "medium": 10.0, "heavy": 40.0})]
        out = rm.run_validation("routerai", cfg, presets)
        self.assertTrue([m for m in out if m.startswith("R9:")], out)

    def test_unknown_provider_id_has_no_rule_set(self):
        cfg = make_cfg()
        presets = [make_preset("routerai-x")]
        self.assertEqual(rm.run_validation("nosuch", cfg, presets), [])


class ApplyValidationTests(unittest.TestCase):
    """apply fails loudly (stderr + exit 3) when a validation rule fires."""

    def _run(self, pools):
        cfg = make_cfg()

        def resolve(ref):
            if ref == "~nope/missing-latest":
                return None, "not stored in this snapshot"
            return ref.strip("~"), None

        ctx = {"resolver": rm._Resolver(resolve, lambda mid: 10.0),
               "con": _FakeCon(), "day": "2026-12-12"}
        saved = (rm._load_snapshot_context, rm.load_pools)
        rm._load_snapshot_context = lambda: (cfg, ctx)
        rm.load_pools = lambda: pools
        err = io.StringIO()
        try:
            with contextlib.redirect_stderr(err):
                with tempfile.TemporaryDirectory() as tmp:
                    rc = rm.cmd_apply(SimpleNamespace(
                        preset="routerai-bad", opencode_dir=tmp, dry_run=True))
        finally:
            rm._load_snapshot_context, rm.load_pools = saved
        return rc, err.getvalue()

    def test_apply_aborts_on_r1_violation(self):
        pools = {
            "routerai-bad": {
                "fast": {"model": "~nope/missing-latest",
                         "reasoning_effort": "low"},
                "medium": {"model": "~z-ai/glm-flash-latest",
                           "reasoning_effort": "high"},
                "heavy": {"model": "~z-ai/glm-flash-latest",
                          "reasoning_effort": "high"},
            }
        }
        rc, err = self._run(pools)
        self.assertEqual(rc, 3)
        self.assertIn("R1", err)

    def test_apply_aborts_on_r8_violation(self):
        pools = {
            "routerai-bad": {
                "fast": {"model": "~z-ai/a-latest", "reasoning_effort": "low"},
                "medium": {"model": "~z-ai/b-latest", "reasoning_effort": "high"},
                "heavy": {"model": "~z-ai/c-latest", "reasoning_effort": "high"},
            }
        }

        def resolve(ref):
            return ref.strip("~"), None

        cfg = make_cfg()
        ctx = {"resolver": rm._Resolver(resolve, lambda mid: {
            "a": 30.0, "b": 20.0, "c": 40.0}[mid.rsplit("/", 1)[-1].split("-")[0]]),
               "con": _FakeCon(), "day": "2026-12-12"}
        saved = (rm._load_snapshot_context, rm.load_pools)
        rm._load_snapshot_context = lambda: (cfg, ctx)
        rm.load_pools = lambda: pools
        err = io.StringIO()
        try:
            with contextlib.redirect_stderr(err):
                with tempfile.TemporaryDirectory() as tmp:
                    rc = rm.cmd_apply(SimpleNamespace(
                        preset="routerai-bad", opencode_dir=tmp, dry_run=True))
        finally:
            rm._load_snapshot_context, rm.load_pools = saved
        self.assertEqual(rc, 3)
        self.assertIn("R8", err.getvalue())


class ReportValidationTests(unittest.TestCase):
    """report fails loudly (stderr + exit 2) when a validation rule fires."""

    def test_report_aborts_on_r1_violation(self):
        cfg = make_cfg()
        pools = {
            "routerai-bad": {
                "fast": {"model": "~nope/missing-latest",
                         "reasoning_effort": "low"},
                "medium": {"model": "~z-ai/glm-flash-latest",
                           "reasoning_effort": "high"},
                "heavy": {"model": "~z-ai/glm-flash-latest",
                          "reasoning_effort": "high"},
            }
        }
        saved_active = rm.active_provider()
        saved_dirs = (rm.REPORTS_DIR, rm.OVERRIDES_DIR)
        saved = (rm.load_config, rm.connect, rm.load_all_days, rm.load_series,
                 rm.load_tiers, rm.load_pools, rm.load_agentic)
        err = io.StringIO()
        tmp = tempfile.TemporaryDirectory()
        try:
            sandbox = Path(tmp.name)
            rm.set_active_provider(saved_active.id, sandbox)
            rm.REPORTS_DIR = sandbox / "reports"
            rm.OVERRIDES_DIR = sandbox / "overrides"
            rm.load_config = lambda: cfg
            rm.connect = lambda: _FakeCon()
            rm.load_all_days = lambda con: ["2026-12-12"]
            rm.load_series = lambda con: (["2026-12-12"], {}, {})
            rm.load_tiers = lambda: (3, True, {})
            rm.load_pools = lambda: pools
            rm.load_agentic = lambda: ({}, None, [])
            with contextlib.redirect_stderr(err):
                rc = rm.cmd_report(SimpleNamespace())
        finally:
            rm.set_active_provider(saved_active.id, saved_active.dir)
            rm.REPORTS_DIR, rm.OVERRIDES_DIR = saved_dirs
            (rm.load_config, rm.connect, rm.load_all_days, rm.load_series,
             rm.load_tiers, rm.load_pools, rm.load_agentic) = saved
            tmp.cleanup()
        self.assertEqual(rc, 2)
        self.assertIn("R1", err.getvalue())


if __name__ == "__main__":
    unittest.main()
