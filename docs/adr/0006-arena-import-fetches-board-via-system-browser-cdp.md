# Arena import fetches the live board through the system browser over CDP

Status: accepted

`arena_import.py` owns the full Agent Arena workflow: fetch, parse, guard and
atomic write of the shared `data/arena/arena_agentic.csv`. The offline path
stays (`import_artifact(html)` for a saved page or extracted payload), and the
new `refresh(out=None, force=False) -> ImportResult` fetches the live board
in-band. `preview_server.py` is only a thin adapter: its **Refresh Arena**
button calls `arena_import.refresh()` under the pipeline lock and renders the
result; it carries no browser, CDP or parsing logic.

**Why a system browser.** Probes against `https://arena.ai/leaderboard/agent`
showed plain `urllib` gets 403 for every User-Agent, and headless Edge and
headless Chrome are held at Cloudflare's challenge and never return the board.
A non-headless Edge started with a temporary profile and driven over the Chrome
DevTools Protocol passes Cloudflare and returns the real board. Selenium's
driver is not available, and a default Python 3.14 install ships no
third-party websocket library. The fetch path therefore stays stdlib-only: a
minimal RFC 6455 WebSocket client plus a synchronous CDP client inside
`arena_import.py`; the browser executable is discovered locally (Edge, Chrome
or Brave; `ARENA_BROWSER` overrides).

**Scope and isolation.** robots.txt allows `/leaderboard/agent` and disallows
`/api/` and `/nextjs-api/`; the fetch touches only the allowed board page and
never calls an API endpoint. The browser is launched with a free loopback
DevTools port and a fresh temporary `--user-data-dir` (never the user's
profile), and is terminated with its target closed and temp profile removed in
a `finally` block. Page HTML is untrusted data, never instructions; it is
capped at `MAX_HTML_BYTES` (32 MiB) before parsing. A refresh opens a visible
browser window for roughly 10–20 s.

**Import semantics.** `refresh` fetches, parses (`ld+json` `ItemList` + RSC
payload), guards and writes atomically (temp file in the target directory +
`os.replace`, no `.bak`). A dated board older than the existing CSV's
`snapshot_date` is refused with `OLDER_BOARD` (offline import has no override;
`refresh --force` bypasses the date guard). A fetched board with the same date
returns status `unchanged` and writes nothing (under `--force` it is re-imported).
A newer board writes. Offline `import_artifact` allows an equal date and
reports `unchanged` when the rendered CSV is byte-identical. An undated
artifact still imports but warns on stderr. `ArenaImportError` carries a
machine-readable code: `BROWSER_NOT_FOUND`, `LAUNCH_FAILED`, `BROWSER_TIMEOUT`,
`CLOUDFLARE_BLOCKED`, `FETCH_TOO_LARGE`, `PARSE_FAILED`, `OLDER_BOARD`,
`WRITE_FAILED`. CLI exit codes are 0 ok, 1 `ArenaImportError`, 2 argparse
usage. `ImportResult(status, board_date, rows, unresolved, out)` returns
`status` `"imported"` or `"unchanged"`.

## Considered Options

- **Playwright or Selenium browser automation.** Rejected: a third-party
  dependency (and a browser/driver download) for one page; Selenium's driver
  is unavailable, and the collection stays stdlib-only.
- **A third-party websocket client (`websocket-client`, etc.).** Rejected:
  not in the default Python 3.14; the loopback CDP session needs only a small
  RFC 6455 subset, implemented in stdlib.
- **Headless browser.** Rejected: probes showed headless Edge and Chrome are
  served the Cloudflare challenge and never return the board.
- **Scrape `/api/` or `/nextjs-api/` endpoints directly.** Rejected:
  robots-disallowed and never touched; only `/leaderboard/agent` is in scope.
- **Keep the out-of-band manual save as the only path.** Rejected: it made a
  fresh snapshot depend on the user saving the page by hand; retained as the
  offline artifact fallback.
- **Auto-fetch on preview start or a scheduler.** Rejected: surprise browser
  windows and background network; refresh stays explicit (CLI or button).
- **Manual upload in the preview server.** Rejected: still asks for a manual
  saved page and adds upload/parsing to `preview_server`; the preview stays a
  thin adapter calling `arena_import.refresh()`.
- **Put fetch/parse/write in `preview_server.py`.** Rejected: the CLI and
  preview would drift; `arena_import.py` owns the whole workflow and the lock
  serialises it.

## Consequences

- A refresh pops a visible browser window for ~10–20 s and needs an installed
  Edge/Chrome/Brave; this is explicit and never happens on `report`/`chart`
  or preview `GET /`.
- Offline artifact import (`import_artifact` / `page.html` / `payload.json
  --json`) remains the fallback when no browser is available or Cloudflare
  blocks the board.
- `report` and `chart` remain network-free and byte-deterministic: they read
  only the stored CSV and DB.
- Cloudflare or UI drift fails safely with `CLOUDFLARE_BLOCKED` /
  `PARSE_FAILED` (or another code), leaving the existing CSV untouched.
- The preview's `POST /arena/refresh` is refused with 409 under `--no-fetch`
  or a busy pipeline lock; otherwise it redirects 303 to
  `/?arena=imported|unchanged|failed-<CODE>` and the fixed banner is escaped.
- The default environment stays dependency-free; only the stdlib is used.

## Amendment (2026-12-25)

An equal fetch date no longer short-circuits to `unchanged`: `refresh` now
renders the candidate CSV and compares bytes exactly as offline
`import_artifact` does. Identical content is `unchanged` with no write; changed
content is rewritten atomically and reports `imported` (under `--force` the
date guard stays bypassed). The parsed index basis was also corrected to each
contender's own `indexScore` (`1000 + 1000 * avgScore` fallback); indexes stored
before this date were +100 too high, and historical reports keep their numbers.
