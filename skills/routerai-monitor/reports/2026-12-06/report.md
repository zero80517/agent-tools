# RouterAI model prices — 2026-12-06

- Day (latest snapshot): **2026-12-06**
- Source: https://routerai.ru/api/v1/models
- Rates: RUB per 1M tokens (currency per RouterAI docs, no FX conversion)
- Cost ceiling (preset pools): 500.00 ₽ per 1M tokens, sum of prompt + completion
- Matrix ceiling: 500.00 ₽ per 1M tokens
- Source of truth:
  - routerai.ru/llms-full.txt ~7655: list_models gives ₽ per 1M tokens; get_model / list_model_endpoints give ₽ per pricing_units unit
  - routerai.ru/llms-full.txt ~841: pricing = ₽ for this provider
  - cross-check: aion-labs/aion-2.0 pricing.prompt 8.6713328e-05 × 1e6 = 86.71 ₽, matching the ₽/1M figure published for that model
- Snapshot days on record: 3
- Catalogue: 620 entries fetched, 314 chat models stored, 306 non-chat kept in `data/raw/` only

## Cell format

A cell is filled by the **newest Arena-ranked model of the right class at or below 500.00 ₽** (prompt + completion). Class is declared per provider in `config.json` (`provider_tiers`); a model is eligible only when it has an Arena row, and legacy/excluded families never fill a cell.

- `<model>` is the catalogue name with the vendor prefix stripped (e.g. `Claude Haiku 5.5`).
- `<sum>` is that model's sum price, 2 decimals, `₽` per 1M tokens.
- `Elo`/`#rank` come from the Arena board; `text` is the default board and `webdev` is a different scale, used only when the model has no text row.
- An empty cell renders as `—`: no Arena-ranked model of that class for that vendor fits under 500.00 ₽.

## Preset pools — RUB per 1M tokens

| Preset | Models (fast → medium → heavy) | Price |
|---|---|---|
| deepseek-flash-pro | fast: DeepSeek V4.1 Flash 1017 @low → medium: DeepSeek V4.1 Flash 1017 @medium → heavy: DeepSeek V4 Pro 0813 @high | 154.90 |
| glm-haiku-deepseek | fast: GLM 5.3 Flash @low → medium: Claude Haiku 5.5 @medium → heavy: DeepSeek V4 Pro 0813 @high | 170.94 |
| glm-flash-deepseek-pro | fast: GLM 5.3 Flash @low → medium: DeepSeek V3.2 @medium → heavy: DeepSeek V4 Pro 0813 @high | 175.28 |
| glm-deepseek | fast: GLM 5.3 Flash @low → medium: GLM 5.3 @high → heavy: DeepSeek V4 Pro 0813 @high | 256.55 |

> Price is the sum of the three tiers' sum prices. Every tier must stay at or below 500.00 ₽; a preset that breaks the ceiling is refused by `report` (the overrides file is not written) but still listed here.

## Sum (prompt + completion) — RUB per 1M tokens

