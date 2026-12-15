# RouterAI model prices — 2026-12-15

- Day (latest snapshot): **2026-12-15**
- Source: https://routerai.ru/api/v1/models
- Rates: RUB per 1M tokens (currency per RouterAI docs, no FX conversion)
- Cost ceiling (preset pools, per tier): fast 500.00, medium 500.00, heavy 1000.00 ₽ per 1M tokens, sum of prompt + completion
- Matrix ceiling (per tier): fast 500.00, medium 500.00, heavy 1000.00 ₽ per 1M tokens
- Ranking source: https://arena.ai/leaderboard/agent — Agent Arena Index (snapshot 2026-12-04)
- Source of truth:
  - routerai.ru/llms-full.txt ~7655: list_models gives ₽ per 1M tokens; get_model / list_model_endpoints give ₽ per pricing_units unit
  - routerai.ru/llms-full.txt ~841: pricing = ₽ for this provider
  - cross-check: aion-labs/aion-2.0 pricing.prompt 8.6821072e-05 × 1e6 = 86.82 ₽, matching the ₽/1M figure published for that model
- Snapshot days on record: 8
- Catalogue: 626 entries fetched, 309 chat models stored, 317 non-chat kept in `data/raw/` only

## Cell format

A cell is filled by the **best Agent Arena Index rank of the right class at or below that tier's matrix cap (fast 500.00, medium 500.00, heavy 1000.00 ₽)** (prompt + completion). Class is declared per provider in the shared `data/model_tiers.json` (`tier_keywords` + `provider_tiers`); a model is eligible only when it has an Agent Arena contender row, and legacy/excluded families never fill a cell.

- `<model>` is the catalogue name with the vendor prefix stripped (e.g. `Claude Haiku 5.5`).
- `<sum>` is that model's sum price, 2 decimals, `₽` per 1M tokens.
- `#rank` is the contender's Agent Arena Index rank; `index` follows in the Alternatives section. Effort (`Max`/`High`/`Low`) is part of a contender's identity, so two efforts of one model compete as two models.
- An empty cell renders as `—`: no Agent Arena-ranked model of that class for that vendor fits under that tier's cap (fast 500.00, medium 500.00, heavy 1000.00 ₽).

## Preset pools — RUB per 1M tokens

| Preset | Models (fast → medium → heavy) | Price | Notes |
|---|---|---|---|
| routerai-glm-flash-ds-flash-pro | fast: GLM 5.3 Flash @low → medium: DeepSeek V4.1 Flash 1214 @high → heavy: DeepSeek V4 Pro 0813 @high | 380.62 | DeepSeek V4 Flash as medium tier is solid: it does not drop connections and reasons well. (2026-12-08) |
| routerai-deepseek-flash-pro | fast: DeepSeek V4.1 Flash 1214 @low → medium: DeepSeek V4.1 Flash 1214 @high → heavy: DeepSeek V4 Pro 0813 @high | 388.43 |  |
| routerai-glm-flash-ember-ds-pro | fast: GLM 5.3 Flash @low → medium: Muse Ember @high → heavy: DeepSeek V4 Pro 0813 @high | 418.39 |  |
| routerai-glm-haiku-ds | fast: GLM 5.3 Flash @low → medium: Claude Haiku 5.5 @high → heavy: DeepSeek V4 Pro 0813 @high | 418.39 | Claude Haiku as medium tier is the weakest link; it reasons noticeably poorly. (2026-12-08) |
| routerai-flash-ds-minimax | fast: GLM 5.3 Flash @low → medium: DeepSeek V4.1 Flash 1214 @high → heavy: MiniMax M4 @high | 470.14 |  |
| routerai-glm-flash-ember-minimax | fast: GLM 5.3 Flash @low → medium: Muse Ember @high → heavy: MiniMax M4 @high | 507.91 |  |
| routerai-flash-glm-minimax | fast: GLM 5.3 Flash @low → medium: GLM 5.3 @high → heavy: MiniMax M4 @high | 653.95 | GLM 5.3 as medium tier is strong, but the provider intermittently drops the connection. (2026-12-08) |

> Price is the sum of the three tiers' sum prices. Each tier has its own ceiling (fast 500.00, medium 500.00, heavy 1000.00 ₽); a tier over its ceiling is flagged OVER CEILING but never blocks `report` — the overrides file is still written.

## Sum (prompt + completion) — RUB per 1M tokens

