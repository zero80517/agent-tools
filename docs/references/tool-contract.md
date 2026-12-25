# Tool contract — provider_monitor.py

One engine, stdlib only, Python 3.9-compatible syntax, UTF-8. Run from the
**repo root**: `python skills/provider-monitor/scripts/provider_monitor.py
[--provider ID] <command>` — `--provider` defaults to `routerai`; packs are
directory-discovered from `providers/<id>/manifest.json`, so a new pack needs
no engine change.

Three scripts ship in `skills/provider-monitor/scripts/`:
`provider_monitor.py` (DB, report, charts, presets, apply), `arena_import.py`
(shared Agent Arena Index CSV: live refresh + offline artifact import), and
`preview_server.py` (loopback-only live preview). All stdlib-only. Only three
paths touch the network: provider `snapshot`, the preview's live price fetch
(`GET /`), and Arena refresh, which drives a system browser over CDP through
`arena_import.refresh()`. `report`, `chart`, `tiers`, `pools`, `apply`,
offline `arena_import.py` and preview rendering stay network-free.

## Commands and exit codes

| Command | Purpose | Exit codes |
| --- | --- | --- |
| `snapshot` | Store every chat model (one row per day, model, dim); archive the raw payload; compute matrix + presets. | 0 ok; non-zero on fetch/parse failure. |
| `report` | Write + print `providers/<id>/reports/<day>/report.md` + `charts.html`; write `providers/<id>/overrides/<overrides_filename>`. | 0 = no **selected** model's sum changed; 1 = a selected model's sum changed (**by design, not an error**); 2 = no snapshots **or validation failure** (violations on stderr, nothing written). Over-budget presets warn and exit 0 — there is no 3. |
| `chart` | Write the single self-contained `charts.html` into `reports/<day>/` (preset charts plus two index-vs-price scatter panels: matrix picks, and matrix picks + the `## Alternatives` contenders); delete legacy per-tier charts and any stale `chart_*.svg` twins in that day. | 0 ok; 2 = no snapshots in DB. |
| `import <csv>` | Append historical points (`day,model_id,dim,value_rub_per_1m`). | 0 ok; 2 = file missing. |
| `endpoints <model_id>` | Print per-provider `pricing` / `variable_pricings`. Read-only, no DB write. | 0 ok; 2 = fetch/HTTP error. |
| `tiers` | Print the matrix and each cell's source. **DB-only.** | 0 ok; 2 = no snapshots. |
| `pools` | Print each preset, resolved tiers, effort and ceiling status. **DB-only.** | 0 ok; 2 = no snapshots. Ceiling status is informational; no ceiling refusal. |
| `apply [<preset>]` | **Merge-only**: install/update only this provider's presets in the live overrides file at `--opencode-dir` (default `~/.config/opencode`); a foreign manual block survives byte-for-byte; `activePreset`/`activeMode` change only with `--set-active` (previous value printed). Routerai also patches `opencode.jsonc` (`model`, `agent.explore.model`, `agent.general.model`, missing `provider.routerai.models` keys); opencode-go registers `"opencode-go": {}`. `--migrate-manual` (**opencode-go only**) retires the pre-pack manual block and switches `activePreset`, `.bak` kept. **DB-only.** | 0 ok (over-ceiling tiers warn, do not block); 2 = unknown preset / no snapshots / `--migrate-manual` target absent; 3 = unresolved preset or validation failure; 4 = write/verification failure. |

`tiers`, `pools` and `apply` never hit the network — they read the last snapshot from
the DB. (The previous `tiers` fetched; that is fixed.) `report` also regenerates
`reports/index.html` — one section per provider pack, links only, no cross-provider
comparisons. `preview_server.py` binds 127.0.0.1 only; `POST /refresh
{"provider": "<id>"}` switches to that pack and re-renders in memory.
`GET /` shows an Arena status line (snapshot date, contender count, age, stale
flag) and a **Refresh Arena** button; `POST /arena/refresh` calls
`arena_import.refresh()` under the shared pipeline lock and redirects **303** to
`/?arena=imported|unchanged|failed-<CODE>` (or **409** under `--no-fetch` or a
busy lock). Preview rendering writes nothing except via the `Report` button and
Arena refresh (which writes the shared CSV through `arena_import`). No `/arena`
page, file upload or startup fetch exists. Commands not meaningful for a pack
refuse loudly (e.g. `endpoints` is routerai-only, `--migrate-manual` is
opencode-go-only).

## `arena_import.py` (shared Agent Arena Index CSV)

```
python skills/provider-monitor/scripts/arena_import.py page.html
python skills/provider-monitor/scripts/arena_import.py payload.json --json
python skills/provider-monitor/scripts/arena_import.py refresh [--out PATH] [--force]
```

