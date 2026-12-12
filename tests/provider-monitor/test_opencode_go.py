#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Phase 3a — the opencode-go pack's data layer, tested against the frozen
catalogue fixture (tests/provider-monitor/fixtures/go_models_2026-12-12.json).
No test here touches the network: the HTTP boundary is stubbed.

Covers, in order:
- go_parse_models: fixture -> rows (spot assertions on prices, monthly_usage,
  effort lists, multipliers, free models, flags), deterministic parsing.
- the go.db store: schema, roundtrip, same-fixture-same-content, per-day
  DELETE-then-INSERT (no duplicates on a same-day rerun).
- metric helpers: profile_cost / capacity / burn_per_request / burn_ratio
  (unrounded Decimal derivation, 2dp only at emit).
- the escalation ladder math (pure function, plugin defaults 1/5/20, multiple 4).
- the opencode-go rule set wired into RULE_SETS, each rule failing loudly on a
  crafted violation and the clean pool passing everything.
- the fetch contract through a stubbed HTTP layer: no User-Agent -> 403 is a
  hard error, body archived, no partial DB write; manifest UA + Accept -> 200
  parsed and stored; parse failure -> hard error, no partial DB write.

Stdlib unittest only. Run from the repo root:

    python -m unittest discover -s tests/provider-monitor -v
