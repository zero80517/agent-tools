#!/usr/bin/env python3
"""Fetch or ingest the arena.ai Agent Arena leaderboard into
the shared skills/provider-monitor/data/arena/arena_agentic.csv.

The Agent Arena Index is the SOLE ranking source for this skill. arena.ai serves
the board behind bot protection: plain HTTP is refused (403) for every
User-Agent, `robots.txt` allows `/leaderboard/agent` but disallows `/api/` and
`/nextjs-api/`. So this script never calls those endpoints. The live board is
fetched in-band through the user's own system browser (Edge / Chrome / Brave)
driven over the Chrome DevTools Protocol on localhost; Cloudflare sees a real
non-headless browser window. A saved page or extracted payload can still be
imported offline.

Two machine-readable payloads are embedded in the page and both are used:

  * a schema.org `ItemList` in an `application/ld+json` script holding every
    ranked contender -- `position`, `name`, and a `url` ending in the contender
    slug. This is the authoritative roster (78 rows on 2026-12-04) and the only
    place the full list appears in the DOM.
  * the Next.js RSC payload (`self.__next_f.push`) carrying `rank`,
    `contenderName`, `model`, `modelOrganization`, `avgScore.value`,
    `sessions` and `rankSpread` per contender in the snapshot rows, plus the
    ranking entries keyed by `contenderName` that carry `indexScore` (and
    per-signal index scores nested under `signals`).

The leaderboard plots an index, not an Elo. Each contender's own `indexScore`
is the primary source. On the 2026-12-23 board (82 rows) every top-level
`indexScore` equalled `1000 + 1000 * avgScore` (e.g. avgScore 0.44758... ->
indexScore 1447.58 -> shown 1,448; avgScore 0.15363... -> 1153.63 -> shown
1,154). When a row carries no `indexScore`, the same map is applied to
`avgScore` as a fallback:

    index = 1000 + 1000 * avgScore

rounded to 1 decimal. `indexScore` is read only from the contender's own row /
entry so a missing field can never borrow the next row's (or a nested
signal's) value. Earlier imports used base 1100, which left every stored index
+100 too high; this was corrected on 2026-12-25.

Usage:
    python skills/provider-monitor/scripts/arena_import.py page.html [--out skills/provider-monitor/data/arena/arena_agentic.csv]
    python skills/provider-monitor/scripts/arena_import.py payload.json --json [--out PATH]
    python skills/provider-monitor/scripts/arena_import.py refresh [--out PATH] [--force]

Determinism: the same artifact always yields a byte-identical CSV.
"""

from __future__ import annotations

import argparse
import base64
import csv
import dataclasses
import hashlib
import io
import json
import os
import re
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import time
import urllib.parse
import urllib.request
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent  # .../skills/provider-monitor
DEFAULT_OUT = SKILL_DIR / "data" / "arena" / "arena_agentic.csv"

BOARD_URL = "https://arena.ai/leaderboard/agent"
MAX_HTML_BYTES = 32 * 1024 * 1024

BOARD_POLL_INTERVAL = 1.0
DEVTOOLS_POLL_INTERVAL = 0.25
DEVTOOLS_START_TIMEOUT = 10.0
BOARD_WAIT_TIMEOUT = 45.0
EVALUATE_TIMEOUT = 30.0

COLUMNS = [
    "catalogue_id",
    "arena_name",
    "effort",
    "rank",
    "index",
    "sessions",
    "contender",
    "snapshot_date",
]

INDEX_BASE = 1000.0
INDEX_SCALE = 1000.0

# Effort is part of the contender's identity: arena.ai ranks `GPT-6 Luna (Max)`
# and `GPT-6 Luna (Low)` as separate contenders, both backed by one RouterAI
# catalogue id. The suffix is the only place the effort appears.
EFFORT_RE = re.compile(r"\((?P<effort>[A-Za-z]+)(?:,[^)]*)?\)\s*$")

MONTHS = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
    "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12,
}
DATE_RE = re.compile(r"\b([A-Z][a-z]{2})[a-z]*\s+(\d{1,2}),\s+(\d{4})\b")


class ArenaImportError(Exception):
    """A workflow failure with a machine-readable code and optional hint."""

    def __init__(self, code: str, message: str, hint: str = "") -> None:
        self.code = code
        self.message = message
        self.hint = hint
        text = f"[{code}] {message}"
        if hint:
            text += f" ({hint})"
        super().__init__(text)


@dataclasses.dataclass
class ImportResult:
    status: str        # "imported" | "unchanged"
    board_date: str    # ISO date from the board, "" when undated
    rows: int
    unresolved: int    # rows without a catalogue id
    out: Path


def index_from_avg_score(value: float) -> float:
    """Fallback map from `avgScore` to the index when `indexScore` is absent."""
    return round(INDEX_BASE + INDEX_SCALE * value, 1)


