# Report format — the pinned section contract

Every provider pack's `report.md` follows one grammar. This file pins it; the
generator enforces it, and a new pack implements it.

## Spine — sections every pack renders, in order

1. **Title + provenance block** — `# <Provider> models — <day>`, then bullets:
   snapshot source and db, pricing model, plans (configured plan named), the
   **provenance line** (plan · standard request profile · snapshot day · unit —
   **byte-identical to the preset header**, R13: any provenance change lands in
   the report and the preset header in the same commit), effort note, rate-cap
   note (go), catalogue counts, ranking source + alias counts, vendor join.
2. **`## Cell format`** — a cell is `model (index, #rank)`; the class rules are
   named (shared `data/model_tiers.json`); the eligibility statement; empty-cell
   semantics (`—` = no eligible ranked model of that class for that vendor — an
   honest empty, not a gap).
3. **`## Preset pools — <unit>`** — one row per preset: models fast → medium →
   heavy with effort, capacity/price per unit, ladder notes. go marks any preset
   model whose shared-rule tier differs: `(matrix: heavy)`.
4. **`## Alternatives`** — `###` per vendor in cfg `display_vendor_order`;
   same-vendor, same-tier, ranked, non-pick models with index and rank; free or
   region-blocked models may appear with the hatched `∞` marker and never won a
   cell.
5. **`## Unranked`** → **`### Rank-only contenders`** — models with no arena row
   (never eligible for a cell); board rows with no catalogue id (display-only).
6. **`## Notes`** — provider notes: rate caps, peak multipliers, the ceiling
   rationale (go), the shared-rule divergence statement.
7. **`## Charts`** — pointer to `charts.html` and the panel list.
8. **`## Changes since previous snapshot`** — new/removed/changed models vs the
   previous snapshot day.
9. **`## Selection audit`** — every cell:
   `Tier · Vendor · Source (heuristic/empty/pin) · Resolved id · Model · Preset tier · <price-unit value> · Arena board · Rank · Arena index`.
10. **`## Overrides file`** — path, presets written (cheapest first),
    `activePreset`, the no-costRatio statement (go), the full generated file
    fenced.
11. **`## Data quality`** — arena staleness (vs `stale_after_days`), alias
    resolved/unranked counts, free and limited_regions lists, models without a
    resolvable vendor, the vendor map, cells filled x/y, the gap list, and a
    standing `Intraday reprices` line (N/A until same-day re-snapshots exist —
    the dropped section is declared, never silent).

## Pack-family sections (inserted after Preset pools)

- **routerai (per-token, real money)**: `## Sum (prompt + completion) — RUB per
  1M tokens` (the tier × vendor price matrix) and `## Intraday reprices (same
  day)` when same-day re-snapshots exist.
- **opencode-go (subscription)**: `### Ladder — plugin defaults block every
  climb` (**mandatory**: no `costRatio` emitted; plugin tier defaults 1/5/20 at
  the default `costCeiling.multiple` 4 block 6>4 / 25>20 / 21>4 / 26>4; heavier
  tiers are explicit opt-in by mention; no config is set or suggested —
  asserted by `test_ladder.py`, not prose), `## Capacity matrix — tier × vendor
  picks` (the picks table), and `## Models` (the flat data table, including
  Arena Index and Rank columns).

## Units

routerai prices are **₽ per 1M tokens** (sum = prompt + completion). The go
"price" is **standard requests per month on the configured plan**, with burn
(× vs the preset's fast tier) as the ratio column — allowed requests are the
subscription pack's price unit everywhere.