`arena_import.py` owns the full Arena workflow — fetch, parse, guard and atomic
write of the shared `data/arena/arena_agentic.csv` (leaderboard-global, read by
every pack). `report` and `chart` never run it; they read the CSV offline.

- **Live refresh** — `refresh [--out PATH] [--force]` (Python:
  `refresh(out=None, force=False) -> ImportResult`) fetches
  `BOARD_URL = https://arena.ai/leaderboard/agent` through the user's installed
  system browser (Edge, Chrome, or Brave; non-headless) driven over the Chrome
  DevTools Protocol on a loopback debugging port. The browser uses a fresh
  temporary profile, a visible window (~10–20 s), and is closed with the temp
  profile removed in a `finally` block. Only the board page is fetched —
  `/api/` and `/nextjs-api/` are never touched (robots-disallowed); HTML is
  capped at `MAX_HTML_BYTES` (32 MiB). Stdlib only (minimal RFC 6455 WebSocket
  client + CDP); `ARENA_BROWSER` overrides browser discovery.
- **Offline import** — `page.html` (saved page, default mode) or `payload.json`
  (`--json`, extracted payload); calls `import_artifact(html, out=None) ->
  ImportResult` with no browser and no network.
- Parses the ld+json `ItemList` (roster: position + name + slug) and the
  Next.js RSC payload (`avgScore`, `indexScore`, `sessions`, org, rank).
  `index` is the contender's own top-level `indexScore`, bounded to that row or
  ranking entry (nested signal scores and following rows are never read); when
  a row has no `indexScore`, it falls back to `1000 + 1000 * avgScore`.
- Writes deterministic columns: `catalogue_id, arena_name, effort, rank, index,
  sessions, contender, snapshot_date`, sorted by rank then contender.
- Carries an existing `catalogue_id` forward by contender slug — the name →
  catalogue mapping is a human decision, never invented by a scrape. Contenders
  with no id become **rank-only contenders** (rank shown, no price, cannot fill
  a cell); none are dropped.
- **Atomic write**: rendered CSV → temp file in the target directory +
  `os.replace`; the target changes only after parse and guards succeed. No
  `.bak` is kept (the CSV is regenerated data, not hand-edited state).
- **Guards**: a dated board older than the existing CSV's snapshot date fails
  with `OLDER_BOARD` (offline import has no override; `refresh --force` skips
  the date guard). An equal date compares the rendered CSV bytes exactly as
  offline import does: identical content is `unchanged` with no write, changed
  content is rewritten and reported `imported` on both `refresh` and offline
  import. An undated artifact still imports but
  prints `warning: no board date found; the staleness check cannot age this
  snapshot` to stderr.
- `ImportResult(status, board_date, rows, unresolved, out)` — `status` is
  `"imported"` or `"unchanged"`. `ArenaImportError` carries a code:
  `BROWSER_NOT_FOUND`, `LAUNCH_FAILED`, `BROWSER_TIMEOUT`, `CLOUDFLARE_BLOCKED`,
  `FETCH_TOO_LARGE`, `PARSE_FAILED`, `OLDER_BOARD`, `WRITE_FAILED`.
- Exit codes: **0** ok (imported or unchanged), **1** on `ArenaImportError`
  (`error: [CODE] …` on stderr; missing/unknown artifact, parse/guard/write/fetch
  failure), **2** on argparse usage errors. Never writes the DB or report
  artifacts.

The script stays stdlib-only. The suite lives at the repo root:
`python -m unittest discover -s tests/provider-monitor` (236 tests).


## What `snapshot` stores

- **Every chat model** in the catalogue — text-output models with per-token
  `prompt` + `completion`, across all vendors (≈314 of ≈620 entries on 2026-12-06). Not
  a curated shortlist.
- A model is a "chat model" when `has_token_price()` holds and it is not an
  image/video/3D/audio/rerank/embedding entry: `is_chat_model()` rejects any
  `architecture.output_modalities` that is non-text and any `pricing` with `seconds`
  or `model_3d`. A text model that merely accepts image **input** is kept.
- Non-chat entries are **not** written to SQLite; they are preserved in
  `data/raw/<timestamp>.json` untouched.
- Aliases (`~…`) are never stored as rows; they resolve to the concrete model with
  the same `(name, created)` and are recorded in `alias_map`.

## Report section order

The pinned contract for **both** packs lives in
`docs/references/report-format.md` (spine sections + pack-family sections,
R13 provenance byte-identity). Below is the **routerai** pack's rendering of
that spine; the **opencode-go** pack renders the same spine with its
pack-family sections (`### Ladder`, `## Capacity matrix`, `## Models`) — see
`providers/opencode-go/reports/2026-12-12/report.md` for a live example.