def effort_of(arena_name: str) -> str:
    """Return `Max` / `High` / `xHigh` / `Medium` / `Low`, else ''."""
    match = EFFORT_RE.search(arena_name or "")
    if not match:
        return ""
    effort = match.group("effort")
    # `(NVFP4)`, `(0902)` and similar are quantisation/date tags, not efforts.
    return effort if effort.lower() in {"max", "high", "xhigh", "medium", "low"} else ""


def snapshot_date_of(text: str) -> str:
    """Find the board's own date stamp ('Dec 4, 2026') and return ISO form."""
    for name, day, year in DATE_RE.findall(text):
        month = MONTHS.get(name[:3].lower())
        if month:
            return f"{int(year):04d}-{month:02d}-{int(day):02d}"
    return ""


def _slug_from_url(url: str) -> str:
    return (url or "").rstrip("/").rsplit("/", 1)[-1]


def parse_item_list(html: str) -> dict[str, dict]:
    """Read the ld+json ItemList: position + name + contender slug per row."""
    found: dict[str, dict] = {}
    for block in re.findall(
        r'<script[^>]+type="application/ld\+json"[^>]*>(.*?)</script>', html, re.S
    ):
        try:
            data = json.loads(block)
        except json.JSONDecodeError:
            continue
        if not isinstance(data, dict) or data.get("@type") != "ItemList":
            continue
        for item in data.get("itemListElement") or []:
            name = item.get("name")
            slug = _slug_from_url(item.get("url") or "")
            if not name or not slug:
                continue
            found[slug] = {"arena_name": name, "rank": int(item.get("position") or 0)}
    return found


# The page ships compact JSON, but a payload re-serialised by hand (or by
# `json.dumps` defaults) carries spaces after the colons. Tolerate both.
_SCORE_RE = re.compile(r'"avgScore"\s*:\s*\{\s*"value"\s*:\s*([-0-9.eE+]+)')
_ROW_START_RE = re.compile(r'\{\s*"rank"\s*:\s*(\d+)')
_INDEX_SCORE_RE = re.compile(r'"indexScore"\s*:\s*([-0-9.eE+]+)')
# Ranking entries in the same RSC payload open with `contenderName` +
# `modelKey` and carry the contender's top-level `indexScore` immediately
# after (nested signal objects later in the entry carry their own indexScore).
_ENTRY_SCORE_RE = re.compile(
    r'\{\s*"contenderName"\s*:\s*"([^"]+)"\s*,\s*"modelKey"\s*:\s*"[^"]*"'
    r'\s*,\s*"indexScore"\s*:\s*([-0-9.eE+]+)'
)
# Nested per-signal objects repeat the key name; stop the row-local search
# before them so only the contender's own top-level indexScore is read.
_NESTED_SCORE_MARKERS = ('"signals"', '"signalScores"')


def _json_object_end(text: str, start: int, limit: int) -> int:
    """Return the index just past the `{...}` object at `start`, capped at `limit`.

    Used to bound a contender's row window to its own JSON object so a field
    missing from that row can never be read from the next row or the following
    payload block.
    """
    stop = min(len(text), limit)
    depth = 0
    in_string = False
    escaped = False
    pos = start
    while pos < stop:
        char = text[pos]
        if in_string:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
        elif char == '"':
            in_string = True
        elif char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                return pos + 1
        pos += 1
    return stop


def parse_rsc_payload(html: str) -> dict[str, dict]:
    """Read the RSC payload for avgScore / indexScore / org / sessions per slug.

    `index_score` is the contender's explicit `indexScore` when the payload
    carries it (row-local first, then the matching ranking entry), else None
    so `build_rows` can fall back to the avgScore formula.
    """
    unescaped = html.replace('\\"', '"')
    found: dict[str, dict] = {}
    cursor = 0
    while True:
        match = _SCORE_RE.search(unescaped, cursor)
        if not match:
            break
        cursor = match.end()
        start_match = None
        for start_match in _ROW_START_RE.finditer(unescaped, max(0, match.start() - 4000), match.start()):
            pass
        if start_match is None:
            continue
        # Bound the window to this row's own JSON object so a missing
        # indexScore can never bleed into the following row or payload entry.
        window_limit = match.end() + 1200
        next_row = _ROW_START_RE.search(unescaped, match.end())
        if next_row is not None:
            window_limit = min(window_limit, next_row.start())
        window_end = _json_object_end(unescaped, start_match.start(), window_limit)
        window = unescaped[start_match.start():window_end]
        slug_match = re.search(r'"contenderName"\s*:\s*"([^"]+)"', window)
        if not slug_match:
            continue
        try:
            score = float(match.group(1))
        except ValueError:
            continue
        sessions = re.search(r'"sessions"\s*:\s*(\d+)', window)
        org = re.search(r'"modelOrganization"\s*:\s*"([^"]*)"', window)
        top_window = window
        for marker in _NESTED_SCORE_MARKERS:
            marker_pos = top_window.find(marker)
            if marker_pos >= 0:
                top_window = top_window[:marker_pos]
        index_match = _INDEX_SCORE_RE.search(top_window)
        index_score = None
        if index_match:
            try:
                index_score = float(index_match.group(1))
            except ValueError:
                index_score = None
        found[slug_match.group(1)] = {
            "avg_score": score,
            "index_score": index_score,
            "rank": int(start_match.group(1)),
            "sessions": int(sessions.group(1)) if sessions else 0,
            "org": org.group(1) if org else "",
        }
    for match in _ENTRY_SCORE_RE.finditer(unescaped):
        slug = match.group(1)
        try:
            index_score = float(match.group(2))
        except ValueError:
            continue
        entry = found.get(slug)
        if entry is None:
            found[slug] = {
                "avg_score": None,
                "index_score": index_score,
                "rank": 0,
                "sessions": 0,
                "org": "",
            }
        elif entry.get("index_score") is None:
            entry["index_score"] = index_score
    return found