"""

import contextlib
import copy
import io
import json
import sqlite3
import sys
import tempfile
import unittest
import urllib.error
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[2]
                       / "skills" / "provider-monitor" / "scripts"))

import provider_monitor as rm  # noqa: E402

SKILL = Path(__file__).resolve().parents[2] / "skills" / "provider-monitor"
PROVIDERS = SKILL / "providers"
GO_MANIFEST_PATH = PROVIDERS / "opencode-go" / "manifest.json"
FIXTURE = (Path(__file__).resolve().parent / "fixtures"
           / "go_models_2026-12-12.json")

CENTS2 = Decimal("0.01")
TWO_PLACES = Decimal("0.01")


def load_fixture_doc():
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


def load_go_manifest():
    return json.loads(GO_MANIFEST_PATH.read_text(encoding="utf-8"))


def synth_catalogue(*models):
    """Wrap crafted API-shaped model dicts in an OpenAI-like catalogue."""
    return {"object": "list", "data": list(models)}


def synth_model(mid, type_="chat", ctx=1000000, out=100000, in_=0.5, out_=0.5,
                monthly=None, training=False, limited=False):
    """A minimal but fixture-shaped model for rule-violation tests."""
    if monthly is None:
        monthly = {"go": 100, "go-plus": 200, "go-teams": 105}
    return {
        "id": mid,
        "object": "model",
        "created": 1797056670,
        "name": mid,
        "type": type_,
        "limit": {"context": ctx, "output": out},
        "cost": {"text": {"input": {"price": in_}, "output": {"price": out_}}},
        "capabilities": {"reasoning": {"supported": True,
                                       "effort": ["low", "high", "max"]}},
        "go": {"monthly_usage": monthly, "training": training,
               "zdr": True, "limited_regions": limited, "featured": False},
    }


def q2(value):
    """2dp HALF_UP, the emit-time rounding only."""
    return Decimal(value).quantize(TWO_PLACES, rounding=ROUND_HALF_UP)


class GoParserTests(unittest.TestCase):
    """go_parse_models: fixture -> deterministic normalized rows."""

    @classmethod
    def setUpClass(cls):
        cls.doc = load_fixture_doc()
        cls.rows = rm.go_parse_models(cls.doc)
        cls.models = {row["id"]: row for row in cls.rows}

    def test_counts_total_free_and_types(self):
        self.assertEqual(len(self.rows), 38)
        free = sorted(r["id"] for r in self.rows if r["monthly_usage"] is None)
        self.assertEqual(free, ["beam-contributor", "iceman-contributor-free",
                                "muse-ember-1.1-free", "subq-savant-1.4-free"])
        self.assertEqual(sum(1 for r in self.rows if r["type"] == "chat"), 32)
        self.assertEqual(sum(1 for r in self.rows if r["type"] == "decision"), 3)
        self.assertEqual(sum(1 for r in self.rows if r["type"] == "embedding"), 3)

    def test_monthly_usage_spot_values(self):
        cases = {
            "deepseek-v4.1-flash": (100, 200, 105),
            "glm-5.3": (200, 400, 205),
            "minimax-m4": (15, 60, 20),
            "kimi-k3": (15, 60, 20),
        }
        for mid, (go, plus, teams) in cases.items():
            mu = self.models[mid]["monthly_usage"]
            self.assertEqual((mu["go"], mu["go-plus"], mu["go-teams"]),
                             (go, plus, teams), mid)

    def test_prices_are_as_fetched_per_1m(self):
        cases = {
            "deepseek-v4.1-flash": (0.15, 0.6),
            "glm-5.3": (1.4, 4.4),
            "minimax-m4": (0.8, 3.1),
            "kimi-k3": (3, 15),
        }
        for mid, (inp, out) in cases.items():
            row = self.models[mid]
            self.assertEqual((row["input_price"], row["output_price"]),
                             (inp, out), mid)
            # as-fetched: never rescaled by 1e6 or any FX factor
            raw = next(m for m in self.doc["data"] if m["id"] == mid)
            self.assertEqual(row["input_price"],
                             raw["cost"]["text"]["input"]["price"], mid)

    def test_effort_lists_and_default(self):
        self.assertEqual(self.models["deepseek-v4.1-flash"]["effort"],
                         ["low", "high", "max"])
        self.assertEqual(self.models["kimi-k3"]["effort"], ["max"])
        self.assertEqual(self.models["minimax-m4"]["default_effort"], "max")
        self.assertEqual(self.models["minimax-m4"]["effort"],
                         ["low", "medium", "high", "xhigh", "max"])

    def test_deepseek_weekday_multiplier(self):
        mult = self.models["deepseek-v4.1-flash"]["multipliers"]
        self.assertEqual(len(mult), 1)
        self.assertEqual(mult[0]["factor"], 2)
        when = mult[0]["when"]
        self.assertIn("utc_days", when)
        self.assertIn("mon", when["utc_days"]["in"])

    def test_free_models_have_null_monthly_usage(self):
        for mid in ("muse-ember-1.1-free", "beam-contributor",
                    "iceman-contributor-free", "subq-savant-1.4-free"):
            self.assertIsNone(self.models[mid]["monthly_usage"], mid)

    def test_flags_spot_values(self):
        self.assertTrue(self.models["muse-ember-1.1-free"]["limited_regions"])
        for mid in ("muse-spark-1.2-contributor", "muse-spark-1.3-contributor",
                    "beam-contributor", "iceman-contributor-free"):
            self.assertTrue(self.models[mid]["training"], mid)
        self.assertEqual(self.models["subq-savant-1.4-free"]["status"], "beta")
        self.assertTrue(self.models["subq-savant-1.4-free"]["limited_regions"])

    def test_limits_and_cache_shapes_preserved(self):
        self.assertEqual(self.models["deepseek-v4.1-flash"]["context_limit"],
                         1000000)
        self.assertEqual(self.models["deepseek-v4.1-flash"]["output_limit"],
                         384000)
        # cache.write may be a scalar (kimi) or a windowed dict (gpt-5.6-luna):
        # the as-fetched cost.text is preserved verbatim.
        kimi = self.models["kimi-k3"]["cost_text"]["input"]["cache"]
        self.assertEqual(kimi["write"], 3)
        luna = self.models["gpt-5.6-luna"]["cost_text"]["input"]["cache"]
        self.assertEqual(luna["write"], {"30m": 0.25, "12h": 0.5})

    def test_parsing_is_deterministic(self):
        again = rm.go_parse_models(load_fixture_doc())
        self.assertEqual(again, self.rows)

    def test_missing_optional_fields_do_not_crash(self):
        rows = rm.go_parse_models(synth_catalogue(synth_model("bare-min")))
        self.assertEqual(rows[0]["status"], None)
        self.assertEqual(rows[0]["multipliers"], None)
        self.assertEqual(rows[0]["cache_read"], None)


class GoStoreTests(unittest.TestCase):
    """The go.db store: day-keyed DELETE-then-INSERT, byte-stable content."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.pack = Path(self._tmp.name) / "opencode-go"
        self.pack.mkdir(parents=True)
        (self.pack / "manifest.json").write_bytes(GO_MANIFEST_PATH.read_bytes())
        self._saved = rm.active_provider()
        rm.set_active_provider("opencode-go", self.pack)
        self.addCleanup(rm.set_active_provider, self._saved.id,
                        self._saved.dir)
        self.rows = rm.go_parse_models(load_fixture_doc())

    def _store(self, day="2026-12-12", fetched_at="2026-12-12T00:00:00Z"):
        con = rm.go_connect()
        try:
            snap_id = rm.go_upsert_snapshot(con, day, fetched_at,
                                            "fixture://go_models")
            rm.go_store_models(con, snap_id, day, self.rows)
            con.commit()
        finally:
            con.close()

    def test_roundtrip_returns_the_parsed_rows(self):
        self._store()
        con = rm.go_connect()
        try:
            loaded = rm.go_load_models(con, "2026-12-12")
        finally:
            con.close()
        by_id = lambda rows: sorted(rows, key=lambda r: r["id"])
        self.assertEqual(by_id(loaded), by_id(self.rows))

    def test_same_fixture_same_db_content(self):
        """Two independent stores of the same fixture produce identical DBs."""
        self._store()
        other = Path(self._tmp.name) / "opencode-go-2"
        other.mkdir(parents=True)
        (other / "manifest.json").write_bytes(GO_MANIFEST_PATH.read_bytes())
        saved = rm.active_provider()
        rm.set_active_provider("opencode-go", other)
        try:
            self._store()
        finally:
            rm.set_active_provider(saved.id, saved.dir)
        self.assertEqual((self.pack / "data" / "go.db").read_bytes(),
                         (other / "data" / "go.db").read_bytes())
        # a same-day rerun keeps exactly one row set (DELETE-then-INSERT)
        self._store()
        con = rm.go_connect()
        try:
            n = con.execute(
                "SELECT COUNT(*) FROM go_model WHERE day=?", ("2026-12-12",)
            ).fetchone()[0]
        finally:
            con.close()
        self.assertEqual(n, 38)

    def test_second_day_keeps_the_first(self):
        self._store(day="2026-12-11")
        self._store(day="2026-12-12")
        con = rm.go_connect()
        try:
            days = [r[0] for r in con.execute(
                "SELECT DISTINCT day FROM go_model ORDER BY day")]
            per_day = dict(con.execute(
                "SELECT day, COUNT(*) FROM go_model GROUP BY day"))
        finally:
            con.close()
        self.assertEqual(days, ["2026-12-11", "2026-12-12"])
        self.assertEqual(per_day, {"2026-12-11": 38, "2026-12-12": 38})


