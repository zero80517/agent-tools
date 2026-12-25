#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Tests for the preview_server Agent Arena refresh adapter.

Stdlib unittest only (no pytest). Run from the repo root:

    python -m unittest discover -s tests/provider-monitor -v
"""

import io
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[2]
                       / "skills" / "provider-monitor" / "scripts"))

import arena_import as ai  # noqa: E402
import preview_server as ps  # noqa: E402


IMPORTED_NOTE = "Arena snapshot refreshed from the live board."
UNCHANGED_NOTE = "Arena snapshot is already up to date."
FAIL_PREFIX = "Arena refresh failed: "
FAIL_REASONS = {
    "BROWSER_NOT_FOUND": "no supported browser (Edge, Chrome, or Brave) was found.",
    "LAUNCH_FAILED": "the browser could not be launched.",
    "BROWSER_TIMEOUT": "the board did not finish loading in time.",
    "CLOUDFLARE_BLOCKED": "arena.ai is showing a Cloudflare challenge; try again later.",
    "FETCH_TOO_LARGE": "the fetched page was too large.",
    "PARSE_FAILED": "the live board page could not be parsed.",
    "OLDER_BOARD": "the fetched board is older than the saved snapshot.",
    "WRITE_FAILED": "the snapshot file could not be written.",
}


class _FakeHandler:
    """Minimal Handler stand-in for direct route dispatch tests."""

    def __init__(self):
        self.sent = []

    def _send(self, status, body, content_type="text/html; charset=utf-8", extra=None):
        self.sent.append((status, body, extra))

    @property
    def headers(self):
        raise AssertionError("route must not touch request headers")

    @property
    def rfile(self):
        raise AssertionError("route must not read a request body")


class ArenaNoteTests(unittest.TestCase):
    def test_imported(self):
        note = ps._arena_note({"arena": ["imported"]})
        self.assertEqual(note, IMPORTED_NOTE)

    def test_unchanged(self):
        note = ps._arena_note({"arena": ["unchanged"]})
        self.assertEqual(note, UNCHANGED_NOTE)

    def test_every_known_failure_code_has_fixed_text(self):
        for code, reason in FAIL_REASONS.items():
            with self.subTest(code=code):
                note = ps._arena_note({"arena": ["failed-" + code]})
                self.assertEqual(note, FAIL_PREFIX + reason)

    def test_unknown_failure_code_is_warned_and_escaped(self):
        note = ps._arena_note({"arena": ["failed-WEIRD<tag>\"&'"]})
        self.assertTrue(note.startswith(FAIL_PREFIX))
        self.assertIn("WEIRD&lt;tag&gt;&quot;&amp;&#x27;", note)
        self.assertNotIn("<tag>", note)
        self.assertNotIn('"&', note)

    def test_unknown_token_is_warned_and_escaped(self):
        note = ps._arena_note({"arena": ["garbage<x>"]})
        self.assertTrue(note.startswith(FAIL_PREFIX))
        self.assertIn("garbage&lt;x&gt;", note)
        self.assertNotIn("<x>", note)

    def test_absent_empty_or_blank_is_empty(self):
        self.assertEqual(ps._arena_note({}), "")
        self.assertEqual(ps._arena_note({"arena": []}), "")
        self.assertEqual(ps._arena_note({"arena": [""]}), "")
        self.assertEqual(ps._arena_note({"arena": ["   "]}), "")
        self.assertEqual(ps._arena_note({"other": ["imported"]}), "")

    def test_accepts_plain_string_value(self):
        self.assertEqual(ps._arena_note({"arena": "unchanged"}), UNCHANGED_NOTE)


class ArenaStatusTests(unittest.TestCase):
    def test_fresh_snapshot_text_and_staleness(self):
        contenders = {
            ("openai/a", "Max"): {"rank": 1},
            ("openai/b", ""): {"rank": 2},
        }
        rank_only = [{"arena_name": "Unmapped", "rank": 3}]
        with mock.patch.object(
                ps.mon, "load_agentic",
                return_value=(contenders, "2026-12-04", rank_only)), \
                mock.patch.object(ps.mon, "staleness_days", return_value=21) as stale, \
                mock.patch.object(ps.mon, "load_config",
                                  return_value={"stale_after_days": 28}):
            text, is_stale = ps._arena_status()
        self.assertEqual(text, "Arena: 2026-12-04 \u00b7 3 contenders \u00b7 21d old")
        self.assertIs(is_stale, False)
        self.assertEqual(stale.call_args[0][0], "2026-12-04")
        self.assertRegex(stale.call_args[0][1], r"^\d{4}-\d{2}-\d{2}$")

    def test_stale_uses_threshold_inclusive(self):
        with mock.patch.object(
                ps.mon, "load_agentic",
                return_value=({("m", ""): {}}, "2026-12-04", [])), \
                mock.patch.object(ps.mon, "staleness_days", return_value=28), \
                mock.patch.object(ps.mon, "load_config",
                                  return_value={"stale_after_days": 28}):
            _text, is_stale = ps._arena_status()
        self.assertFalse(is_stale)

        with mock.patch.object(
                ps.mon, "load_agentic",
                return_value=({("m", ""): {}}, "2026-12-04", [])), \
                mock.patch.object(ps.mon, "staleness_days", return_value=29), \
                mock.patch.object(ps.mon, "load_config",
                                  return_value={"stale_after_days": 28}):
            text, is_stale = ps._arena_status()
        self.assertTrue(is_stale)
        self.assertIn("29d old", text)

    def test_missing_threshold_defaults_to_28(self):
        with mock.patch.object(
                ps.mon, "load_agentic",
                return_value=({("m", ""): {}}, "2026-12-04", [])), \
                mock.patch.object(ps.mon, "staleness_days", return_value=29), \
                mock.patch.object(ps.mon, "load_config", return_value={}):
            _text, is_stale = ps._arena_status()
        self.assertTrue(is_stale)

    def test_unreadable_config_defaults_to_28(self):
        with mock.patch.object(
                ps.mon, "load_agentic",
                return_value=({("m", ""): {}}, "2026-12-04", [])), \
                mock.patch.object(ps.mon, "staleness_days", return_value=29), \
                mock.patch.object(ps.mon, "load_config", side_effect=OSError("no cfg")):
            _text, is_stale = ps._arena_status()
        self.assertTrue(is_stale)

    def test_no_snapshot_or_missing_csv(self):
        with mock.patch.object(ps.mon, "load_agentic",
                               return_value=({}, "", [])), \
                mock.patch.object(ps.mon, "load_config") as cfg:
            self.assertEqual(ps._arena_status(), ("Arena: no snapshot", False))
        cfg.assert_not_called()

        with mock.patch.object(ps.mon, "load_agentic", side_effect=OSError("missing")):
            self.assertEqual(ps._arena_status(), ("Arena: no snapshot", False))


class HeaderBlockTests(unittest.TestCase):
    def _render(self, arena_status, stale, arena_note=""):
        with mock.patch.object(ps, "_arena_status",
                               return_value=(arena_status, stale)), \
                mock.patch.object(ps.mon, "active_provider",
                                  return_value=SimpleNamespace(id="routerai")), \
                mock.patch.object(ps.mon, "discover_providers",
                                  return_value=["routerai"]):
            return ps._header_block("Live", ["2026-12-25"], 5,
                                    arena_note=arena_note)

    def test_fresh_status_is_info_and_has_refresh_form(self):
        status_text = "Arena: 2026-12-04 \u00b7 78 contenders \u00b7 21d old"
        body = self._render(status_text, False)
        self.assertIn('<div class="banner info">%s</div>' % status_text, body)
        self.assertIn('action="/arena/refresh"', body)
        self.assertIn(">Refresh Arena</button>", body)
        self.assertIn("Opens a browser window (~10\u201320 s)", body)
        self.assertIn("this.querySelector('button').disabled=true;return true", body)

    def test_stale_status_uses_warn_banner(self):
        status_text = "Arena: 2026-12-04 \u00b7 78 contenders \u00b7 29d old"
        body = self._render(status_text, True)
        self.assertIn('<div class="banner warn">%s</div>' % status_text, body)

    def test_status_text_is_escaped(self):
        body = self._render("Arena: <b>bad</b>", False)
        self.assertIn("Arena: &lt;b&gt;bad&lt;/b&gt;", body)
        self.assertNotIn("<b>bad</b>", body)

    def test_note_rendered_only_when_nonempty(self):
        body = self._render("Arena: no snapshot", False, arena_note=IMPORTED_NOTE)
        self.assertIn('<div class="banner info">%s</div>' % IMPORTED_NOTE, body)

        body = self._render("Arena: no snapshot", False,
                            arena_note=FAIL_PREFIX + "boom")
        self.assertIn('<div class="banner warn">%s</div>' % (FAIL_PREFIX + "boom"), body)

        body = self._render("Arena: no snapshot", False)
        self.assertEqual(body.count("banner warn"), 0)
        self.assertNotIn(IMPORTED_NOTE, body)

    def test_existing_callers_without_note_still_get_arena_line(self):
        body = self._render("Arena: no snapshot", False)
        self.assertIn("Arena: no snapshot", body)
        self.assertIn('action="/arena/refresh"', body)


class RunArenaRefreshTests(unittest.TestCase):
    def tearDown(self):
        if ps._PIPELINE_LOCK.locked():
            ps._PIPELINE_LOCK.release()

    def test_no_fetch_refuses_with_409(self):
        with mock.patch.object(ps, "NO_FETCH", True):
            self.assertEqual(
                ps._run_arena_refresh(),
                (409, "arena refresh needs the network; server started with --no-fetch"))
        self.assertFalse(ps._PIPELINE_LOCK.locked())

    def test_lock_held_refuses_with_409(self):
        with mock.patch.object(ps, "NO_FETCH", False):
            self.assertTrue(ps._PIPELINE_LOCK.acquire(blocking=False))
            try:
                self.assertEqual(ps._run_arena_refresh(),
                                 (409, "a run is already in progress"))
            finally:
                ps._PIPELINE_LOCK.release()
        self.assertFalse(ps._PIPELINE_LOCK.locked())

    def test_imported_and_unchanged_return_status_and_release_lock(self):
        for status in ("imported", "unchanged"):
            with self.subTest(status=status):
                result = ai.ImportResult(status, "2026-12-04", 78, 0, Path("out.csv"))
                with mock.patch.object(ps, "NO_FETCH", False), \
                        mock.patch.object(ps.arena_import, "refresh",
                                          return_value=result) as refresh:
                    self.assertEqual(ps._run_arena_refresh(), (303, status))
                refresh.assert_called_once_with()
                self.assertFalse(ps._PIPELINE_LOCK.locked())

    def test_arena_import_error_returns_failed_code_and_logs(self):
        exc = ai.ArenaImportError("BROWSER_NOT_FOUND", "no browser found")
        stderr = io.StringIO()
        with mock.patch.object(ps, "NO_FETCH", False), \
                mock.patch.object(ps.arena_import, "refresh", side_effect=exc), \
                mock.patch.object(sys, "stderr", stderr):
            self.assertEqual(ps._run_arena_refresh(),
                             (303, "failed-BROWSER_NOT_FOUND"))
        self.assertIn("BROWSER_NOT_FOUND", stderr.getvalue())
        self.assertFalse(ps._PIPELINE_LOCK.locked())

    def test_unexpected_exception_returns_failed_unknown_and_logs(self):
        stderr = io.StringIO()
        with mock.patch.object(ps, "NO_FETCH", False), \
                mock.patch.object(ps.arena_import, "refresh",
                                  side_effect=RuntimeError("boom")), \
                mock.patch.object(sys, "stderr", stderr):
            self.assertEqual(ps._run_arena_refresh(), (303, "failed-UNKNOWN"))
        self.assertIn("RuntimeError: boom", stderr.getvalue())
        self.assertIn("Traceback", stderr.getvalue())
        self.assertFalse(ps._PIPELINE_LOCK.locked())


class RouteDispatchTests(unittest.TestCase):
    def test_post_arena_refresh_redirects_with_quoted_token(self):
        fake = _FakeHandler()
        with mock.patch.object(ps, "_run_arena_refresh",
                               return_value=(303, "failed-BAD<CODE>")):
            ps.Handler._handle_post(fake, "/arena/refresh")
        self.assertEqual(
            fake.sent,
            [(303, b"", {"Location": "/?arena=failed-BAD%3CCODE%3E"})])

    def test_post_arena_refresh_409_renders_error_page(self):
        fake = _FakeHandler()
        with mock.patch.object(ps, "_run_arena_refresh",
                               return_value=(409, "a run is already in progress")), \
                mock.patch.object(ps, "_error_page", return_value=b"err") as err:
            ps.Handler._handle_post(fake, "/arena/refresh")
        err.assert_called_once_with(
            "Arena refresh refused", [], 0, "a run is already in progress",
            warning=True)
        self.assertEqual(fake.sent, [(409, b"err", None)])

    def test_post_arena_refresh_does_not_read_body(self):
        fake = _FakeHandler()
        with mock.patch.object(ps, "_run_arena_refresh", return_value=(303, "imported")):
            ps.Handler._handle_post(fake, "/arena/refresh")
        # _FakeHandler.headers/rfile raise AssertionError if touched; reaching
        # here means this route short-circuits before body handling.
        self.assertEqual(fake.sent[0][0], 303)

    def test_get_root_passes_arena_note_to_live_render(self):
        fake = _FakeHandler()
        with mock.patch.object(ps.mon, "active_provider",
                               return_value=SimpleNamespace(id="routerai")), \
                mock.patch.object(ps, "_render_live",
                                  return_value=(200, b"page")) as render:
            ps.Handler._handle_get(fake, "/", "arena=imported")
        render.assert_called_once_with(arena_note=IMPORTED_NOTE)
        self.assertEqual(fake.sent, [(200, b"page", None)])

    def test_get_root_passes_arena_note_to_go_render(self):
        fake = _FakeHandler()
        with mock.patch.object(ps.mon, "active_provider",
                               return_value=SimpleNamespace(id="opencode-go")), \
                mock.patch.object(ps, "_render_go",
                                  return_value=(200, b"page")) as render:
            ps.Handler._handle_get(fake, "/", "arena=failed-BROWSER_NOT_FOUND")
        render.assert_called_once_with(arena_note=FAIL_PREFIX + FAIL_REASONS["BROWSER_NOT_FOUND"])
        self.assertEqual(fake.sent, [(200, b"page", None)])


if __name__ == "__main__":
    unittest.main()
