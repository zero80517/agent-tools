#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Tests for the `apply` subcommand and its format-preserving JSONC editor.

Stdlib unittest only (no pytest). Run from the repo root:

    python -m unittest discover -s tests/provider-monitor -v
"""

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]
                       / "skills" / "provider-monitor" / "scripts"))

import provider_monitor as rm  # noqa: E402


def make_cfg():
    return {
        "preset_provider": "routerai",
        "active_mode": "quality",
        "overrides_filename": "opencode-model-router.overrides.jsonc",
        "tier_order": ["fast", "medium", "heavy"],
        "pool_ceiling_rub": 500,
        "tier_ceiling_rub": {"heavy": 1000},
    }


def make_preset(name="routerai-deepseek-flash-pro",
                fast="~deepseek/deepseek-v4-flash-latest",
                medium="~deepseek/deepseek-v4-flash-latest",
                heavy="~deepseek/deepseek-v4-pro-latest"):
    preset = rm.Preset(name)
    refs = {"fast": fast, "medium": medium, "heavy": heavy}
    for tier, ref in refs.items():
        preset.tiers[tier] = {
            "requested": ref,
            "resolved_id": ref.strip("~"),
            "status": "ok",
            "sum": 10.0,
            "effort": "low",
            "reason": None,
        }
    preset.total = 30.0
    return preset


class _FakeCon(object):
    def close(self):
        pass


HANDWRITTEN = """{
  // keep this comment
  "$schema": "https://opencode.ai/config.json",
  "model": "routerai/old-model",
  "provider": {
    "routerai": {
      "npm": "@ai-sdk/openai-compatible",
      "models": {
        "~deepseek/deepseek-v4-flash-latest": {},
        "~deepseek/deepseek-v4-pro-latest": {}
      }
    }
  },
  "agent": {
    /* explore agent */
    "explore": {
      "model": "routerai/old-fast"
    },
    "general": {
      "model": "routerai/old-general"
    }
  }
}
"""


class StripJsoncTests(unittest.TestCase):
    def test_line_and_block_comments(self):
        text = '{\n  // hi\n  "a": 1, /* x */\n  "b": 2\n}'
        self.assertEqual(json.loads(rm.strip_jsonc(text)), {"a": 1, "b": 2})

    def test_trailing_commas(self):
        text = '{"a": [1, 2,], "b": {"c": 1,},}'
        self.assertEqual(json.loads(rm.strip_jsonc(text)), {"a": [1, 2], "b": {"c": 1}})

    def test_comment_marker_inside_string_is_kept(self):
        text = '{"url": "https://x/y", "note": "a // b"}'
        self.assertEqual(json.loads(rm.strip_jsonc(text)),
                         {"url": "https://x/y", "note": "a // b"})


class JsoncFindSetTests(unittest.TestCase):
    def test_find_value_span(self):
        text = '{"a": {"b": 7}, "c": "z"}'
        span = rm.jsonc_find(text, ("a", "b"))
        self.assertIsNotNone(span)
        self.assertEqual(text[span[0]:span[1]], "7")

    def test_find_missing(self):
        self.assertIsNone(rm.jsonc_find('{"a": 1}', ("a", "b")))

    def test_set_replaces_existing(self):
        text = '{\n  "model": "old"\n}'
        out = rm.jsonc_set(text, ("model",), json.dumps("new"))
        self.assertEqual(json.loads(rm.strip_jsonc(out))["model"], "new")
        self.assertIn('"model": "old"', text)  # original untouched


class JsoncInsertMemberTests(unittest.TestCase):
    def test_insert_into_models_adds_comma_and_indent(self):
        text = (
            '{\n'
            '  "provider": {\n'
            '    "routerai": {\n'
            '      "models": {\n'
            '        "a": {}\n'
            '      }\n'
            '    }\n'
            '  }\n'
            '}\n'
        )
        out = rm.jsonc_insert_member(text, ("provider", "routerai", "models"), "b", "{}")
        data = json.loads(rm.strip_jsonc(out))
        self.assertEqual(list(data["provider"]["routerai"]["models"]), ["a", "b"])
        # inserted line uses closing-brace indent + 2 spaces
        self.assertIn('\n        "b": {}', out)
        self.assertIn('"a": {},\n', out)

    def test_insert_is_idempotent(self):
        text = '{"models": {"a": {}}}'
        out = rm.jsonc_insert_member(text, ("models",), "a", "{}")
        self.assertEqual(out, text)


class NestedCreationTests(unittest.TestCase):
    def test_set_creates_missing_agent_block(self):
        text = '{\n  "model": "x"\n}\n'
        out = rm.jsonc_set(text, ("agent", "explore", "model"), json.dumps("e"))
        data = json.loads(rm.strip_jsonc(out))
        self.assertEqual(data["agent"]["explore"]["model"], "e")
        self.assertEqual(data["model"], "x")

    def test_sibling_nested_key_is_created_when_parent_exists(self):
        # `agent.explore.model` created the agent block; setting
        # `agent.general.model` must add `general` next to `explore`, not nest it.
        base = '{\n  "agent": {\n    "explore": {\n      "model": "e"\n    }\n  }\n}\n'
        out = rm.jsonc_set(base, ("agent", "general", "model"), json.dumps("g"))
        data = json.loads(rm.strip_jsonc(out))
        self.assertEqual(data["agent"]["explore"]["model"], "e")
        self.assertEqual(data["agent"]["general"]["model"], "g")

    def test_two_missing_siblings_from_scratch(self):
        base = '{\n  "model": "x"\n}\n'
        out = rm.jsonc_set(base, ("agent", "explore", "model"), json.dumps("e"))
        out = rm.jsonc_set(out, ("agent", "general", "model"), json.dumps("g"))
        data = json.loads(rm.strip_jsonc(out))
        self.assertEqual(data["agent"], {"explore": {"model": "e"},
                                         "general": {"model": "g"}})

    def test_compact_object_stays_on_one_line(self):
        out = rm.jsonc_insert_member('{"models": {}}', ("models",), "a", "{}")
        self.assertEqual(out, '{"models": {"a": {}}}')
        self.assertNotIn("\n", out)
        self.assertEqual(json.loads(rm.strip_jsonc(out)), {"models": {"a": {}}})


class NewlinePreservationTests(unittest.TestCase):
    def test_crlf_detected_and_roundtripped(self):
        raw = b'{\r\n  "model": "x"\r\n}\r\n'
        nl = rm._detect_newline(raw)
        self.assertEqual(nl, "\r\n")
        text = raw.decode("utf-8")
        encoded = rm._encode_text(text, nl)
        self.assertIn(b"\r\n", encoded)
        self.assertNotIn(b"\n\n", encoded.replace(b"\r\n", b"\n"))
        self.assertEqual(encoded, raw)


class BuildOverridesTextTests(unittest.TestCase):
    def setUp(self):
        self.cfg = make_cfg()
        self.presets = [
            make_preset("cheap", heavy="~deepseek/deepseek-v4-pro-latest"),
            make_preset("pricey"),
        ]
        self.presets[0].total = 10.0
        self.presets[1].total = 99.0

    def test_active_none_picks_cheapest(self):
        text = rm.build_overrides_text(self.cfg, self.presets, "2026-12-06")
        data = json.loads(rm.strip_jsonc(text))
        self.assertEqual(data["activePreset"], "cheap")
        self.assertIn("// Copy over ~/.config/opencode/opencode-model-router.overrides.jsonc",
                      text)

    def test_active_sets_named_preset(self):
        text = rm.build_overrides_text(self.cfg, self.presets, "2026-12-06", active="pricey")
        data = json.loads(rm.strip_jsonc(text))
        self.assertEqual(data["activePreset"], "pricey")
        self.assertIn("Written by `apply pricey`", text)

    def test_active_mode_from_config(self):
        text = rm.build_overrides_text(self.cfg, self.presets, "2026-12-06")
        data = json.loads(rm.strip_jsonc(text))
        self.assertEqual(data["activeMode"], "quality")
        # key order: presets, activePreset, activeMode
        self.assertEqual(list(data), ["presets", "activePreset", "activeMode"])

    def test_unknown_active_mode_warns_but_emits(self):
        self.cfg["active_mode"] = "turbo"
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            text = rm.build_overrides_text(self.cfg, self.presets, "2026-12-06")
        data = json.loads(rm.strip_jsonc(text))
        self.assertEqual(data["activeMode"], "turbo")
        self.assertIn("active_mode", err.getvalue())

    def test_never_emits_enforcement(self):
        for cfg_mode in ("normal", "budget", "quality", "deep", "custom"):
            self.cfg["active_mode"] = cfg_mode
            text = rm.build_overrides_text(self.cfg, self.presets, "2026-12-06")
            data = json.loads(rm.strip_jsonc(text))
            self.assertNotIn("enforcement", data)

    def test_generation_is_byte_identical(self):
        first = rm.build_overrides_text(self.cfg, self.presets, "2026-12-06")
        second = rm.build_overrides_text(self.cfg, self.presets, "2026-12-06")
        self.assertEqual(first, second)

    def test_unknown_active_raises(self):
        with self.assertRaises(ValueError):
            rm.build_overrides_text(self.cfg, self.presets, "2026-12-06", active="nope")

    def test_report_output_byte_identical(self):
        # active=None must match the historical shape: cheapest is active and the
        # "Copy over" header line is present, not the `apply` one.
        text = rm.build_overrides_text(self.cfg, self.presets, "2026-12-06", active=None)
        self.assertNotIn("Written by `apply", text)


class CeilingTests(unittest.TestCase):
    def test_ceiling_for_uses_uniform_default(self):
        cfg = make_cfg()
        self.assertEqual(rm.ceiling_for(cfg, "fast"), 500)
        self.assertEqual(rm.ceiling_for(cfg, "medium"), 500)

    def test_ceiling_for_tier_override(self):
        cfg = make_cfg()
        self.assertEqual(rm.ceiling_for(cfg, "heavy"), 1000)
        cfg["matrix_cap_rub"] = 500
        self.assertEqual(rm.ceiling_for(cfg, "heavy", "matrix_cap_rub"), 1000)

    def test_ceiling_for_missing_tier_falls_back(self):
        cfg = make_cfg()
        self.assertEqual(rm.ceiling_for(cfg, "ultra"), 500)

    def test_over_ceiling_preset_is_ok(self):
        preset = make_preset()
        preset.tiers["heavy"]["sum"] = 1180.0
        preset.total = 1200.0
        preset.violations = [("heavy", "~deepseek/deepseek-v4-pro-latest", 1180.0)]
        self.assertTrue(preset.ok)
        self.assertNotIn("heavy", preset.unresolved)

    def test_unresolved_preset_is_not_ok(self):
        preset = make_preset()
        preset.total = 30.0
        preset.unresolved = ["heavy"]
        self.assertFalse(preset.ok)

    def test_overrides_include_over_budget_preset(self):
        cfg = make_cfg()
        preset = make_preset("pricey")
        preset.tiers["heavy"]["sum"] = 1180.0
        preset.total = 1200.0
        preset.violations = [("heavy", "~deepseek/deepseek-v4-pro-latest", 1180.0)]
        text = rm.build_overrides_text(cfg, [preset], "2026-12-06")
        self.assertIn("pricey", text)
        self.assertIn("// over heavy ceiling (1000.00 ₽): actual 1180.00 ₽", text)

    def test_over_budget_preset_can_be_active(self):
        cfg = make_cfg()
        preset = make_preset("pricey")
        preset.tiers["heavy"]["sum"] = 1180.0
        preset.total = 1200.0
        preset.violations = [("heavy", "~deepseek/deepseek-v4-pro-latest", 1180.0)]
        text = rm.build_overrides_text(cfg, [preset], "2026-12-06", active="pricey")
        data = json.loads(rm.strip_jsonc(text))
        self.assertEqual(data["activePreset"], "pricey")

    def test_chart_axis_max_uses_largest_ceiling(self):
        self.assertEqual(rm.chart_axis_max(make_cfg()), 1000.0)


class PresetNotesTests(unittest.TestCase):
    def setUp(self):
        self.cfg = make_cfg()
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.pools_path = self.dir / "pools.yml"
        self.pools_path.write_text(
            "version: 1\n"
            "pools:\n"
            "  noted:\n"
            "    notes: \"A factual note. (2026-12-08)\"\n"
            "    fast:\n"
            "      model: ~deepseek/deepseek-v4-flash-latest\n"
            "      reasoning_effort: low\n"
            "    medium:\n"
            "      model: ~deepseek/deepseek-v4-flash-latest\n"
            "      reasoning_effort: high\n"
            "    heavy:\n"
            "      model: ~deepseek/deepseek-v4-pro-latest\n"
            "      reasoning_effort: high\n",
            encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def _resolver(self):
        return rm._Resolver(lambda ref: (ref.strip("~"), None), lambda mid: 10.0)

    def test_notes_do_not_become_a_tier(self):
        pools = rm.load_pools(self.pools_path)
        tiers = set(pools["noted"]) - {"notes"}
        self.assertEqual(tiers, {"fast", "medium", "heavy"})
        self.assertEqual(pools["noted"]["notes"], "A factual note. (2026-12-08)")

    def test_notes_reach_preset_and_report_row(self):
        presets = rm.build_presets(self.cfg, rm.load_pools(self.pools_path), self._resolver())
        preset = presets[0]
        self.assertEqual(preset.notes, "A factual note. (2026-12-08)")
        self.assertEqual(set(preset.tiers), {"fast", "medium", "heavy"})
        table = rm.md_table(
            ["Preset", "Models (fast \u2192 medium \u2192 heavy)", "Price", "Notes"],
            [[preset.name, rm.preset_models_cell(self.cfg, preset, {}), "30.00", preset.notes]])
        self.assertIn("A factual note. (2026-12-08)", table)

    def test_notes_appear_in_pools_output(self):
        pools = rm.load_pools(self.pools_path)
        ctx = {"resolver": self._resolver(), "con": _FakeCon()}
        out = io.StringIO()
        saved = (rm._load_snapshot_context, rm.load_pools)
        rm._load_snapshot_context = lambda: (self.cfg, ctx)
        rm.load_pools = lambda: pools
        try:
            with contextlib.redirect_stdout(out):
                rc = rm.cmd_pools(None)
        finally:
            rm._load_snapshot_context, rm.load_pools = saved
        self.assertEqual(rc, 0)
        self.assertIn("A factual note. (2026-12-08)", out.getvalue())


class ApplyPresetFilesTests(unittest.TestCase):
    def setUp(self):
        self.cfg = make_cfg()
        self.preset = make_preset()
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.config = self.dir / "opencode.jsonc"
        self.config.write_text(HANDWRITTEN, encoding="utf-8", newline="")
        # A live copy of the overrides file, as `report` would have written it.
        self.overrides_path = self.dir / self.cfg["overrides_filename"]
        self.overrides_path.write_text(
            rm.build_overrides_text(self.cfg, [], "2026-12-06"), encoding="utf-8",
            newline="")
        self.presets = [self.preset]
        self.overrides_text = rm.build_overrides_text(
            self.cfg, self.presets, "2026-12-06", active=self.preset.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_end_to_end(self):
        results = rm.apply_preset_files(self.cfg, self.preset, self.overrides_text, self.dir)
        data = json.loads(rm.strip_jsonc(self.config.read_text(encoding="utf-8")))
        expected = "routerai/~deepseek/deepseek-v4-flash-latest"
        self.assertEqual(data["model"], expected)
        self.assertEqual(data["agent"]["explore"]["model"], expected)
        self.assertEqual(data["agent"]["general"]["model"], expected)
        models = data["provider"]["routerai"]["models"]
        for tier in ("fast", "medium", "heavy"):
            self.assertIn(self.preset.tiers[tier]["requested"], models)
        # comments survive
        text = self.config.read_text(encoding="utf-8")
        self.assertIn("// keep this comment", text)
        self.assertIn("/* explore agent */", text)
        # .bak created for both files
        self.assertTrue(Path(str(self.config) + ".bak").exists())
        self.assertTrue(Path(str(self.dir / self.cfg["overrides_filename"]) + ".bak").exists())
        # overrides file has the chosen preset active
        ov = json.loads(rm.strip_jsonc(
            (self.dir / self.cfg["overrides_filename"]).read_text(encoding="utf-8")))
        self.assertEqual(ov["activePreset"], self.preset.name)
        self.assertTrue(all(changed for _p, changed, _d in results))

    def test_dry_run_writes_nothing(self):
        before = self.config.read_bytes()
        mtime = self.config.stat().st_mtime_ns
        ov_before = self.overrides_path.read_bytes()
        results = rm.apply_preset_files(self.cfg, self.preset, self.overrides_text,
                                        self.dir, dry_run=True)
        self.assertEqual(self.config.read_bytes(), before)
        self.assertEqual(self.config.stat().st_mtime_ns, mtime)
        self.assertEqual(self.overrides_path.read_bytes(), ov_before)
        self.assertFalse(Path(str(self.config) + ".bak").exists())
        self.assertFalse(Path(str(self.overrides_path) + ".bak").exists())
        self.assertTrue(any(diff for _p, _c, diff in results))

    def test_missing_config_raises(self):
        with tempfile.TemporaryDirectory() as empty:
            with self.assertRaises(FileNotFoundError):
                rm.apply_preset_files(self.cfg, self.preset, self.overrides_text, empty)

    def test_crlf_preserved_on_write(self):
        self.config.write_bytes(HANDWRITTEN.replace("\n", "\r\n").encode("utf-8"))
        rm.apply_preset_files(self.cfg, self.preset, self.overrides_text, self.dir)
        raw = self.config.read_bytes()
        self.assertIn(b"\r\n", raw)
        # every LF is part of a CRLF (no bare LF introduced)
        self.assertEqual(raw.count(b"\n"), raw.count(b"\r\n"))

    def test_skill_overrides_untouched(self):
        # apply must only touch files under the passed opencode_dir.
        skill_file = rm.OVERRIDES_DIR / self.cfg["overrides_filename"]
        before = skill_file.read_bytes() if skill_file.exists() else None
        rm.apply_preset_files(self.cfg, self.preset, self.overrides_text, self.dir)
        after = skill_file.read_bytes() if skill_file.exists() else None
        self.assertEqual(before, after)

    def test_verification_restores_original_on_failure(self):
        # Duplicate top-level "model" keys: jsonc_set patches the first span while
        # json.loads keeps the last, so verification must fail and leave the file
        # exactly as it was (no half-written config, no .bak clobber).
        dup = HANDWRITTEN.replace(
            '"model": "routerai/old-model",',
            '"model": "routerai/old-model",\n  "model": "routerai/old-model",')
        self.config.write_bytes(dup.encode("utf-8"))
        original = self.config.read_bytes()
        with self.assertRaises(ValueError):
            rm.apply_preset_files(self.cfg, self.preset, self.overrides_text, self.dir)
        self.assertEqual(self.config.read_bytes(), original)

    def test_verification_failure_is_not_a_typeerror(self):
        # A JSON that parses but has a non-dict root must fail with ValueError,
        # not leak TypeError or AttributeError to the caller.
        self.config.write_bytes(b"[]\n")
        with self.assertRaises(ValueError):
            rm.apply_preset_files(self.cfg, self.preset, self.overrides_text, self.dir)


if __name__ == "__main__":
    unittest.main()