class GoMetricTests(unittest.TestCase):
    """profile_cost / capacity / burn helpers — unrounded Decimal derivation."""

    @classmethod
    def setUpClass(cls):
        cls.rows = rm.go_parse_models(load_fixture_doc())
        cls.models = {row["id"]: row for row in cls.rows}
        cls.manifest = load_go_manifest()
        cls.profile = cls.manifest["profile"]

    def test_profile_costs(self):
        cases = {
            "deepseek-v4.1-flash": Decimal("0.0021"),
            "glm-5.3": Decimal("0.0184"),
            "minimax-m4": Decimal("0.0111"),
        }
        for mid, expected in cases.items():
            self.assertEqual(rm.go_profile_cost(self.models[mid],
                                                 self.profile), expected, mid)

    def test_capacity_go_plan(self):
        cases = {
            "deepseek-v4.1-flash": 47619,
            "glm-5.3": 10870,
            "minimax-m4": 1351,
        }
        for mid, expected in cases.items():
            cap = rm.go_capacity(self.models[mid], "go", self.profile)
            self.assertEqual(int(rm.go_fmt_capacity(cap)), expected, mid)

    def test_burn_per_request_go_plan(self):
        cases = {
            "deepseek-v4.1-flash": Decimal("0.000021"),
            "glm-5.3": Decimal("0.000092"),
            "minimax-m4": Decimal("0.00074"),
        }
        for mid, expected in cases.items():
            self.assertEqual(rm.go_burn_per_request(self.models[mid], "go",
                                                     self.profile), expected,
                             mid)

    def test_burn_ratio_plan_go(self):
        fast = self.models["deepseek-v4.1-flash"]
        medium = self.models["glm-5.3"]
        heavy = self.models["minimax-m4"]
        self.assertEqual(q2(rm.go_burn_ratio(fast, fast, "go", self.profile)),
                         Decimal("1.00"))
        self.assertEqual(q2(rm.go_burn_ratio(medium, fast, "go", self.profile)),
                         Decimal("4.38"))
        self.assertEqual(q2(rm.go_burn_ratio(heavy, fast, "go", self.profile)),
                         Decimal("35.24"))

    def test_plan_table_plus_and_teams(self):
        fast = self.models["deepseek-v4.1-flash"]
        medium = self.models["glm-5.3"]
        heavy = self.models["minimax-m4"]
        for plan, medium_r, heavy_r in (("go", "4.38", "35.24"),
                                        ("go-plus", "4.38", "17.62"),
                                        ("go-teams", "4.49", "27.75")):
            self.assertEqual(str(q2(rm.go_burn_ratio(medium, fast, plan,
                                                     self.profile))), medium_r,
                             plan)
            self.assertEqual(str(q2(rm.go_burn_ratio(heavy, fast, plan,
                                                     self.profile))), heavy_r,
                             plan)

    def test_capacity_uses_unrounded_derivation(self):
        glm = self.models["glm-5.3"]
        cap = rm.go_capacity(glm, "go", self.profile)
        # 200 / 0.0184 = 10869.565... — the rounded 10870 is emit-time only
        self.assertNotEqual(int(cap), 10870)
        self.assertAlmostEqual(float(cap), 10869.565, places=2)


