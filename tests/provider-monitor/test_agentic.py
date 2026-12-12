#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Tests for the Agent Arena Index ranking path.

Stdlib unittest only (no pytest). Run from the repo root:

    python -m unittest discover -s tests/provider-monitor -v
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]
                       / "skills" / "provider-monitor" / "scripts"))

import provider_monitor as rm  # noqa: E402


def make_cfg(**overrides):
    cfg = {
        "tier_order": ["fast", "medium", "heavy"],
        "pool_ceiling_rub": 500,
        "tier_ceiling_rub": {"heavy": 1000},
        "matrix_cap_rub": 500,
        "alt_margin": 10,
        "stale_after_days": 28,
        "display_vendor_order": ["OpenAI", "Qwen"],
        "provider_tiers": {
            "openai": [{"contains": "luna", "tier": "fast"},
                       {"contains": "sol", "tier": "heavy"}],
            "qwen": [{"contains": "flash", "tier": "fast"},
                     {"contains": "max", "tier": "heavy"}],
        },
        "exclude_families": [],
        "exclude_id_tokens": [],
        "tier_keywords": {},
    }
    cfg.update(overrides)
    return cfg


def contender(mid, effort, rank, index):
    return {"board": "agentic", "rank": rank, "rating": index, "index": index,
            "effort": effort, "arena_name": "%s %s" % (mid, effort), "id": mid}


def row(mid, vendor, name, total, created=0):
    return {"id": mid, "name": name, "vendor": vendor, "sum": total, "created": created}


class RankFirstTests(unittest.TestCase):
    """Best agentic rank wins; `created` is only a tiebreak."""

    def test_better_rank_beats_newer_model(self):
        cfg = make_cfg()
        rows = [row("qwen/qwen-old", "Qwen", "Qwen: old max", 100.0, created=1),
                row("qwen/qwen-new", "Qwen", "Qwen: new max", 100.0, created=999)]
        arena = {("qwen/qwen-old", ""): contender("qwen/qwen-old", "", 5, 1400.0),
                 ("qwen/qwen-new", ""): contender("qwen/qwen-new", "", 40, 1100.0)}
        cell, _source, info = rm.fill_matrix(cfg, rows, arena)
        self.assertEqual(cell[("heavy", "Qwen")], "qwen/qwen-old")
        self.assertEqual(info[("heavy", "Qwen")]["rank"], 5)

    def test_created_breaks_equal_rank_ties(self):
        cfg = make_cfg()
        rows = [row("qwen/a", "Qwen", "Qwen: a max", 100.0, created=1),
                row("qwen/b", "Qwen", "Qwen: b max", 100.0, created=999)]
        arena = {("qwen/a", ""): contender("qwen/a", "", 7, 1200.0),
                 ("qwen/b", ""): contender("qwen/b", "", 7, 1200.0)}
        cell, _source, _info = rm.fill_matrix(cfg, rows, arena)
        self.assertEqual(cell[("heavy", "Qwen")], "qwen/b")


class EffortContenderTests(unittest.TestCase):
    """Two efforts of one catalogue id compete as two models."""

    def test_best_effort_row_wins_for_one_id(self):
        cfg = make_cfg()
        rows = [row("openai/gpt-6-luna", "OpenAI", "OpenAI: GPT-6 Luna", 65.0)]
        arena = {("openai/gpt-6-luna", "Max"): contender("openai/gpt-6-luna", "Max", 38, 1098.8),
                 ("openai/gpt-6-luna", "Low"): contender("openai/gpt-6-luna", "Low", 61, 1015.1)}
        cell, _source, info = rm.fill_matrix(cfg, rows, arena)
        self.assertEqual(cell[("fast", "OpenAI")], "openai/gpt-6-luna")
        self.assertEqual(info[("fast", "OpenAI")]["effort"], "Max")
        self.assertEqual(info[("fast", "OpenAI")]["rank"], 38)

    def test_contenders_of_returns_best_rank_first(self):
        arena = {("openai/x", "Low"): contender("openai/x", "Low", 61, 1015.1),
                 ("openai/x", "Max"): contender("openai/x", "Max", 38, 1098.8)}
        found = rm.contenders_of(arena, "openai/x")
        self.assertEqual([c["effort"] for c in found], ["Max", "Low"])


