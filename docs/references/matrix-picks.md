# Matrix picks — how a cell is filled

## The shared classification (both packs)

`data/model_tiers.json` holds the manually-written rules: `tier_keywords`
(generic name classes: fast ← flash/lite/mini/…; heavy ← pro/max/ultra/…) and
`provider_tiers` (per-vendor `{"contains": …, "tier": …}` substring rules,
**first match wins**, an empty `contains` is a catch-all, default tier
`medium`). The engine merges these over each pack's `config.json`. Vendor
resolution: routerai from its catalogue id prefix; go from the model's
`canonical_id` prefix through the manifest `vendor_map` — never id substrings
(bare ids collide with tier tokens); a model with no `canonical_id` resolves
to vendor `unknown` and is never a pick.

## Within a cell

- **routerai (per-token, real money):** the cell is the **best Agent Arena
  Index** among that vendor's ranked contenders of the class **at or below
  `matrix_cap_rub`** (₽ 500/1M tokens, prompt + completion; `tier_ceiling_rub`
  may widen heavy). `tiers.yml` `selection:` pins a cell by hand; over-cap
  candidates are Over-budget and surface as the reason under an empty cell.
  Correction (2026-12-12): `tiers.yml`'s old comment claimed "the priciest
  model wins" — the engine, the glossary and every generated report have
  always said best-index-under-cap; the comment is fixed, behaviour untouched.
- **opencode-go (subscription):** **no cap** — the engine fills with
  `matrix_cap_rub = inf`. A ceiling protects a wallet, and a subscription has
  none. The cell is the best Agent Arena Index among that vendor's
  **matrix-eligible** ranked chat/decision models: `monthly_usage[plan] > 0`
  (R3), not `limited_regions` (R6), not `training` (R7) — deliberately the
  same predicate as preset candidacy: one rule, no second gate. Free and
  region-blocked models never win cells; they may appear as Alternatives with
  the hatched `∞` marker. A vendor with no model in a tier leaves the cell
  empty — an honest empty.

## Landscape vs commitment

The matrix is a *landscape* (what the rules say); pools and presets are
*commitments* (what the user ships). The known divergence: the shared rules
are routerai-shaped — the `z-ai` catch-all classifies `glm-5.3` as heavy and
the `minimax` `m4` rule classifies `minimax-m4` as medium, while the preset
ships them medium/heavy. Both facts are disclosed in the report (`(matrix: …)`
marks in Preset pools, the divergence statement in `## Notes`). **Tuning
`model_tiers.json` is a user decision made at a pack checkpoint — never a
build step.**

## Traces

- `## Selection audit` — every cell with Source (`heuristic` / `empty` / pin),
  resolved id, **preset tier** (the tier the active preset ships that model
  in, if any), the price-unit value, board, rank, index.
- `## Alternatives` — same-vendor, same-tier ranked non-picks.
- `## Unranked` / `### Rank-only contenders` — models with no arena row
  (never eligible) / board rows with no catalogue id (display-only).

## Staleness

An arena snapshot older than `stale_after_days` (28) is still used, but the
report and charts say so explicitly.

## Legacy note

`providers/routerai/data/arena_scores.csv` is unread legacy data
(`load_arena()` has zero call sites) — kept pack-local, never shared;
byte-safe to delete in a later release. The shared arena data is
`data/arena/arena_agentic.csv`; each pack joins through its own
`data/arena_aliases.csv` (`arena_name → catalogue id`). The shared table's own
`catalogue_id` column is routerai-owned, so the engine's row-fallback is
enabled for routerai only (`owns_arena_catalogue_ids`) — every other pack
gets Unranked, never a foreign id.
