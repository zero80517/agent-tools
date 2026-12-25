# Changelog

This project uses [Semantic Versioning](https://semver.org/). The current version is also in [VERSION](VERSION).

## Unreleased

### Fixed

- **Arena index basis corrected (2026-12-25)**: the live RSC payload carries a per-contender `indexScore` equal to `1000 + 1000 * avgScore` on every one of the 82 rows of the 2026-12-23 board (e.g. DeepSeek-V4.1-Flash-20261214 (Max) 1153.6, Claude Fable 5.2 1447.6). `arena_import.py` now reads `indexScore` as the primary source — top-level per row or ranking entry, bounded to that row so nested signal scores and the following row cannot bleed — and falls back to `1000 + 1000 * avgScore` only when it is absent. The old base 1100 left every stored index +100 too high; historical reports keep their pre-fix numbers
- **Same-date Arena refresh content-compares**: `arena_import.refresh()` now renders the candidate CSV and compares bytes exactly as offline `import_artifact()` does; identical content is `unchanged` with no write, changed content is rewritten atomically and reports `imported` (so a corrected same-date board imports without `--force`). `--force` and the `OLDER_BOARD` guard are unchanged
- **Arena aliases**: `providers/opencode-go/data/arena_aliases.csv` maps `DeepSeek-V4.1-Flash-20261214 (Max)` to `opencode-go/deepseek-v4.1-flash` alongside the existing 20261017 row (lowest rank wins); `providers/routerai/data/arena_aliases.csv` replaces its dead 20260910 alias with the 20261214 contender
- **Docs**: `SKILL.md`, `GLOSSARY.md`, ADR-0002 and ADR-0006 (amendments), `tool-contract.md` and `tiers.md` state the corrected `indexScore` / base-1000 formula and range; shared `data/arena/arena_agentic.csv` and both packs' reports were regenerated

### Added

- **Arena refresh via the system browser (ADR-0006)**: `arena_import.py refresh [--out PATH] [--force]` fetches the live `https://arena.ai/leaderboard/agent` board through an installed Edge/Chrome/Brave (non-headless, fresh temporary profile, visible window ~10–20 s) driven over CDP on a loopback debugging port, using a minimal stdlib RFC 6455 WebSocket client. Parses, guards (an older board is refused with `OLDER_BOARD` unless `--force`; an equal board date is content-compared and rewrites only when the rendered CSV changed) and atomically writes the shared `data/arena/arena_agentic.csv` (temp file + `os.replace`, no `.bak`). `ArenaImportError` codes: `BROWSER_NOT_FOUND`, `LAUNCH_FAILED`, `BROWSER_TIMEOUT`, `CLOUDFLARE_BLOCKED`, `FETCH_TOO_LARGE`, `PARSE_FAILED`, `OLDER_BOARD`, `WRITE_FAILED`; CLI exit codes 0/1/2. Only the board page is fetched — `/api/` and `/nextjs-api/` are never touched. Offline artifact import (`page.html` or `payload.json --json`) remains unchanged, and undated artifacts still import with a warning
- **Preview Arena status and Refresh Arena button**: `preview_server.py` header shows the Arena snapshot date, contender count, age and stale flag; `POST /arena/refresh` calls `arena_import.refresh()` under the shared pipeline lock, returns **303** to `/?arena=imported|unchanged|failed-<CODE>` and **409** under `--no-fetch` or a busy lock. The preview remains a thin adapter — no `/arena` page, upload, CDP or parsing logic
- **`arena_import.py` tests**: `test_arena_import.py`, `test_arena_fetch.py` and `test_preview_arena.py` bring the suite to 236 tests (1 skipped)

### Changed

- **`arena_import.py` owns the full Arena workflow**: `refresh()` (live fetch) and `import_artifact()` (offline) share parse, guard and atomic write; `report`/`chart` remain network-free and byte-deterministic
- **Docs**: new ADR-0006, ADR-0002 status marked superseded in part, and updated tool contract, SKILL.md, GLOSSARY, ARCHITECTURE and CHANGELOG

## 1.1.0 - 2026-12-15

### Added

- **`docx` skill** (third-party, [anthropics/skills](https://github.com/anthropics/skills)): stored byte-verbatim at `e4bb5d9` via `scripts/fetch.py --apply` — create, read, edit and manipulate `.docx`/`.dotx` (tracked changes, comments, find-and-replace, conversion). The stored copy is never edited; updates come from the fetch script only
- **Required tools**: `sources.json` skill entries gain an optional `requires` field (`docx`: `pandoc`), and the step-2 copy loops in [INSTALL.md](INSTALL.md) skip a skill whose required tools are missing — no pandoc, no docx installation, the other skills unaffected. The field is declaration-only: `fetch.py` preserves but never reads it, and the INSTALL.md text is the sole enforcement; the list is an intentionally non-exhaustive subset of the skill's dependencies (LibreOffice `soffice`, `pdftoppm`, npm `docx` are known and deliberately not enforced yet — ADR-0005)
- **`Required tool` glossary term**: an external package or CLI a skill needs before it can be installed, distinct from **Required skill** (text vs. package), cross-referenced both ways in [GLOSSARY.md](GLOSSARY.md)

## 1.0.0 - 2026-12-12

### Breaking

- **`routerai-monitor` is now `provider-monitor`**: one engine over any configured provider, with per-provider packs under `providers/<id>/` — a new folder with a `manifest.json` adds provider #3 with zero engine changes. Old skill triggers are stale (re-fetch the skill or update references), and the CLI is now `python skills/provider-monitor/scripts/provider_monitor.py [--provider ID] <command>` (default `routerai`). Both packs produce a self-contained report + charts + presets + overrides, generated on demand, never compared across providers
- **Preset renames**: routerai presets gain the `routerai-` prefix (e.g. `routerai-deepseek-flash-pro`) and `activePreset` references are updated; a live overrides file carrying old names must be regenerated and re-applied
- **Docs relocation**: all provider-monitor documentation lives at the repo root — `docs/adr/` (ADR-0003 per-provider packs, ADR-0004 subscription cost semantics), `docs/references/` (tool-contract, tiers, report-format, charts-format, matrix-picks), `docs/ARCHITECTURE.md`, and the root `GLOSSARY.md` (merged and extended: Capacity corrected to requests-per-month, new terms Burn / Arena aliases / Vendor slug / Matrix cell)
- **`opencode-go` presets carry no `costRatio`** (ADR-0004): the plugin's tier defaults (1/5/20) at the default `costCeiling.multiple` (4) block every climb — heavier tiers are explicit opt-in by mention, and no config is set or suggested anywhere

### Added

- **`opencode-go` provider pack** (subscription, USD allowances): snapshot → `go.db` (a User-Agent is required — plain fetch is 403), a vendor×tier matrix with **no ceilings** (eligibility = preset candidacy: paid allowance, not region-blocked, not training), the `opencode-go-ds-glm-minimax` preset (deepseek-v4.1-flash / glm-5.3 / minimax-m4, effort `max`), and honest capacity/burn reporting on the standard request profile (10k in / 1k out, no cache) — report and charts mirror the routerai grammar with the price axis replaced by **standard requests per month, log, reversed** (right/up = heavier burn)
- **Shared infrastructure**: `data/model_tiers.json` (the manually-written tier rules, both packs), `data/arena/arena_agentic.csv` (the leaderboard-global Agent Arena Index) joined per pack through `arena_aliases.csv`, and `arena_import.py` at the skill layer; the shared CSV's `catalogue_id` fallback is pack-scoped (routerai only — every other pack gets Unranked, never a foreign id)
- **`apply` is merge-only**, with `--set-active` and an opencode-go `--migrate-manual` (retires the pre-pack manual block, switches `activePreset`, keeps a `.bak`); `preview_server.py` takes a provider; `reports/index.html` lists the latest pack per provider
- **Format contracts**: `docs/references/report-format.md`, `charts-format.md` and `matrix-picks.md` pin the report/charts grammar and the matrix pick rule; `docs/TECH-DEBT.md` records the deferred test pins (user ruling: tech debt, not TDD)

### Fixed

- **Effort honesty**: the silent `xhigh|max → high` clamp is gone — the Phase-1 spike proved opencode-model-router 2.13.2 forwards `reasoning.effort` verbatim for non-Claude models, presets emit `max` where the catalogue lists it, and a value outside the plugin's union fails loudly instead of being downgraded
- The routerai pack regenerates **byte-identically** after the shared extraction (one whitelisted `## Cell format` sentence names `data/model_tiers.json`), re-proven after every engine change

## 0.4.0 - 2026-12-09

### Added

- **`routerai-monitor` `activeMode`**: the generated overrides file now carries `"activeMode"` from `config.json` `active_mode` (shipped `quality`), after `activePreset`. Values outside the plugin's shipped `normal|budget|quality|deep` print a warning but are still emitted, so user-defined modes keep working. `report` and `apply` both write it, so a mode set here no longer has to be hand-added and silently lost on the next regeneration
- **`routerai-monitor` preset notes**: `pools.yml` presets accept a `notes:` string, surfaced as a fourth **Notes** column at the end of the report's `## Preset pools` table and in `pools` output. Seeded with dated observations on three presets (2026-12-08)
- **`routerai-monitor` apply warning**: `apply` warns instead of silently discarding a hand-added `enforcement` block when it regenerates the live overrides file

### Changed

- **`routerai-monitor` `load_pools`**: only keys in `tier_order` are read as tiers, so a preset-level key such as `notes:` no longer becomes a phantom tier; preset-level metadata is preserved instead of dropped
- **`routerai-monitor` GLOSSARY**: adds **Preset**, **Mode** and **Escalation cost ceiling**

## 0.3.4 - 2026-12-07

### Changed

- **`routerai-monitor` charts are HTML-only**: `chart` no longer writes static `chart_<preset>.svg` twins. `charts.html` is the sole chart artifact — it already drew every preset client-side, so the SVGs were a second renderer nothing consumed. A rewritten day now drops its stale `chart_*.svg` files (and the legacy `chart_small/medium/large/ultra.svg`); other days keep theirs untouched, and `render_chart_svg` is gone
- **`routerai-monitor` tier filter**: fast/medium/heavy checkboxes (all on by default) above both scatter charts gray out non-selected tiers instead of removing them; shape and size still encode board and pick-vs-alternative, and zero-checked means everything coloured
- **`routerai-monitor` combined chart**: a second panel, **"Elo vs price — matrix picks + alternatives"**, follows the matrix scatter and plots the picks plus the same-tier under-cap models from the report's `## Alternatives` (`fill_matrix` `alts`), never the wider catalogue. Alternatives are smaller solid vendor-coloured dots labelled `model #rank`; the dashed Pareto frontier is still computed over picks only, the Elo window autoscales per panel, and a day with no alternatives renders the picks with a one-line note
- **`routerai-monitor` charts section in `report.md`** now points at `charts.html` alone and describes the tier filter and the combined panel, instead of linking `chart_<preset>.svg` files that are no longer written
- **`routerai-monitor` docs**: `SKILL.md`, `references/tool-contract.md` and `references/tiers.md` describe the single-artifact charts, the tier filter and the combined panel

### Added

- **`routerai-monitor` ADR** `docs/adr/0001-charts-html-only-and-picks-plus-alternatives.md` records the HTML-only chart decision and the picks-plus-alternatives scope with a picks-only frontier
- **`routerai-monitor` GLOSSARY.md** distinguishes a matrix pick, a candidate, an alternative and an over-budget model

## 0.3.3 - 2026-12-07

### Changed

- **`routerai-monitor` price ceilings are per tier**: `config.json` gains `tier_ceiling_rub`, so `matrix_cap_rub` and `pool_ceiling_rub` stay a uniform 500 ₽ default while heavy is raised to 1000 ₽. One resolver feeds both the matrix cap and the preset ceiling, so they cannot drift apart. Heavy models between 500 and 1000 ₽ — DeepSeek V4 Pro, Qwen4 Max, Kimi K3.1 Pro, Gemini 4 Hydrogen — now appear in the matrix instead of being invisible
- **`routerai-monitor` cost is advisory**: `apply` no longer refuses an over-ceiling preset and `report` no longer refuses to write the overrides file, so `report` no longer exits 3. Over-budget presets stay listed cheapest-first, stay selectable as `activePreset`, and carry a per-tier `// over <tier> ceiling (<cap> ₽): actual <sum> ₽` comment
- **`routerai-monitor` chart axis**: derives from the largest effective ceiling (1000 ₽) with 100-₽ gridlines, instead of a hardcoded 0–500 with 50-₽ gridlines

### Fixed

- **`routerai-monitor` refusals**: only an unresolved preset (unknown name, no snapshots, or a tier whose model ref does not resolve) blocks now. Every price-based refusal is gone, and the caps remain hard filters with no over-cap fallback

## 0.3.2 - 2026-12-07

### Added

- **`vscode-mcp` skill**: DIY skill that drives the VS Code MCP Bridge — LSP diagnostics, symbols, references, renaming, opening files and running commands

## 0.3.1 - 2026-12-06

### Added

- **`routerai-monitor` apply**: `apply <preset>` makes a preset live by rewriting the overrides file and patching `opencode.jsonc`, with `--dry-run` and `--opencode-dir`; ships with `scripts/test_apply.py`
- **`glm-deepseek` preset**: fourth Model Router preset in `pools.yml`

### Changed

- **`.opencode/INSTALL.md`**: preset setup now runs `apply` instead of hand-editing the overrides file and config, and lists presets from the skill instead of naming them inline
- **routerai-monitor**: synced the skill with the local copy — `references/tool-contract.md`, `pools.yml` and generated `data/`/`reports/`

### Fixed

- **routerai-monitor SKILL.md**: the preset section claimed `deepseek-flash-pro` was the only shipped preset

## 0.3.0 - 2026-12-06

### Added

- **routerai-monitor skill**: DIY skill for RouterAI price monitoring and OpenCode Model Router preset generation
- **Optional Model Router setup**: `.opencode/INSTALL.md` documents the `opencode-model-router` plugin as an alternative to this project's agents, with a warning about the mid-tier model
- **`general` agent**: documented next to `worker` and `explore`, and set to the same model as `worker`
- **Comparison images**: token usage, cost and request generation charts in `attachments/`
- **`.gitignore`**: ignores `__pycache__`

### Changed

- **README.md**: plugin tiers marked optional, `general` row added, plugin note replaced by one line under the Agents table
- **.opencode/INSTALL.md**: two exclusive setups, replacing the duplicated plugin, migration and verification sections
- **sources.json**: restored the `git-commit` commit hash

### Removed

- Standalone plugin, migration, configuration-example and agent-instruction sections from `.opencode/INSTALL.md`

## 0.2.0 - 2026-11-26

### Added

- OpenCode installation asks which models `worker` and the built-in `explore` agent use, and saves them in the OpenCode config.

### Changed

- Renamed the `flash-worker` agent to `worker`. If the old file is still installed, the install steps ask before deleting it.
- `worker` no longer sets a model.
- `worker` reports changed files, commands, evidence and blockers, and says tests passed only if it ran them.
- `orchestrator` is in English and replies in the user's language. Its references to specific tools and standards are now generic.
- `orchestrator` requires a delegation list only when a request needs delegation or it delegated something.
- `orchestrator` says when to use `general`, and runs tasks that edit the same files one at a time.

### Fixed

- `orchestrator` now has permission rules that block reading files outside skill folders.

## 0.1.0 - 2026-11-26

### Added

- The `git-commit` skill, from `github/awesome-copilot`.
- The `grill-me` and `grill-with-docs` skills, from `mattpocock/skills`, with the skills they require.
- The `orchestrator` and `flash-worker` agents for OpenCode.
- Install instructions for Claude Code and OpenCode, including superpowers.
- `sources.json` and `scripts/fetch.py` to update stored third-party skills.
- README, glossary and third-party notices.
