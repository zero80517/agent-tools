# The Agent Arena Index is the only ranking source

Status: accepted

Superseded in part by ADR-0006 (fetching is now in-band via arena_import.py).

Every matrix cell used to be filled by the **newest** LMArena-ranked model of the
right class under its tier's ceiling: `rank` and `rating` came from
`data/arena_scores.csv` (LMArena `text` board, `webdev` as a fallback on a
different scale) and were display-only, while the pick itself sorted on `created`.
Two consequences were wrong for the question the matrix exists to answer. A model
that actually performs better agentically could never win a cell if a newer
sibling existed, and the two boards were not comparable, so a "rank" carried no
single meaning.

We now rank on Arena's **Agent Arena Index** (`https://arena.ai/leaderboard/agent`)
and nothing else. It is the sole source of eligibility and the sole comparator:
the best agentic rank wins, and `created` only breaks ties. The LMArena CSV stays
on disk, frozen, for historical explanation and is never consulted for
eligibility — there is no fallback, and an empty cell is the honest answer.

## Considered Options

- **Keep newest-first and treat rank as a label.** Rejected: it makes "use the
  rank" meaningless, and it hid GLM-5.4 and Qwen3.8-Max behind newer siblings that
  the index ranks lower.
- **Agentic first, LMArena as fallback when it has no row.** Rejected: a fallback
  reinstates the two-scale comparison through the back door, and silently mixes a
  different metric's ordering into the same column. Coverage was measured: strict
  agentic fills 15 of 30 cells, and those 15 empty cells are information, not a
  defect to paper over.
- **Rank first within one board, newest-first across boards.** Rejected: it
  preserves the incomparability that motivated the change.
- **Raise the ceilings so the frontier fits.** Rejected: it would destroy the only
  budget guardrail. The frontier agentic models cost 1300–7500 ₽ per 1M tokens, so
  the 500/500/1000 ₽ ceilings now exclude exactly the top-ranked models; that
  trade-off is reported (`Over cap:` flags) rather than dissolved.

## Consequences

- **A contender is `(catalogue id, effort)`, not a catalogue id.** arena.ai ranks
  `GPT-6 Luna (Max)` #38 and `GPT-6 Luna (Low)` #61 separately while RouterAI sells
  one id at one price, so two efforts of one model genuinely compete. The winning
  contender's effort is printed with its rank, and the same id can fill two cells.
- **Volume rose, so the alt-margin changed meaning.** With rank deciding the pick,
  no alternative can outrank it, so `alt_margin` (10 index points) no longer gates
  a flag; the flag was repurposed to name the better-ranked contender the ceiling
  blocked.
- **The metric is an index, not Elo.** The payload carries an explicit
  `indexScore` alongside `avgScore`, which maps linearly
  (`index = 1000 + 1000 × avgScore`, verified on every row of the 2026-12-23
  board — see Amendment), so the chart's axis is labelled with the index and a
  hard-coded "+10 Elo" comparison would have been meaningless.
- **Fetching is out-of-band.** arena.ai refuses plain HTTP (403 for every
  User-Agent) and its `robots.txt` disallows `/api/` and `/nextjs-api/` while
  allowing `/leaderboard/agent`. `scripts/arena_import.py` therefore has no network
  code: it parses a saved page (ld+json roster + RSC scores) and writes the frozen
  `data/arena_agentic.csv`, keeping `report`/`chart` network-free and
  byte-deterministic.
- **Staleness is explicit.** A snapshot older than `stale_after_days` (28) prints a
  banner in the report and on no silent path, because a stale index is
  indistinguishable from a wrong one.

## Amendment (2026-12-25)

The index basis was corrected from base 1100 to base 1000. The live RSC payload
carries a per-contender `indexScore`, and on the 2026-12-23 board (82 rows)
`indexScore = 1000 + 1000 × avgScore` (e.g. DeepSeek-V4.1-Flash-20261214 (Max)
1153.63 → 1153.6, Claude Fable 5.2 1447.58 → 1447.6). `arena_import.py` now reads
`indexScore` as the primary source and falls back to `1000 + 1000 × avgScore`
when it is absent. Stored indexes imported before this date were +100 too high;
historical reports keep their old numbers. The "index, not Elo" conclusion and
the ranking semantics are unchanged.
