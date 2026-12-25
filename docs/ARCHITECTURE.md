# Architecture — provider-monitor

One stdlib-only engine (`scripts/provider_monitor.py`) produces a
self-contained **pack** per provider. Providers are **directory-discovered**:
`providers/<id>/manifest.json` registers a pack — no engine change is needed
to add one. `report`/`chart` and preview rendering are offline and
deterministic; the only network paths are provider `snapshot`, the preview's
live price fetch, and Arena refresh through the system browser.

## Pipeline

```mermaid
flowchart LR
    M["providers/&lt;id&gt;/manifest.json<br/>(source_url, user_agent, plan, profile,<br/>vendor_map, vendor_styles) --> S
    S["snapshot --provider &lt;id&gt;<br/>(UA + Accept headers; 403 without UA on opencode-go)"]
    S --> R["data/raw/&lt;ts&gt;.json<br/>(untouched payload)"]
    S --> DB[("prices.db (routerai)<br/>go.db (opencode-go)")]

    BOARD["arena.ai/leaderboard/agent"] --> SYS["system browser (Edge/Chrome/Brave)<br/>non-headless, temp profile,<br/>CDP on loopback port"]
    SYS --> AI["arena_import.py refresh<br/>(parse, guard, atomic write)"]
    ART["saved page (.html) / payload (.json)<br/>(offline artifact)"] --> AI
    AI --> A["data/arena/arena_agentic.csv<br/>(shared Agent Arena Index)"]
    PV["preview_server.py<br/>(loopback only; POST /refresh provider,<br/>POST /arena/refresh, Report)"] --> AI
    A --> AL["providers/&lt;id&gt;/data/arena_aliases.csv"]
    T["data/model_tiers.json<br/>(shared tier rules)"] --> F
    AL --> F["fill_matrix<br/>(one pass, rendered thrice)"]
    DB --> F

    F --> REP["report --provider &lt;id&gt;<br/>(offline, deterministic)"]
    REP --> MD["providers/&lt;id&gt;/reports/&lt;day&gt;/report.md"]
    REP --> CH["providers/&lt;id&gt;/reports/&lt;day&gt;/charts.html<br/>(self-contained, no CDN)"]
    REP --> OV["providers/&lt;id&gt;/overrides/<br/>opencode-model-router.overrides.jsonc"]
    REP --> IX["reports/index.html<br/>(latest pack per provider, links only)"]

    DB --> PV
    OV --> AP["apply --provider &lt;id&gt; &lt;preset&gt;<br/>(MERGE-ONLY)"] --> LIVE["~/.config/opencode/<br/>(.bak kept; foreign blocks survive)"]
```

## Adapters

- **Snapshot/report dispatch per provider** — the `--provider` flag selects
  the pack; `DEFAULT_PROVIDER = routerai`. A fetch failure is a loud hard
  error with **no partial DB write**.
- **Shared layer, pack joins** — tier rules (`model_tiers.json`) are merged
  over each pack's `config.json`; arena index values are joined through
  per-pack `arena_aliases.csv`, with the shared CSV's `catalogue_id` column
  routerai-owned (row fallback scoped by `owns_arena_catalogue_ids`).
- **Arena refresh is a thin preview adapter** — `arena_import.py` owns fetch
  (system browser + CDP + stdlib WebSocket), parse, date guard and atomic
  write of the shared Arena CSV; `preview_server.py` only calls
  `arena_import.refresh()` under the pipeline lock and redirects with a fixed
  status token. Offline artifact import (`import_artifact`) remains available.
- **One validation framework, per-provider rule sets** — R1–R15 assertions
  run at report and apply time, fail-loud, exit 2 (nothing written).
- **One fill, three renders** — the matrix is computed once per report and
  rendered in the Capacity/Sum table, both scatter panels, and the
  Selection audit.

## Invariants

- **Determinism (ADR-0001)** — regeneration is byte-identical: no wall-clock
  in generated text, sorted iteration, `Decimal` 2-dp rounding; the only
  timestamp anywhere is the raw-archive filename.
- **Arena refresh is explicit and separate (ADR-0006)** — only
  `arena_import.py` (CLI or preview **Refresh Arena**) fetches the board, in a
  visible system browser window ~10–20 s; `report`/`chart` read the stored CSV
  offline and stay byte-deterministic.
- **Packs never cross-compare** — no chart or report mixes providers; the
  index links only.
- **Merge-only apply** — `apply` installs only its provider's presets;
  foreign blocks and `activePreset` survive unless `--set-active` /
  `--migrate-manual` say otherwise.
- **No costRatio for subscription packs (ADR-0004)** — the plugin's tier
  defaults (1/5/20 at multiple 4) block every climb; heavier tiers are
  explicit opt-in; no config is set or suggested anywhere.
- **R13 provenance byte-identity** — the provenance line is byte-identical
  between the report header and the generated preset header, changed only
  in the same commit.
- **Matrix eligibility = preset candidacy** (subscription packs) —
  `monthly_usage[plan] > 0`, not `limited_regions`, not `training`; free and
  region-blocked models never win cells.