| Tier | Anthropic | OpenAI | DeepSeek | Kimi | Meta | Qwen | GLM | Google | MiniMax | xAI |
|---|---|---|---|---|---|---|---|---|---|---|
| fast | Claude Haiku 5.5 (65.12, #34) | GPT-6 Luna (65.12, #38) | DeepSeek V4.1 Flash (53.18, #35) | — | Muse Ember (65.12, #40) | Qwen3.8 Flash (67.29, #59) | GLM 5.3 Flash (19.54, #55) | Gemini 3.8 Flash (488.37, #28) | MiniMax M3.1 Flash (81.39, #56) | — |
| medium | — | — | — | — | — | Qwen4 35B A3B (25.53, #46) | — | — | MiniMax M4 (423.25, #17) | — |
| heavy | — | — | DeepSeek V4 Pro 0813 (333.73, #49) | Kimi K3.1 Pro (879.06, #25) | — | Qwen4 Max (618.60, #22) | GLM 5.4 (629.45, #27) | Gemini 4 Hydrogen (976.74, #9) | — | — |

> Each cell is `model (sum, #rank)`. Sum is rounded once from the raw per-token prices. Full picks, Agent Arena Index and priced alternatives are under `## Alternatives`.

## Alternatives

### Anthropic

- **fast** — Claude Haiku 5.5 High — 65.12 ₽ — index 1101.8 — #34

- **medium** — Empty — cheapest over budget: Claude Sonnet 5 1302.32 ₽

- **heavy** — Empty — cheapest over budget: Claude Opus 5.5 2604.63 ₽


### OpenAI

- **fast** — GPT-6 Luna Max — 65.12 ₽ — index 1098.8 — #38
  - GPT-6 Luna Medium — 65.12 ₽ — index 1060.5 — #52
  - GPT-5.6 Luna xHigh — 151.94 ₽ — index 1048.8 — #54
  - GPT-6 Luna Low — 65.12 ₽ — index 1015.1 — #61

- **medium** — Empty — cheapest over budget: GPT-6.1 Terra 651.16 ₽

- **heavy** — Empty — cheapest over budget: GPT-6 Sol 1302.32 ₽


### DeepSeek

- **fast** — DeepSeek V4.1 Flash Max — 53.18 ₽ — index 1101.3 — #35

- **medium** — Empty — no ranked model under 500

- **heavy** — DeepSeek V4 Pro 0813 High — 333.73 ₽ — index 1073.4 — #49


### Kimi

- **fast** — Empty — no ranked model under 500

- **medium** — Empty — cheapest over budget: Kimi K3 600.15 ₽

- **heavy** — Kimi K3.1 Pro Max — 879.06 ₽ — index 1145.8 — #25


### Meta

- **fast** — Muse Ember Max — 65.12 ₽ — index 1096.0 — #40

- **medium** — Empty — cheapest over budget: Muse Spark 1.3 596.89 ₽

- **heavy** — Empty — cheapest over budget: Muse Wonder 2604.63 ₽


### Qwen

- **fast** — Qwen3.8 Flash — 67.29 ₽ — index 1038.2 — #59

- **medium** — Qwen4 35B A3B — 25.53 ₽ — index 1086.5 — #46
  - Qwen3.8 27B — 186.12 ₽ — index 1030.7 — #60
  - Qwen3.7 Plus — 217.05 ₽ — index 992.8 — #66

- **heavy** — Qwen4 Max xHigh — 618.60 ₽ — index 1170.9 — #22
  - Qwen3.8 Max (0902) — 868.21 ₽ — index 1087.8 — #44
  - Qwen3.7 Max — 640.31 ₽ — index 994.9 — #65


### GLM

- **fast** — GLM 5.3 Flash — 19.54 ₽ — index 1047.5 — #55

- **medium** — Empty — no ranked model under 500

- **heavy** — GLM 5.4 Max — 629.45 ₽ — index 1130.1 — #27
  - GLM 5.3 Max — 211.16 ₽ — index 1095.5 — #41
  - GLM 5.2 Max — 256.39 ₽ — index 1086.7 — #45


### Google

- **fast** — Gemini 3.8 Flash High — 488.37 ₽ — index 1119.6 — #28
  - Gemini 3.7 Flash High — 488.37 ₽ — index 1059.6 — #53

- **medium** — Empty — no ranked model under 500

- **heavy** — Gemini 4 Hydrogen xHigh — 976.74 ₽ — index 1261.6 — #9
  - ⚠ Over cap: Gemini 4 Neon 1953.47 (#3) ranks better than this pick but exceeds the heavy ceiling of 1000 ₽


### MiniMax

- **fast** — MiniMax M3.1 Flash — 81.39 ₽ — index 1043.2 — #56

- **medium** — MiniMax M4 — 423.25 ₽ — index 1193.5 — #17
  - MiniMax M3 — 149.77 ₽ — index 970.0 — #70

- **heavy** — Empty — no ranked model under 1000


### xAI

- **fast** — Empty — no ranked model under 500

- **medium** — Empty — cheapest over budget: Grok 4.6 868.21 ₽

- **heavy** — Empty — no ranked model under 1000


## Unranked

Models within their tier's cap (fast 500.00, medium 500.00, heavy 1000.00 ₽) with no Agent Arena contender row — never eligible for a cell:

- deepseek/deepseek-chat — 131.32 ₽ — DeepSeek V3 — tier medium
- deepseek/deepseek-chat-v3-0324 — 135.66 ₽ — DeepSeek V3 0324 — tier medium
- deepseek/deepseek-chat-v3.1 — 130.23 ₽ — DeepSeek V3.1 — tier medium
- deepseek/deepseek-r1-0528 — 287.59 ₽ — R1 0528 — tier heavy
- deepseek/deepseek-v3.1-terminus — 137.83 ₽ — DeepSeek V3.1 Terminus — tier medium
- deepseek/deepseek-v3.1-terminus:exacto — 137.83 ₽ — DeepSeek V3.1 Terminus (exacto) — tier medium
- 💩 deepseek/deepseek-v3.2 — 69.46 ₽ — DeepSeek V3.2 — tier medium
- deepseek/deepseek-v3.2-exp — 73.80 ₽ — DeepSeek V3.2 Exp — tier medium
- deepseek/deepseek-v4-flash — 31.91 ₽ — DeepSeek V4 Flash 0423 — tier fast
- deepseek/deepseek-v4-flash-0731 — 28.65 ₽ — DeepSeek V4 Flash 0731 — tier fast
- deepseek/deepseek-v4-flash-vision-exp — 93.59 ₽ — DeepSeek V4 Flash Vision Exp — tier fast
- deepseek/deepseek-v4-pro — 294.26 ₽ — DeepSeek V4 Pro 0423 — tier heavy
- deepseek/deepseek-v4.1-flash-1017 — 27.35 ₽ — DeepSeek V4.1 Flash 1017 — tier fast
- deepseek/deepseek-v4.1-flash-1214 — 27.35 ₽ — DeepSeek V4.1 Flash 1214 — tier fast
- z-ai/glm-4.5 — 303.87 ₽ — GLM 4.5 — tier heavy
- z-ai/glm-4.5-air — 108.53 ₽ — GLM 4.5 Air — tier heavy
- z-ai/glm-4.5v — 260.46 ₽ — GLM 4.5V — tier heavy
- z-ai/glm-4.6 — 271.32 ₽ — GLM 4.6 — tier heavy
- z-ai/glm-4.6:exacto — 271.32 ₽ — GLM 4.6 (exacto) — tier heavy
- z-ai/glm-4.6v — 130.23 ₽ — GLM 4.6V — tier heavy
- z-ai/glm-4.7 — 233.33 ₽ — GLM 4.7 — tier heavy
- z-ai/glm-4.7-flash — 69.97 ₽ — GLM 4.7 Flash — tier fast
- z-ai/glm-5 — 379.84 ₽ — GLM 5 — tier heavy
- z-ai/glm-5-turbo — 564.34 ₽ — GLM 5 Turbo — tier heavy
- z-ai/glm-5.1 — 535.03 ₽ — GLM 5.1 — tier heavy
- z-ai/glm-5.3-flashx — 193.39 ₽ — GLM 5.3 FlashX — tier fast
- z-ai/glm-5.3-flashx-legal — 175.81 ₽ — GLM 5.3 FlashX Legal — tier fast
- z-ai/glm-5.3-prime — 755.34 ₽ — GLM 5.3 Prime — tier heavy
- z-ai/glm-5v-turbo — 564.34 ₽ — GLM 5V Turbo — tier heavy
- google/gemini-2.5-flash-lite — 54.26 ₽ — Gemini 2.5 Flash Lite — tier fast
- google/gemini-3-flash-preview — 379.84 ₽ — Gemini 3 Flash Preview — tier fast
- google/gemini-3.1-flash-lite — 189.92 ₽ — Gemini 3.1 Flash Lite — tier fast
- google/gemini-3.1-flash-lite-preview — 189.92 ₽ — Gemini 3.1 Flash Lite Preview — tier fast
- google/gemini-3.5-flash-lite — 303.87 ₽ — Gemini 3.5 Flash Lite — tier fast
- google/gemini-3.6-flash — 488.37 ₽ — Gemini 3.6 Flash — tier fast
- google/gemma-2-27b-it — 197.52 ₽ — Gemma 2 27B — tier medium
- google/gemma-3-12b-it — 21.71 ₽ — Gemma 3 12B — tier medium
- google/gemma-3-27b-it — 26.05 ₽ — Gemma 3 27B — tier medium
- google/gemma-3-4b-it — 9.77 ₽ — Gemma 3 4B — tier medium
- google/gemma-4-26b-a4b-it — 22.64 ₽ — Gemma 4 26B A4B — tier medium
- google/gemma-4-31b-it — 58.60 ₽ — Gemma 4 31B — tier medium
- moonshotai/kimi-k2.5 — 325.58 ₽ — Kimi K2.5 — tier medium
- moonshotai/kimi-k2.6 — 451.25 ₽ — Kimi K2.6 — tier medium
- meta-llama/llama-3.1-70b-instruct — 156.28 ₽ — Llama 3.1 70B Instruct — tier medium
- meta-llama/llama-3.1-8b-instruct — 6.51 ₽ — Llama 3.1 8B Instruct — tier medium
- meta-llama/llama-3.2-3b-instruct — 41.24 ₽ — Llama 3.2 3B Instruct — tier medium
- meta-llama/llama-3.3-70b-instruct — 45.58 ₽ — Llama 3.3 70B Instruct — tier medium
- meta-llama/llama-4-maverick — 146.51 ₽ — Llama 4 Maverick — tier medium
- meta-llama/llama-4-scout — 43.41 ₽ — Llama 4 Scout — tier medium
- meta-llama/llama-guard-4-12b — 39.07 ₽ — Llama Guard 4 12B — tier medium
- meta/muse-glimmer-30b — 156.49 ₽ — Muse Glimmer 30B — tier medium
- meta/muse-spark-1.2-contributor — 32.56 ₽ — Muse Spark 1.2 Contributor — tier medium
- meta/muse-spark-1.3-contributor — 32.56 ₽ — Muse Spark 1.3 Contributor — tier medium
- minimax/minimax-m2.5 — 227.91 ₽ — MiniMax M2.5 — tier medium
- minimax/minimax-m2.7 — 364.65 ₽ — MiniMax M2.7 — tier medium
- openai/gpt-4.1-mini — 217.05 ₽ — GPT-4.1 Mini — tier fast
- openai/gpt-4o-mini — 81.39 ₽ — GPT-4o-mini — tier fast
- openai/gpt-4o-mini-2024-07-18 — 81.39 ₽ — GPT-4o-mini (2024-07-18) — tier fast
- openai/gpt-5.1-codex-mini — 244.18 ₽ — GPT-5.1-Codex-Mini — tier fast
- openai/gpt-5.4-nano — 165.23 ₽ — GPT-5.4 Nano — tier fast
- openai/gpt-5.6-luna-pro — 151.94 ₽ — GPT-5.6 Luna Pro — tier fast
- openai/gpt-6-luna-pro — 65.12 ₽ — GPT-6 Luna Pro — tier fast
- openai/gpt-oss-120b — 22.46 ₽ — gpt-oss-120b — tier medium
- openai/gpt-oss-120b:exacto — 22.46 ₽ — gpt-oss-120b (exacto) — tier medium
- openai/gpt-oss-20b — 15.50 ₽ — gpt-oss-20b — tier medium
- openai/gpt-oss-safeguard-20b — 29.30 ₽ — gpt-oss-safeguard-20b — tier medium
- qwen/qwen-2.5-72b-instruct — 82.48 ₽ — Qwen2.5 72B Instruct — tier medium
- qwen/qwen-2.5-coder-32b-instruct — 252.22 ₽ — Qwen2.5 Coder 32B Instruct — tier medium
- qwen/qwen-plus — 112.87 ₽ — Qwen-Plus — tier medium
- qwen/qwen2.5-vl-72b-instruct — 195.35 ₽ — Qwen2.5 VL 72B Instruct — tier medium
- qwen/qwen3-14b — 39.07 ₽ — Qwen3 14B — tier medium
- qwen/qwen3-235b-a22b-2507 — 69.46 ₽ — Qwen3 235B A22B Instruct 2507 — tier medium
- qwen/qwen3-30b-a3b — 67.29 ₽ — Qwen3 30B A3B — tier medium
- qwen/qwen3-30b-a3b-instruct-2507 — 42.33 ₽ — Qwen3 30B A3B Instruct 2507 — tier medium
- qwen/qwen3-32b — 39.07 ₽ — Qwen3 32B — tier medium
- qwen/qwen3-coder — 141.08 ₽ — Qwen3 Coder 480B A35B — tier medium
- qwen/qwen3-coder-30b-a3b-instruct — 37.98 ₽ — Qwen3 Coder 30B A3B Instruct — tier medium
- qwen/qwen3-coder-flash — 126.98 ₽ — Qwen3 Coder Flash — tier fast
- qwen/qwen3-coder-next — 99.84 ₽ — Qwen3 Coder Next — tier medium
- qwen/qwen3-coder:exacto — 141.08 ₽ — Qwen3 Coder 480B A35B (exacto) — tier medium
- qwen/qwen3-next-80b-a3b-instruct — 129.15 ₽ — Qwen3 Next 80B A3B Instruct — tier medium
- qwen/qwen3-vl-235b-a22b-instruct — 117.21 ₽ — Qwen3 VL 235B A22B Instruct — tier medium
- qwen/qwen3-vl-30b-a3b-instruct — 81.39 ₽ — Qwen3 VL 30B A3B Instruct — tier medium
- qwen/qwen3-vl-8b-instruct — 108.53 ₽ — Qwen3 VL 8B Instruct — tier medium
- qwen/qwen3.5-122b-a10b — 253.95 ₽ — Qwen3.5-122B-A10B — tier medium
- qwen/qwen3.5-27b — 190.46 ₽ — Qwen3.5-27B — tier medium
- qwen/qwen3.5-35b-a3b — 123.72 ₽ — Qwen3.5-35B-A3B — tier medium
- qwen/qwen3.5-397b-a17b — 296.28 ₽ — Qwen3.5 397B A17B — tier medium
- qwen/qwen3.5-9b — 27.13 ₽ — Qwen3.5-9B — tier medium
- qwen/qwen3.5-flash-02-23 — 35.27 ₽ — Qwen3.5-Flash — tier fast
- qwen/qwen3.5-plus-02-15 — 197.52 ₽ — Qwen3.5 Plus 2026-02-15 — tier medium
- qwen/qwen3.5-plus-20260420 — 227.91 ₽ — Qwen3.5 Plus 2026-04-20 — tier medium
- qwen/qwen3.6-27b — 341.86 ₽ — Qwen3.6 27B — tier medium
- qwen/qwen3.6-35b-a3b — 113.95 ₽ — Qwen3.6 35B A3B — tier medium
- qwen/qwen3.6-flash — 142.44 ₽ — Qwen3.6 Flash — tier fast
- qwen/qwen3.6-plus — 246.90 ₽ — Qwen3.6 Plus — tier medium
- qwen/qwen3.7-flash — 17.36 ₽ — Qwen3.7 Flash — tier fast
- qwen/qwen3.8-omni-flash — 67.29 ₽ — Qwen3.8 Omni Flash — tier fast
- x-ai/grok-4.20 — 406.97 ₽ — Grok 4.20 — tier medium
- x-ai/grok-4.20-multi-agent — 406.97 ₽ — Grok 4.20 Multi-Agent — tier medium
- x-ai/grok-4.3 — 447.67 ₽ — Grok 4.3 — tier medium

### Rank-only contenders

Ranked by arena.ai but absent from the RouterAI catalogue, so they have no price and can never fill a cell:

- MiMo-V2.5-Pro — #71 — index 965.6
- Spark-X2.6 — #72 — index 942.4

## Notes

- heavy / Google — Over cap: Gemini 4 Neon 1953.47 (#3) ranks better than this pick but exceeds the heavy ceiling of 1000 ₽

## Charts

- `charts.html` — the only chart artifact: interactive preset charts plus two index-vs-price scatter panels (matrix picks; matrix picks + the `## Alternatives` models). Points are positioned by the Agent Arena Index and coloured by vendor; the dashed frontier is computed over matrix picks only.
- A shared fast/medium/heavy filter grays out non-selected tiers on both scatter panels without removing any dot; unchecked-all shows everything.

## Changes since previous snapshot

Comparing **2026-12-10** → **2026-12-15**. Only models selected by a preset or a matrix cell are compared; the rest of the 309 stored models is catalogue churn, not a price signal.

### New selected models

- deepseek/deepseek-v4.1-flash-1214

### Removed selected models

- none

### Price changes

- `anthropic/claude-haiku-5.5` input: 10.76 → 10.85 (up 0.84%)
- `anthropic/claude-haiku-5.5` output: 53.82 → 54.26 (up 0.82%)
- `anthropic/claude-haiku-5.5` sum: 64.58 → 65.12 (up 0.84%)
- `deepseek/deepseek-v4-pro-0813` input: 21.68 → 83.43 (up 284.82%)
- `deepseek/deepseek-v4-pro-0813` output: 65.04 → 250.29 (up 284.82%)
- `deepseek/deepseek-v4-pro-0813` sum: 86.72 → 333.73 (up 284.84%)
- `deepseek/deepseek-v4.1-flash` input: 7.50 → 22.79 (up 203.87%)
- `deepseek/deepseek-v4.1-flash` output: 30.02 → 30.39 (up 1.23%)
- `deepseek/deepseek-v4.1-flash` sum: 37.52 → 53.18 (up 41.74%)
- `google/gemini-3.8-flash` input: 80.73 → 81.39 (up 0.82%)
- `google/gemini-3.8-flash` output: 403.63 → 406.97 (up 0.83%)
- `google/gemini-3.8-flash` sum: 484.36 → 488.37 (up 0.83%)
- `google/gemini-4-hydrogen` input: 161.45 → 162.79 (up 0.83%)
- `google/gemini-4-hydrogen` output: 807.26 → 813.95 (up 0.83%)
- `google/gemini-4-hydrogen` sum: 968.71 → 976.74 (up 0.83%)
- `meta/muse-ember` input: 10.76 → 10.85 (up 0.84%)
- `meta/muse-ember` output: 53.82 → 54.26 (up 0.82%)
- `meta/muse-ember` sum: 64.58 → 65.12 (up 0.84%)
- `minimax/minimax-m3.1-flash` input: 14.13 → 16.28 (up 15.22%)
- `minimax/minimax-m3.1-flash` output: 56.51 → 65.12 (up 15.24%)
- `minimax/minimax-m3.1-flash` sum: 70.64 → 81.39 (up 15.22%)
- `minimax/minimax-m4` input: 86.11 → 86.82 (up 0.82%)
- `minimax/minimax-m4` output: 333.67 → 336.43 (up 0.83%)
- `minimax/minimax-m4` sum: 419.78 → 423.25 (up 0.83%)
- `moonshotai/kimi-k3.1-pro` input: 27.23 → 146.51 (up 438.05%)
- `moonshotai/kimi-k3.1-pro` output: 871.84 → 732.55 (down 15.98%)
- `moonshotai/kimi-k3.1-pro` sum: 899.07 → 879.06 (down 2.23%)
- `openai/gpt-6-luna` input: 10.76 → 10.85 (up 0.84%)
- `openai/gpt-6-luna` output: 53.82 → 54.26 (up 0.82%)
- `openai/gpt-6-luna` sum: 64.58 → 65.12 (up 0.84%)
- `qwen/qwen3.8-flash` input: 12.16 → 16.28 (up 33.88%)
- `qwen/qwen3.8-flash` output: 41.12 → 51.01 (up 24.05%)
- `qwen/qwen3.8-flash` sum: 53.28 → 67.29 (up 26.30%)
- `qwen/qwen4-35b-a3b` input: 2.58 → 3.65 (up 41.47%)
- `qwen/qwen4-35b-a3b` output: 15.50 → 21.88 (up 41.16%)
- `qwen/qwen4-35b-a3b` sum: 18.08 → 25.53 (up 41.21%)
- `qwen/qwen4-max` input: 153.38 → 154.65 (up 0.83%)
- `qwen/qwen4-max` output: 460.14 → 463.95 (up 0.83%)
- `qwen/qwen4-max` sum: 613.52 → 618.60 (up 0.83%)
- `z-ai/glm-5.3` input: 7.51 → 10.61 (up 41.28%)
- `z-ai/glm-5.3` output: 142.08 → 200.56 (up 41.16%)
- `z-ai/glm-5.3` sum: 149.59 → 211.16 (up 41.16%)
- `z-ai/glm-5.3-flash` input: 5.36 → 5.41 (up 0.93%)
- `z-ai/glm-5.3-flash` output: 11.81 → 14.13 (up 19.64%)
- `z-ai/glm-5.3-flash` sum: 17.18 → 19.54 (up 13.74%)
- `z-ai/glm-5.4` input: 129.16 → 151.94 (up 17.64%)
- `z-ai/glm-5.4` output: 430.54 → 477.52 (up 10.91%)
- `z-ai/glm-5.4` sum: 559.70 → 629.45 (up 12.46%)

## Intraday reprices (same day)

None recorded.

## Selection audit

Every matrix cell with its source: `heuristic` (newest Arena-ranked model of the class), `override` (`tiers.yml`), `unresolved` (bad override id) or `empty`. `Arena board`/`Arena rank` show which board the pick was scored on.

| Tier | Vendor | Source | Resolved id | Model | ₽ sum | Arena board | Arena rank |
|---|---|---|---|---|---|---|---|
| fast | Anthropic | heuristic | anthropic/claude-haiku-5.5 | Claude Haiku 5.5 | 65.12 | agentic | 34 |
| fast | OpenAI | heuristic | openai/gpt-6-luna | GPT-6 Luna | 65.12 | agentic | 38 |
| fast | DeepSeek | heuristic | deepseek/deepseek-v4.1-flash | DeepSeek V4.1 Flash | 53.18 | agentic | 35 |
| fast | Kimi | empty | — | — | — | — | — |
| fast | Meta | heuristic | meta/muse-ember | Muse Ember | 65.12 | agentic | 40 |
| fast | Qwen | heuristic | qwen/qwen3.8-flash | Qwen3.8 Flash | 67.29 | agentic | 59 |
| fast | GLM | heuristic | z-ai/glm-5.3-flash | GLM 5.3 Flash | 19.54 | agentic | 55 |
| fast | Google | heuristic | google/gemini-3.8-flash | Gemini 3.8 Flash | 488.37 | agentic | 28 |
| fast | MiniMax | heuristic | minimax/minimax-m3.1-flash | MiniMax M3.1 Flash | 81.39 | agentic | 56 |
| fast | xAI | empty | — | — | — | — | — |
| medium | Anthropic | empty | — | — | — | — | — |
| medium | OpenAI | empty | — | — | — | — | — |
| medium | DeepSeek | empty | — | — | — | — | — |
| medium | Kimi | empty | — | — | — | — | — |
| medium | Meta | empty | — | — | — | — | — |
| medium | Qwen | heuristic | qwen/qwen4-35b-a3b | Qwen4 35B A3B | 25.53 | agentic | 46 |
| medium | GLM | empty | — | — | — | — | — |
| medium | Google | empty | — | — | — | — | — |
| medium | MiniMax | heuristic | minimax/minimax-m4 | MiniMax M4 | 423.25 | agentic | 17 |
| medium | xAI | empty | — | — | — | — | — |
| heavy | Anthropic | empty | — | — | — | — | — |
| heavy | OpenAI | empty | — | — | — | — | — |
| heavy | DeepSeek | heuristic | deepseek/deepseek-v4-pro-0813 | DeepSeek V4 Pro 0813 | 333.73 | agentic | 49 |
| heavy | Kimi | heuristic | moonshotai/kimi-k3.1-pro | Kimi K3.1 Pro | 879.06 | agentic | 25 |
| heavy | Meta | empty | — | — | — | — | — |
| heavy | Qwen | heuristic | qwen/qwen4-max | Qwen4 Max | 618.60 | agentic | 22 |
| heavy | GLM | heuristic | z-ai/glm-5.4 | GLM 5.4 | 629.45 | agentic | 27 |
| heavy | Google | heuristic | google/gemini-4-hydrogen | Gemini 4 Hydrogen | 976.74 | agentic | 9 |
| heavy | MiniMax | empty | — | — | — | — | — |
| heavy | xAI | empty | — | — | — | — | — |

## Overrides file

- Path: `providers/routerai/overrides/opencode-model-router.overrides.jsonc` (rewrite of the same file every run)
- Presets written: 7, cheapest first; `activePreset` = `routerai-glm-flash-ds-flash-pro` (380.62 ₽).
- The provider-registration snippet and the `effort` caveat are comments at the top of the file.

```jsonc
// Generated by the provider-monitor skill — do not edit by hand;
// edit pools.yml and re-run `report` instead.
// Copy over ~/.config/opencode/opencode-model-router.overrides.jsonc
// Prices: RUB per 1M tokens (prompt + completion), snapshot 2026-12-15.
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
// the expensive tier cannot be auto-escalated into. Raise the plugin's
// own escalation cost ceiling (costCeiling.multiple) in the plugin config.
//

// Required provider registration in opencode.jsonc:
//   "meta/muse-ember": {}
//   "minimax/minimax-m4": {}
//   "z-ai/glm-5.3": {}
//   "z-ai/glm-5.3-flash": {}
//   "~anthropic/claude-haiku-latest": {}
//   "~deepseek/deepseek-v4-flash-latest": {}
//   "~deepseek/deepseek-v4-pro-latest": {}
//   "~z-ai/glm-flash-latest": {}

{
  "presets": {
    // 380.62 ₽ per 1M tokens (19.54 fast + 27.35 medium + 333.73 heavy)
    "routerai-glm-flash-ds-flash-pro": {
      "fast": { "model": "routerai/~z-ai/glm-flash-latest", "reasoning": { "effort": "low" }, "costRatio": 1 },
      "medium": { "model": "routerai/~deepseek/deepseek-v4-flash-latest", "reasoning": { "effort": "high" }, "costRatio": 1.4 },
      "heavy": { "model": "routerai/~deepseek/deepseek-v4-pro-latest", "reasoning": { "effort": "high" }, "costRatio": 17.08 }
    },
    // 388.43 ₽ per 1M tokens (27.35 fast + 27.35 medium + 333.73 heavy)
    "routerai-deepseek-flash-pro": {
      "fast": { "model": "routerai/~deepseek/deepseek-v4-flash-latest", "reasoning": { "effort": "low" }, "costRatio": 1 },
      "medium": { "model": "routerai/~deepseek/deepseek-v4-flash-latest", "reasoning": { "effort": "high" }, "costRatio": 1 },
      "heavy": { "model": "routerai/~deepseek/deepseek-v4-pro-latest", "reasoning": { "effort": "high" }, "costRatio": 12.2 }
    },
    // 418.39 ₽ per 1M tokens (19.54 fast + 65.12 medium + 333.73 heavy)
    "routerai-glm-flash-ember-ds-pro": {
      "fast": { "model": "routerai/~z-ai/glm-flash-latest", "reasoning": { "effort": "low" }, "costRatio": 1 },
      "medium": { "model": "routerai/meta/muse-ember", "reasoning": { "effort": "high" }, "costRatio": 3.33 },
      "heavy": { "model": "routerai/~deepseek/deepseek-v4-pro-latest", "reasoning": { "effort": "high" }, "costRatio": 17.08 }
    },
    // 418.39 ₽ per 1M tokens (19.54 fast + 65.12 medium + 333.73 heavy)
    "routerai-glm-haiku-ds": {
      "fast": { "model": "routerai/~z-ai/glm-flash-latest", "reasoning": { "effort": "low" }, "costRatio": 1 },
      "medium": { "model": "routerai/~anthropic/claude-haiku-latest", "reasoning": { "effort": "high" }, "costRatio": 3.33 },
      "heavy": { "model": "routerai/~deepseek/deepseek-v4-pro-latest", "reasoning": { "effort": "high" }, "costRatio": 17.08 }
    },
    // 470.14 ₽ per 1M tokens (19.54 fast + 27.35 medium + 423.25 heavy)
    "routerai-flash-ds-minimax": {
      "fast": { "model": "routerai/z-ai/glm-5.3-flash", "reasoning": { "effort": "low" }, "costRatio": 1 },
      "medium": { "model": "routerai/~deepseek/deepseek-v4-flash-latest", "reasoning": { "effort": "high" }, "costRatio": 1.4 },
      "heavy": { "model": "routerai/minimax/minimax-m4", "reasoning": { "effort": "high" }, "costRatio": 21.66 }
    },
    // 507.91 ₽ per 1M tokens (19.54 fast + 65.12 medium + 423.25 heavy)
    "routerai-glm-flash-ember-minimax": {
      "fast": { "model": "routerai/~z-ai/glm-flash-latest", "reasoning": { "effort": "low" }, "costRatio": 1 },
      "medium": { "model": "routerai/meta/muse-ember", "reasoning": { "effort": "high" }, "costRatio": 3.33 },
      "heavy": { "model": "routerai/minimax/minimax-m4", "reasoning": { "effort": "high" }, "costRatio": 21.66 }
    },
    // 653.95 ₽ per 1M tokens (19.54 fast + 211.16 medium + 423.25 heavy)
    "routerai-flash-glm-minimax": {
      "fast": { "model": "routerai/z-ai/glm-5.3-flash", "reasoning": { "effort": "low" }, "costRatio": 1 },
      "medium": { "model": "routerai/z-ai/glm-5.3", "reasoning": { "effort": "high" }, "costRatio": 10.81 },
      "heavy": { "model": "routerai/minimax/minimax-m4", "reasoning": { "effort": "high" }, "costRatio": 21.66 }
    }
  },
  "activePreset": "routerai-glm-flash-ds-flash-pro",
  "activeMode": "quality"
}
```

## Data quality

- Chat models stored: 309
- Models selected (preset or matrix): 17
- Cells filled: 15 / 30
- Cells empty: 15
- Unresolved overrides: 0
- Distinct snapshot days on record: 8

Gaps — no model of that class under that tier's cap (fast 500.00, medium 500.00, heavy 1000.00 ₽):

- Anthropic: no medium, heavy
- OpenAI: no medium, heavy
- DeepSeek: no medium
- Kimi: no fast, medium
- Meta: no medium, heavy
- GLM: no medium
- Google: no medium
- MiniMax: no heavy
- xAI: no fast, medium, heavy