def build_rows(html: str) -> list[dict]:
    roster = parse_item_list(html)
    scores = parse_rsc_payload(html)
    snapshot = snapshot_date_of(html)
    if not roster and not scores:
        raise ArenaImportError(
            "PARSE_FAILED",
            "no Agent Arena payload found: the artifact must be the saved "
            "https://arena.ai/leaderboard/agent page (ld+json ItemList + RSC payload)",
            "save the live board page in a browser or pass the extracted payload with --json",
        )
    rows: list[dict] = []
    for slug in sorted(set(roster) | set(scores)):
        entry = roster.get(slug, {})
        metric = scores.get(slug, {})
        arena_name = entry.get("arena_name") or ""
        if not arena_name:
            continue
        rank = entry.get("rank") or metric.get("rank") or 0
        avg = metric.get("avg_score")
        index_score = metric.get("index_score")
        if index_score is not None:
            index = f"{round(index_score, 1):.1f}"
        elif avg is not None:
            index = f"{index_from_avg_score(avg):.1f}"
        else:
            index = ""
        rows.append(
            {
                "catalogue_id": "",
                "arena_name": arena_name,
                "effort": effort_of(arena_name),
                "rank": rank,
                "index": index,
                "sessions": metric.get("sessions", ""),
                "contender": slug,
                "snapshot_date": snapshot,
            }
        )
    rows.sort(key=lambda row: (row["rank"] or 10**6, row["contender"]))
    if not rows:
        raise ArenaImportError(
            "PARSE_FAILED",
            "parsed no contenders",
            "the artifact contained no ranked contender rows",
        )
    return rows


def apply_catalogue_ids(rows: list[dict], path: Path) -> None:
    """Carry forward catalogue ids already agreed for these contenders.

    The mapping is a human decision (normalised-name match plus explicit
    renames), not something a scrape may invent, so an existing CSV's
    `catalogue_id` is preserved when the contender slug still matches.
    """
    if not path.exists():
        return
    with path.open(encoding="utf-8", newline="") as handle:
        previous = {
            row["contender"]: row["catalogue_id"]
            for row in csv.DictReader(handle)
            if row.get("contender")
        }
    for row in rows:
        if not row["catalogue_id"]:
            row["catalogue_id"] = previous.get(row["contender"], "")


def _render_rows(rows: list[dict]) -> bytes:
    buffer = io.StringIO(newline="")
    # QUOTE_MINIMAL is what keeps a name like `DeepSeek-V4-Pro (High, 20260813)`
    # in one field; without it the comma splits every following column.
    writer = csv.DictWriter(buffer, fieldnames=COLUMNS, lineterminator="\n",
                            quoting=csv.QUOTE_MINIMAL)
    writer.writeheader()
    for row in rows:
        writer.writerow({key: row.get(key, "") for key in COLUMNS})
    return buffer.getvalue().encode("utf-8")


def write_rows(rows: list[dict], path: Path) -> None:
    """Atomically replace `path` with the rendered CSV."""
    path = Path(path)
    data = _render_rows(rows)
    tmp_path = None
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp_name = tempfile.mkstemp(prefix=path.name + ".tmp-", dir=str(path.parent))
        tmp_path = Path(tmp_name)
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(str(tmp_path), str(path))
        tmp_path = None
    except OSError as exc:
        raise ArenaImportError(
            "WRITE_FAILED",
            f"could not write {path}: {exc}",
            "check that the directory exists and is writable",
        ) from exc
    finally:
        if tmp_path is not None:
            try:
                tmp_path.unlink()
            except OSError:
                pass