1. `# RouterAI model prices — <day>` header: Day, Source, Rates, per-tier cost ceilings,
   per-tier matrix ceilings, "Source of truth" (doc quotes + self-derived cross-check),
   snapshot days on record, and catalogue counts (`<E> entries fetched, <C> chat models
   stored, <E−C> non-chat kept in data/raw/ only`).
2. `> Only 1 snapshot day so far — this is a single date, never a trend.` when there
   is exactly one day.
3. `## Cell format` — the model-class legend plus its sub-bullets (best Agent Arena
   rank of the declared tier at/below that tier's cap; agentic-board-only eligibility;
   effort-split contenders count separately).
4. `## Preset pools — RUB per 1M tokens` — one row per preset (`Preset | Models
   (fast → medium → heavy) | Price`), sorted by total then name; `OVER CEILING` when a
   tier breaks its cap (a warning, not a refusal).
5. `## Sum (prompt + completion) — RUB per 1M tokens` — the single 3 × 10 matrix. Each
   cell is `model (sum, #rank)`; the note says Sum is rounded once from the raw prices.
   There are **no** per-dimension matrices.
6. `## Alternatives` — grouped by vendor, one bullet per tier: the pick (`model — sum ₽
   — Agent Arena Index — #rank`), then the other same-tier under-cap contenders **best
   rank first** (`model — sum ₽ — index — #rank`), then any `Over cap:` flag naming a
   better-ranked contender blocked by the ceiling. An empty cell reads
   `Empty — <reason>` (`cheapest over budget: …` or `no ranked model under the tier
   cap`).
7. `## Unranked` — under-cap contenders with no catalogue id (**rank-only contenders**:
   rank shown, no price, cannot fill a cell) plus models excluded for price/vendor
   reasons, sorted by vendor then id; `None — …` when nothing is left over.
8. `## Notes` — cells carrying an `Over cap:` flag (a better-ranked contender blocked by
   the tier ceiling).
9. `## Charts` — points at the single `charts.html` artifact (preset charts plus the
   two index-vs-price scatter panels) and at the shared fast/medium/heavy tier filter.
   No per-preset SVG line.
10. `## Changes since previous snapshot` — new / removed **selected** models and price
    changes, all restricted to the selected set.
11. `## Intraday reprices (same day)` — `model | dim | old ₽ | new ₽ | detected (UTC)`,
    sorted by model id then `sum, input, output, cache_read, cache_write`;
    `None recorded.` when empty.
12. `## Selection audit` — `Tier | Vendor | Source | Resolved id | Model | ₽ sum | Arena
    board | Arena rank`, one row per (tier, vendor); `Source` is `heuristic | override |
    unresolved | empty`. Unresolved overrides are re-listed below it.
13. `## Overrides file` — path, presets written / `activePreset`, then the identical
    file text in a ```jsonc block. The file is **always written** when presets exist and
    resolve; over-budget presets appear as warnings and per-tier comments, never as a
    refusal or a **Refused** notice.
14. `## Data quality` — chat models stored, models selected, cells filled / empty,
    unresolved overrides, distinct days, gaps per vendor, and any model that fills more
    than one tier.

Only **selected** models (a preset tier or a matrix cell) drive the "Changes" diff and
the exit code. The other stored models are catalogue-wide monitoring only.

## DB schema (`data/prices.db`)

```sql
CREATE TABLE snapshot(
  id INTEGER PRIMARY KEY,
  day TEXT NOT NULL UNIQUE,
  fetched_at_utc TEXT NOT NULL,
  source TEXT NOT NULL
);
CREATE TABLE price(
  snapshot_id INTEGER NOT NULL,
  day TEXT NOT NULL,
  model_id TEXT NOT NULL,
  vendor TEXT NOT NULL,
  family TEXT NOT NULL,
  tier TEXT NOT NULL,
  dim TEXT NOT NULL,
  value_rub_per_1m REAL,
  raw_value_rub REAL,
  unit TEXT,
  name TEXT,
  created INTEGER,
  is_rep INTEGER NOT NULL DEFAULT 0,
  selected INTEGER NOT NULL DEFAULT 0,
  PRIMARY KEY(day, model_id, dim)
);
CREATE TABLE reprice(
  day TEXT NOT NULL,
  model_id TEXT NOT NULL,
  dim TEXT NOT NULL,
  old_value REAL,
  new_value REAL,
  detected_at_utc TEXT NOT NULL
);
```

Auxiliary tables: `nontoken(day, model_id, vendor, key, value_rub, unit)`,
`alias_map(day, alias_id, concrete_id)`. `connect()` runs an additive migration:
`ensure_column(price, selected, INTEGER NOT NULL DEFAULT 0)` upgrades a database made
by an older version without dropping data.

- `selected = 1` — the model is used by a preset tier or fills a matrix cell;
  `selected = 0` — stored for catalogue-wide monitoring only.
