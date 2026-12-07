# Changelog

This project uses [Semantic Versioning](https://semver.org/). The current version is also in [VERSION](VERSION).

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