def _snapshot_date_of_csv(path: Path) -> str:
    """Return the oldest non-empty snapshot_date in an existing CSV, else ''."""
    try:
        with Path(path).open(encoding="utf-8", newline="") as handle:
            dates = [
                (row.get("snapshot_date") or "").strip()
                for row in csv.DictReader(handle)
            ]
    except (OSError, csv.Error, UnicodeError):
        return ""
    present = sorted(date for date in dates if date)
    return present[0] if present else ""


def _dates_of(rows: list[dict]) -> tuple[str, list[str]]:
    dated = sorted({row["snapshot_date"] for row in rows if row["snapshot_date"]})
    return (dated[0] if dated else ""), dated


def _unresolved_count(rows: list[dict]) -> int:
    return sum(1 for row in rows if not row["catalogue_id"])


def import_artifact(html: str, out: Path | None = None) -> ImportResult:
    """parse -> guard -> apply_catalogue_ids -> atomic write.

    `html` is page HTML (or `json.dumps`-normalised payload text; `--json`
    normalisation stays in main). `out=None` resolves `DEFAULT_OUT` at call time.
    """
    path = Path(out) if out is not None else DEFAULT_OUT
    rows = build_rows(html)
    board_date, _dated = _dates_of(rows)
    existing_date = _snapshot_date_of_csv(path) if board_date else ""
    if board_date and existing_date and board_date < existing_date:
        raise ArenaImportError(
            "OLDER_BOARD",
            f"board snapshot {board_date} is older than the existing snapshot "
            f"{existing_date} in {path}",
            "keep the existing CSV or refresh with --force",
        )
    apply_catalogue_ids(rows, path)
    if (
        board_date
        and existing_date
        and board_date == existing_date
        and path.exists()
        and path.read_bytes() == _render_rows(rows)
    ):
        return ImportResult(
            "unchanged", board_date, len(rows), _unresolved_count(rows), path
        )
    write_rows(rows, path)
    return ImportResult("imported", board_date, len(rows), _unresolved_count(rows), path)


def refresh(out: Path | None = None, force: bool = False) -> ImportResult:
    """Fetch the live board, compare its date to the existing snapshot, import."""
    path = Path(out) if out is not None else DEFAULT_OUT
    html = fetch_board_html()
    rows = build_rows(html)
    board_date, _dated = _dates_of(rows)
    existing_date = _snapshot_date_of_csv(path) if board_date else ""
    if not force and board_date and existing_date:
        if board_date < existing_date:
            raise ArenaImportError(
                "OLDER_BOARD",
                f"fetched board snapshot {board_date} is older than the existing "
                f"snapshot {existing_date} in {path}",
                "use --force to import it anyway or keep the existing CSV",
            )
        if board_date == existing_date:
            apply_catalogue_ids(rows, path)
            # Same board date can still carry corrected content (e.g. the
            # 2026-12-25 index-basis fix); compare rendered bytes exactly as
            # import_artifact does and rewrite only when they differ.
            if path.exists() and path.read_bytes() == _render_rows(rows):
                return ImportResult(
                    "unchanged", board_date, len(rows), _unresolved_count(rows), path
                )
            write_rows(rows, path)
            return ImportResult(
                "imported", board_date, len(rows), _unresolved_count(rows), path
            )
    apply_catalogue_ids(rows, path)
    write_rows(rows, path)
    return ImportResult("imported", board_date, len(rows), _unresolved_count(rows), path)


# --------------------------------------------------------------------------
# Live fetch: system browser + minimal RFC 6455 WebSocket + Chrome DevTools
# --------------------------------------------------------------------------

_WINDOWS_BROWSER_PATHS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe",
]
_BROWSER_NAMES = ["msedge", "google-chrome", "chrome", "chromium", "brave-browser"]


def find_browser() -> Path:
    """Locate a Chromium-family browser: env override, known paths, then PATH."""
    env = os.environ.get("ARENA_BROWSER", "").strip()
    if env:
        candidate = Path(env)
        if candidate.is_file():
            return candidate
        raise ArenaImportError(
            "BROWSER_NOT_FOUND",
            f"ARENA_BROWSER does not point to an executable file: {env}",
            "set ARENA_BROWSER to the full path of msedge.exe or chrome.exe",
        )
    for raw in _WINDOWS_BROWSER_PATHS:
        candidate = Path(raw)
        if candidate.is_file():
            return candidate
    for name in _BROWSER_NAMES:
        found = shutil.which(name)
        if found:
            return Path(found)
    raise ArenaImportError(
        "BROWSER_NOT_FOUND",
        "no supported browser (Edge, Chrome, or Brave) was found",
        "install one or set ARENA_BROWSER to the full path of msedge.exe or chrome.exe",
    )


