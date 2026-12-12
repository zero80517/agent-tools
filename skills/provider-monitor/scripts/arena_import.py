#!/usr/bin/env python3
"""Ingest a saved arena.ai Agent Arena leaderboard page into
the shared skills/provider-monitor/data/arena/arena_agentic.csv.

The Agent Arena Index is the SOLE ranking source for this skill. arena.ai serves
the board behind bot protection: plain HTTP is refused (403) for every
User-Agent, `robots.txt` allows `/leaderboard/agent` but disallows `/api/` and
`/nextjs-api/`. So there is deliberately NO network code here. The page is
fetched out-of-band (an agent's browser tool, or the user's own browser,
"Save page as"), and this script turns the saved artifact into a frozen
snapshot.

Two machine-readable payloads are embedded in the page and both are used:

  * a schema.org `ItemList` in an `application/ld+json` script holding every
    ranked contender -- `position`, `name`, and a `url` ending in the contender
    slug. This is the authoritative roster (78 rows on 2026-12-04) and the only
    place the full list appears in the DOM.
  * the Next.js RSC payload (`self.__next_f.push`) carrying `rank`,
    `contenderName`, `model`, `modelOrganization`, `avgScore.value`,
    `sessions` and `rankSpread` per contender.

The leaderboard plots an index, not an Elo. `avgScore` is the driver:

    index = 1100 + 1000 * avgScore

verified against every rendered row of the 2026-12-04 board (avgScore 0.3341 ->
1434.1 rendered as 1,435; avgScore -0.2784 -> 821.6 rendered as 821).

Usage:
    python skills/provider-monitor/scripts/arena_import.py page.html [--out skills/provider-monitor/data/arena/arena_agentic.csv]
    python skills/provider-monitor/scripts/arena_import.py payload.json --json

Determinism: the same artifact always yields a byte-identical CSV.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent  # .../skills/provider-monitor
DEFAULT_OUT = SKILL_DIR / "data" / "arena" / "arena_agentic.csv"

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

INDEX_BASE = 1100.0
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


def index_from_avg_score(value: float) -> float:
    """Map the board's `avgScore` onto the displayed Agent Arena Index."""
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


def parse_rsc_payload(html: str) -> dict[str, dict]:
    """Read the RSC payload for avgScore / org / sessions per contender slug."""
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
        window = unescaped[start_match.start():match.end() + 1200]
        slug_match = re.search(r'"contenderName"\s*:\s*"([^"]+)"', window)
        if not slug_match:
            continue
        try:
            score = float(match.group(1))
        except ValueError:
            continue
        sessions = re.search(r'"sessions"\s*:\s*(\d+)', window)
        org = re.search(r'"modelOrganization"\s*:\s*"([^"]*)"', window)
        found[slug_match.group(1)] = {
            "avg_score": score,
            "rank": int(start_match.group(1)),
            "sessions": int(sessions.group(1)) if sessions else 0,
            "org": org.group(1) if org else "",
        }
    return found


def build_rows(html: str) -> list[dict]:
    roster = parse_item_list(html)
    scores = parse_rsc_payload(html)
    snapshot = snapshot_date_of(html)
    if not roster and not scores:
        raise SystemExit(
            "no Agent Arena payload found: the artifact must be the saved "
            "https://arena.ai/leaderboard/agent page (ld+json ItemList + RSC payload)"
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
        rows.append(
            {
                "catalogue_id": "",
                "arena_name": arena_name,
                "effort": effort_of(arena_name),
                "rank": rank,
                "index": "" if avg is None else f"{index_from_avg_score(avg):.1f}",
                "sessions": metric.get("sessions", ""),
                "contender": slug,
                "snapshot_date": snapshot,
            }
        )
    rows.sort(key=lambda row: (row["rank"] or 10**6, row["contender"]))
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


def write_rows(rows: list[dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        # QUOTE_MINIMAL is what keeps a name like `DeepSeek-V4-Pro (High, 20260813)`
        # in one field; without it the comma splits every following column.
        writer = csv.DictWriter(handle, fieldnames=COLUMNS, lineterminator="\n",
                                quoting=csv.QUOTE_MINIMAL)
        writer.writeheader()
        for row in rows:
            writer.writerow({key: row.get(key, "") for key in COLUMNS})


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("artifact", type=Path, help="saved page (.html) or extracted payload (.json)")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT, help="CSV to write")
    parser.add_argument(
        "--json",
        action="store_true",
        help="artifact is a JSON payload rather than a saved HTML page",
    )
    args = parser.parse_args(argv)

    raw = args.artifact.read_text(encoding="utf-8", errors="replace")
    html = json.dumps(json.loads(raw)) if args.json else raw

    rows = build_rows(html)
    if not rows:
        raise SystemExit(f"{args.artifact}: parsed no contenders")
    apply_catalogue_ids(rows, args.out)
    write_rows(rows, args.out)

    dated = sorted({row["snapshot_date"] for row in rows if row["snapshot_date"]})
    unresolved = sum(1 for row in rows if not row["catalogue_id"])
    print(
        f"{args.out}: {len(rows)} contenders"
        f", snapshot {'/'.join(dated) if dated else 'UNDATED'}"
        f", {unresolved} without a catalogue id"
    )
    if not dated:
        print("warning: no board date found; the staleness check cannot age this snapshot", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
