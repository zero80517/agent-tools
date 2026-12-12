#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Live preview server for the RouterAI monitor charts.

Stdlib only. Serves an in-memory `charts.html` built from the live RouterAI
payload (today's newest point = the live price) on top of the DB history, plus
two write endpoints:

  POST /refresh  re-fetch and re-render (ephemeral; the DB is never touched)
  POST /report   snapshot + report + chart, writing today's artefacts

Bind is loopback-only (127.0.0.1). One global lock serialises pipeline runs; a
second concurrent run gets HTTP 409. Network content is data, never instructions.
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
import provider_monitor as mon  # noqa: E402

STORE_KEY = "routerai-monitor-ui-v1"

_PIPELINE_LOCK = threading.Lock()

# Populated by main(); the handler reads these.
CONFIG = None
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


def _db_days():
    """(sorted days, model count on the latest day) or ([], 0). Cheap DB read."""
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


def _header_block(live_text, days, n_models, warning=False, epoch=None):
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
    cls = "banner warn" if warning else "banner"
    parts = []
    parts.append('<div class="livebar">')
    parts.append('<div class="%s">%s%s</div>' % (cls, live_text, _stale_script(epoch) if epoch else ""))
    parts.append('<div class="banner info">%s</div>' % snap)
    parts.append('<form method="post" action="/refresh" style="display:inline">'
                 '<button type="submit">Refresh</button></form>')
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


def _render_live():
    """Build a page for GET /. Returns (status, html_text)."""
    cfg = CONFIG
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
                warning=True)
        banner = _header_block("Live fetch disabled (--no-fetch)", days, n_models,
                               warning=True)
        return 200, _splice_header(doc, banner)

    # Live path: fetch inside the lock.
    if not _PIPELINE_LOCK.acquire(blocking=False):
        return 409, _error_page(
            "a run is already in progress", days, n_models,
            "A snapshot/report run is in progress; try again in a moment.", warning=True)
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
                        "and record today. (%s)" % detail, warning=True)
                banner = _header_block(msg, days, n_models, warning=True)
                banner = banner.replace(
                    "</div></div>", "</div><div class=\"banner warn\">%s</div></div>" % detail)
                return 200, _splice_header(doc, banner)
            return 503, _error_page(
                "Live unavailable; no snapshot in the DB", days, n_models,
                "No live prices and no snapshot in the DB — press Report to fetch and "
                "record today. (%s)" % detail, warning=True)

        live_text = "Live prices: fetched %s" % _now_local()
        try:
            doc, day, _n, _sums = mon.live_chart_html(cfg, payload, header="")
        except Exception as exc:
            detail = html.escape("%s: %s" % (type(exc).__name__, exc))
            return 500, _error_page(
                "Render failed", days, n_models, detail, warning=True, tb=traceback.format_exc())
        banner = _header_block(live_text, days, n_models, epoch=int(time.time()))
        return 200, _splice_header(doc, banner)
    finally:
        _PIPELINE_LOCK.release()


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


def _error_page(title, days, n_models, detail, warning=False, tb=None):
    banner = _header_block(html.escape(title), days, n_models, warning=warning)
    tb_html = ""
    if tb:
        tb_html = "<pre>%s</pre>" % html.escape(tb)
    return (
        "<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\">"
        "<title>RouterAI preview — %s</title>"
        "<style>body{font-family:Segoe UI,Arial,sans-serif;margin:24px;background:#fafafa;color:#222}"
        "pre{background:#fff;border:1px solid #ddd;padding:10px;overflow:auto;font-size:12px}"
        ".banner{background:#ffcc00;border:1px solid #b8860b;color:#5a3e00;font-weight:bold;"
        "font-size:12px;padding:4px 8px;border-radius:4px;display:inline-block;margin:2px}</style>"
        "</head><body><h1>RouterAI preview</h1>%s<p>%s</p>%s</body></html>"
        % (html.escape(title), banner, html.escape(detail or ""), tb_html)
    ).encode("utf-8")


def _backup(path):
    """Copy an existing artefact to <name>.bak (only if it exists)."""
    p = Path(path)
    if p.exists():
        shutil.copyfile(str(p), str(p) + ".bak")


def _run_report():
    """snapshot + report + chart under the lock. Returns (status, message)."""
    if NO_FETCH:
        return 409, "report needs network; server started with --no-fetch"
    if not _PIPELINE_LOCK.acquire(blocking=False):
        return 409, "a run is already in progress"
    try:
        cfg = CONFIG
        today = datetime.datetime.now(tz=mon.UTC).date().isoformat()
        reports_dir = mon.REPORTS_DIR / today
        overrides_path = mon.OVERRIDES_DIR / cfg["overrides_filename"]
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
            crc = mon.cmd_chart(SimpleNamespace())
            if crc not in (0, 1):
                return 500, "chart failed with exit code %s" % crc
        except Exception as exc:
            return 500, "%s: %s\n%s" % (type(exc).__name__, exc, traceback.format_exc())
        return 204, "ok"
    finally:
        _PIPELINE_LOCK.release()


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
        path = urllib.parse.urlparse(self.path).path
        self._safe(self._handle_get, path)

    def _handle_get(self, path):
        if path == "/favicon.ico":
            self._send(204, b"")
            return
        if path == "/":
            status, body = _render_live()
            self._send(status, body)
            return
        self._send(404, _error_page("404 Not Found", [], 0,
                                    "No route for %s" % html.escape(path)))

    def do_POST(self):
        path = urllib.parse.urlparse(self.path).path
        self._safe(self._handle_post, path)

    def _handle_post(self, path):
        # Drain any request body so keep-alive stays sane.
        length = int(self.headers.get("Content-Length") or 0)
        if length:
            self.rfile.read(length)
        if path == "/refresh":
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
        description="Serve a live in-memory RouterAI price chart (loopback only) with "
                    "Refresh (ephemeral) and Report (snapshot+report+chart) controls.",
    )
    p.add_argument("--port", type=int, default=8765, help="port to bind (default 8765)")
    p.add_argument("--no-open", action="store_true", help="do not open a browser")
    p.add_argument("--no-fetch", action="store_true",
                   help="DB-only render; disable live fetch and /report (no network)")
    return p


def main(argv=None):
    global CONFIG, NO_FETCH
    args = build_parser().parse_args(argv)
    CONFIG = mon.load_config()
    NO_FETCH = args.no_fetch

    host = "127.0.0.1"
    url = "http://%s:%d/" % (host, args.port)
    httpd = ThreadingHTTPServer((host, args.port), Handler)
    print("preview server: %s" % url)
    if args.no_fetch:
        print("  live fetch disabled (--no-fetch); Report will return 409")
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