class LadderMathTests(unittest.TestCase):
    """The escalation ladder as a pure function.

    Plugin defaults: fast 1, medium 5, heavy 20 weighted requests;
    enforcement.escalate.costCeiling.multiple = 4. A climb costs every
    weighted request it spends (source + each escalation attempt); it is
    allowed only when that cost fits under source_weight x multiple.
    """

    def test_default_weights_and_multiple(self):
        self.assertEqual(rm.GO_TIER_WEIGHTS,
                         {"fast": 1, "medium": 5, "heavy": 20})
        self.assertEqual(rm.PLUGIN_COST_CEILING, 4)

    def test_fast_to_medium_blocked(self):
        cost, ceiling, allowed = rm.ladder_climb(["fast", "medium"])
        self.assertEqual((cost, ceiling), (6, 4))
        self.assertFalse(allowed)

    def test_medium_to_heavy_blocked(self):
        cost, ceiling, allowed = rm.ladder_climb(["medium", "heavy"])
        self.assertEqual((cost, ceiling), (25, 20))
        self.assertFalse(allowed)

    def test_fast_to_heavy_blocked(self):
        cost, ceiling, allowed = rm.ladder_climb(["fast", "heavy"])
        self.assertEqual((cost, ceiling), (21, 4))
        self.assertFalse(allowed)

    def test_chained_climb_blocked(self):
        cost, ceiling, allowed = rm.ladder_climb(["fast", "medium", "heavy"])
        self.assertEqual((cost, ceiling), (26, 4))
        self.assertFalse(allowed)

    def test_relaxed_multiple_allows_the_same_climb(self):
        cost, ceiling, allowed = rm.ladder_climb(["fast", "medium"], multiple=10)
        self.assertEqual((cost, ceiling), (6, 10))
        self.assertTrue(allowed)


