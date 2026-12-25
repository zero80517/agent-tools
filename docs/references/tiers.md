# Choosing models for the price tiers

The report is a matrix with exactly one chosen model per (tier, vendor) cell. The fill
is automatic: a cell is the **best-ranked eligible contender on the Agent Arena Index,
at or below the ceiling**. Ranking is rank-first (lower rank number wins) and comes only
from `data/arena_agentic.csv` (the agentic board at
`https://arena.ai/leaderboard/agent`). Nothing is chosen by price, and nothing is filled
from a curated list unless you override it in `tiers.yml`.

An **empty cell is correct output**, not a gap to close. With the shipped config 15 of
30 cells fill and 15 stay intentionally empty; the eligibility and price-cap rules are
never relaxed just to fill one.

## The three tiers

| Tier | Meaning |
| --- | --- |
| **fast** | Fast / cheap workhorses. |
| **medium** | Balanced general models. |
| **heavy** | High-capability flagships. |

Tier order is fixed by `tier_order` in `config.json`: `fast, medium, heavy`. Vendor
column order is fixed by `display_vendor_order`: `Anthropic, OpenAI, DeepSeek, Kimi,
Meta, Qwen, GLM, Google, MiniMax, xAI`. The `vendor:` keys in `tiers.yml` are these
**display** names.

## How a cell is chosen

1. **Tier** — from `provider_tiers` in `config.json`, keyed by the vendor prefix. Each
   vendor holds an ordered list of `{contains, tier}` rules matched case-insensitively
   against the product slug + catalogue short name. **First match wins**; an empty
   `contains` is a catch-all. `tier_keywords` (the name-token scan: `heavy` → `pro,
   max, ultra, prime, opus, sol, astra, fable, wonder, r1, reasoning, thinking`;
   `fast` → `flash, lite, mini, nano, small, air, edge, haiku, instant`) is only a
   **fallback** when no provider rule matches. Where the board splits efforts for a
   vendor, the effort decides: `z-ai` maps `flash` → `fast` and everything else →
   `heavy` (no medium) — the same shape as the DeepSeek flash/pro split. The tier never
   comes from the price.
2. **Eligibility** — the model must appear as a contender row in
   `data/arena_agentic.csv` (the frozen Agent Arena Index). Models with no contender row
   are never eligible, however cheap. A contender is a `(catalogue_id, effort)` pair, so
   one catalogue id can compete in two cells: the board ranks `GPT-6 Luna (Max)` #38 and
   `GPT-6 Luna (Low)` #61 separately, both backed by the same RouterAI model.
3. **Ceiling** — sum (prompt + completion) at or below the effective cap of the tier.
   The cap is per tier: `matrix_cap_rub` / `pool_ceiling_rub` are the uniform 500 ₽
   default, `tier_ceiling_rub: {"heavy": 1000}` overrides heavy, so the effective caps
   are **fast 500 / medium 500 / heavy 1000 ₽**.
4. **Exclusions** — `exclude_families` (`gpt-oss`, `gemma`, `llama`, `contributor`,
   `open`, `flashx`) and `exclude_id_tokens` block side-lines from ever filling a cell.
5. **Pick** — among the survivors the **best rank wins** (lowest `rank`); catalogue
   `created` only breaks ties. Price is a ceiling, never a ranking signal.
6. **Flag** — when a better-ranked contender for the cell is blocked by the tier ceiling
   (`alt_margin = 10` index points), the cell carries an `Over cap:` flag naming it,
   repeated in `## Notes`.

## The Agent Arena Index

`data/arena_agentic.csv` is the frozen snapshot of the agentic board
(`https://arena.ai/leaderboard/agent`) — the **single source of truth** for eligibility
and ordering. Its metric is `index`, roughly **789–1448**, taken from each
contender's RSC `indexScore` and derived by the importer as
`1000 + 1000 * avgScore` when `indexScore` is absent. It is an index, not a rating.

Columns: `catalogue_id, arena_name, effort, rank, index, sessions, contender,
snapshot_date`. `snapshot_date` drives the staleness check: when it is older than
`stale_after_days = 28` (`config.json`), `report` prints a staleness warning banner.
`report`/`chart` never make a network call.

`data/arena_scores.csv` — the old LMArena snapshot — is retained **frozen for history
only**. It is never used for eligibility or ordering.

`data/arena_aliases.csv` maps `arena_name` → `catalogue_id` for cases where the
catalogue id differs from Arena's name. `Qwen3.8-Flash-Next` is treated as
`Qwen3.8 Flash`. **An alias always beats the CSV's own `catalogue_id` column**; the CSV
id is only a fallback.

