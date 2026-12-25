#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Tests for the Agent Arena board import/fetch workflow.

Stdlib unittest only (no pytest). Run from the repo root:

    python -m unittest discover -s tests/provider-monitor -v
"""

import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[2]
                       / "skills" / "provider-monitor" / "scripts"))

import arena_import as ai  # noqa: E402


ITEMS = [
    {
        "position": 1,
        "name": "GPT-6 Astra (Max)",
        "url": "https://arena.ai/leaderboard/agent/gpt-6-astra-max",
    },
    {
        "position": 2,
        "name": "Claude Fable 5.2 (Low)",
        "url": "https://arena.ai/leaderboard/agent/claude-fable-5.2-low",
    },
    {
        "position": 3,
        "name": "DeepSeek-V4-Pro (High, 20260813)",
        "url": "https://arena.ai/leaderboard/agent/deepseek-v4-pro",
    },
]

RSC_ROWS = [
    {
        "rank": 1,
        "contenderName": "gpt-6-astra-max",
        "model": "gpt-6",
        "modelOrganization": "OpenAI",
        "avgScore": {"value": 0.3341},
        "sessions": 9146,
        "rankSpread": 3,
    },
    {
        "rank": 2,
        "contenderName": "claude-fable-5.2-low",
        "model": "claude",
        "modelOrganization": "Anthropic",
        "avgScore": {"value": 0.2341},
        "sessions": 8882,
        "rankSpread": 2,
    },
    {
        "rank": 3,
        "contenderName": "deepseek-v4-pro",
        "model": "deepseek",
        "modelOrganization": "DeepSeek",
        "avgScore": {"value": -0.2784},
        "sessions": 5000,
        "rankSpread": 1,
    },
]

EXPECTED_ROWS = [
    {
        "catalogue_id": "",
        "arena_name": "GPT-6 Astra (Max)",
        "effort": "Max",
        "rank": 1,
        "index": "1334.1",
        "sessions": 9146,
        "contender": "gpt-6-astra-max",
        "snapshot_date": "2026-12-23",
    },
    {
        "catalogue_id": "",
        "arena_name": "Claude Fable 5.2 (Low)",
        "effort": "Low",
        "rank": 2,
        "index": "1234.1",
        "sessions": 8882,
        "contender": "claude-fable-5.2-low",
        "snapshot_date": "2026-12-23",
    },
    {
        "catalogue_id": "",
        "arena_name": "DeepSeek-V4-Pro (High, 20260813)",
        "effort": "High",
        "rank": 3,
        "index": "721.6",
        "sessions": 5000,
        "contender": "deepseek-v4-pro",
        "snapshot_date": "2026-12-23",
    },
]

EXPECTED_CSV = (
    "catalogue_id,arena_name,effort,rank,index,sessions,contender,snapshot_date\n"
    ",GPT-6 Astra (Max),Max,1,1334.1,9146,gpt-6-astra-max,2026-12-23\n"
    ",Claude Fable 5.2 (Low),Low,2,1234.1,8882,claude-fable-5.2-low,2026-12-23\n"
    ',"DeepSeek-V4-Pro (High, 20260813)",High,3,721.6,5000,deepseek-v4-pro,2026-12-23\n'
).encode("utf-8")

EXPECTED_CSV_OPENAI_ID = (
    "catalogue_id,arena_name,effort,rank,index,sessions,contender,snapshot_date\n"
    "openai/gpt-6-astra,GPT-6 Astra (Max),Max,1,1334.1,9146,gpt-6-astra-max,2026-12-23\n"
    ",Claude Fable 5.2 (Low),Low,2,1234.1,8882,claude-fable-5.2-low,2026-12-23\n"
    ',"DeepSeek-V4-Pro (High, 20260813)",High,3,721.6,5000,deepseek-v4-pro,2026-12-23\n'
).encode("utf-8")

SEED_OLDER_DATED = (
    "catalogue_id,arena_name,effort,rank,index,sessions,contender,snapshot_date\n"
    "openai/gpt-6-astra,GPT-6 Astra (Max),Max,1,1400.0,1,gpt-6-astra-max,2026-12-01\n"
).encode("utf-8")

SEED_NEWER_DATED = (
    "catalogue_id,arena_name,effort,rank,index,sessions,contender,snapshot_date\n"
    "openai/gpt-6-astra,GPT-6 Astra (Max),Max,1,1400.0,1,gpt-6-astra-max,2027-01-05\n"
).encode("utf-8")

SEED_EQUAL_DATED = EXPECTED_CSV_OPENAI_ID

SEED_EQUAL_DATED_STALE = (
    "catalogue_id,arena_name,effort,rank,index,sessions,contender,snapshot_date\n"
    "openai/gpt-6-astra,GPT-6 Astra (Max),Max,1,1400.0,1,gpt-6-astra-max,2026-12-23\n"
).encode("utf-8")

SEED_UNDATED = (
    "catalogue_id,arena_name,effort,rank,index,sessions,contender,snapshot_date\n"
    "openai/gpt-6-astra,Old Name,Max,1,1000.0,1,gpt-6-astra-max,\n"
).encode("utf-8")


def make_html(items=None, rows=None, stamp="Dec 23, 2026", entries=None):
    """Synthetic saved board page: ld+json ItemList + RSC rows + date stamp."""
    if items is None:
        items = ITEMS
    if rows is None:
        rows = RSC_ROWS
    ld = json.dumps(
        {
            "@context": "https://schema.org",
            "@type": "ItemList",
            "itemListElement": items,
        }
    )
    parts = [
        "<!doctype html><html><head>",
        "<title>Agent Arena Leaderboard: AI Agent Rankings &amp; Benchmarks</title>",
        '<script type="application/ld+json">%s</script>' % ld,
        "</head><body>",
    ]
    if stamp:
        parts.append('<div class="stamp">Updated %s</div>' % stamp)
    for row in rows:
        # Mirror the page: the RSC stream embeds JSON with escaped quotes.
        encoded = json.dumps(json.dumps(row))
        parts.append("<script>self.__next_f.push([1,%s])</script>" % encoded)
    for entry in entries or []:
        encoded = json.dumps(json.dumps(entry))
        parts.append("<script>self.__next_f.push([1,%s])</script>" % encoded)
    parts.append("</body></html>")
    return "\n".join(parts)


class _TempDirMixin:
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self._tmp.name)
        self.addCleanup(self._tmp.cleanup)

    def write_artifact(self, name, text):
        path = self.dir / name
        path.write_bytes(text.encode("utf-8"))
        return path

    def run_cli(self, argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                code = ai.main(argv)
            except SystemExit as exc:
                code = exc.code
        return code, out.getvalue(), err.getvalue()


class ParseIndexScoreTests(_TempDirMixin, unittest.TestCase):
    """indexScore is primary; rows without it fall back to 1000 + 1000*avg."""

    def test_row_index_score_is_parsed_and_preferred_over_avg_score_formula(self):
        rows_payload = [
            {
                "rank": 1,
                "contenderName": "gpt-6-astra-max",
                "model": "gpt-6",
                "modelOrganization": "OpenAI",
                "avgScore": {"value": 0.3341},
                "indexScore": 1400.04,
                "sessions": 9146,
                "rankSpread": 3,
            },
        ]
        items = [ITEMS[0]]
        html = make_html(items=items, rows=rows_payload)
        parsed = ai.parse_rsc_payload(html)
        entry = parsed["gpt-6-astra-max"]
        self.assertEqual(entry["avg_score"], 0.3341)
        self.assertEqual(entry["index_score"], 1400.04)
        rows = ai.build_rows(html)
        # avgScore alone would give 1334.1; indexScore wins and rounds to 1 dp.
        self.assertEqual(rows[0]["index"], "1400.0")

    def test_row_without_index_score_falls_back_to_base_1000_formula(self):
        parsed = ai.parse_rsc_payload(make_html())
        self.assertEqual(
            [parsed[slug]["index_score"] for slug in
             ("gpt-6-astra-max", "claude-fable-5.2-low", "deepseek-v4-pro")],
            [None, None, None],
        )
        rows = ai.build_rows(make_html())
        self.assertEqual([row["index"] for row in rows], ["1334.1", "1234.1", "721.6"])

    def test_missing_index_score_does_not_bleed_from_next_row(self):
        rows_payload = [
            {
                "rank": 1,
                "contenderName": "gpt-6-astra-max",
                "model": "gpt-6",
                "avgScore": {"value": 0.1},
                "sessions": 1,
            },
            {
                "rank": 2,
                "contenderName": "claude-fable-5.2-low",
                "model": "claude",
                "avgScore": {"value": 0.2},
                "indexScore": 1777.7,
                "sessions": 2,
            },
        ]
        items = ITEMS[:2]
        html = make_html(items=items, rows=rows_payload)
        rows = ai.build_rows(html)
        # Row 1 has no indexScore: fallback 1100.0, never row 2's 1777.7.
        self.assertEqual([row["index"] for row in rows], ["1100.0", "1777.7"])

    def test_entries_index_score_preferred_and_nested_signal_score_ignored(self):
        entries = [
            {
                "contenderName": "gpt-6-astra-max",
                "modelKey": "gpt-6-astra-max",
                "indexScore": 1401.234,
                "rank": 1,
                "signals": {"praise_complaint": {"indexScore": 1800.0}},
            },
            {
                "contenderName": "claude-fable-5.2-low",
                "modelKey": "claude-fable-5.2-low",
                "indexScore": 1235.57,
                "rank": 2,
                "signals": {"read_redundancy": {"indexScore": 1900.0}},
            },
        ]
        html = make_html(entries=entries)
        parsed = ai.parse_rsc_payload(html)
        self.assertEqual(parsed["gpt-6-astra-max"]["index_score"], 1401.234)
        self.assertEqual(parsed["claude-fable-5.2-low"]["index_score"], 1235.57)
        self.assertIsNone(parsed["deepseek-v4-pro"]["index_score"])
        rows = ai.build_rows(html)
        self.assertEqual([row["index"] for row in rows], ["1401.2", "1235.6", "721.6"])


class OfflineCharacterizationTests(_TempDirMixin, unittest.TestCase):
    """Current offline behavior that must stay byte-identical."""

    def test_build_rows_derives_roster_score_index_effort(self):
        rows = ai.build_rows(make_html())
        self.assertEqual(rows, EXPECTED_ROWS)

    def test_cli_writes_expected_csv_bytes_and_summary(self):
        artifact = self.write_artifact("page.html", make_html())
        out = self.dir / "arena.csv"
        code, stdout, stderr = self.run_cli([str(artifact), "--out", str(out)])
        self.assertEqual(code, 0)
        self.assertEqual(out.read_bytes(), EXPECTED_CSV)
        self.assertEqual(
            stdout,
            "%s: 3 contenders, snapshot 2026-12-23, 3 without a catalogue id\n" % out,
        )
        self.assertEqual(stderr, "")

    def test_catalogue_id_carry_forward_by_contender_slug(self):
        out = self.dir / "arena.csv"
        out.write_bytes((
            "catalogue_id,arena_name,effort,rank,index,sessions,contender,snapshot_date\n"
            "openai/gpt-6-astra,GPT-6 Astra (Max),Max,1,1400.0,1,gpt-6-astra-max,2026-12-01\n"
            "anthropic/claude-fable-5.2,Old Name,Low,2,1200.0,1,claude-fable-5.2-low,2026-12-01\n"
        ).encode("utf-8"))
        artifact = self.write_artifact("page.html", make_html())
        code, stdout, stderr = self.run_cli([str(artifact), "--out", str(out)])
        self.assertEqual(code, 0)
        self.assertEqual(stderr, "")
        self.assertEqual(
            out.read_bytes(),
            (
                "catalogue_id,arena_name,effort,rank,index,sessions,contender,snapshot_date\n"
                "openai/gpt-6-astra,GPT-6 Astra (Max),Max,1,1334.1,9146,gpt-6-astra-max,2026-12-23\n"
                "anthropic/claude-fable-5.2,Claude Fable 5.2 (Low),Low,2,1234.1,8882,claude-fable-5.2-low,2026-12-23\n"
                ',"DeepSeek-V4-Pro (High, 20260813)",High,3,721.6,5000,deepseek-v4-pro,2026-12-23\n'
            ).encode("utf-8"),
        )
        self.assertEqual(
            stdout,
            "%s: 3 contenders, snapshot 2026-12-23, 1 without a catalogue id\n" % out,
        )

    def test_undated_page_imports_with_undated_summary_and_warning(self):
        out = self.dir / "arena.csv"
        artifact = self.write_artifact("page.html", make_html(stamp=None))
        code, stdout, stderr = self.run_cli([str(artifact), "--out", str(out)])
        self.assertEqual(code, 0)
        self.assertEqual(
            stdout,
            "%s: 3 contenders, snapshot UNDATED, 3 without a catalogue id\n" % out,
        )
        self.assertEqual(
            stderr,
            "warning: no board date found; the staleness check cannot age this snapshot\n",
        )
        self.assertIn(b",deepseek-v4-pro,\n", out.read_bytes())


class ErrorAndResultTests(unittest.TestCase):
    def test_error_string_without_hint(self):
        exc = ai.ArenaImportError("PARSE_FAILED", "no payload")
        self.assertIsInstance(exc, Exception)
        self.assertEqual(exc.code, "PARSE_FAILED")
        self.assertEqual(exc.message, "no payload")
        self.assertEqual(exc.hint, "")
        self.assertEqual(str(exc), "[PARSE_FAILED] no payload")

    def test_error_string_with_hint(self):
        exc = ai.ArenaImportError("OLDER_BOARD", "board is older", "use --force")
        self.assertEqual(str(exc), "[OLDER_BOARD] board is older (use --force)")

    def test_import_result_fields(self):
        res = ai.ImportResult(
            status="imported",
            board_date="2026-12-23",
            rows=3,
            unresolved=1,
            out=Path("x.csv"),
        )
        self.assertEqual(res.status, "imported")
        self.assertEqual(res.board_date, "2026-12-23")
        self.assertEqual(res.rows, 3)
        self.assertEqual(res.unresolved, 1)
        self.assertEqual(res.out, Path("x.csv"))

    def test_public_constants(self):
        self.assertEqual(ai.BOARD_URL, "https://arena.ai/leaderboard/agent")
        self.assertEqual(ai.MAX_HTML_BYTES, 32 * 1024 * 1024)


class SnapshotDateOfCsvTests(_TempDirMixin, unittest.TestCase):
    def test_missing_csv_is_empty(self):
        self.assertEqual(ai._snapshot_date_of_csv(self.dir / "missing.csv"), "")

    def test_minimum_non_empty_snapshot_date(self):
        path = self.dir / "arena.csv"
        path.write_bytes((
            "catalogue_id,arena_name,effort,rank,index,sessions,contender,snapshot_date\n"
            ",A,Max,1,1.0,1,a,2026-12-23\n"
            ",B,Max,2,2.0,1,b,2026-12-01\n"
            ",C,Max,3,3.0,1,c,\n"
        ).encode("utf-8"))
        self.assertEqual(ai._snapshot_date_of_csv(path), "2026-12-01")

    def test_undated_and_header_only_csv_are_empty(self):
        undated = self.dir / "undated.csv"
        undated.write_bytes((
            "catalogue_id,arena_name,effort,rank,index,sessions,contender,snapshot_date\n"
            ",A,Max,1,1.0,1,a,\n"
        ).encode("utf-8"))
        self.assertEqual(ai._snapshot_date_of_csv(undated), "")
        header = self.dir / "header.csv"
        header.write_bytes((
            "catalogue_id,arena_name,effort,rank,index,sessions,contender,snapshot_date\n"
        ).encode("utf-8"))
        self.assertEqual(ai._snapshot_date_of_csv(header), "")


class ImportArtifactTests(_TempDirMixin, unittest.TestCase):
    def test_first_import_writes_csv_and_returns_result_silently(self):
        out = self.dir / "arena.csv"
        stdout, stderr = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            result = ai.import_artifact(make_html(), out)
        self.assertEqual(stdout.getvalue(), "")
        self.assertEqual(stderr.getvalue(), "")
        self.assertEqual(result.status, "imported")
        self.assertEqual(result.board_date, "2026-12-23")
        self.assertEqual(result.rows, 3)
        self.assertEqual(result.unresolved, 3)
        self.assertEqual(result.out, out)
        self.assertEqual(out.read_bytes(), EXPECTED_CSV)

    def test_out_none_resolves_default_out_at_call_time(self):
        target = self.dir / "default.csv"
        with mock.patch.object(ai, "DEFAULT_OUT", target):
            result = ai.import_artifact(make_html())
        self.assertEqual(result.out, target)
        self.assertTrue(target.exists())
        self.assertEqual(target.read_bytes(), EXPECTED_CSV)

    def test_equal_date_identical_content_is_unchanged_without_write(self):
        out = self.dir / "arena.csv"
        out.write_bytes(EXPECTED_CSV)
        with mock.patch.object(ai, "write_rows", side_effect=AssertionError("must not write")):
            result = ai.import_artifact(make_html(), out)
        self.assertEqual(result.status, "unchanged")
        self.assertEqual(result.board_date, "2026-12-23")
        self.assertEqual(result.rows, 3)
        self.assertEqual(result.unresolved, 3)
        self.assertEqual(result.out, out)
        self.assertEqual(out.read_bytes(), EXPECTED_CSV)

    def test_equal_date_different_content_is_imported(self):
        out = self.dir / "arena.csv"
        out.write_bytes(SEED_EQUAL_DATED_STALE)
        result = ai.import_artifact(make_html(), out)
        self.assertEqual(result.status, "imported")
        self.assertEqual(result.board_date, "2026-12-23")
        self.assertEqual(result.rows, 3)
        self.assertEqual(result.unresolved, 2)
        self.assertEqual(out.read_bytes(), EXPECTED_CSV_OPENAI_ID)

    def test_older_board_raises_and_leaves_csv_untouched(self):
        out = self.dir / "arena.csv"
        out.write_bytes(SEED_NEWER_DATED)
        with self.assertRaises(ai.ArenaImportError) as ctx:
            ai.import_artifact(make_html(), out)
        self.assertEqual(ctx.exception.code, "OLDER_BOARD")
        self.assertIn("2026-12-23", str(ctx.exception))
        self.assertIn("2027-01-05", str(ctx.exception))
        self.assertEqual(out.read_bytes(), SEED_NEWER_DATED)
        self.assertEqual(list(self.dir.glob("*.tmp*")), [])

    def test_parse_failure_raises_parse_failed_and_keeps_existing_csv(self):
        out = self.dir / "arena.csv"
        out.write_bytes(EXPECTED_CSV)
        with self.assertRaises(ai.ArenaImportError) as ctx:
            ai.import_artifact("<html><body>not the board</body></html>", out)
        self.assertEqual(ctx.exception.code, "PARSE_FAILED")
        self.assertEqual(out.read_bytes(), EXPECTED_CSV)

    def test_parse_failure_does_not_create_csv(self):
        out = self.dir / "arena.csv"
        with self.assertRaises(ai.ArenaImportError) as ctx:
            ai.import_artifact("", out)
        self.assertEqual(ctx.exception.code, "PARSE_FAILED")
        self.assertFalse(out.exists())

    def test_roster_less_page_is_parse_failed(self):
        html = make_html(items=[])
        with self.assertRaises(ai.ArenaImportError) as ctx:
            ai.build_rows(html)
        self.assertEqual(ctx.exception.code, "PARSE_FAILED")
        self.assertIn("parsed no contenders", str(ctx.exception))

    def test_undated_artifact_imports_with_empty_board_date(self):
        out = self.dir / "arena.csv"
        result = ai.import_artifact(make_html(stamp=None), out)
        self.assertEqual(result.status, "imported")
        self.assertEqual(result.board_date, "")
        self.assertEqual(result.rows, 3)
        self.assertIn(b",deepseek-v4-pro,\n", out.read_bytes())

    def test_undated_artifact_imports_even_over_a_dated_csv(self):
        out = self.dir / "arena.csv"
        out.write_bytes(SEED_NEWER_DATED)
        result = ai.import_artifact(make_html(stamp=None), out)
        self.assertEqual(result.status, "imported")
        self.assertEqual(result.board_date, "")
        self.assertNotEqual(out.read_bytes(), SEED_NEWER_DATED)

    def test_undated_csv_is_replaced_by_dated_board(self):
        out = self.dir / "arena.csv"
        out.write_bytes(SEED_UNDATED)
        result = ai.import_artifact(make_html(), out)
        self.assertEqual(result.status, "imported")
        self.assertEqual(result.board_date, "2026-12-23")
        self.assertEqual(out.read_bytes(), EXPECTED_CSV_OPENAI_ID)

    def test_success_leaves_no_tmp_siblings(self):
        out = self.dir / "arena.csv"
        ai.import_artifact(make_html(), out)
        self.assertEqual(sorted(p.name for p in self.dir.iterdir()), ["arena.csv"])

    def test_write_failure_raises_write_failed_and_is_atomic(self):
        out = self.dir / "arena.csv"
        out.write_bytes(SEED_OLDER_DATED)
        with mock.patch.object(ai.os, "replace", side_effect=OSError("disk full")):
            with self.assertRaises(ai.ArenaImportError) as ctx:
                ai.import_artifact(make_html(), out)
        self.assertEqual(ctx.exception.code, "WRITE_FAILED")
        self.assertEqual(out.read_bytes(), SEED_OLDER_DATED)
        self.assertEqual(list(self.dir.glob("*.tmp*")), [])
        self.assertEqual(sorted(p.name for p in self.dir.iterdir()), ["arena.csv"])

    def test_write_rows_failure_cleans_temp_file(self):
        out = self.dir / "arena.csv"
        out.write_bytes(SEED_OLDER_DATED)
        rows = ai.build_rows(make_html())
        with mock.patch.object(ai.os, "replace", side_effect=OSError("disk full")):
            with self.assertRaises(ai.ArenaImportError) as ctx:
                ai.write_rows(rows, out)
        self.assertEqual(ctx.exception.code, "WRITE_FAILED")
        self.assertEqual(out.read_bytes(), SEED_OLDER_DATED)
        self.assertEqual(list(self.dir.glob("*.tmp*")), [])


class RefreshTests(_TempDirMixin, unittest.TestCase):
    def test_no_csv_imports_and_calls_fetch(self):
        out = self.dir / "arena.csv"
        with mock.patch.object(ai, "fetch_board_html", return_value=make_html()) as fetch:
            result = ai.refresh(out)
        fetch.assert_called_once_with()
        self.assertEqual(result.status, "imported")
        self.assertEqual(result.board_date, "2026-12-23")
        self.assertEqual(result.rows, 3)
        self.assertEqual(result.unresolved, 3)
        self.assertEqual(result.out, out)
        self.assertEqual(out.read_bytes(), EXPECTED_CSV)

    def test_newer_board_imports_updates_csv_and_carries_ids(self):
        out = self.dir / "arena.csv"
        out.write_bytes(SEED_OLDER_DATED)
        with mock.patch.object(ai, "fetch_board_html", return_value=make_html()):
            result = ai.refresh(out)
        self.assertEqual(result.status, "imported")
        self.assertEqual(result.board_date, "2026-12-23")
        self.assertEqual(result.unresolved, 2)
        self.assertEqual(out.read_bytes(), EXPECTED_CSV_OPENAI_ID)

    def test_equal_date_different_content_is_imported_and_rewritten(self):
        out = self.dir / "arena.csv"
        out.write_bytes(SEED_EQUAL_DATED_STALE)
        with mock.patch.object(ai, "fetch_board_html", return_value=make_html()):
            result = ai.refresh(out)
        self.assertEqual(result.status, "imported")
        self.assertEqual(result.board_date, "2026-12-23")
        self.assertEqual(result.rows, 3)
        self.assertEqual(result.unresolved, 2)
        self.assertEqual(result.out, out)
        self.assertEqual(out.read_bytes(), EXPECTED_CSV_OPENAI_ID)

    def test_equal_date_is_unchanged_without_write(self):
        out = self.dir / "arena.csv"
        out.write_bytes(SEED_EQUAL_DATED)
        with mock.patch.object(ai, "fetch_board_html", return_value=make_html()):
            with mock.patch.object(ai, "write_rows", side_effect=AssertionError("must not write")):
                result = ai.refresh(out)
        self.assertEqual(result.status, "unchanged")
        self.assertEqual(result.board_date, "2026-12-23")
        self.assertEqual(result.rows, 3)
        self.assertEqual(result.unresolved, 2)
        self.assertEqual(out.read_bytes(), SEED_EQUAL_DATED)

    def test_older_board_raises_and_leaves_csv_untouched(self):
        out = self.dir / "arena.csv"
        out.write_bytes(SEED_NEWER_DATED)
        with mock.patch.object(ai, "fetch_board_html", return_value=make_html()):
            with mock.patch.object(ai, "write_rows", side_effect=AssertionError("must not write")):
                with self.assertRaises(ai.ArenaImportError) as ctx:
                    ai.refresh(out)
        self.assertEqual(ctx.exception.code, "OLDER_BOARD")
        self.assertIn("2026-12-23", str(ctx.exception))
        self.assertIn("2027-01-05", str(ctx.exception))
        self.assertEqual(out.read_bytes(), SEED_NEWER_DATED)

    def test_force_overrides_equal_date(self):
        out = self.dir / "arena.csv"
        out.write_bytes(SEED_EQUAL_DATED_STALE)
        with mock.patch.object(ai, "fetch_board_html", return_value=make_html()):
            result = ai.refresh(out, force=True)
        self.assertEqual(result.status, "imported")
        self.assertEqual(out.read_bytes(), EXPECTED_CSV_OPENAI_ID)

    def test_force_overrides_older_board(self):
        out = self.dir / "arena.csv"
        out.write_bytes(SEED_NEWER_DATED)
        with mock.patch.object(ai, "fetch_board_html", return_value=make_html()):
            result = ai.refresh(out, force=True)
        self.assertEqual(result.status, "imported")
        self.assertEqual(result.board_date, "2026-12-23")
        self.assertEqual(out.read_bytes(), EXPECTED_CSV_OPENAI_ID)

    def test_fetch_error_leaves_csv_untouched(self):
        out = self.dir / "arena.csv"
        out.write_bytes(SEED_OLDER_DATED)
        error = ai.ArenaImportError("CLOUDFLARE_BLOCKED", "still challenged", "retry later")
        with mock.patch.object(ai, "fetch_board_html", side_effect=error):
            with mock.patch.object(ai, "write_rows", side_effect=AssertionError("must not write")):
                with self.assertRaises(ai.ArenaImportError) as ctx:
                    ai.refresh(out)
        self.assertIs(ctx.exception, error)
        self.assertEqual(ctx.exception.code, "CLOUDFLARE_BLOCKED")
        self.assertEqual(out.read_bytes(), SEED_OLDER_DATED)

    def test_fetch_error_without_csv_creates_nothing(self):
        out = self.dir / "arena.csv"
        error = ai.ArenaImportError("BROWSER_NOT_FOUND", "no browser")
        with mock.patch.object(ai, "fetch_board_html", side_effect=error):
            with self.assertRaises(ai.ArenaImportError):
                ai.refresh(out)
        self.assertFalse(out.exists())

    def test_parse_failure_of_fetched_board_leaves_csv_untouched(self):
        out = self.dir / "arena.csv"
        out.write_bytes(SEED_OLDER_DATED)
        with mock.patch.object(ai, "fetch_board_html", return_value="<html>challenge</html>"):
            with self.assertRaises(ai.ArenaImportError) as ctx:
                ai.refresh(out)
        self.assertEqual(ctx.exception.code, "PARSE_FAILED")
        self.assertEqual(out.read_bytes(), SEED_OLDER_DATED)

    def test_undated_fetched_board_imports_with_empty_date(self):
        out = self.dir / "arena.csv"
        with mock.patch.object(ai, "fetch_board_html", return_value=make_html(stamp=None)):
            result = ai.refresh(out)
        self.assertEqual(result.status, "imported")
        self.assertEqual(result.board_date, "")
        self.assertIn(b",deepseek-v4-pro,\n", out.read_bytes())

    def test_undated_fetched_board_imports_even_over_dated_csv(self):
        out = self.dir / "arena.csv"
        out.write_bytes(SEED_NEWER_DATED)
        with mock.patch.object(ai, "fetch_board_html", return_value=make_html(stamp=None)):
            result = ai.refresh(out)
        self.assertEqual(result.status, "imported")
        self.assertEqual(result.board_date, "")
        self.assertNotEqual(out.read_bytes(), SEED_NEWER_DATED)

    def test_out_none_resolves_default_out_at_call_time(self):
        target = self.dir / "default.csv"
        with mock.patch.object(ai, "DEFAULT_OUT", target):
            with mock.patch.object(ai, "fetch_board_html", return_value=make_html()):
                result = ai.refresh()
        self.assertEqual(result.out, target)
        self.assertEqual(target.read_bytes(), EXPECTED_CSV)


class CliTests(_TempDirMixin, unittest.TestCase):
    def test_missing_artifact_exit_1(self):
        out = self.dir / "arena.csv"
        missing = self.dir / "missing.html"
        code, stdout, stderr = self.run_cli([str(missing), "--out", str(out)])
        self.assertEqual(code, 1)
        self.assertEqual(stdout, "")
        self.assertTrue(stderr.startswith("error: [PARSE_FAILED] "), stderr)
        self.assertFalse(out.exists())

    def test_unparseable_page_exit_1(self):
        artifact = self.write_artifact("bad.html", "<html>nothing here</html>")
        out = self.dir / "arena.csv"
        code, stdout, stderr = self.run_cli([str(artifact), "--out", str(out)])
        self.assertEqual(code, 1)
        self.assertEqual(stdout, "")
        self.assertTrue(stderr.startswith("error: [PARSE_FAILED] "), stderr)
        self.assertFalse(out.exists())

    def test_older_board_exit_1(self):
        out = self.dir / "arena.csv"
        out.write_bytes(SEED_NEWER_DATED)
        artifact = self.write_artifact("page.html", make_html())
        code, stdout, stderr = self.run_cli([str(artifact), "--out", str(out)])
        self.assertEqual(code, 1)
        self.assertEqual(stdout, "")
        self.assertTrue(stderr.startswith("error: [OLDER_BOARD] "), stderr)
        self.assertEqual(out.read_bytes(), SEED_NEWER_DATED)

    def test_unchanged_artifact_exit_0_and_no_rewrite(self):
        out = self.dir / "arena.csv"
        out.write_bytes(EXPECTED_CSV)
        artifact = self.write_artifact("page.html", make_html())
        with mock.patch.object(ai, "write_rows", side_effect=AssertionError("must not write")):
            code, stdout, stderr = self.run_cli([str(artifact), "--out", str(out)])
        self.assertEqual(code, 0)
        self.assertEqual(stderr, "")
        self.assertEqual(
            stdout,
            "%s: unchanged, snapshot 2026-12-23, 3 without a catalogue id\n" % out,
        )
        self.assertEqual(out.read_bytes(), EXPECTED_CSV)

    def test_usage_error_exit_2(self):
        code, stdout, stderr = self.run_cli([])
        self.assertEqual(code, 2)
        self.assertEqual(stdout, "")
        self.assertIn("usage:", stderr)

    def test_invalid_json_artifact_exit_1(self):
        artifact = self.write_artifact("payload.json", "{not valid json")
        out = self.dir / "arena.csv"
        code, stdout, stderr = self.run_cli([str(artifact), "--json", "--out", str(out)])
        self.assertEqual(code, 1)
        self.assertEqual(stdout, "")
        self.assertTrue(stderr.startswith("error: [PARSE_FAILED] "), stderr)
        self.assertFalse(out.exists())

    def test_json_flag_decodes_valid_json_but_payload_less_exits_1(self):
        artifact = self.write_artifact("payload.json", json.dumps("no board here"))
        out = self.dir / "arena.csv"
        code, stdout, stderr = self.run_cli([str(artifact), "--json", "--out", str(out)])
        self.assertEqual(code, 1)
        self.assertEqual(stdout, "")
        self.assertTrue(stderr.startswith("error: [PARSE_FAILED] "), stderr)
        self.assertFalse(out.exists())

    def test_import_uses_default_out_at_call_time(self):
        target = self.dir / "default.csv"
        artifact = self.write_artifact("page.html", make_html())
        with mock.patch.object(ai, "DEFAULT_OUT", target):
            code, stdout, stderr = self.run_cli([str(artifact)])
        self.assertEqual(code, 0)
        self.assertEqual(stderr, "")
        self.assertEqual(
            stdout,
            "%s: 3 contenders, snapshot 2026-12-23, 3 without a catalogue id\n" % target,
        )
        self.assertEqual(target.read_bytes(), EXPECTED_CSV)

    def test_refresh_cli_success_with_mocked_fetch(self):
        out = self.dir / "arena.csv"
        with mock.patch.object(ai, "fetch_board_html", return_value=make_html()):
            code, stdout, stderr = self.run_cli(["refresh", "--out", str(out)])
        self.assertEqual(code, 0)
        self.assertEqual(stderr, "")
        self.assertEqual(
            stdout,
            "%s: 3 contenders, snapshot 2026-12-23, 3 without a catalogue id\n" % out,
        )
        self.assertEqual(out.read_bytes(), EXPECTED_CSV)

    def test_refresh_cli_unchanged_output(self):
        out = self.dir / "arena.csv"
        out.write_bytes(SEED_EQUAL_DATED)
        with mock.patch.object(ai, "fetch_board_html", return_value=make_html()):
            code, stdout, stderr = self.run_cli(["refresh", "--out", str(out)])
        self.assertEqual(code, 0)
        self.assertEqual(stderr, "")
        self.assertEqual(
            stdout,
            "%s: unchanged, snapshot 2026-12-23, 2 without a catalogue id\n" % out,
        )
        self.assertEqual(out.read_bytes(), SEED_EQUAL_DATED)

    def test_refresh_cli_undated_warns_on_stderr(self):
        out = self.dir / "arena.csv"
        with mock.patch.object(ai, "fetch_board_html", return_value=make_html(stamp=None)):
            code, stdout, stderr = self.run_cli(["refresh", "--out", str(out)])
        self.assertEqual(code, 0)
        self.assertEqual(
            stdout,
            "%s: 3 contenders, snapshot UNDATED, 3 without a catalogue id\n" % out,
        )
        self.assertEqual(
            stderr,
            "warning: no board date found; the staleness check cannot age this snapshot\n",
        )

    def test_refresh_cli_older_exit_1(self):
        out = self.dir / "arena.csv"
        out.write_bytes(SEED_NEWER_DATED)
        with mock.patch.object(ai, "fetch_board_html", return_value=make_html()):
            code, stdout, stderr = self.run_cli(["refresh", "--out", str(out)])
        self.assertEqual(code, 1)
        self.assertEqual(stdout, "")
        self.assertTrue(stderr.startswith("error: [OLDER_BOARD] "), stderr)
        self.assertEqual(out.read_bytes(), SEED_NEWER_DATED)

    def test_refresh_cli_force_flag_imports_older(self):
        out = self.dir / "arena.csv"
        out.write_bytes(SEED_NEWER_DATED)
        with mock.patch.object(ai, "fetch_board_html", return_value=make_html()):
            code, stdout, stderr = self.run_cli(["refresh", "--out", str(out), "--force"])
        self.assertEqual(code, 0)
        self.assertEqual(stderr, "")
        self.assertEqual(out.read_bytes(), EXPECTED_CSV_OPENAI_ID)

    def test_refresh_cli_fetch_error_exit_1(self):
        out = self.dir / "arena.csv"
        error = ai.ArenaImportError("CLOUDFLARE_BLOCKED", "still challenged", "retry later")
        with mock.patch.object(ai, "fetch_board_html", side_effect=error):
            code, stdout, stderr = self.run_cli(["refresh", "--out", str(out)])
        self.assertEqual(code, 1)
        self.assertEqual(stdout, "")
        self.assertEqual(
            stderr,
            "error: [CLOUDFLARE_BLOCKED] still challenged (retry later)\n",
        )
        self.assertFalse(out.exists())

    def test_refresh_cli_unknown_option_exit_2(self):
        code, stdout, stderr = self.run_cli(["refresh", "--json"])
        self.assertEqual(code, 2)
        self.assertEqual(stdout, "")
        self.assertIn("usage:", stderr)

    def test_refresh_default_out_uses_default_out_at_call_time(self):
        target = self.dir / "default.csv"
        with mock.patch.object(ai, "DEFAULT_OUT", target):
            with mock.patch.object(ai, "fetch_board_html", return_value=make_html()):
                code, stdout, stderr = self.run_cli(["refresh"])
        self.assertEqual(code, 0)
        self.assertEqual(stderr, "")
        self.assertEqual(
            stdout,
            "%s: 3 contenders, snapshot 2026-12-23, 3 without a catalogue id\n" % target,
        )
        self.assertEqual(target.read_bytes(), EXPECTED_CSV)


if __name__ == "__main__":
    unittest.main()
