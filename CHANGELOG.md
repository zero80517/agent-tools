# Changelog

This project uses [Semantic Versioning](https://semver.org/). The current version is also in [VERSION](VERSION).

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