Contenders that resolve to no catalogue id are **rank-only contenders**: shown with
their rank and no price, they can never fill a cell. `arena_import.py` never invents a
name → catalogue mapping.

## Selection file format (overrides only)

```yaml
version: 3
heuristic: fill
selection:
  # fast:
  #   GLM: ~z-ai/glm-flash-latest
```

`selection:` holds **overrides only**; `heuristic: fill` (default on) fills every cell
you do not override. `heuristic: off` disables the fill. Unknown tier keys and
unresolved ids warn on stderr and never crash. Cell sources: `heuristic` (Agent Arena
fill),
`override` (`tiers.yml`), `unresolved` (bad override id), `empty` (no eligible model).

## Adding an override

Edit `tiers.yml` — no code change:

- **Add / change a cell:** add or edit the `Vendor: id` line under its tier. `id` is
  either a concrete model id (`metaname/vendor-model`) or a `~vendor/model-latest`
  alias.
- **Remove a cell:** delete the line. The cell then renders as an em dash (`—`) and the
  fill resumes for that cell.
- An override is kept even when it is above its tier's ceiling, with a stderr warning
  (`override wins`). An override that does not resolve becomes source `unresolved` and
  the cell is cleared.

Preset pools share the same per-tier caps. A preset tier above its ceiling is flagged
`OVER CEILING` and reported as a warning, but it is **advisory**: it never blocks
`report` or `apply`, and over-budget presets stay listed and selectable in the
overrides file. Only an unresolved tier (a ref that does not resolve) is fatal.

## `~…-latest` aliases

An id starting with `~` is an alias. It resolves to the **concrete** catalogue model
whose `name` and `created` are identical, so `latest` never forks a family and the
alias id itself is never stored. If an alias does not match a concrete model, its cell
is `UNRESOLVED`.

## Cell rendering

Each Sum-table cell is `model (sum, #rank)`:

- `<model>` is the catalogue `name` with the vendor prefix stripped
  (`Anthropic: Claude Haiku 5.5` → `Claude Haiku 5.5`).
- `<sum>` is that model's sum price, 2 decimals, `₽` per 1M tokens.
- `#rank` is its Agent Arena rank.
- An empty cell is an em dash (`—`), never `0`, and is legitimate output. The reason
  (no eligible agentic contender under that tier's ceiling) is stated in
  `## Alternatives`.

## Report order

The single **Sum (prompt + completion)** table (3 × 10) comes first, followed by
`## Alternatives` (one paragraph per cell: the pick, then the other same-tier under-cap
contenders best rank first, `Over cap:` flags and `Empty — <reason>` lines),
`## Unranked` (excluded models plus rank-only contenders), `## Notes`, then the
`## Charts` pointer. After the tables come `## Changes since previous snapshot`,
`## Intraday reprices (same day)`, `## Selection audit`, `## Overrides file` and
`## Data quality`. There are no per-dimension matrices any more.

Exit code: `report` exits **1** when any **selected** model's **sum** price changed vs
the previous snapshot day — that is by design, not an error. It exits **2** when the DB
holds no snapshots.

## Charts

`chart` writes the single self-contained `charts.html` — no standalone SVG per preset
any more. Each preset panel plots sum price in ₽ per 1M tokens (Y) against the snapshot
days (X), with one polyline + markers per vendor in that preset's tiers. Above the
preset panels, `charts.html` carries two index-vs-price scatter panels and a shared
fast/medium/heavy filter that grays out non-selected tiers without removing them. The
first panel is **matrix picks only**; the second, **"Index vs price — matrix picks +
alternatives"**, adds the same-tier under-cap contenders from `## Alternatives` as
smaller solid dots, with the Pareto frontier still computed over picks only. Axes:
x = sum RUB, linear over the maximum effective ceiling (1000 ₽ with the shipped config)
with 100-₽ gridlines, y = Agent Arena Index autoscaled per panel; the tooltip shows
vendor, tier, model, sum, index and rank. Legacy per-tier charts (`chart_small.svg`,
`chart_medium.svg`, `chart_large.svg`, `chart_ultra.svg`) and stale `chart_*.svg` twins
are deleted when that day is rewritten.

## Unpicked models

Models with no Agent Arena contender row never fill a cell, but every chat model is
still stored and priced (`selected = 0`); non-selected models do not move the exit code.
The report's `## Unranked` section lists the excluded models and the **rank-only
contenders** (a contender with a rank but no catalogue id, so no price and no cell) so
you can see why they were skipped.