class _WSProtocolError(Exception):
    """WebSocket framing/handshake protocol violation."""


@dataclasses.dataclass
class _WSFrame:
    opcode: int
    payload: bytes
    fin: bool = True


def _encode_frame(payload: bytes, opcode: int = 0x1) -> bytes:
    """Encode one masked client-to-server RFC 6455 frame."""
    if isinstance(payload, bytearray):
        payload = bytes(payload)
    mask = os.urandom(4)
    header = bytearray([0x80 | (opcode & 0x0F)])
    length = len(payload)
    if length < 126:
        header.append(0x80 | length)
    elif length < 65536:
        header.append(0x80 | 126)
        header.extend(struct.pack("!H", length))
    else:
        header.append(0x80 | 127)
        header.extend(struct.pack("!Q", length))
    header.extend(mask)
    masked = bytes(byte ^ mask[index % 4] for index, byte in enumerate(payload))
    return bytes(header) + masked


def _parse_frames(buf: bytearray) -> list[_WSFrame]:
    """Decode complete server-to-client frames from `buf`, consuming them.

    Incomplete trailing bytes stay in `buf` for the next read.
    """
    frames: list[_WSFrame] = []
    pos = 0
    size = len(buf)
    while True:
        if size - pos < 2:
            break
        first = buf[pos]
        second = buf[pos + 1]
        fin = bool(first & 0x80)
        opcode = first & 0x0F
        masked = bool(second & 0x80)
        length = second & 0x7F
        offset = pos + 2
        if length == 126:
            if size - offset < 2:
                break
            length = struct.unpack("!H", bytes(buf[offset:offset + 2]))[0]
            offset += 2
        elif length == 127:
            if size - offset < 8:
                break
            length = struct.unpack("!Q", bytes(buf[offset:offset + 8]))[0]
            offset += 8
        if masked:
            raise _WSProtocolError("server websocket frames must not be masked")
        if size - offset < length:
            break
        payload = bytes(buf[offset:offset + length])
        pos = offset + length
        frames.append(_WSFrame(opcode=opcode, payload=payload, fin=fin))
    if pos:
        del buf[:pos]
    return frames


