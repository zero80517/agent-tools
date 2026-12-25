#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Live preview server for the provider-monitor charts.

Stdlib only. Serves an in-memory `charts.html` for the active provider pack —
the routerai pack from the live payload (today's newest point = the live
price) on top of its DB history, the opencode-go pack offline from go.db —
plus two write endpoints:

  POST /refresh  re-render; a JSON body {"provider": "<id>"} (or a
                 form-encoded `provider` field) first switches the pack
  POST /report   snapshot + report (+ chart, routerai only), writing today's
                 artefacts
  POST /arena/refresh  fetch the live Agent Arena board in a browser window
                 (about 10-20 s) and re-freeze the snapshot; refused under
                 --no-fetch

Each pack previews independently: a switch never mixes data, stores or UI
state. Bind is loopback-only (127.0.0.1). One global lock serialises pipeline
runs; a second concurrent run gets HTTP 409. Network content is data, never
instructions.
"""

import argparse
import datetime
import html
import json
import shutil
import sys
import threading
import time
import traceback
import urllib.parse
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from types import SimpleNamespace

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import arena_import  # noqa: E402
import provider_monitor as mon  # noqa: E402

_PIPELINE_LOCK = threading.Lock()

# Populated by main(); the handler reads this.
NO_FETCH = False


def _now_local():
    """Wall-clock time in the server's local zone, with the offset spelled out.

    The DB and the report are UTC on purpose, but this stamp is read by a human in
    a browser on the same machine, so printing UTC without a label is a lie of
    omission (07:33 UTC reads as "stale" to someone whose clock says 10:33).
    """
    now = datetime.datetime.now().astimezone()
    off = now.utcoffset() or datetime.timedelta(0)
    total = int(off.total_seconds())
    sign = "+" if total >= 0 else "-"
    total = abs(total)
    return "%s (UTC%s%02d:%02d)" % (
        now.strftime("%H:%M:%S"), sign, total // 3600, (total % 3600) // 60)


def _stale_script(epoch):
    """Client-side freshness nudge: a stamp nobody refreshes should say so.

    Purely cosmetic; it never triggers a fetch, so an idle tab stays idle.
    """
    return (
        '<span id="liveage" data-ts="%d" style="font-weight:normal"></span>'
        '<script>(function(){'
        "var el=document.getElementById('liveage');if(!el){return;}"
        "var ts=parseInt(el.getAttribute('data-ts'),10)*1000;"
        "function fmt(ms){var s=Math.floor(ms/1000),m=Math.floor(s/60),h=Math.floor(m/60);"
        "if(h>0){return h+'h '+(m%%60)+'m';}if(m>0){return m+'m';}return s+'s';}"
        "function tick(){var age=Date.now()-ts;"
        "if(age<600000){el.textContent='';el.style.color='';return;}"
        "el.textContent=' \\u00b7 stale '+fmt(age)+', click Refresh';"
        "el.style.color='#b00020';el.style.fontWeight='bold';}"
        "tick();setInterval(tick,30000);"
        '})();</script>' % epoch)


def _pack_label():
    """Display name of the active pack (manifest name, id as fallback)."""
    try:
        return str(mon.load_manifest().get("name") or mon.active_provider().id)
    except (OSError, ValueError):
        return mon.active_provider().id


def _db_days():
    """(sorted days, model count on the latest day) or ([], 0). Cheap DB read.

    The store is the active pack's: prices.db for routerai, go.db for
    opencode-go. Each pack previews independently.
    """
    if mon.active_provider().id == "opencode-go":
        con = mon.go_connect()
        try:
            days = [row[0] for row in con.execute(
                "SELECT day FROM go_snapshot ORDER BY day").fetchall()]
            n = 0
            if days:
                row = con.execute(
                    "SELECT COUNT(*) FROM go_model WHERE day=?",
                    (days[-1],)).fetchone()
                n = row[0] if row else 0
        finally:
            con.close()
        return days, n
    con = mon.connect()
    try:
        days = mon.load_all_days(con)
        n = 0
        if days:
            row = con.execute(
                "SELECT COUNT(DISTINCT model_id) FROM price WHERE day=? AND is_rep=1",
                (days[-1],)).fetchone()
            n = row[0] if row else 0
    finally:
        con.close()
    return days, n


_ARENA_IMPORTED_NOTE = "Arena snapshot refreshed from the live board."
_ARENA_UNCHANGED_NOTE = "Arena snapshot is already up to date."
_ARENA_FAIL_REASONS = {
    "BROWSER_NOT_FOUND": "no supported browser (Edge, Chrome, or Brave) was found.",
    "LAUNCH_FAILED": "the browser could not be launched.",
    "BROWSER_TIMEOUT": "the board did not finish loading in time.",
    "CLOUDFLARE_BLOCKED": "arena.ai is showing a Cloudflare challenge; try again later.",
    "FETCH_TOO_LARGE": "the fetched page was too large.",
    "PARSE_FAILED": "the live board page could not be parsed.",
    "OLDER_BOARD": "the fetched board is older than the saved snapshot.",
    "WRITE_FAILED": "the snapshot file could not be written.",
}


def _arena_status():
    """(status text, stale flag) for the frozen Agent Arena snapshot."""
    try:
        contenders, snapshot, rank_only = mon.load_agentic()
    except (OSError, ValueError, KeyError, SystemExit):
        return "Arena: no snapshot", False
    if not snapshot:
        return "Arena: no snapshot", False
    try:
        stale_after = int(mon.load_config().get("stale_after_days", 28))
    except (OSError, ValueError, TypeError, AttributeError, KeyError, SystemExit):
        stale_after = 28
    today = datetime.datetime.now(tz=mon.UTC).date().isoformat()
    age = mon.staleness_days(snapshot, today)
    count = len(contenders) + len(rank_only)
    if age is None:
        return "Arena: %s \u00b7 %d contenders" % (snapshot, count), False
    text = "Arena: %s \u00b7 %d contenders \u00b7 %dd old" % (
        snapshot, count, age)
    return text, age > stale_after


def _arena_note(query):
    """Fixed, escaped note for a GET /?arena=<token> result; never page data."""
    if not isinstance(query, dict):
        return ""
    values = query.get("arena")
    if isinstance(values, (list, tuple)):
        token = values[0] if values else ""
    elif isinstance(values, str):
        token = values
    else:
        token = ""
    token = str(token).strip()
    if not token:
        return ""
    if token == "imported":
        return _ARENA_IMPORTED_NOTE
    if token == "unchanged":
        return _ARENA_UNCHANGED_NOTE
    code = token[len("failed-"):] if token.startswith("failed-") else token
    reason = _ARENA_FAIL_REASONS.get(code)
    if reason is not None:
        return "Arena refresh failed: " + reason
    return "Arena refresh failed: " + html.escape(code)


def _header_block(live_text, days, n_models, warning=False, epoch=None,
                  arena_note=""):
    """The banner row shown only on GET / and the 409/503 pages."""
    today = datetime.datetime.now(tz=mon.UTC).date().isoformat()
    if days:
        snap_day = days[-1]
        recorded = "Not recorded today — click Report to save" if today not in days else ""
        snap = "Snapshot: %s (%d models)%s" % (
            html.escape(snap_day), n_models,
            (" — " + recorded) if recorded else "")
    else:
        snap = "Snapshot: none in the DB"
    arena_text, arena_stale = _arena_status()
    cls = "banner warn" if warning else "banner"
    parts = []
    parts.append('<div class="livebar">')
    parts.append('<div class="%s">%s%s</div>' % (cls, live_text, _stale_script(epoch) if epoch else ""))
    parts.append('<div class="banner info">%s</div>' % snap)
    parts.append('<div class="banner info">pack: %s</div>'
                 % html.escape(mon.active_provider().id))
    parts.append('<div class="banner %s">%s</div>'
                 % ("warn" if arena_stale else "info",
                    html.escape(arena_text)))
    if arena_note:
        note_cls = "warn" if arena_note.startswith("Arena refresh failed") else "info"
        parts.append('<div class="banner %s">%s</div>'
                     % (note_cls, arena_note))
    parts.append('<form method="post" action="/refresh" style="display:inline">'
                 '<button type="submit">Refresh</button></form>')
    parts.append('<form method="post" action="/arena/refresh" style="display:inline" '
                 "onsubmit=\"this.querySelector('button').disabled=true;return true\">"
                 '<button type="submit" title="Opens a browser window (~10\u201320 s), '
                 'fetches the live Agent Arena board and re-freezes the snapshot">'
                 'Refresh Arena</button></form>')
    for other in sorted(mon.discover_providers()):
        if other == mon.active_provider().id:
            continue
        parts.append('<form method="post" action="/refresh" style="display:inline">'
                     '<input type="hidden" name="provider" value="%s">'
                     '<button type="submit" title="Switch the preview to the '
                     '%s pack">Preview %s</button></form>'
                     % (html.escape(other, quote=True), html.escape(other),
                        html.escape(other)))
    parts.append('<form method="post" action="/report" style="display:inline" '
                 "onsubmit=\"return confirm('Report will record today\\'s prices to the DB "
                 "and write report.md, charts.html and the overrides file. Continue?')\">"
                 '<button type="submit">Report</button></form>')
    parts.append('<label class="ar"><input type="checkbox" id="autorefresh"> auto-refresh</label>')
    # Clearing storage alone is invisible: the current DOM keeps its old layout and
    # the change only lands on the next load. Reload in the same click.
    parts.append('<button type="button" title="Forget saved filters, pins, legend and '
                 'auto-refresh, then reload" '
                 'onclick="window.__rmClearUIState&&window.__rmClearUIState()'
                 ';location.reload()">Reset view</button>')
    parts.append('</div>')
    return "".join(parts)


def _render_live(arena_note=""):
    """Build a page for GET /. Returns (status, html_text)."""
    cfg = mon.load_config()
    days, n_models = _db_days()

    if NO_FETCH:
        con = mon.connect()
        try:
            day, _data, _sections, doc = mon.build_chart_html(
                cfg, con, header="")
        finally:
            con.close()
        if day is None:
            return 503, _error_page(
                "Live fetch disabled (--no-fetch)", days, n_models,
                "No snapshot in the DB either — press Report to fetch and record today.",
                warning=True, arena_note=arena_note)
        banner = _header_block("Live fetch disabled (--no-fetch)", days, n_models,
                               warning=True, arena_note=arena_note)
        return 200, _splice_header(doc, banner)

    # Live path: fetch inside the lock.
    if not _PIPELINE_LOCK.acquire(blocking=False):
        return 409, _error_page(
            "a run is already in progress", days, n_models,
            "A snapshot/report run is in progress; try again in a moment.",
            warning=True, arena_note=arena_note)
    try:
        try:
            _payload_bytes, payload = mon.fetch_json(cfg["source_url"], cfg["user_agent"])
        except Exception as exc:  # broad: any fetch/parse failure falls back to the DB
            msg = "Live unavailable — showing snapshot %s" % (
                html.escape(days[-1]) if days else "(none)")
            detail = html.escape("%s: %s" % (type(exc).__name__, exc))
            if days:
                con = mon.connect()
                try:
                    day, _data, _sections, doc = mon.build_chart_html(cfg, con, header="")
                finally:
                    con.close()
                if day is None:
                    return 503, _error_page(
                        "Live unavailable; no snapshot in the DB",
                        days, n_models,
                        "No live prices and no snapshot in the DB — press Report to fetch "
                        "and record today. (%s)" % detail, warning=True,
                        arena_note=arena_note)
                banner = _header_block(msg, days, n_models, warning=True,
                                       arena_note=arena_note)
                banner = banner.replace(
                    "</div></div>", "</div><div class=\"banner warn\">%s</div></div>" % detail)
                return 200, _splice_header(doc, banner)
            return 503, _error_page(
                "Live unavailable; no snapshot in the DB", days, n_models,
                "No live prices and no snapshot in the DB — press Report to fetch and "
                "record today. (%s)" % detail, warning=True, arena_note=arena_note)

        live_text = "Live prices: fetched %s" % _now_local()
        try:
            doc, day, _n, _sums = mon.live_chart_html(cfg, payload, header="")
        except Exception as exc:
            detail = html.escape("%s: %s" % (type(exc).__name__, exc))
            return 500, _error_page(
                "Render failed", days, n_models, detail, warning=True,
                tb=traceback.format_exc(), arena_note=arena_note)
        banner = _header_block(live_text, days, n_models, epoch=int(time.time()),
                               arena_note=arena_note)
        return 200, _splice_header(doc, banner)
    finally:
        _PIPELINE_LOCK.release()


def _render_go(arena_note=""):
    """Build a page for GET / from the opencode-go pack. Returns (status, html).

    The go pack previews offline from go.db — its prices are subscription
    allowances, so there is no live-fetch render; Report re-fetches the
    catalogue and rewrites the pack's artefacts.
    """
    manifest = mon.load_manifest()
    days, n_models = _db_days()
    if not days:
        return 503, _error_page(
            "No snapshot in go.db", days, n_models,
            "Run `snapshot --provider opencode-go` (or press Report) to fetch "
            "and record the catalogue.", warning=True, arena_note=arena_note)
    con = mon.go_connect()
    try:
        models = mon.go_load_models(con, days[-1])
    finally:
        con.close()
    models_by_id = {m["id"]: m for m in models}
    pools = mon.go_load_pools()
    complete, _partial = mon.go_split_pools(pools, models_by_id, manifest)
    provenance = mon.go_provenance_text(manifest, days[-1])
    payload = mon.go_chart_payload(manifest, days[-1], models, complete,
                                   models_by_id, provenance)
    doc = mon.go_charts_html(payload)
    banner = _header_block("OpenCode Go pack — rendered offline from go.db",
                           days, n_models, arena_note=arena_note)
    return 200, _splice_header(doc, banner)


def _splice_header(doc, banner):
    """The template carries exactly one `__HEADER__`-derived blank line position.

    We re-render with the banner as the header instead: the blank line after the
    `<p class="sub">` is where a header would sit, so we insert the banner there.
    """
    marker = '</p>\n__SECTIONS__'
    if "__HEADER__" in doc:
        return doc.replace("__HEADER__", banner)
    # build_chart_html/live_chart_html already substituted __HEADER__ with "",
    # leaving an empty line right before the first <section>.
    idx = doc.find("<section")
    if idx == -1:
        return doc.replace('<script type="application/json"', banner +
                           '<script type="application/json"', 1)
    return doc[:idx] + banner + "\n" + doc[idx:]


def _error_page(title, days, n_models, detail, warning=False, tb=None,
                arena_note=""):
    banner = _header_block(html.escape(title), days, n_models, warning=warning,
                           arena_note=arena_note)
    tb_html = ""
    if tb:
        tb_html = "<pre>%s</pre>" % html.escape(tb)
    label = html.escape(_pack_label())
    return (
        "<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\">"
        "<title>%s preview — %s</title>"
        "<style>body{font-family:Segoe UI,Arial,sans-serif;margin:24px;background:#fafafa;color:#222}"
        "pre{background:#fff;border:1px solid #ddd;padding:10px;overflow:auto;font-size:12px}"
        ".banner{background:#ffcc00;border:1px solid #b8860b;color:#5a3e00;font-weight:bold;"
        "font-size:12px;padding:4px 8px;border-radius:4px;display:inline-block;margin:2px}</style>"
        "</head><body><h1>%s preview</h1>%s<p>%s</p>%s</body></html>"
        % (label, html.escape(title), label, banner,
           html.escape(detail or ""), tb_html)
    ).encode("utf-8")


def _backup(path):
    """Copy an existing artefact to <name>.bak (only if it exists)."""
    p = Path(path)
    if p.exists():
        shutil.copyfile(str(p), str(p) + ".bak")


def _run_report():
    """snapshot + report (+ chart, routerai only) under the lock.

    Returns (status, message). The run targets the ACTIVE pack: its store,
    its report directory, its overrides file. The go pack has no separate
    `chart` command — its report writes charts.html itself.
    """
    if NO_FETCH:
        return 409, "report needs network; server started with --no-fetch"
    if not _PIPELINE_LOCK.acquire(blocking=False):
        return 409, "a run is already in progress"
    try:
        pack = mon.active_provider()
        today = datetime.datetime.now(tz=mon.UTC).date().isoformat()
        if pack.id == "opencode-go":
            manifest = mon.load_manifest(pack)
            overrides_name = manifest.get("overrides_filename",
                                          mon.GO_OVERRIDES_FILENAME)
        else:
            cfg = mon.load_config()
            overrides_name = cfg["overrides_filename"]
        reports_dir = pack.reports / today
        overrides_path = pack.overrides / overrides_name
        # Snapshot writes today's day; back up its artefacts before they change.
        _backup(reports_dir / "report.md")
        _backup(reports_dir / "charts.html")
        _backup(overrides_path)

        try:
            mon.cmd_snapshot(SimpleNamespace())
            rc = mon.cmd_report(SimpleNamespace())
            # report exits 1 by design (a selected model's price changed); 2 = no DB.
            if rc not in (0, 1):
                return 500, "report failed with exit code %s" % rc
            if pack.id != "opencode-go":
                crc = mon.cmd_chart(SimpleNamespace())
                if crc not in (0, 1):
                    return 500, "chart failed with exit code %s" % crc
        except Exception as exc:  # noqa: BLE001
            return 500, "%s: %s\n%s" % (type(exc).__name__, exc, traceback.format_exc())
        return 204, "ok"
    finally:
        _PIPELINE_LOCK.release()


def _run_arena_refresh():
    """Refresh the frozen Agent Arena snapshot via arena_import.refresh().

    Returns (status, token); 303 carries "imported", "unchanged" or
    "failed-<CODE>" for the redirect note, 409 is a refusal.
    """
    if NO_FETCH:
        return 409, "arena refresh needs the network; server started with --no-fetch"
    if not _PIPELINE_LOCK.acquire(blocking=False):
        return 409, "a run is already in progress"
    try:
        try:
            result = arena_import.refresh()
        except arena_import.ArenaImportError as exc:
            sys.stderr.write("arena refresh failed: %s\n" % exc)
            return 303, "failed-%s" % exc.code
        except Exception:  # broad: log and report a generic failure token
            sys.stderr.write(traceback.format_exc())
            return 303, "failed-UNKNOWN"
        return 303, result.status
    finally:
        _PIPELINE_LOCK.release()


def _provider_from_body(body):
    """Provider id from a POST body: {"provider": "<id>"} or form-encoded.

    None when the body is empty (plain refresh of the active pack); "" when a
    body is present but names no provider — the caller resolves and refuses.
    """
    if not body.strip():
        return None
    text = body.decode("utf-8", "replace").strip()
    try:
        doc = json.loads(text)
        if isinstance(doc, dict) and doc.get("provider"):
            return str(doc["provider"])
        return ""
    except ValueError:
        pass
    values = (urllib.parse.parse_qs(text).get("provider") or [])
    return str(values[0]) if values else ""


class Handler(BaseHTTPRequestHandler):
    server_version = "RouterAIPreview/1.0"

    def log_message(self, fmt, *args):
        sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))

    def _send(self, status, body, content_type="text/html; charset=utf-8", extra=None):
        if isinstance(body, str):
            body = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        if extra:
            for k, v in extra.items():
                self.send_header(k, v)
        self.end_headers()
        if body:
            self.wfile.write(body)

    def _safe(self, fn, *args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except Exception:
            tb = traceback.format_exc()
            try:
                self._send(500, _error_page("Internal error", [], 0,
                                            "Unhandled exception", warning=True, tb=tb))
            except Exception:
                pass

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        self._safe(self._handle_get, parsed.path, parsed.query)

    def _handle_get(self, path, query=""):
        if path == "/favicon.ico":
            self._send(204, b"")
            return
        if path == "/":
            note = _arena_note(urllib.parse.parse_qs(query))
            if mon.active_provider().id == "opencode-go":
                status, body = _render_go(arena_note=note)
            else:
                status, body = _render_live(arena_note=note)
            self._send(status, body)
            return
        self._send(404, _error_page("404 Not Found", [], 0,
                                    "No route for %s" % html.escape(path)))

    def do_POST(self):
        path = urllib.parse.urlparse(self.path).path
        self._safe(self._handle_post, path)

    def _handle_post(self, path):
        if path == "/arena/refresh":
            status, token = _run_arena_refresh()
            if status == 303:
                location = "/?arena=%s" % urllib.parse.quote(token, safe="")
                self._send(303, b"", extra={"Location": location})
                return
            if status == 409:
                self._send(409, _error_page("Arena refresh refused", [], 0,
                                            token, warning=True))
                return
            self._send(500, _error_page("Arena refresh failed", [], 0,
                                        token, warning=True))
            return
        # Read the body: /refresh uses it to name a provider pack; every other
        # route just drains it so keep-alive stays sane.
        length = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(length) if length else b""
        if path == "/refresh":
            provider = _provider_from_body(body)
            if provider is None:
                self._send(303, b"", extra={"Location": "/"})
                return
            paths, error = mon.resolve_provider(provider)
            if paths is None:
                self._send(400, _error_page("Unknown provider", [], 0, error,
                                            warning=True))
                return
            mon.set_active_provider(paths.id, paths.dir)
            self._send(303, b"", extra={"Location": "/"})
            return
        if path == "/report":
            status, message = _run_report()
            if status == 204:
                self._send(204, b"")
            elif status == 409:
                self._send(409, _error_page("Report refused", [], 0,
                                            message, warning=True))
            else:
                self._send(500, _error_page("Report failed", [], 0,
                                            message, warning=True, tb=message))
            return
        self._send(404, _error_page("404 Not Found", [], 0,
                                    "No route for %s" % html.escape(path)))


def build_parser():
    p = argparse.ArgumentParser(
        prog="preview_server.py",
        description="Serve a live in-memory provider-monitor chart (loopback only) "
                    "with Refresh (ephemeral; a body naming a provider switches "
                    "packs), Report (snapshot+report+chart) and Refresh Arena "
                    "(opens a browser window to fetch and re-freeze the Agent "
                    "Arena snapshot) controls.",
    )
    p.add_argument("--port", type=int, default=8765, help="port to bind (default 8765)")
    p.add_argument("--provider", default="routerai", metavar="ID",
                   help="provider pack to preview first: providers/<id>/ with a "
                        "manifest.json (default: %(default)s). At runtime, "
                        "POST /refresh with {\"provider\": \"<id>\"} switches packs.")
    p.add_argument("--no-open", action="store_true", help="do not open a browser")
    p.add_argument("--no-fetch", action="store_true",
                   help="DB-only render; disable live fetch, /report and "
                        "/arena/refresh (no network; both POSTs return 409)")
    return p


def main(argv=None):
    global NO_FETCH
    args = build_parser().parse_args(argv)
    NO_FETCH = args.no_fetch
    paths, error = mon.resolve_provider(args.provider)
    if paths is None:
        sys.stderr.write("error: %s\n" % error)
        return 2
    mon.set_active_provider(paths.id, paths.dir)

    # Loopback only: the preview is for this machine, never the network.
    host = "127.0.0.1"
    url = "http://%s:%d/" % (host, args.port)
    httpd = ThreadingHTTPServer((host, args.port), Handler)
    print("preview server: %s (pack: %s)" % (url, paths.id))
    if args.no_fetch:
        print("  live fetch disabled (--no-fetch); Report and Arena refresh "
              "will return 409")
    if not args.no_open:
        try:
            webbrowser.open(url)
        except Exception:
            pass
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nstopping")
    finally:
        httpd.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