class GoRuleTests(unittest.TestCase):
    """The opencode-go rule set: every gate fails loudly, clean pool passes."""

    @classmethod
    def setUpClass(cls):
        cls.rows = rm.go_parse_models(load_fixture_doc())
        cls.models = {row["id"]: row for row in cls.rows}
        cls.manifest = load_go_manifest()

    def run_rules(self, pools, models=None, cfg=None):
        return rm.run_validation("opencode-go", cfg or self.manifest, pools,
                                 models=self.models if models is None
                                 else models)

    @staticmethod
    def clean_pool():
        return {"go-deepseek-glm-minimax": {
            "fast": {"model": "deepseek-v4.1-flash", "effort": "max"},
            "medium": {"model": "glm-5.3", "effort": "max"},
            "heavy": {"model": "minimax-m4", "effort": "max"},
        }}

    def test_rule_set_wiring(self):
        self.assertEqual(rm.RULE_SETS["opencode-go"],
                         ["R1", "R2", "R3", "R4", "R6", "R7", "R8", "R9",
                          "R10", "R11", "R13", "R14"])
        self.assertEqual(rm.RULE_SETS["routerai"], ["R1", "R8", "R9"])
        for rule_id in rm.RULE_SETS["opencode-go"]:
            self.assertIn(rule_id, rm.RULES, rule_id)

    def test_clean_pool_passes_every_rule(self):
        self.assertEqual(self.run_rules(self.clean_pool()), [])

    def test_r1_unknown_model(self):
        pools = {"p": {"fast": {"model": "no-such-model"}}}
        self.assertIn("R1:", self.run_rules(pools)[0])

    def test_r2_non_chat_types_rejected(self):
        pools = {"p": {"fast": {"model": "jev-1.14"}}}
        self.assertTrue(any(m.startswith("R2:") for m in self.run_rules(pools)))

    def test_r3_free_models_never_candidates(self):
        pools = {"p": {"fast": {"model": "muse-ember-1.1-free"}}}
        self.assertTrue(any(m.startswith("R3:") for m in self.run_rules(pools)))

    def test_r4_pool_effort_must_be_in_catalogue(self):
        pools = {"p": {"fast": {"model": "glm-5.3", "effort": "medium"}}}
        self.assertTrue(any(m.startswith("R4:") for m in self.run_rules(pools)))

    def test_r4_representable_effort_passes(self):
        pools = {"p": {"fast": {"model": "glm-5.3", "effort": "max"},
                      "medium": {"model": "kimi-k3", "effort": "max"},
                      "heavy": {"model": "minimax-m4", "effort": "low"}}}
        self.assertFalse(any(m.startswith("R4:")
                             for m in self.run_rules(pools)))

    def test_r4_effort_on_a_listless_model_fires(self):
        # mimo-v2.6-flash publishes no effort list at all
        pools = {"p": {"fast": {"model": "mimo-v2.6-flash", "effort": "low"}}}
        self.assertTrue(any(m.startswith("R4:") for m in self.run_rules(pools)))

    def test_r6_limited_regions_is_hard(self):
        pools = {"p": {"fast": {"model": "muse-spark-1.2-contributor"}}}
        messages = self.run_rules(pools)
        self.assertTrue(any(m.startswith("R6:") for m in messages))

    def test_r6_allowed_by_pool_flag(self):
        pools = {"p": {"fast": {"model": "muse-spark-1.2-contributor",
                                "allow_limited_regions": True,
                                "allow_training": True}}}
        messages = self.run_rules(pools)
        self.assertFalse(any(m.startswith("R6:") for m in messages))
        self.assertFalse(any(m.startswith("R7:") for m in messages))

    def test_r7_training_is_hard(self):
        pools = {"p": {"fast": {"model": "iceman-contributor-free"}}}
        messages = self.run_rules(pools)
        self.assertTrue(any(m.startswith("R7:") for m in messages))

    def test_r10_limits_floor(self):
        row = rm.go_parse_models(synth_catalogue(
            synth_model("tiny-ctx", ctx=8192, out=512)))[0]
        models = {"tiny-ctx": row}
        pools = {"p": {"fast": {"model": "tiny-ctx"}}}
        self.assertTrue(any(m.startswith("R10:")
                            for m in self.run_rules(pools, models=models)))

    def test_r11_cost_must_be_under_allowance(self):
        row = rm.go_parse_models(synth_catalogue(
            synth_model("too-pricey", in_=100, out_=100,
                        monthly={"go": 1, "go-plus": 2, "go-teams": 2})))[0]
        models = {"too-pricey": row}
        pools = {"p": {"fast": {"model": "too-pricey"}}}
        self.assertTrue(any(m.startswith("R11:")
                            for m in self.run_rules(pools, models=models)))

    def test_r13_monthly_usage_covers_every_plan(self):
        row = rm.go_parse_models(synth_catalogue(
            synth_model("single-plan", monthly={"go": 50})))[0]
        models = {"single-plan": row}
        pools = {"p": {"fast": {"model": "single-plan"}}}
        self.assertTrue(any(m.startswith("R13:")
                            for m in self.run_rules(pools, models=models)))

    def test_r14_price_band_as_fetched(self):
        row = rm.go_parse_models(synth_catalogue(
            synth_model("dust-cheap", in_=0.001)))[0]
        models = {"dust-cheap": row}
        pools = {"p": {"fast": {"model": "dust-cheap"}}}
        self.assertTrue(any(m.startswith("R14:")
                            for m in self.run_rules(pools, models=models)))

    def test_r8_burn_must_be_monotonic(self):
        pools = {"p": {"fast": {"model": "deepseek-v4.1-flash"},
                       "medium": {"model": "minimax-m4"},
                       "heavy": {"model": "glm-5.3"}}}
        self.assertTrue(any(m.startswith("R8:")
                            for m in self.run_rules(pools)))

    def test_r9_fast_is_the_preset_minimum(self):
        pools = {"p": {"fast": {"model": "glm-5.3"},
                       "medium": {"model": "deepseek-v4.1-flash"},
                       "heavy": {"model": "minimax-m4"}}}
        self.assertTrue(any(m.startswith("R9:")
                            for m in self.run_rules(pools)))