| Tier | Anthropic | OpenAI | DeepSeek | Kimi | Meta | Qwen | GLM | Google | MiniMax | xAI |
|---|---|---|---|---|---|---|---|---|---|---|
| fast | Claude Haiku 5.5 (65.03, #166) | GPT-6 Luna (65.03, #176) | DeepSeek V4.1 Flash (38.01, #42) | — | Muse Ember (65.03, #48) | Qwen3.8 Flash (67.20, #33) | GLM 5.3 Flash (17.77, #32) | Gemini 3.8 Flash (487.76, #11) | MiniMax M3.1 Flash (73.16, #49) | — |
| medium | — | — | 💩 DeepSeek V3.2 (69.37, #110) | Kimi K2.7 Code (390.21, #87) | Muse Glimmer 30B (162.59, #177) | Qwen4 35B A3B (31.43, #56) | GLM 5.3 (150.64, #30) | — | MiniMax M3 (128.99, #104) | Grok 4.3 (447.12, #168) |
| heavy | — | — | DeepSeek V4 Pro 0813 (88.14, #53) | — | — | — | — | — | — | — |

> Each cell is `model (sum, #rank)`. Sum is rounded once from the raw per-token prices. Full picks, Elo and priced alternatives are under `## Alternatives`.

## Alternatives

### Anthropic

- **fast** — Claude Haiku 5.5 — 65.03 ₽ — text board — Elo 1397.8 — #166

- **medium** — Empty — cheapest over budget: Claude Sonnet 5 1300.70 ₽

- **heavy** — Empty — cheapest over budget: Claude Opus 5.5 2601.40 ₽


### OpenAI

- **fast** — GPT-6 Luna — 65.03 ₽ — text board — Elo 1390.6 — #176
  - GPT-5.6 Luna — 151.75 ₽ — Elo 1430.9 — #96 (text)
  - GPT-5.4 Nano — 165.03 ₽ — Elo 1371.9 — #192 (text)
  - GPT-5 Mini — 243.88 ₽ — Elo 1373.6 — #190 (text)
  - GPT-5 Nano — 48.78 ₽ — Elo 1320.0 — #243 (text)
  - ⚠ Alt: GPT-5.6 Luna 151.75 ₽, Elo 1430.9 (#96)

- **medium** — Empty — cheapest over budget: GPT-6.1 Terra 650.35 ₽

- **heavy** — Empty — cheapest over budget: GPT-6 Sol 1300.70 ₽


### DeepSeek

- **fast** — DeepSeek V4.1 Flash — 38.01 ₽ — text board — Elo 1462.8 — #42
  - DeepSeek V4 Flash 0423 — 12.68 ₽ — Elo 1431.8 — #95 (text)

- **medium** — 💩 DeepSeek V3.2 — 69.37 ₽ — text board — Elo 1424.5 — #110

- **heavy** — DeepSeek V4 Pro 0813 — 88.14 ₽ — text board — Elo 1451.3 — #53


### Kimi

- **fast** — Empty — no ranked model under 500

- **medium** — Kimi K2.7 Code — 390.21 ₽ — webdev board — Elo 1474.8 — #87
  - Kimi K2.6 — 237.38 ₽ — Elo 1455.5 — #49 (text)

- **heavy** — Empty — cheapest over budget: Kimi K3.1 Pro 871.47 ₽


### Meta

- **fast** — Muse Ember — 65.03 ₽ — webdev board — Elo 1584.5 — #48

- **medium** — Muse Glimmer 30B — 162.59 ₽ — text board — Elo 1389.1 — #177

- **heavy** — Empty — cheapest over budget: Muse Wonder 2601.40 ₽


### Qwen

- **fast** — Qwen3.8 Flash — 67.20 ₽ — webdev board — Elo 1625.2 — #33

- **medium** — Qwen4 35B A3B — 31.43 ₽ — webdev board — Elo 1563.2 — #56
  - Qwen3.8 27B — 83.83 ₽ — Elo 1437.7 — #85 (text)
  - Qwen3.5 397B A17B — 295.91 ₽ — Elo 1437.6 — #86 (text)

- **heavy** — Empty — cheapest over budget: Qwen4 Max 617.83 ₽


### GLM

- **fast** — GLM 5.3 Flash — 17.77 ₽ — text board — Elo 1471.7 — #32

- **medium** — GLM 5.3 — 150.64 ₽ — text board — Elo 1474.6 — #30
  - GLM 5.1 — 403.61 ₽ — Elo 1462.3 — #43 (text)

- **heavy** — Empty — no ranked model under 500


### Google

- **fast** — Gemini 3.8 Flash — 487.76 ₽ — text board — Elo 1500.9 — #11
  - Gemini 3.7 Flash — 487.76 ₽ — Elo 1489.1 — #17 (text)
  - Gemini 3.6 Flash — 487.76 ₽ — Elo 1479.3 — #24 (text)

- **medium** — Empty — no ranked model under 500

- **heavy** — Empty — cheapest over budget: Gemini 4 Hydrogen 975.52 ₽


### MiniMax

- **fast** — MiniMax M3.1 Flash — 73.16 ₽ — webdev board — Elo 1584.4 — #49

- **medium** — MiniMax M3 — 128.99 ₽ — text board — Elo 1426.2 — #104

- **heavy** — Empty — no ranked model under 500


### xAI

- **fast** — Empty — no ranked model under 500

- **medium** — Grok 4.3 — 447.12 ₽ — text board — Elo 1396.8 — #168

- **heavy** — Empty — no ranked model under 500


## Unranked (excluded)

Models under 500.00 ₽ with no Arena row — never eligible for a cell:

- deepseek/deepseek-chat — 131.15 ₽ — DeepSeek V3 — tier medium
- deepseek/deepseek-chat-v3-0324 — 135.49 ₽ — DeepSeek V3 0324 — tier medium
- deepseek/deepseek-chat-v3.1 — 130.07 ₽ — DeepSeek V3.1 — tier medium
- deepseek/deepseek-r1-0528 — 287.24 ₽ — R1 0528 — tier heavy
- deepseek/deepseek-v3.1-terminus — 137.66 ₽ — DeepSeek V3.1 Terminus — tier medium
- deepseek/deepseek-v3.1-terminus:exacto — 137.66 ₽ — DeepSeek V3.1 Terminus (exacto) — tier medium
- deepseek/deepseek-v3.2-exp — 73.71 ₽ — DeepSeek V3.2 Exp — tier medium
- deepseek/deepseek-v4-flash-0731 — 28.62 ₽ — DeepSeek V4 Flash 0731 — tier fast
- deepseek/deepseek-v4-flash-vision-exp — 93.48 ₽ — DeepSeek V4 Flash Vision Exp — tier fast
- deepseek/deepseek-v4-pro — 113.87 ₽ — DeepSeek V4 Pro 0423 — tier heavy
- deepseek/deepseek-v4.1-flash-1017 — 33.38 ₽ — DeepSeek V4.1 Flash 1017 — tier fast
- z-ai/glm-4.5 — 303.50 ₽ — GLM 4.5 — tier medium
- z-ai/glm-4.5-air — 108.39 ₽ — GLM 4.5 Air — tier medium
- z-ai/glm-4.5v — 260.14 ₽ — GLM 4.5V — tier medium
- z-ai/glm-4.6 — 236.29 ₽ — GLM 4.6 — tier medium
- z-ai/glm-4.6:exacto — 236.29 ₽ — GLM 4.6 (exacto) — tier medium
- z-ai/glm-4.6v — 130.07 ₽ — GLM 4.6V — tier medium
- z-ai/glm-4.7 — 233.04 ₽ — GLM 4.7 — tier medium
- z-ai/glm-4.7-flash — 49.91 ₽ — GLM 4.7 Flash — tier fast
- z-ai/glm-5 — 273.15 ₽ — GLM 5 — tier medium
- z-ai/glm-5.2 — 84.87 ₽ — GLM 5.2 — tier medium
- z-ai/glm-5.3-flashx — 193.15 ₽ — GLM 5.3 FlashX — tier fast
- z-ai/glm-5.3-flashx-legal — 175.59 ₽ — GLM 5.3 FlashX Legal — tier fast
- google/gemini-2.5-flash-lite — 54.20 ₽ — Gemini 2.5 Flash Lite — tier fast
- google/gemini-3-flash-preview — 379.37 ₽ — Gemini 3 Flash Preview — tier fast
- google/gemini-3.1-flash-lite — 189.69 ₽ — Gemini 3.1 Flash Lite — tier fast
- google/gemini-3.5-flash-lite — 303.50 ₽ — Gemini 3.5 Flash Lite — tier fast
- google/gemma-2-27b-it — 140.91 ₽ — Gemma 2 27B — tier medium
- google/gemma-3-12b-it — 21.68 ₽ — Gemma 3 12B — tier medium
- google/gemma-3-27b-it — 26.01 ₽ — Gemma 3 27B — tier medium
- google/gemma-3-4b-it — 9.76 ₽ — Gemma 3 4B — tier medium
- google/gemma-4-26b-a4b-it — 23.48 ₽ — Gemma 4 26B A4B — tier medium
- google/gemma-4-31b-it — 31.87 ₽ — Gemma 4 31B — tier medium
- moonshotai/kimi-k2.5 — 325.17 ₽ — Kimi K2.5 — tier medium
- meta-llama/llama-3.1-70b-instruct — 156.08 ₽ — Llama 3.1 70B Instruct — tier medium
- meta-llama/llama-3.1-8b-instruct — 6.50 ₽ — Llama 3.1 8B Instruct — tier medium
- meta-llama/llama-3.2-3b-instruct — 41.19 ₽ — Llama 3.2 3B Instruct — tier medium
- meta-llama/llama-3.3-70b-instruct — 45.52 ₽ — Llama 3.3 70B Instruct — tier medium
- meta-llama/llama-4-maverick — 146.33 ₽ — Llama 4 Maverick — tier medium
- meta-llama/llama-4-scout — 43.36 ₽ — Llama 4 Scout — tier medium
- meta-llama/llama-guard-4-12b — 39.02 ₽ — Llama Guard 4 12B — tier medium
- meta/muse-spark-1.2-contributor — 32.52 ₽ — Muse Spark 1.2 Contributor — tier medium
- meta/muse-spark-1.3-contributor — 32.52 ₽ — Muse Spark 1.3 Contributor — tier medium
- minimax/minimax-m2.5 — 162.59 ₽ — MiniMax M2.5 — tier medium
- minimax/minimax-m2.7 — 260.14 ₽ — MiniMax M2.7 — tier medium
- minimax/minimax-m4 — 422.73 ₽ — MiniMax M4 — tier medium
- openai/gpt-4.1-mini — 216.78 ₽ — GPT-4.1 Mini — tier fast
- openai/gpt-4o-mini — 81.29 ₽ — GPT-4o-mini — tier fast
- openai/gpt-4o-mini-2024-07-18 — 81.29 ₽ — GPT-4o-mini (2024-07-18) — tier fast
- openai/gpt-5.1-codex-mini — 243.88 ₽ — GPT-5.1-Codex-Mini — tier fast
- openai/gpt-5.6-luna-pro — 151.75 ₽ — GPT-5.6 Luna Pro — tier fast
- openai/gpt-6-luna-pro — 65.03 ₽ — GPT-6 Luna Pro — tier fast
- openai/gpt-oss-120b — 19.51 ₽ — gpt-oss-120b — tier medium
- openai/gpt-oss-120b:exacto — 19.51 ₽ — gpt-oss-120b (exacto) — tier medium
- openai/gpt-oss-20b — 11.06 ₽ — gpt-oss-20b — tier medium
- openai/gpt-oss-safeguard-20b — 29.27 ₽ — gpt-oss-safeguard-20b — tier medium
- qwen/qwen-2.5-72b-instruct — 82.38 ₽ — Qwen2.5 72B Instruct — tier medium
- qwen/qwen-2.5-coder-32b-instruct — 179.93 ₽ — Qwen2.5 Coder 32B Instruct — tier medium
- qwen/qwen-plus — 112.73 ₽ — Qwen-Plus — tier medium
- qwen/qwen2.5-vl-72b-instruct — 195.10 ₽ — Qwen2.5 VL 72B Instruct — tier medium
- qwen/qwen3-14b — 39.02 ₽ — Qwen3 14B — tier medium
- qwen/qwen3-235b-a22b-2507 — 69.37 ₽ — Qwen3 235B A22B Instruct 2507 — tier medium
- qwen/qwen3-30b-a3b — 67.20 ₽ — Qwen3 30B A3B — tier medium
- qwen/qwen3-30b-a3b-instruct-2507 — 42.27 ₽ — Qwen3 30B A3B Instruct 2507 — tier medium
- qwen/qwen3-32b — 39.02 ₽ — Qwen3 32B — tier medium
- qwen/qwen3-coder — 140.91 ₽ — Qwen3 Coder 480B A35B — tier medium
- qwen/qwen3-coder-30b-a3b-instruct — 37.94 ₽ — Qwen3 Coder 30B A3B Instruct — tier medium
- qwen/qwen3-coder-flash — 126.82 ₽ — Qwen3 Coder Flash — tier fast
- qwen/qwen3-coder-next — 99.72 ₽ — Qwen3 Coder Next — tier medium
- qwen/qwen3-coder:exacto — 140.91 ₽ — Qwen3 Coder 480B A35B (exacto) — tier medium
- qwen/qwen3-next-80b-a3b-instruct — 128.99 ₽ — Qwen3 Next 80B A3B Instruct — tier medium
- qwen/qwen3-vl-235b-a22b-instruct — 117.06 ₽ — Qwen3 VL 235B A22B Instruct — tier medium
- qwen/qwen3-vl-30b-a3b-instruct — 81.29 ₽ — Qwen3 VL 30B A3B Instruct — tier medium
- qwen/qwen3-vl-8b-instruct — 108.39 ₽ — Qwen3 VL 8B Instruct — tier medium
- qwen/qwen3.5-122b-a10b — 253.64 ₽ — Qwen3.5-122B-A10B — tier medium
- qwen/qwen3.5-27b — 190.23 ₽ — Qwen3.5-27B — tier medium
- qwen/qwen3.5-35b-a3b — 88.34 ₽ — Qwen3.5-35B-A3B — tier medium
- qwen/qwen3.5-9b — 20.39 ₽ — Qwen3.5-9B — tier medium
- qwen/qwen3.5-flash-02-23 — 35.23 ₽ — Qwen3.5-Flash — tier fast
- qwen/qwen3.5-plus-02-15 — 197.27 ₽ — Qwen3.5 Plus 2026-02-15 — tier medium
- qwen/qwen3.5-plus-20260420 — 227.62 ₽ — Qwen3.5 Plus 2026-04-20 — tier medium
- qwen/qwen3.6-27b — 243.88 ₽ — Qwen3.6 27B — tier medium
- qwen/qwen3.6-35b-a3b — 81.29 ₽ — Qwen3.6 35B A3B — tier medium
- qwen/qwen3.6-flash — 142.26 ₽ — Qwen3.6 Flash — tier fast
- qwen/qwen3.6-plus — 246.59 ₽ — Qwen3.6 Plus — tier medium
- qwen/qwen3.7-flash — 17.34 ₽ — Qwen3.7 Flash — tier fast
- qwen/qwen3.7-plus — 173.43 ₽ — Qwen3.7 Plus — tier medium
- qwen/qwen3.8-omni-flash — 67.20 ₽ — Qwen3.8 Omni Flash — tier fast
- x-ai/grok-4.20 — 406.47 ₽ — Grok 4.20 — tier medium
- x-ai/grok-4.20-multi-agent — 406.47 ₽ — Grok 4.20 Multi-Agent — tier medium

## Notes

- fast / OpenAI — newest pick is not the top scorer; Alt: GPT-5.6 Luna 151.75 ₽, Elo 1430.9 (#96)
- `webdev` board used for medium/Kimi, fast/Meta, fast/MiniMax, fast/Qwen, medium/Qwen — a different scale from `text`, not directly comparable and excluded from the chart frontier.

## Charts

- `charts.html` — interactive preset charts plus an **Elo vs price scatter** of the matrix picks (text-board points filled, webdev hollow, Pareto frontier over text-board points only).
- Hover a point for its model; click a point to pin or unpin the name; click a legend entry to hide or show that model.
- `chart_deepseek-flash-pro.svg` — static sum-price twin of `deepseek-flash-pro`.
- `chart_glm-deepseek.svg` — static sum-price twin of `glm-deepseek`.
- `chart_glm-flash-deepseek-pro.svg` — static sum-price twin of `glm-flash-deepseek-pro`.
- `chart_glm-haiku-deepseek.svg` — static sum-price twin of `glm-haiku-deepseek`.

## Changes since previous snapshot

Comparing **2026-12-05** → **2026-12-06**. Only models selected by a preset or a matrix cell are compared; the rest of the 314 stored models is catalogue churn, not a price signal.

### New selected models

- none

### Removed selected models

- none

### Price changes

- `qwen/qwen4-35b-a3b` output: 32.52 → 27.10 (down 16.67%)
- `qwen/qwen4-35b-a3b` sum: 36.85 → 31.43 (down 14.71%)

## Intraday reprices (same day)

| model | dim | old ₽ | new ₽ | detected (UTC) |
| --- | --- | --- | --- | --- |
| deepseek/deepseek-v4-flash | sum | 13.83 | 12.68 | 2026-12-06T14:58:36Z |
| deepseek/deepseek-v4-flash | input | 4.61 | 4.23 | 2026-12-06T14:58:36Z |
| deepseek/deepseek-v4-flash | output | 9.22 | 8.46 | 2026-12-06T14:58:36Z |
| deepseek/deepseek-v4-flash | cache_read | 0.92 | 0.85 | 2026-12-06T14:58:36Z |
| qwen/qwen4-35b-a3b | sum | 36.85 | 31.43 | 2026-12-06T14:58:36Z |
| qwen/qwen4-35b-a3b | output | 32.52 | 27.10 | 2026-12-06T14:58:36Z |

## Selection audit

Every matrix cell with its source: `heuristic` (newest Arena-ranked model of the class), `override` (`tiers.yml`), `unresolved` (bad override id) or `empty`. `Arena board`/`Arena rank` show which board the pick was scored on.

| Tier | Vendor | Source | Resolved id | Model | ₽ sum | Arena board | Arena rank |
|---|---|---|---|---|---|---|---|
| fast | Anthropic | heuristic | anthropic/claude-haiku-5.5 | Claude Haiku 5.5 | 65.03 | text | 166 |
| fast | OpenAI | heuristic | openai/gpt-6-luna | GPT-6 Luna | 65.03 | text | 176 |
| fast | DeepSeek | heuristic | deepseek/deepseek-v4.1-flash | DeepSeek V4.1 Flash | 38.01 | text | 42 |
| fast | Kimi | empty | — | — | — | — | — |
| fast | Meta | heuristic | meta/muse-ember | Muse Ember | 65.03 | webdev | 48 |
| fast | Qwen | heuristic | qwen/qwen3.8-flash | Qwen3.8 Flash | 67.20 | webdev | 33 |
| fast | GLM | heuristic | z-ai/glm-5.3-flash | GLM 5.3 Flash | 17.77 | text | 32 |
| fast | Google | heuristic | google/gemini-3.8-flash | Gemini 3.8 Flash | 487.76 | text | 11 |
| fast | MiniMax | heuristic | minimax/minimax-m3.1-flash | MiniMax M3.1 Flash | 73.16 | webdev | 49 |
| fast | xAI | empty | — | — | — | — | — |
| medium | Anthropic | empty | — | — | — | — | — |
| medium | OpenAI | empty | — | — | — | — | — |
| medium | DeepSeek | heuristic | 💩 deepseek/deepseek-v3.2 | 💩 DeepSeek V3.2 | 69.37 | text | 110 |
| medium | Kimi | heuristic | moonshotai/kimi-k2.7-code | Kimi K2.7 Code | 390.21 | webdev | 87 |
| medium | Meta | heuristic | meta/muse-glimmer-30b | Muse Glimmer 30B | 162.59 | text | 177 |
| medium | Qwen | heuristic | qwen/qwen4-35b-a3b | Qwen4 35B A3B | 31.43 | webdev | 56 |
| medium | GLM | heuristic | z-ai/glm-5.3 | GLM 5.3 | 150.64 | text | 30 |
| medium | Google | empty | — | — | — | — | — |
| medium | MiniMax | heuristic | minimax/minimax-m3 | MiniMax M3 | 128.99 | text | 104 |
| medium | xAI | heuristic | x-ai/grok-4.3 | Grok 4.3 | 447.12 | text | 168 |
| heavy | Anthropic | empty | — | — | — | — | — |
| heavy | OpenAI | empty | — | — | — | — | — |
| heavy | DeepSeek | heuristic | deepseek/deepseek-v4-pro-0813 | DeepSeek V4 Pro 0813 | 88.14 | text | 53 |
| heavy | Kimi | empty | — | — | — | — | — |
| heavy | Meta | empty | — | — | — | — | — |
| heavy | Qwen | empty | — | — | — | — | — |
| heavy | GLM | empty | — | — | — | — | — |
| heavy | Google | empty | — | — | — | — | — |
| heavy | MiniMax | empty | — | — | — | — | — |
| heavy | xAI | empty | — | — | — | — | — |

## Overrides file

- Path: `opencode-model-router.overrides.jsonc` (skill root; rewrite of the same file every run)
- Presets written: 4, cheapest first; `activePreset` = `deepseek-flash-pro` (154.90 ₽).
- The provider-registration snippet and the `effort` caveat are comments at the top of the file.

```jsonc
// Generated by the routerai-monitor skill — do not edit by hand;
// edit pools.yml and re-run `report` instead.
// Copy over ~/.config/opencode/opencode-model-router.overrides.jsonc
// Prices: RUB per 1M tokens (prompt + completion), snapshot 2026-12-06.
//
// IMPORTANT: a tier's `effort` field is IGNORED for provider families the
// plugin does not recognise, and `routerai` is one of them: isOpenAIModel()
// only matches openai/, gpt-, o1/o3/o4, so `effort` is dropped with a
// warning and the tier silently runs at the provider default.
// `reasoning: { effort: ... }` is NOT family-gated: it sets
// agent.options.reasoningEffort, which is why every tier below uses it.
//
// NOTE: this preset exceeds the plugin's default costCeiling.multiple (4).
// That ceiling is escalation-only (it never blocks loading a preset), but
// the expensive tier cannot be auto-escalated into. Raise it in the same
// file with: "enforcement": { "escalate": { "costCeiling": { "multiple": <n> } } }
//

// Required provider registration in opencode.jsonc:
//   "deepseek/deepseek-v3.2": {}
//   "z-ai/glm-5.3": {}
//   "z-ai/glm-5.3-flash": {}
//   "~anthropic/claude-haiku-latest": {}
//   "~deepseek/deepseek-v4-flash-latest": {}
//   "~deepseek/deepseek-v4-pro-latest": {}
//   "~z-ai/glm-flash-latest": {}

{
  "presets": {
    // 154.90 ₽ per 1M tokens (33.38 fast + 33.38 medium + 88.14 heavy)
    "deepseek-flash-pro": {
      "fast": { "model": "routerai/~deepseek/deepseek-v4-flash-latest", "reasoning": { "effort": "low" }, "costRatio": 1 },
      "medium": { "model": "routerai/~deepseek/deepseek-v4-flash-latest", "reasoning": { "effort": "medium" }, "costRatio": 1 },
      "heavy": { "model": "routerai/~deepseek/deepseek-v4-pro-latest", "reasoning": { "effort": "high" }, "costRatio": 2.64 }
    },
    // 170.94 ₽ per 1M tokens (17.77 fast + 65.03 medium + 88.14 heavy)
    "glm-haiku-deepseek": {
      "fast": { "model": "routerai/~z-ai/glm-flash-latest", "reasoning": { "effort": "low" }, "costRatio": 1 },
      "medium": { "model": "routerai/~anthropic/claude-haiku-latest", "reasoning": { "effort": "medium" }, "costRatio": 3.66 },
      "heavy": { "model": "routerai/~deepseek/deepseek-v4-pro-latest", "reasoning": { "effort": "high" }, "costRatio": 4.96 }
    },
    // 175.28 ₽ per 1M tokens (17.77 fast + 69.37 medium + 88.14 heavy)
    "glm-flash-deepseek-pro": {
      "fast": { "model": "routerai/~z-ai/glm-flash-latest", "reasoning": { "effort": "low" }, "costRatio": 1 },
      "medium": { "model": "routerai/deepseek/deepseek-v3.2", "reasoning": { "effort": "medium" }, "costRatio": 3.9 },
      "heavy": { "model": "routerai/~deepseek/deepseek-v4-pro-latest", "reasoning": { "effort": "high" }, "costRatio": 4.96 }
    },
    // 256.55 ₽ per 1M tokens (17.77 fast + 150.64 medium + 88.14 heavy)
    "glm-deepseek": {
      "fast": { "model": "routerai/z-ai/glm-5.3-flash", "reasoning": { "effort": "low" }, "costRatio": 1 },
      "medium": { "model": "routerai/z-ai/glm-5.3", "reasoning": { "effort": "high" }, "costRatio": 8.48 },
      "heavy": { "model": "routerai/~deepseek/deepseek-v4-pro-latest", "reasoning": { "effort": "high" }, "costRatio": 4.96 }
    }
  },
  "activePreset": "deepseek-flash-pro"
}
```

## Data quality

- Chat models stored: 314
- Models selected (preset or matrix): 17
- Cells filled: 16 / 30
- Cells empty: 14
- Unresolved overrides: 0
- Distinct snapshot days on record: 3

Gaps — no model of that class under 500.00 ₽:

- Anthropic: no medium, heavy
- OpenAI: no medium, heavy
- Kimi: no fast, heavy
- Meta: no heavy
- Qwen: no heavy
- GLM: no heavy
- Google: no medium, heavy
- MiniMax: no heavy
- xAI: no fast, heavy

