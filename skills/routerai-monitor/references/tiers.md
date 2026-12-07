# Choosing models for the price tiers

The report is a matrix with exactly one chosen model per (tier, vendor) cell. The fill
is automatic: a cell is the **newest Arena-ranked model of the declared tier at or
below the ceiling**. Nothing is chosen by price, and nothing is filled from a curated
list unless you override it in `tiers.yml`.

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
   **fallback** when no provider rule matches. The tier never comes from the price.
2. **Eligibility** — the model must have a row in `data/arena_scores.csv` (the frozen
   LMArena snapshot). Unranked models are never eligible, however cheap; they are
   listed in the report's `## Unranked (excluded)` section.
3. **Ceiling** — sum (prompt + completion) at or below the effective cap of the tier.
   The cap is per tier: `matrix_cap_rub` / `pool_ceiling_rub` are the uniform 500 ₽
   default, `tier_ceiling_rub: {"heavy": 1000}` overrides heavy, so the effective caps
   are **fast 500 / medium 500 / heavy 1000 ₽**.
4. **Exclusions** — `exclude_families` (`gpt-oss`, `gemma`, `llama`, `contributor`,
   `open`, `flashx`) and `exclude_id_tokens` block side-lines from ever filling a cell.
5. **Pick** — among the survivors the **newest by `created`** wins; ties break by model
   id.
6. **Flag** — if an older same-tier sibling on the same board scores ≥10 Elo higher, the
   cell carries a `⚠ Alt:` flag, repeated in `## Notes`.

## Arena boards

`data/arena_scores.csv` holds two boards in one file, distinguished by `scale`:

- `text` — primary board, Elo ~1400–1540.
- `webdev` — secondary board on a **different scale**.

A model with a `text` row uses it; only a model with no `text` row falls back to
`webdev`. The board is shown in the `Arena board` column of `## Selection audit`, the
board label in `## Alternatives`, and hollow points in the scatter. The board update
date is the CSV `publish_date`; no network call is made during `report`/`chart`.

`data/arena_aliases.csv` maps `arena_name` → `catalogue_id` for cases where the
catalogue id differs from Arena's name (e.g. `Qwen3.8-Flash-Next` →
`qwen/qwen3.8-flash`). **An alias always beats the CSV's own `catalogue_id` column**;
the CSV id is only a fallback. Rows that resolve to neither are dropped and can never
make a model eligible.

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
unresolved ids warn on stderr and never crash. Cell sources: `heuristic` (Arena fill),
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
- `#rank` is its Arena rank on the board it was scored on.
- An empty cell is an em dash (`—`), never `0`. The reason (no ranked model under that
  tier's ceiling) is stated in `## Alternatives`.

## Report order

The single **Sum (prompt + completion)** table (3 × 10) comes first, followed by
`## Alternatives` (one paragraph per cell: the pick, then other same-tier under-cap
models newest first, `⚠ Alt:` flags and `Empty — <reason>` lines), `## Unranked
(excluded)`, `## Notes`, then the `## Charts` pointer. After the tables come
`## Changes since previous snapshot`, `## Intraday reprices (same day)`, `## Selection
audit`, `## Overrides file` and `## Data quality`. There are no per-dimension matrices
any more.

Exit code: `report` exits non-zero when any **selected** model's **sum** price changed
vs the previous snapshot day.

## Charts

`chart` writes the single self-contained `charts.html` — no standalone SVG per preset
any more. Each preset panel plots sum price in ₽ per 1M tokens (Y) against the snapshot
days (X), with one polyline + markers per vendor in that preset's tiers. Above the
preset panels, `charts.html` carries two Elo-vs-price scatter panels and a shared
fast/medium/heavy filter that grays out non-selected tiers without removing them. The
first panel is **matrix picks only**; the second, **"Elo vs price — matrix picks +
alternatives"**, adds the same-tier under-cap models from `## Alternatives` as smaller
solid dots, with the Pareto frontier still computed over picks only. Axes: x = sum RUB,
linear over the maximum effective ceiling (1000 ₽ with the shipped config) with 100-₽
gridlines, y = Elo autoscaled per panel; filled points = text board, hollow/dashed =
webdev; the tooltip shows vendor, tier, model, sum, Elo, rank and board. Legacy per-tier
charts (`chart_small.svg`, `chart_medium.svg`, `chart_large.svg`, `chart_ultra.svg`) and
stale `chart_*.svg` twins are deleted when that day is rewritten.

## Unpicked models

Models that are not Arena-ranked never fill a cell, but every chat model is still
stored and priced (`selected = 0`); non-selected models do not move the exit code.
Chat models under their tier's ceiling with no Arena row are listed in
`## Unranked (excluded)` so you can see why they were skipped.