class GoFetchContractTests(unittest.TestCase):
    """snapshot --provider opencode-go through a stubbed HTTP layer."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.pack = Path(self._tmp.name) / "opencode-go"
        self.pack.mkdir(parents=True)
        (self.pack / "manifest.json").write_bytes(GO_MANIFEST_PATH.read_bytes())
        self._saved_active = rm.active_provider()
        rm.set_active_provider("opencode-go", self.pack)
        self.addCleanup(rm.set_active_provider, self._saved_active.id,
                        self._saved_active.dir)
        self._saved_http = rm.http_get
        self.manifest = load_go_manifest()
        self.payload = FIXTURE.read_bytes()

    def tearDown(self):
        rm.http_get = self._saved_http

    def test_403_without_user_agent_is_a_hard_error(self):
        # The endpoint 403s UA-less requests; a manifest without user_agent
        # produces exactly that request shape.
        manifest = copy.deepcopy(self.manifest)
        manifest.pop("user_agent", None)
        (self.pack / "manifest.json").write_text(
            json.dumps(manifest), encoding="utf-8")

        def fake_http_get(url, headers, timeout=120):
            if "User-Agent" not in headers:
                raise urllib.error.HTTPError(
                    url, 403, "Forbidden", {},
                    io.BytesIO(b'{"error":"a User-Agent is required"}'))
            return self.payload

        rm.http_get = fake_http_get
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            with contextlib.redirect_stdout(io.StringIO()):
                rc = rm.cmd_snapshot(SimpleNamespace())
        self.assertEqual(rc, 2)
        self.assertIn("error:", err.getvalue())
        self.assertIn("403", err.getvalue())
        # the body is archived for debugging ...
        errors = list((self.pack / "data" / "raw").glob("*.error.json"))
        self.assertEqual(len(errors), 1)
        self.assertIn(b"a User-Agent is required", errors[0].read_bytes())
        # ... and nothing was written to the DB
        self.assertFalse((self.pack / "data" / "go.db").exists())

    def test_200_with_manifest_headers_snapshots(self):
        seen = []

        def fake_http_get(url, headers, timeout=120):
            seen.append(headers)
            return self.payload

        rm.http_get = fake_http_get
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = rm.cmd_snapshot(SimpleNamespace())
        self.assertEqual(rc, 0)
        # the request carried the manifest UA + headers
        self.assertEqual(seen[0]["User-Agent"],
                         self.manifest["user_agent"])
        self.assertEqual(seen[0]["Accept"], "application/json")
        # the raw payload is archived verbatim ...
        raws = list((self.pack / "data" / "raw").glob("*.json"))
        self.assertEqual(len(raws), 1)
        self.assertEqual(raws[0].read_bytes(), self.payload)
        # ... and the DB holds every model
        con = sqlite3.connect(str(self.pack / "data" / "go.db"))
        try:
            n = con.execute("SELECT COUNT(*) FROM go_model").fetchone()[0]
        finally:
            con.close()
        self.assertEqual(n, 38)
        self.assertIn("38", out.getvalue())
        # a same-day rerun with an unchanged payload rewrites nothing
        with contextlib.redirect_stdout(io.StringIO()) as again:
            rc = rm.cmd_snapshot(SimpleNamespace())
        self.assertEqual(rc, 0)
        self.assertIn("unchanged since", again.getvalue())
        self.assertEqual(len(list((self.pack / "data" / "raw")
                                  .glob("*.json"))), 1)

    def test_parse_failure_is_a_hard_error_with_no_partial_write(self):
        rm.http_get = lambda url, headers, timeout=120: b"not-json-at-all{"
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            rc = rm.cmd_snapshot(SimpleNamespace())
        self.assertEqual(rc, 2)
        self.assertIn("error:", err.getvalue())
        self.assertFalse((self.pack / "data" / "go.db").exists())

    def test_routerai_dispatch_stays_on_the_routerai_path(self):
        rm.set_active_provider("routerai", self._saved_active.dir)
        saved = rm.cmd_snapshot_routerai
        rm.cmd_snapshot_routerai = lambda args: 42
        try:
            self.assertEqual(rm.cmd_snapshot(SimpleNamespace()), 42)
        finally:
            rm.cmd_snapshot_routerai = saved


if __name__ == "__main__":
    unittest.main()