class EligibilityTests(unittest.TestCase):
    """Only an Agent Arena row makes a model eligible."""

    def test_unranked_model_never_fills_a_cell(self):
        cfg = make_cfg()
        rows = [row("qwen/qwen-cheap", "Qwen", "Qwen: cheap max", 10.0)]
        cell, _source, _info = rm.fill_matrix(cfg, rows, {})
        self.assertEqual(cell, {})

    def test_over_cap_model_is_excluded_and_leaves_cell_empty(self):
        cfg = make_cfg()
        rows = [row("qwen/expensive", "Qwen", "Qwen: expensive max", 4000.0)]
        arena = {("qwen/expensive", ""): contender("qwen/expensive", "", 3, 1400.0)}
        cell, _source, _info = rm.fill_matrix(cfg, rows, arena)
        self.assertEqual(cell, {})


class OverCapFlagTests(unittest.TestCase):
    """The flag reports the budget trade-off, not an impossible rank inversion."""

    def test_flag_names_the_better_contender_blocked_by_the_cap(self):
        cfg = make_cfg()
        rows = [row("openai/cheap", "OpenAI", "OpenAI: cheap sol", 100.0),
                row("openai/frontier", "OpenAI", "OpenAI: frontier sol", 6000.0)]
        arena = {("openai/cheap", ""): contender("openai/cheap", "", 40, 1100.0),
                 ("openai/frontier", ""): contender("openai/frontier", "", 5, 1281.2)}
        cell, _src, info = rm.fill_matrix(cfg, rows, arena)
        self.assertEqual(cell[("heavy", "OpenAI")], "openai/cheap")
        flag = info[("heavy", "OpenAI")]["flag"]
        self.assertIn("Over cap", flag)
        self.assertIn("#5", flag)

    def test_no_flag_when_the_pick_is_the_best_contender(self):
        cfg = make_cfg()
        rows = [row("openai/best", "OpenAI", "OpenAI: best sol", 100.0),
                row("openai/worse", "OpenAI", "OpenAI: worse sol", 6000.0)]
        arena = {("openai/best", ""): contender("openai/best", "", 5, 1281.2),
                 ("openai/worse", ""): contender("openai/worse", "", 40, 1100.0)}
        _cell, _src, info = rm.fill_matrix(cfg, rows, arena)
        self.assertIsNone(info[("heavy", "OpenAI")]["flag"])


class StalenessTests(unittest.TestCase):
    def test_days_between_snapshot_and_day(self):
        self.assertEqual(rm.staleness_days("2026-12-04", "2027-01-05"), 32)
        self.assertEqual(rm.staleness_days("2026-12-04", "2026-12-04"), 0)

    def test_missing_or_bad_snapshot_is_none(self):
        self.assertIsNone(rm.staleness_days("", "2026-12-04"))
        self.assertIsNone(rm.staleness_days("not-a-date", "2026-12-04"))

    def test_threshold_is_inclusive_of_the_configured_window(self):
        cfg = make_cfg(stale_after_days=28)
        self.assertEqual(rm.staleness_days("2026-12-04", "2026-12-31"), 27)
        self.assertFalse(rm.staleness_days("2026-12-04", "2026-12-31") > cfg["stale_after_days"])
        self.assertEqual(rm.staleness_days("2026-12-04", "2027-01-02"), 29)
        self.assertTrue(rm.staleness_days("2026-12-04", "2027-01-02") > cfg["stale_after_days"])


class ArenaOfTests(unittest.TestCase):
    def test_accepts_contender_map_and_returns_best(self):
        arena = {("qwen/x", "Low"): contender("qwen/x", "Low", 50, 1000.0),
                 ("qwen/x", "Max"): contender("qwen/x", "Max", 9, 1300.0)}
        self.assertEqual(rm.arena_of(arena, "qwen/x")["rank"], 9)

    def test_accepts_a_plain_list(self):
        arena = [contender("qwen/x", "Max", 9, 1300.0),
                 contender("qwen/x", "Low", 50, 1000.0)]
        self.assertEqual(rm.arena_of(arena, "qwen/x")["rank"], 9)

    def test_unknown_model_is_none(self):
        self.assertIsNone(rm.arena_of({}, "qwen/nope"))


if __name__ == "__main__":
    unittest.main()