- `tier` on a stored row is the model's own **declared class** (`fast|medium|heavy` from
  `classify_model`: `provider_tiers` first, `tier_keywords` fallback), **not** the cell
  it may occupy. Reports and charts build the cell index from the Arena-scored fill and
  `pools.yml`, so a model can serve several tiers even though it has one `tier` value.
- `family = model_id` for stored chat models; `is_rep = 1` for every stored row.
- `reprice` is append-only: same-day changes are recorded there and are NOT lost by the
  per-(day, model, dim) UPSERT.

Rule: after deleting imported rows, run `VACUUM` — a plain `DELETE` leaves old values
in SQLite free pages until the file is rebuilt.

## The opencode-go pack (`providers/opencode-go/data/go.db`)

Snapshot source: `GET https://opencode.ai/inference/go/v1/models` (public, no
auth, OpenAI-shaped JSON) — **requires a User-Agent header** (plain fetch →
403); the manifest carries it plus `Accept: application/json`. Prices are
**USD per 1M tokens as fetched** (R14), never rescaled. A fetch failure is a
loud hard error with **no partial DB write**; the failing body is archived.

```sql
CREATE TABLE IF NOT EXISTS go_snapshot(
  id INTEGER PRIMARY KEY,
  day TEXT NOT NULL UNIQUE,
  fetched_at_utc TEXT NOT NULL,
  source TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS go_model(
  snapshot_id INTEGER NOT NULL,
  day TEXT NOT NULL,
  model_id TEXT NOT NULL,
  name TEXT,
  type TEXT NOT NULL,               -- chat | decision | embedding
  status TEXT,
  family TEXT,
  open_weights INTEGER NOT NULL DEFAULT 0,
  modalities TEXT,
  context_limit INTEGER,
  output_limit INTEGER,
  input_price REAL,
  output_price REAL,
  cache_read REAL,
  cost_text TEXT,
  effort TEXT,
  default_effort TEXT,
  reasoning_supported INTEGER NOT NULL DEFAULT 0,
  multipliers TEXT,                 -- cost.multipliers as fetched (peak windows)
  monthly_usage TEXT,               -- per-plan USD allowances; null = free
  training INTEGER NOT NULL DEFAULT 0,
  zdr INTEGER NOT NULL DEFAULT 0,
  limited_regions INTEGER NOT NULL DEFAULT 0,
  featured INTEGER NOT NULL DEFAULT 0,
  created INTEGER,
  PRIMARY KEY(day, model_id)
);
```

Subscription semantics: the pack's price unit is **standard requests per
month on the configured plan** (`monthly_usage[plan] ÷ profile_cost` at the
10k/1k no-cache profile) — never a USD chart axis; burn is the allowance one
standard request eats as a ratio of the preset's fast tier. The matrix fill
runs with **no cap** (`matrix_cap_rub = inf`) and eligibility = the
preset-candidacy predicate (`monthly_usage[plan] > 0`, not `limited_regions`,
not `training`) — free and region-blocked models never win cells. Vendors
resolve from `canonical_id` prefixes through the manifest `vendor_map`
(never id substrings; a model with no `canonical_id` is vendor `unknown`,
never a pick). Arena values join through the pack's own
`data/arena_aliases.csv` — the shared CSV's `catalogue_id` fallback is
routerai-only. `stale_after_days` (28) lives in the pack's `config.json`.

## Money

`value_rub_per_1m = raw_value_rub * 1_000_000`, quantized once to 2 dp with
`decimal.Decimal` and `ROUND_HALF_UP`; `raw_value_rub` is the unrounded per-unit price.
Sum is quantized once from the raw `prompt + completion`, so adding the rounded Input
and Output cells can differ by 0.01.

## Cell format

Every filled matrix cell is one chosen model, rendered as `<model> (sum, #rank)`:

| Cell | Text | What it means |
| --- | --- | --- |
| filled | `<name> (65.03, #166)` | the chosen model's sum price (2 dp) and its Agent Arena rank. |
| empty | `—` | no agentic-ranked contender of that class for that vendor fits under the tier's cap (reason in `## Alternatives`). An empty cell is correct output, not a failure. |

`<name>` is the catalogue `name` with the vendor prefix stripped (`Anthropic: Claude
Haiku 5.5` → `Claude Haiku 5.5`). Numbers use 2 decimals, no thousands separator —
the table header carries `RUB per 1M tokens`. A pipe in a name is replaced with `/`.
There is a single **Sum (prompt + completion)** table; per-dimension matrices are no
longer produced (`monitored_dims` is `["input","output","sum"]`, used only by
`import`/reprices — not rendered as matrix tables).

## Tier classification and the matrix fill