def _ws_connect(host: str, port: int, path: str, timeout: float = 10.0) -> socket.socket:
    """Open a WebSocket connection to the local DevTools endpoint."""
    sock = socket.create_connection((host, port), timeout=timeout)
    try:
        key = base64.b64encode(os.urandom(16)).decode("ascii")
        request = (
            f"GET {path} HTTP/1.1\r\n"
            f"Host: {host}:{port}\r\n"
            "Upgrade: websocket\r\n"
            "Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\n"
            "Sec-WebSocket-Version: 13\r\n"
            "\r\n"
        )
        sock.sendall(request.encode("ascii"))
        received = b""
        while b"\r\n\r\n" not in received:
            chunk = sock.recv(4096)
            if not chunk:
                raise _WSProtocolError("connection closed during websocket handshake")
            received += chunk
            if len(received) > 65536:
                raise _WSProtocolError("websocket handshake response too large")
        header_block = received.split(b"\r\n\r\n", 1)[0]
        lines = header_block.decode("latin-1").split("\r\n")
        status_line = lines[0] if lines else ""
        if " 101 " not in status_line + " ":
            raise _WSProtocolError(f"websocket handshake rejected: {status_line}")
        headers: dict[str, str] = {}
        for line in lines[1:]:
            if ":" in line:
                name, _, value = line.partition(":")
                headers[name.strip().lower()] = value.strip()
        expected = base64.b64encode(
            hashlib.sha1(
                (key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode("ascii")
            ).digest()
        ).decode("ascii")
        if headers.get("sec-websocket-accept") != expected:
            raise _WSProtocolError(
                "websocket handshake returned an invalid Sec-WebSocket-Accept"
            )
        return sock
    except BaseException:
        try:
            sock.close()
        except OSError:
            pass
        raise


def _ws_send_text(sock: socket.socket, text: str) -> None:
    sock.sendall(_encode_frame(text.encode("utf-8"), opcode=0x1))


class _CDP:
    """Synchronous Chrome DevTools Protocol client over one WebSocket."""

    def __init__(self, sock: socket.socket) -> None:
        self.sock = sock
        self._buf = bytearray()
        self._next_id = 0
        self._frag_opcode: int | None = None
        self._frag_data = bytearray()

    def _send_pong(self, payload: bytes) -> None:
        try:
            self.sock.sendall(_encode_frame(payload, opcode=0xA))
        except OSError:
            pass

    def call(
        self,
        method: str,
        params: dict | None = None,
        session_id: str | None = None,
        timeout: float = 30.0,
    ) -> dict:
        self._next_id += 1
        req_id = self._next_id
        message: dict = {"id": req_id, "method": method}
        if params is not None:
            message["params"] = params
        if session_id is not None:
            message["sessionId"] = session_id
        try:
            _ws_send_text(self.sock, json.dumps(message))
        except OSError as exc:
            raise ArenaImportError(
                "LAUNCH_FAILED", f"could not send CDP {method}: {exc}"
            ) from exc
        deadline = time.monotonic() + timeout
        while True:
            try:
                frames = _parse_frames(self._buf)
            except _WSProtocolError as exc:
                raise ArenaImportError(
                    "LAUNCH_FAILED", f"CDP websocket protocol error: {exc}"
                ) from exc
            for frame in frames:
                if frame.opcode == 0x9:
                    self._send_pong(frame.payload)
                    continue
                if frame.opcode == 0xA:
                    continue
                if frame.opcode == 0x8:
                    raise ArenaImportError(
                        "LAUNCH_FAILED", "CDP websocket closed by the browser"
                    )
                if frame.opcode in (0x1, 0x2):
                    if frame.fin:
                        data = frame.payload
                    else:
                        self._frag_opcode = frame.opcode
                        self._frag_data = bytearray(frame.payload)
                        continue
                elif frame.opcode == 0x0:
                    if self._frag_opcode is None:
                        raise ArenaImportError(
                            "LAUNCH_FAILED",
                            "CDP websocket protocol error: unexpected continuation frame",
                        )
                    self._frag_data.extend(frame.payload)
                    if not frame.fin:
                        continue
                    data = bytes(self._frag_data)
                    self._frag_opcode = None
                    self._frag_data = bytearray()
                else:
                    raise ArenaImportError(
                        "LAUNCH_FAILED",
                        f"CDP websocket protocol error: unsupported opcode {frame.opcode:#x}",
                    )
                try:
                    answer = json.loads(data.decode("utf-8"))
                except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                    raise ArenaImportError(
                        "LAUNCH_FAILED", f"CDP websocket sent invalid JSON: {exc}"
                    ) from exc
                if not isinstance(answer, dict):
                    continue
                if answer.get("id") != req_id:
                    # Events and responses to other ids are ignored.
                    continue
                if "error" in answer:
                    error = answer.get("error") or {}
                    text = (
                        error.get("message")
                        if isinstance(error, dict)
                        else str(error)
                    )
                    raise ArenaImportError(
                        "LAUNCH_FAILED", f"CDP {method} failed: {text}"
                    )
                result = answer.get("result")
                return result if isinstance(result, dict) else {}

            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise ArenaImportError(
                    "BROWSER_TIMEOUT", f"CDP {method} timed out after {timeout:g}s"
                )
            try:
                self.sock.settimeout(remaining)
                chunk = self.sock.recv(65536)
            except (socket.timeout, TimeoutError):
                raise ArenaImportError(
                    "BROWSER_TIMEOUT", f"CDP {method} timed out after {timeout:g}s"
                ) from None
            except OSError as exc:
                raise ArenaImportError(
                    "LAUNCH_FAILED", f"CDP connection error: {exc}"
                ) from exc
            if not chunk:
                raise ArenaImportError(
                    "LAUNCH_FAILED", "CDP connection closed by the browser"
                )
            self._buf.extend(chunk)


def _free_port() -> int:
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        sock.bind(("", 0))
        return int(sock.getsockname()[1])
    finally:
        sock.close()


def _devtools_ws_url(port: int) -> str:
    """Return the browser's DevTools webSocketDebuggerUrl, or '' if not up."""
    url = f"http://127.0.0.1:{port}/json/version"
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with opener.open(url, timeout=1.0) as response:
            data = json.loads(response.read().decode("utf-8"))
    except (OSError, ValueError):
        return ""
    ws_url = data.get("webSocketDebuggerUrl") if isinstance(data, dict) else ""
    return ws_url if isinstance(ws_url, str) else ""


def _wait_for_devtools(port: int, deadline: float, proc: subprocess.Popen) -> str:
    while True:
        ws_url = _devtools_ws_url(port)
        if ws_url:
            return ws_url
        exit_code = proc.poll()
        if exit_code is not None:
            raise ArenaImportError(
                "LAUNCH_FAILED",
                f"browser exited before its DevTools endpoint started (code {exit_code})",
                "close other browser windows or set ARENA_BROWSER to Edge or Chrome",
            )
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise ArenaImportError(
                "BROWSER_TIMEOUT",
                f"browser DevTools endpoint did not start within {DEVTOOLS_START_TIMEOUT:g}s",
                "close other browser windows or set ARENA_BROWSER to Edge or Chrome",
            )
        time.sleep(min(DEVTOOLS_POLL_INTERVAL, remaining))


def fetch_board_html(
    browser: Path | None = None,
    url: str = BOARD_URL,
    timeout: float = 60.0,
) -> str:
    """Fetch the live board HTML through a visible system browser over CDP."""
    exe = Path(browser) if browser is not None else find_browser()
    port = _free_port()
    profile = tempfile.mkdtemp(prefix="arena-fetch-")
    proc = None
    sock = None
    cdp = None
    target_id = None
    overall_deadline = time.monotonic() + timeout
    try:
        cmd = [
            str(exe),
            f"--remote-debugging-port={port}",
            f"--user-data-dir={profile}",
            "--no-first-run",
            "--no-default-browser-check",
            "--new-window",
            "about:blank",
        ]
        try:
            proc = subprocess.Popen(
                cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
            )
        except OSError as exc:
            raise ArenaImportError(
                "LAUNCH_FAILED",
                f"could not launch browser {exe}: {exc}",
                "set ARENA_BROWSER to the full path of msedge.exe or chrome.exe",
            ) from exc

        ws_url = _wait_for_devtools(
            port,
            min(time.monotonic() + DEVTOOLS_START_TIMEOUT, overall_deadline),
            proc,
        )
        parsed = urllib.parse.urlparse(ws_url)
        if parsed.scheme != "ws" or parsed.hostname not in ("127.0.0.1", "localhost"):
            raise ArenaImportError(
                "LAUNCH_FAILED",
                f"DevTools returned an unexpected websocket URL: {ws_url}",
                "close other browser windows and retry",
            )
        ws_path = parsed.path or "/"
        if parsed.query:
            ws_path += "?" + parsed.query
        try:
            sock = _ws_connect(
                parsed.hostname, parsed.port or port, ws_path, timeout=10.0
            )
        except _WSProtocolError as exc:
            raise ArenaImportError(
                "LAUNCH_FAILED", f"DevTools websocket handshake failed: {exc}"
            ) from exc
        except OSError as exc:
            raise ArenaImportError(
                "LAUNCH_FAILED",
                f"could not connect to browser DevTools at {parsed.hostname}:{parsed.port or port}: {exc}",
            ) from exc
        cdp = _CDP(sock)

        created = cdp.call("Target.createTarget", {"url": url}, timeout=30.0)
        target_id = created.get("targetId")
        if not isinstance(target_id, str) or not target_id:
            raise ArenaImportError(
                "LAUNCH_FAILED", "browser did not return a DevTools target id"
            )
        attached = cdp.call(
            "Target.attachToTarget",
            {"targetId": target_id, "flatten": True},
            timeout=30.0,
        )
        session_id = attached.get("sessionId")
        if not isinstance(session_id, str) or not session_id:
            raise ArenaImportError(
                "LAUNCH_FAILED", "browser did not return a DevTools session id"
            )

        title_expression = (
            "JSON.stringify({"
            "t: document.title,"
            "r: document.readyState,"
            "p: (function(){"
            "var h = (document.documentElement && document.documentElement.outerHTML) || '';"
            "return h.indexOf('avgScore') >= 0 && h.indexOf('contenderName') >= 0;"
            "})()"
            "})"
        )
        board_deadline = min(
            time.monotonic() + BOARD_WAIT_TIMEOUT, overall_deadline
        )
        challenge = False
        last_error = None
        ready = False
        while True:
            remaining = overall_deadline - time.monotonic()
            if remaining <= 0:
                break
            try:
                reply = cdp.call(
                    "Runtime.evaluate",
                    {"expression": title_expression, "returnByValue": True},
                    session_id=session_id,
                    timeout=min(EVALUATE_TIMEOUT, max(0.1, remaining)),
                )
                value = (
                    (reply.get("result") or {}).get("value")
                    if isinstance(reply, dict)
                    else None
                )
                if isinstance(value, str):
                    try:
                        state = json.loads(value)
                    except json.JSONDecodeError:
                        state = {}
                    if isinstance(state, dict):
                        title = str(state.get("t") or "")
                        challenge = "Just a moment" in title
                        if (
                            "Agent Arena Leaderboard" in title
                            and state.get("p") is True
                        ):
                            ready = True
                            break
            except ArenaImportError as exc:
                last_error = exc
                exit_code = proc.poll()
                if exit_code is not None:
                    raise ArenaImportError(
                        "LAUNCH_FAILED",
                        f"browser exited unexpectedly (code {exit_code})",
                    ) from exc
            now = time.monotonic()
            limit = min(board_deadline, overall_deadline)
            if now >= limit:
                break
            time.sleep(min(BOARD_POLL_INTERVAL, max(0.0, limit - now)))
        if not ready:
            if challenge:
                raise ArenaImportError(
                    "CLOUDFLARE_BLOCKED",
                    "arena.ai is still showing a Cloudflare challenge after waiting",
                    "retry later or save the board page in your browser and import "
                    "it with: arena_import.py page.html",
                )
            detail = f" (last error: {last_error})" if last_error else ""
            raise ArenaImportError(
                "BROWSER_TIMEOUT",
                f"board did not finish loading within {timeout:g}s{detail}",
                "check the network connection and retry",
            )

        remaining = overall_deadline - time.monotonic()
        if remaining <= 0:
            raise ArenaImportError(
                "BROWSER_TIMEOUT",
                "board loaded but no time remained to read the page HTML",
                "retry the refresh",
            )
        reply = cdp.call(
            "Runtime.evaluate",
            {
                "expression": "document.documentElement.outerHTML",
                "returnByValue": True,
            },
            session_id=session_id,
            timeout=min(EVALUATE_TIMEOUT, remaining),
        )
        html = (
            (reply.get("result") or {}).get("value")
            if isinstance(reply, dict)
            else None
        )
        if not isinstance(html, str):
            raise ArenaImportError(
                "PARSE_FAILED",
                "could not read the board HTML from the browser page",
                "retry or save the page manually and import it with page.html",
            )
        size = len(html.encode("utf-8"))
        if size > MAX_HTML_BYTES:
            raise ArenaImportError(
                "FETCH_TOO_LARGE",
                f"board HTML is {size} bytes, over the {MAX_HTML_BYTES} byte limit",
                "save the page and import it offline instead",
            )
        keep = os.environ.get("ARENA_KEEP_HTML", "").strip()
        if keep:
            try:
                Path(keep).write_text(html, encoding="utf-8")
            except OSError:
                pass
        return html
    finally:
        if cdp is not None and target_id:
            try:
                cdp.call("Target.closeTarget", {"targetId": target_id}, timeout=2.0)
            except Exception:
                pass
        if sock is not None:
            try:
                sock.sendall(_encode_frame(b"", opcode=0x8))
            except Exception:
                pass
            try:
                sock.close()
            except Exception:
                pass
        if proc is not None:
            try:
                proc.terminate()
            except Exception:
                pass
            try:
                proc.wait(timeout=5)
            except Exception:
                try:
                    proc.kill()
                except Exception:
                    pass
                try:
                    proc.wait(timeout=5)
                except Exception:
                    pass
        shutil.rmtree(profile, ignore_errors=True)


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------

def _print_result(result: ImportResult) -> None:
    date_label = result.board_date or "UNDATED"
    if result.status == "unchanged":
        print(
            f"{result.out}: unchanged, snapshot {date_label}"
            f", {result.unresolved} without a catalogue id"
        )
    else:
        print(
            f"{result.out}: {result.rows} contenders"
            f", snapshot {date_label}"
            f", {result.unresolved} without a catalogue id"
        )
    if not result.board_date:
        print(
            "warning: no board date found; the staleness check cannot age this snapshot",
            file=sys.stderr,
        )


def _main_artifact(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("artifact", type=Path, help="saved page (.html) or extracted payload (.json)")
    parser.add_argument("--out", type=Path, default=None, help="CSV to write")
    parser.add_argument(
        "--json",
        action="store_true",
        help="artifact is a JSON payload rather than a saved HTML page",
    )
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return exc.code if isinstance(exc.code, int) else 2
    try:
        try:
            raw = args.artifact.read_text(encoding="utf-8", errors="replace")
        except OSError as exc:
            raise ArenaImportError(
                "PARSE_FAILED",
                f"cannot read artifact {args.artifact}: {exc}",
                "pass a saved arena.ai leaderboard page or an extracted payload with --json",
            ) from exc
        if args.json:
            try:
                html = json.dumps(json.loads(raw))
            except json.JSONDecodeError as exc:
                raise ArenaImportError(
                    "PARSE_FAILED",
                    f"{args.artifact} is not valid JSON: {exc}",
                    "pass the extracted payload as JSON or omit --json for a saved HTML page",
                ) from exc
        else:
            html = raw
        result = import_artifact(html, args.out)
        _print_result(result)
        return 0
    except ArenaImportError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


def _main_refresh(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        prog="arena_import.py refresh",
        description="Fetch the live Agent Arena board in a system browser and import it.",
    )
    parser.add_argument("--out", type=Path, default=None, help="CSV to write")
    parser.add_argument(
        "--force",
        action="store_true",
        help="import even if the board is not newer than the existing snapshot",
    )
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return exc.code if isinstance(exc.code, int) else 2
    try:
        result = refresh(args.out, force=args.force)
        _print_result(result)
        return 0
    except ArenaImportError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if args and args[0] == "refresh":
        return _main_refresh(args[1:])
    return _main_artifact(args)


if __name__ == "__main__":
    raise SystemExit(main())