`classify_model(cfg, model_id, name)` returns `fast | medium | heavy` — never from
price. The rules live in the **shared `data/model_tiers.json`** (`provider_tiers` +
`tier_keywords`), merged over each pack's `config.json` by `load_config()` — routerai's
`config.json` no longer carries them:

- **`provider_tiers` first.** It is keyed by the vendor prefix (`vendor_of(model_id)`)
  and holds ordered `{contains, tier}` rules. The haystack is
  `product_slug(model_id) + " " + short_name(name)`, lowercased. Rules are checked in
  order; **first match wins**; an empty `contains` matches everything (catch-all). A
  rule whose `tier` is not in `tier_order` is skipped.
- **`tier_keywords` fallback.** Only when no `provider_tiers` rule matched: tokens come
  from `product_slug(model_id) + " " + name`, lowercased, split on `[^a-z0-9.]+`, with
  the vendor's own tokens removed. Checked **heavy → fast**; a token matches on
  equality or prefix (`flash` matches `flashx`). `heavy` = `pro, max, ultra, prime,
  opus, sol, astra, fable, wonder, r1, reasoning, thinking`; `fast` = `flash, lite,
  mini, nano, small, air, edge, haiku, instant`. Anything unmatched is `medium`.

`fill_matrix(cfg, rows, arena)` per (tier, vendor) keeps a candidate only when **all**
hold:

- `sum <= tier_ceiling(tier)` — the effective per-tier cap: `matrix_cap_rub` /
  `pool_ceiling_rub` (500 ₽ each, the uniform default) overridden by
  `tier_ceiling_rub` (so 500 fast, 500 medium, 1000 heavy with the shipped config),
  prompt + completion. A hard filter: an over-cap model is excluded from that tier
  entirely, with no fallback and no "cheapest over cap" rescue;
- not `is_excluded_id` (`exclude_id_tokens`);
- not `is_excluded_family` (`exclude_families`: `gpt-oss, gemma, llama, contributor,
  open, flashx`, matched against product slug + short name, so `open` does not knock out
  `openai/…`);
- `classify_model(...) == tier`, where a vendor effort split wins over the name rules
  (`z-ai`: `flash` → `fast`, everything else → `heavy`, no medium — the DeepSeek
  flash/pro shape);
- `arena_of(arena, id)` is not `None` — **it has an Agent Arena contender row**.

A contender is a `(catalogue_id, effort)` pair, so one catalogue id can contribute two
competing contenders (`GPT-6 Luna (Max)` #38 and `GPT-6 Luna (Low)` #61 are separate).
Among candidates it sorts by `(rank, created, contender)`: the **best agentic rank
wins** (lower rank number), `created` only breaking ties. It returns the rest as
alternatives, best rank first, and raises an `Over cap:` flag when a better-ranked
contender for the cell is blocked by the tier ceiling (`alt_margin = 10` index points
decides how much better it must be). Price is a **ceiling** — a per-tier eligibility
filter, never a budget gate, and never a ranking signal.

Arena data comes from `load_agentic()`, which reads the **shared**
`data/arena/arena_agentic.csv` (the Agent Arena Index) and each pack's
`providers/<id>/data/arena_aliases.csv`:

- The Board is `https://arena.ai/leaderboard/agent`; the CSV metric is `index`
  (the payload's `indexScore`; fallback `1000 + 1000 * avgScore`, roughly
  789–1448) — **not** a rating. Ordering is
  rank-first; there is no second board and no fallback scale.
- `arena_aliases.csv` (`arena_name, catalogue_id`) renames rows where the catalogue id
  differs from Arena's name; `Qwen3.8-Flash-Next` is treated as `Qwen3.8 Flash`. **The
  alias always beats the CSV's own `catalogue_id` column** — and that row fallback is
  **pack-scoped** (`owns_arena_catalogue_ids` in the manifest): enabled for routerai,
  disabled for every other pack, so a pack without an alias gets rank-only/Unranked,
  never a foreign id.
- Rows that resolve to no catalogue id are **rank-only contenders**: kept for display,
  never eligible to fill a cell.
- `data/arena_scores.csv` (the old LMArena snapshot) is retained frozen for history
  only and is never consulted for eligibility or picks — unread legacy
  (`load_arena()` has zero call sites), byte-safe to delete in a later release.


`apply_overrides()` then lays `tiers.yml` `selection:` entries on top. An override
above the cap is **kept** with a stderr warning (`override wins`); an override that
does not resolve becomes source `unresolved` and the cell is cleared.

## `tiers.yml` (version 3)

```yaml
version: 3
heuristic: fill
selection:
  # fast:
  #   GLM: ~z-ai/glm-flash-latest
```

`selection:` holds **overrides only**; `heuristic: fill` (default on) fills every cell
not overridden. `heuristic: off` disables the fill. Unknown tier keys and unresolved
ids warn on stderr and never crash. Cell sources: `heuristic` (Agent Arena-scored fill),
`override` (`tiers.yml`), `unresolved` (bad override id), `empty` (no eligible
contender — legitimate output).

## `pools.yml` presets

- Shape: `pools: { <preset>: { <tier>: { model: <ref>, reasoning_effort: minimal|low|medium|high|xhigh|max } } }`.
  One preset = exactly one model per tier.
- `build_presets()` resolves each tier against the last snapshot. A preset is complete
  (`total` set) only when every tier is `ok`.
- Ceiling check: a resolved tier whose sum is above its cap (`matrix_cap_rub` /
  `pool_ceiling_rub` overridden per tier by `tier_ceiling_rub`) is a **violation**. A
  violation is **informational** and never blocks writing or applying: `report` still
  writes the overrides file, the preset is still listed in `## Preset pools` as
  `OVER CEILING`, and `apply` warns but proceeds.
- `validate_effort()` no longer clamps: the Phase-1 spike proved opencode-model-router
  2.13.2 forwards `reasoning.effort` verbatim for non-Claude models (agent-options.ts:142-145;
  load-time validation covers only the top-level `effort` field, config.ts:886-896). An
  empty value emits no `reasoning` field; a value outside the plugin's union
  (`minimal|low|medium|high|xhigh|max`) fails loudly through the validation gates. The
  opencode-go pack does not call it at all — it emits the pool value verbatim and is
  gated by R4 (effort ∈ the model's catalogue list).

## The effort trap (authoritative)

The OpenCode Model Router plugin's tier-level `effort` field is **ignored** for
provider families it does not recognise:

- `isOpenAIModel()` matches only `openai/`, `gpt-`, `o1`/`o3`/`o4`. For
  `routerai/...` refs the plugin logs `tier <n>: effort ignored for unknown provider
  family` and the tier runs at the provider default.
- The working path is the per-tier `reasoning: { effort: "low"|"medium"|"high" }`
  object, which is **not** family-gated — it sets `agent.options.reasoningEffort`.
  The skill always writes `reasoning`, never a bare `effort`.
- `ReasoningConfig.effort` is typed `low|medium|high` on the **top-level `effort`**
  path, and values are clamped there — but the per-tier `reasoning.effort` object is
  **forwarded verbatim** (spike-verified on opencode-model-router 2.13.2, 2026-12-12),
  so presets emit `max` where the catalogue lists it. The generator never clamps
  silently: an unrepresentable value fails loudly (R5).
- `readOnly` defaults to `true` for the fast tier.
- The plugin's shipped `tiers.json` sets `costCeiling.multiple = 4`. A routerai preset
  whose tier-to-tier price ratio exceeds 4× can be refused or limited by the plugin's
  own ceiling logic; the user must relax the shipped `costCeiling` (raise `multiple`, or
  set it to `null`) when they copy a wider pool. The shipped `deepseek-flash-pro` is
  1 : 1 : 2.64. **Subscription packs carry no `costRatio` at all** (ADR-0004): the
  plugin's tier defaults (1/5/20) apply at that same multiple 4 and block **every**
  climb by design — heavier tiers are explicit opt-in, and the skill neither sets nor
  suggests any ceiling change.

## Charts

- `charts.html` is the **only** chart artifact. `cmd_chart` writes nothing else; it
  deletes `LEGACY_CHARTS` and any remaining `chart_*.svg` in that day's directory, so a
  regenerated day matches the rule. Other days keep their old SVGs untouched. `chart`
  exits 0. Container ids inside the HTML still reuse `chart_slug()` (`[a-z0-9-]`).
- One shared **tier filter** (fast/medium/heavy checkboxes, all on by default) sits above
  the first scatter panel and drives both panels: a non-selected tier is drawn gray,
  never removed; none checked == everything coloured.
- First panel — **index vs price, matrix picks only**: `scatter_points()` emits one point
  per filled cell (vendor, tier, short model, sum, Agent Arena Index, rank, colour,
  `kind: "pick"`), sorted by `(tier_rank, vendor_rank, model)` so it is deterministic.
  x = sum RUB, linear over the maximum effective ceiling (1000 ₽ with the shipped
  config) with 100-₽ gridlines; y = index, autoscaled per panel. The Pareto frontier is
  computed over picks. The tooltip shows vendor, tier, model, sum, index, rank.
- Second panel — **"Index vs price — matrix picks + alternatives"**: the picks plus
  `alternative_points()`, which flattens each cell's `info["alts"]` (the same list the
  report prints under `## Alternatives`), attaching tier and vendor from the
  `(tier, vendor)` key and marking `kind: "alt"`. No wider-catalogue lookup, and
  over-budget models are absent because `alts` never contains them. Alternatives are
  smaller solid dots in the vendor colour, every dot is labelled `model #rank`, and the
  frontier is computed over picks only. `chart_payload()` exposes `scatter` (picks,
  shape unchanged), `scatter_alts`, and `combined` (picks then alts). With no
  alternatives the panel still renders the picks and prints
  `no alternatives recorded for this day`.
- `LEGACY_CHARTS = [chart_small.svg, chart_medium.svg, chart_large.svg,
  chart_ultra.svg]` are deleted on every chart rewrite.
- `charts.html`: vanilla JS, no CDN, no network. The data is inlined as JSON in
  `<script type="application/json" id="chart-data">`; `<` in the payload is escaped to
  `\u003c`. The HTML must never contain a `<?xml?>` declaration.
- Interactions: hover sets the tooltip (label + day + value), a click pins/unpins the
  model name, a legend click toggles the line. A model used by two tiers is drawn
  **once** and labelled `fast+medium` (labels built in `preset_series`).
- With one day there is no `<polyline>` (a single point cannot form a line); the
  styling shows on the markers and value labels, and a "not a trend" banner is drawn.
- `scripts/preview_server.py` renders the same template in memory (`live_chart_html`,
  `build_chart_html`); preview rendering writes nothing except the `Report` button
  (snapshot/report/chart artifacts) and the **Refresh Arena** button (which writes
  the shared `data/arena/arena_agentic.csv` through `arena_import.refresh()`).

## Chart colours and styles (`vendor_colors`, `vendor_styles`)

Colour encodes the **vendor brand**, never the tier or model. The map lives in
`config.json` under `vendor_colors` (display vendor name → hex) and is edited there
with no code change. The same hex drives the line stroke, marker fill, value label and
legend swatch in the SVG, and the series colour in `charts.html`. A second, non-colour
channel (`dash` + `marker`) in `vendor_styles` disambiguates close colours.

| Vendor | Hex | Dash | Marker |
| --- | --- | --- | --- |
| Anthropic | `#D97757` | `none` | `circle` |
| OpenAI | `#10A37F` | `none` | `circle` |
| DeepSeek | `#4D6BFE` | `none` | `circle` |
| Kimi | `#111111` | `none` | `circle` |
| Meta | `#0082FB` | `none` | `circle` |
| Qwen | `#615CED` | `6 3` | `square` |
| GLM | `#3859FF` | `2 2` | `triangle` |
| Google | `#4285F4` | `none` | `circle` |
| MiniMax | `#F04E23` | `none` | `circle` |
| xAI | `#000000` | `4 2` | `diamond` |

Column and legend order is `display_vendor_order`: `Anthropic, OpenAI, DeepSeek, Kimi,
Meta, Qwen, GLM, Google, MiniMax, xAI`. A vendor missing from `vendor_colors` falls
back to grey `#888888` with one stderr warning (`warning: no vendor_colors entry for
<vendor>; using #888888`); a vendor missing from `vendor_styles` falls back to
`dash=none, marker=circle` with no warning.

## The overrides file

`build_overrides_text()` produces `opencode-model-router.overrides.jsonc` **per
provider** (`providers/<id>/overrides/`), rewritten every run — a stable path,
not per-day. It is deterministic:

- Every complete, resolvable preset (over-budget included), sorted by `(total, name)`
  (cheapest first). A breaching tier carries an extra comment
  `// over <tier> ceiling (<cap> ₽): actual <sum> ₽`.
- Each preset is preceded by a `// <total> ₽ per 1M tokens (<a> fast + <b> medium +
  <c> heavy)` comment.
- Each tier entry is `"model": "<provider>/<requested id>"`, plus
  `"reasoning": { "effort": … }` when an effort is set, plus `"costRatio"` (1 for the
  cheapest tier, the tier's price ÷ the cheapest tier's price otherwise, rounded to 2
  dp) — **routerai only**: subscription packs (opencode-go) emit model + reasoning
  per tier and **no `costRatio`** (ADR-0004). The header carries the provenance line,
  byte-identical to the report's (R13).
- `"activePreset"` is the cheapest preset (or `""` when none).
- A commented block lists the `~…-latest` model ids to register in `opencode.jsonc`
  (`"<id>": {}` per line) and the effort-trap caveat.
- The report embeds byte-identical text in a ```jsonc block under `## Overrides file`.

The overrides file is **always written** whenever presets exist and resolve. A preset
that violates its per-tier cap is not withheld: it is listed with a per-tier warning
comment (`// over heavy ceiling (1000.00 ₽): actual 1180.00 ₽`), stays selectable as
`activePreset`, and `report` still returns **0** / **1** (no price-change) — never **3**.

### `apply <preset>`: the live copy

`report` only ever writes the pack-local file. To make a preset live you run
`python skills/provider-monitor/scripts/provider_monitor.py --provider <id> apply <preset>`
— **merge-only** — which:

- Regenerates the **live** copy at `<opencode-dir>/opencode-model-router.overrides.jsonc`
  (default `opencode-dir` = `~/.config/opencode`) with `activePreset` set to the named
  preset. All complete, resolvable presets remain listed cheapest first (over-budget
  ones included, with per-tier comments); the header
  line becomes `// Written by \`apply <name>\` to ~/.config/opencode/…` instead of the
  `report` "Copy over …" line. The skill-root file is never touched.
- Patches `<opencode-dir>/opencode.jsonc` in place, preserving comments and newlines:
  `model` and `agent.general.model` ← `routerai/<medium requested ref>`,
  `agent.explore.model` ← `routerai/<fast requested ref>` (the `requested` value from
  `pools.yml`, not the resolved id).
- Registers any missing `provider.routerai.models["<requested ref>"] = {}` keys.
- Backs each changed file up to `<file>.bak` (overwritten each run) and writes with the
  file's detected newline style and UTF-8 encoding.
- Verifies the result by stripping comments/trailing commas and `json.loads`, then
  restoring the `.bak` and returning **4** on mismatch.
- `--dry-run` prints the unified diff of both files and writes nothing (exit 0).
- Exit codes: **0** ok, **2** unknown preset / no snapshots, **3** unresolved preset
  (a tier whose model ref does not resolve; offending tiers printed), **4** write or
  verification failure. An over-ceiling preset exits **0** with warnings.

`apply` and `report` share `build_overrides_text()`; with `active=None` (the `report`
path) its output is byte-identical to previous releases.

## Determinism contract

Output depends only on stored data, never on wall-clock or randomness:

- All iteration is over sorted keys and fixed tier/vendor orders.
- Money is fixed to 2 dp (`Decimal` `ROUND_HALF_UP`, applied once to the raw per-token
  price).
- No wall-clock or random id appears in `report.md`, `charts.html`, or the overrides
  text. The only timestamp in any artefact is the raw archive
  filename (`data/raw/<ts>.json`).
- SVG x positions derive from the sorted snapshot `day` list.
- Re-running `snapshot` the same day overwrites (DELETE-then-INSERT keyed by day), so
  no duplicate rows accumulate. A byte-identical same-day payload does not create a
  second archive (`archive: unchanged since <ts>, not re-written`); an intraday price
  change writes a new archive, since that change is real history.
- Rerunning `report` and `chart` against an unchanged DB produces **byte-identical**
  `report.md`, `charts.html`, and the overrides file.

## Extending the vendor list

Edit `config.json`; no code change:

- `display_names` — author prefix → display name (also matches `tiers.yml`/`pools.yml`
  keys, which are display names).
- `display_vendor_order` — column order in the tables and legend.
- `tier_order` — tier row order and the set of valid tier keys.
- `provider_tiers` / `tier_keywords` — **moved to the shared `data/model_tiers.json`**;
  both packs classify through it. Tuning it is a human decision at pack review, and it
  affects every pack at once.
- `exclude_families`, `exclude_id_tokens` — models that may never fill a cell.
- `matrix_cap_rub`, `pool_ceiling_rub` — the uniform default tier ceiling (500 ₽ each);
  `tier_ceiling_rub` — per-tier overrides layered on top (`{"heavy": 1000}` shipped),
  resolved through one map so the matrix cap and preset ceiling cannot drift apart.
  Effective caps: fast 500, medium 500, heavy 1000 ₽.
- `stale_after_days` — **28**; when the `arena_agentic.csv` `snapshot_date` is older than
  this, `report` prints a staleness warning banner and the preview header marks the
  Arena status stale. `alt_margin` (10 index points) sets the margin for the
  `Over cap:` flag.
- `vendor_colors`, `vendor_styles` — chart styling.
- `monitored_dims` — `["input","output","sum"]`; drives `import`/reprices only, not a
  rendered per-dimension matrix. `dim_sources` maps a dim to its `pricing` key
  (including `cache_read` → `input_cache_read`, `cache_write` → `input_cache_write`).

The Arena snapshot itself is data, not config: the shared
`data/arena/arena_agentic.csv` (the Agent Arena Index — the sole ranking source) and
each pack's `providers/<id>/data/arena_aliases.csv` (renames). Edit those files to
change eligibility.

## Currency (verified, not inferred)

Prices are **RUB (₽) per 1M tokens** straight from the RouterAI API; no FX conversion
is ever applied. The report states the source quotes and ends the "Source of truth"
list with a cross-check derived at report time from the current payload (never
hard-coded): `<model id> pricing.prompt <raw> × 1e6 = <value> ₽`, using the first
monitored id (sorted) whose `pricing.prompt > 0`. `config.json` carries the doc quotes
under `currency_note`. Do not add a network call just to re-check this.
