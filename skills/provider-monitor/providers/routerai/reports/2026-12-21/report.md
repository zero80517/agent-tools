# RouterAI model prices — 2026-12-21

- Day (latest snapshot): **2026-12-21**
- Source: https://routerai.ru/api/v1/models
- Rates: RUB per 1M tokens (currency per RouterAI docs, no FX conversion)
- Cost ceiling (preset pools, per tier): fast 500.00, medium 500.00, heavy 1000.00 ₽ per 1M tokens, sum of prompt + completion
- Matrix ceiling (per tier): fast 500.00, medium 500.00, heavy 1000.00 ₽ per 1M tokens
- Ranking source: https://arena.ai/leaderboard/agent — Agent Arena Index (snapshot 2026-12-23)
- Source of truth:
  - routerai.ru/llms-full.txt ~7655: list_models gives ₽ per 1M tokens; get_model / list_model_endpoints give ₽ per pricing_units unit
  - routerai.ru/llms-full.txt ~841: pricing = ₽ for this provider
  - cross-check: aion-labs/aion-2.0 pricing.prompt 8.6783632e-05 × 1e6 = 86.78 ₽, matching the ₽/1M figure published for that model
- Snapshot days on record: 9
- Catalogue: 642 entries fetched, 311 chat models stored, 331 non-chat kept in `data/raw/` only

## Cell format

A cell is filled by the **best Agent Arena Index rank of the right class at or below that tier's matrix cap (fast 500.00, medium 500.00, heavy 1000.00 ₽)** (prompt + completion). Class is declared per provider in the shared `data/model_tiers.json` (`tier_keywords` + `provider_tiers`); a model is eligible only when it has an Agent Arena contender row, and legacy/excluded families never fill a cell.

- `<model>` is the catalogue name with the vendor prefix stripped (e.g. `Claude Haiku 5.5`).
- `<sum>` is that model's sum price, 2 decimals, `₽` per 1M tokens.
- `#rank` is the contender's Agent Arena Index rank; `index` follows in the Alternatives section. Effort (`Max`/`High`/`Low`) is part of a contender's identity, so two efforts of one model compete as two models.
- An empty cell renders as `—`: no Agent Arena-ranked model of that class for that vendor fits under that tier's cap (fast 500.00, medium 500.00, heavy 1000.00 ₽).

## Preset pools — RUB per 1M tokens

| Preset | Models (fast → medium → heavy) | Price | Notes |
|---|---|---|---|
| routerai-glm-flash-ds-flash-pro | fast: GLM 5.3 Flash @low → medium: DeepSeek V4.1 Flash 1214 @high → heavy: DeepSeek V4 Pro 0813 @high | 460.32 | DeepSeek V4 Flash as medium tier is solid: it does not drop connections and reasons well. (2026-12-08) |
| routerai-deepseek-flash-pro | fast: DeepSeek V4.1 Flash 1214 @low → medium: DeepSeek V4.1 Flash 1214 @high → heavy: DeepSeek V4 Pro 0813 @high | 464.73 |  |
| routerai-glm-flash-ember-ds-pro | fast: GLM 5.3 Flash @low → medium: Muse Ember @high → heavy: DeepSeek V4 Pro 0813 @high | 486.68 |  |
| routerai-glm-haiku-ds | fast: GLM 5.3 Flash @low → medium: Claude Haiku 5.5 @high → heavy: DeepSeek V4 Pro 0813 @high | 486.68 | Claude Haiku as medium tier is the weakest link; it reasons noticeably poorly. (2026-12-08) |
| routerai-qwen-ds-minimax | fast: Qwen4 35B A3B @low → medium: DeepSeek V4.1 Flash 1214 @high → heavy: MiniMax M4 @high | 487.31 |  |
| routerai-flash-ds-minimax | fast: GLM 5.3 Flash @low → medium: DeepSeek V4.1 Flash 1214 @high → heavy: MiniMax M4 @high | 496.12 |  |
| routerai-glm-flash-ember-minimax | fast: GLM 5.3 Flash @low → medium: Muse Ember @high → heavy: MiniMax M4 @high | 522.48 |  |
| routerai-flash-glm-minimax | fast: GLM 5.3 Flash @low → medium: GLM 5.3 @high → heavy: MiniMax M4 @high | 668.46 | GLM 5.3 as medium tier is strong, but the provider intermittently drops the connection. (2026-12-08) |

> Price is the sum of the three tiers' sum prices. Each tier has its own ceiling (fast 500.00, medium 500.00, heavy 1000.00 ₽); a tier over its ceiling is flagged OVER CEILING but never blocks `report` — the overrides file is still written.

## Sum (prompt + completion) — RUB per 1M tokens

| Tier | Anthropic | OpenAI | DeepSeek | Kimi | Meta | Qwen | GLM | Google | MiniMax | xAI |
|---|---|---|---|---|---|---|---|---|---|---|
| fast | Claude Haiku 5.5 (65.09, #37) | GPT-6 Luna (65.09, #50) | DeepSeek V4.1 Flash (53.15, #30) | — | — | Qwen3.8 Flash (67.26, #60) | GLM 5.3 Flash (34.32, #57) | Gemini 3.8 Flash (488.16, #40) | MiniMax M3.1 Flash (74.04, #64) | — |
| medium | — | — | — | — | — | Qwen4 35B A3B (25.51, #52) | — | — | MiniMax M4 (423.07, #22) | — |
| heavy | — | — | — | Kimi K3.1 Pro (878.68, #29) | — | Qwen4 Max (618.33, #28) | GLM 5.4 (629.18, #34) | Gemini 4 Hydrogen (976.32, #12) | — | — |

> Each cell is `model (sum, #rank)`. Sum is rounded once from the raw per-token prices. Full picks, Agent Arena Index and priced alternatives are under `## Alternatives`.

## Alternatives

### Anthropic

- **fast** — Claude Haiku 5.5 High — 65.09 ₽ — index 1111.4 — #37

- **medium** — Empty — cheapest over budget: Claude Sonnet 5 1301.75 ₽

- **heavy** — Empty — cheapest over budget: Claude Opus 5.5 2603.51 ₽


### OpenAI

- **fast** — GPT-6 Luna Max — 65.09 ₽ — index 1092.0 — #50
  - GPT-6 Luna Medium — 65.09 ₽ — index 1049.5 — #62
  - GPT-6 Luna Low — 65.09 ₽ — index 1013.3 — #67

- **medium** — Empty — cheapest over budget: GPT-6.1 Terra 650.88 ₽

- **heavy** — Empty — cheapest over budget: GPT-6 Sol 1301.75 ₽


### DeepSeek

- **fast** — DeepSeek V4.1 Flash Max — 53.15 ₽ — index 1153.6 — #30

- **medium** — Empty — no ranked model under 500

- **heavy** — Empty — no ranked model under 1000


### Kimi

- **fast** — Empty — no ranked model under 500

- **medium** — Empty — cheapest over budget: Kimi K3 1723.74 ₽

- **heavy** — Kimi K3.1 Pro Max — 878.68 ₽ — index 1155.8 — #29


### Meta

- **fast** — Empty — no ranked model under 500

- **medium** — Empty — cheapest over budget: Muse Spark 1.3 596.64 ₽

- **heavy** — Empty — cheapest over budget: Muse Wonder 2603.51 ₽


### Qwen

- **fast** — Qwen3.8 Flash — 67.26 ₽ — index 1055.6 — #60

- **medium** — Qwen4 35B A3B — 25.51 ₽ — index 1090.4 — #52
  - Qwen3.8 27B — 186.04 ₽ — index 1037.2 — #65
  - Qwen3.7 Plus — 216.96 ₽ — index 962.5 — #74

- **heavy** — Qwen4 Max xHigh — 618.33 ₽ — index 1166.0 — #28
  - Qwen3.8 Max (0902) — 867.84 ₽ — index 1100.0 — #46
  - Qwen3.7 Max — 640.03 ₽ — index 966.8 — #72


### GLM

- **fast** — GLM 5.3 Flash — 34.32 ₽ — index 1069.3 — #57

- **medium** — Empty — no ranked model under 500

- **heavy** — GLM 5.4 Max — 629.18 ₽ — index 1132.2 — #34
  - GLM 5.3 Max — 211.07 ₽ — index 1101.7 — #45
  - GLM 5.2 Max — 256.28 ₽ — index 1079.5 — #55


### Google

- **fast** — Gemini 3.8 Flash High — 488.16 ₽ — index 1105.5 — #40
  - Gemini 3.7 Flash High — 488.16 ₽ — index 1051.3 — #61

- **medium** — Empty — no ranked model under 500

- **heavy** — Gemini 4 Hydrogen xHigh — 976.32 ₽ — index 1264.8 — #12
  - ⚠ Over cap: Gemini 4 Neon 1952.63 (#6) ranks better than this pick but exceeds the heavy ceiling of 1000 ₽


### MiniMax

- **fast** — MiniMax M3.1 Flash — 74.04 ₽ — index 1045.0 — #64

- **medium** — MiniMax M4 — 423.07 ₽ — index 1214.4 — #22
  - MiniMax M3 — 149.70 ₽ — index 953.2 — #75

- **heavy** — Empty — no ranked model under 1000


### xAI

- **fast** — Empty — no ranked model under 500

- **medium** — Empty — cheapest over budget: Grok 4.6 867.84 ₽

- **heavy** — Empty — no ranked model under 1000


## Unranked

Models within their tier's cap (fast 500.00, medium 500.00, heavy 1000.00 ₽) with no Agent Arena contender row — never eligible for a cell:

- deepseek/deepseek-chat — 131.26 ₽ — DeepSeek V3 — tier medium
- deepseek/deepseek-chat-v3-0324 — 135.60 ₽ — DeepSeek V3 0324 — tier medium
- deepseek/deepseek-chat-v3.1 — 130.18 ₽ — DeepSeek V3.1 — tier medium
- deepseek/deepseek-r1-0528 — 287.47 ₽ — R1 0528 — tier heavy
- deepseek/deepseek-v3.1-terminus — 137.77 ₽ — DeepSeek V3.1 Terminus — tier medium
- deepseek/deepseek-v3.1-terminus:exacto — 137.77 ₽ — DeepSeek V3.1 Terminus (exacto) — tier medium
- 💩 deepseek/deepseek-v3.2 — 69.43 ₽ — DeepSeek V3.2 — tier medium
- deepseek/deepseek-v3.2-exp — 73.77 ₽ — DeepSeek V3.2 Exp — tier medium
- deepseek/deepseek-v4-flash — 31.89 ₽ — DeepSeek V4 Flash 0423 — tier fast
- deepseek/deepseek-v4-flash-0731 — 28.64 ₽ — DeepSeek V4 Flash 0731 — tier fast
- deepseek/deepseek-v4-flash-vision-exp — 93.55 ₽ — DeepSeek V4 Flash Vision Exp — tier fast
- deepseek/deepseek-v4-pro — 363.94 ₽ — DeepSeek V4 Pro 0423 — tier heavy
- deepseek/deepseek-v4-pro-0813 — 387.27 ₽ — DeepSeek V4 Pro 0813 — tier heavy
- deepseek/deepseek-v4.1-flash-1017 — 44.80 ₽ — DeepSeek V4.1 Flash 1017 — tier fast
- deepseek/deepseek-v4.1-flash-1214 — 38.73 ₽ — DeepSeek V4.1 Flash 1214 — tier fast
- z-ai/glm-4.5-air — 108.48 ₽ — GLM 4.5 Air — tier heavy
- z-ai/glm-4.6 — 271.20 ₽ — GLM 4.6 — tier heavy
- z-ai/glm-4.6:exacto — 271.20 ₽ — GLM 4.6 (exacto) — tier heavy
- z-ai/glm-4.6v — 130.18 ₽ — GLM 4.6V — tier heavy
- z-ai/glm-4.7 — 233.23 ₽ — GLM 4.7 — tier heavy
- z-ai/glm-4.7-flash — 69.94 ₽ — GLM 4.7 Flash — tier fast
- z-ai/glm-5 — 379.68 ₽ — GLM 5 — tier heavy
- z-ai/glm-5.1 — 534.80 ₽ — GLM 5.1 — tier heavy
- z-ai/glm-5.3-flashx — 193.31 ₽ — GLM 5.3 FlashX — tier fast
- z-ai/glm-5.3-flashx-legal — 175.74 ₽ — GLM 5.3 FlashX Legal — tier fast
- z-ai/glm-5.3-prime — 755.02 ₽ — GLM 5.3 Prime — tier heavy
- z-ai/glm-5v-turbo — 564.09 ₽ — GLM 5V Turbo — tier heavy
- google/gemini-2.5-flash-lite — 54.24 ₽ — Gemini 2.5 Flash Lite — tier fast
- google/gemini-3-flash-preview — 379.68 ₽ — Gemini 3 Flash Preview — tier fast
- google/gemini-3.1-flash-lite — 189.84 ₽ — Gemini 3.1 Flash Lite — tier fast
- google/gemini-3.1-flash-lite-preview — 189.84 ₽ — Gemini 3.1 Flash Lite Preview — tier fast
- google/gemini-3.5-flash-lite — 303.74 ₽ — Gemini 3.5 Flash Lite — tier fast
- google/gemini-3.6-flash — 488.16 ₽ — Gemini 3.6 Flash — tier fast
- google/gemma-2-27b-it — 197.43 ₽ — Gemma 2 27B — tier medium
- google/gemma-3-12b-it — 21.70 ₽ — Gemma 3 12B — tier medium
- google/gemma-3-27b-it — 26.04 ₽ — Gemma 3 27B — tier medium
- google/gemma-3-4b-it — 9.76 ₽ — Gemma 3 4B — tier medium
- google/gemma-4-26b-a4b-it — 23.30 ₽ — Gemma 4 26B A4B — tier medium
- google/gemma-4-31b-it — 55.32 ₽ — Gemma 4 31B — tier medium
- moonshotai/kimi-k2.5 — 325.44 ₽ — Kimi K2.5 — tier medium
- moonshotai/kimi-k2.6 — 451.06 ₽ — Kimi K2.6 — tier medium
- meta-llama/llama-3.1-70b-instruct — 156.21 ₽ — Llama 3.1 70B Instruct — tier medium
- meta-llama/llama-3.1-8b-instruct — 6.51 ₽ — Llama 3.1 8B Instruct — tier medium
- meta-llama/llama-3.2-3b-instruct — 41.22 ₽ — Llama 3.2 3B Instruct — tier medium
- meta-llama/llama-3.3-70b-instruct — 45.56 ₽ — Llama 3.3 70B Instruct — tier medium
- meta-llama/llama-4-maverick — 146.45 ₽ — Llama 4 Maverick — tier medium
- meta-llama/llama-4-scout — 43.39 ₽ — Llama 4 Scout — tier medium
- meta-llama/llama-guard-4-12b — 39.05 ₽ — Llama Guard 4 12B — tier medium
- meta/muse-ember — 65.09 ₽ — Muse Ember — tier fast
- meta/muse-ember-1.1 — 45.56 ₽ — Muse Ember 1.1 — tier fast
- meta/muse-glimmer-1.5 — 162.72 ₽ — Muse Glimmer 1.5 — tier medium
- meta/muse-glimmer-30b — 162.72 ₽ — Muse Glimmer 30B — tier medium
- minimax/minimax-m2.5 — 227.81 ₽ — MiniMax M2.5 — tier medium
- minimax/minimax-m2.7 — 364.49 ₽ — MiniMax M2.7 — tier medium
- openai/gpt-4.1-mini — 216.96 ₽ — GPT-4.1 Mini — tier fast
- openai/gpt-4o-mini — 81.36 ₽ — GPT-4o-mini — tier fast
- openai/gpt-4o-mini-2024-07-18 — 81.36 ₽ — GPT-4o-mini (2024-07-18) — tier fast
- openai/gpt-5.1-codex-mini — 244.08 ₽ — GPT-5.1-Codex-Mini — tier fast
- openai/gpt-5.4-nano — 165.16 ₽ — GPT-5.4 Nano — tier fast
- openai/gpt-5.6-luna — 151.87 ₽ — GPT-5.6 Luna — tier fast
- openai/gpt-5.6-luna-pro — 151.87 ₽ — GPT-5.6 Luna Pro — tier fast
- openai/gpt-6-luna-pro — 65.09 ₽ — GPT-6 Luna Pro — tier fast
- openai/gpt-oss-120b — 22.46 ₽ — gpt-oss-120b — tier medium
- openai/gpt-oss-120b:exacto — 22.46 ₽ — gpt-oss-120b (exacto) — tier medium
- openai/gpt-oss-20b — 15.49 ₽ — gpt-oss-20b — tier medium
- openai/gpt-oss-safeguard-20b — 29.29 ₽ — gpt-oss-safeguard-20b — tier medium
- qwen/qwen-2.5-72b-instruct — 82.44 ₽ — Qwen2.5 72B Instruct — tier medium
- qwen/qwen-2.5-coder-32b-instruct — 252.11 ₽ — Qwen2.5 Coder 32B Instruct — tier medium
- qwen/qwen-plus — 112.82 ₽ — Qwen-Plus — tier medium
- qwen/qwen2.5-vl-72b-instruct — 195.26 ₽ — Qwen2.5 VL 72B Instruct — tier medium
- qwen/qwen3-14b — 39.05 ₽ — Qwen3 14B — tier medium
- qwen/qwen3-235b-a22b-2507 — 69.43 ₽ — Qwen3 235B A22B Instruct 2507 — tier medium
- qwen/qwen3-30b-a3b — 67.26 ₽ — Qwen3 30B A3B — tier medium
- qwen/qwen3-30b-a3b-instruct-2507 — 42.31 ₽ — Qwen3 30B A3B Instruct 2507 — tier medium
- qwen/qwen3-32b — 39.05 ₽ — Qwen3 32B — tier medium
- qwen/qwen3-coder — 141.02 ₽ — Qwen3 Coder 480B A35B — tier medium
- qwen/qwen3-coder-30b-a3b-instruct — 37.97 ₽ — Qwen3 Coder 30B A3B Instruct — tier medium
- qwen/qwen3-coder-flash — 126.92 ₽ — Qwen3 Coder Flash — tier fast
- qwen/qwen3-coder-next — 99.80 ₽ — Qwen3 Coder Next — tier medium
- qwen/qwen3-coder:exacto — 141.02 ₽ — Qwen3 Coder 480B A35B (exacto) — tier medium
- qwen/qwen3-next-80b-a3b-instruct — 129.09 ₽ — Qwen3 Next 80B A3B Instruct — tier medium
- qwen/qwen3-vl-235b-a22b-instruct — 117.16 ₽ — Qwen3 VL 235B A22B Instruct — tier medium
- qwen/qwen3-vl-30b-a3b-instruct — 81.36 ₽ — Qwen3 VL 30B A3B Instruct — tier medium
- qwen/qwen3-vl-8b-instruct — 108.48 ₽ — Qwen3 VL 8B Instruct — tier medium
- qwen/qwen3.5-122b-a10b — 253.84 ₽ — Qwen3.5-122B-A10B — tier medium
- qwen/qwen3.5-27b — 190.38 ₽ — Qwen3.5-27B — tier medium
- qwen/qwen3.5-35b-a3b — 123.67 ₽ — Qwen3.5-35B-A3B — tier medium
- qwen/qwen3.5-397b-a17b — 296.15 ₽ — Qwen3.5 397B A17B — tier medium
- qwen/qwen3.5-9b — 27.12 ₽ — Qwen3.5-9B — tier medium
- qwen/qwen3.5-flash-02-23 — 35.26 ₽ — Qwen3.5-Flash — tier fast
- qwen/qwen3.5-plus-02-15 — 197.43 ₽ — Qwen3.5 Plus 2026-02-15 — tier medium
- qwen/qwen3.5-plus-20260420 — 227.81 ₽ — Qwen3.5 Plus 2026-04-20 — tier medium
- qwen/qwen3.6-27b — 341.71 ₽ — Qwen3.6 27B — tier medium
- qwen/qwen3.6-35b-a3b — 108.48 ₽ — Qwen3.6 35B A3B — tier medium
- qwen/qwen3.6-flash — 142.38 ₽ — Qwen3.6 Flash — tier fast
- qwen/qwen3.6-plus — 246.79 ₽ — Qwen3.6 Plus — tier medium
- qwen/qwen3.7-flash — 17.36 ₽ — Qwen3.7 Flash — tier fast
- qwen/qwen3.8-omni-flash — 67.26 ₽ — Qwen3.8 Omni Flash — tier fast
- x-ai/grok-4.20 — 406.80 ₽ — Grok 4.20 — tier medium
- x-ai/grok-4.20-multi-agent — 406.80 ₽ — Grok 4.20 Multi-Agent — tier medium
- x-ai/grok-4.3 — 447.48 ₽ — Grok 4.3 — tier medium

### Rank-only contenders

Ranked by arena.ai but absent from the RouterAI catalogue, so they have no price and can never fill a cell:

- GPT-6.3 Astra (Max) — #2 — index 1395.2
- Claude Opus 5.6 (High) — #4 — index 1367.5
- Claude Sonnet 5.6 (Max) — #5 — index 1344.1
- GPT-6.3 Astra (Medium) — #8 — index 1312.2
- Gemini Helium (xHigh) — #11 — index 1283.0
- Kimi K3.2 Flash (Max) — #20 — index 1224.2
- Mistral 5 Flash (max) — #31 — index 1149.8
- Hy4.1 Flash (High) — #39 — index 1106.0
- Muse Ember 1.0 (Max) — #41 — index 1102.9
- Muse Ember 1.1 (Max) — #49 — index 1092.3
- Mistral 5 Nano (max) — #54 — index 1084.7
- Hy4 Flash — #59 — index 1057.4
- Spark-X2.6 — #76 — index 936.0

## Notes

- heavy / Google — Over cap: Gemini 4 Neon 1952.63 (#6) ranks better than this pick but exceeds the heavy ceiling of 1000 ₽

## Charts

- `charts.html` — the only chart artifact: interactive preset charts plus two index-vs-price scatter panels (matrix picks; matrix picks + the `## Alternatives` models). Points are positioned by the Agent Arena Index and coloured by vendor; the dashed frontier is computed over matrix picks only.
- A shared fast/medium/heavy filter grays out non-selected tiers on both scatter panels without removing any dot; unchecked-all shows everything.

## Changes since previous snapshot

Comparing **2026-12-15** → **2026-12-21**. Only models selected by a preset or a matrix cell are compared; the rest of the 311 stored models is catalogue churn, not a price signal.

### New selected models

- none

### Removed selected models

- none

### Price changes

- `anthropic/claude-haiku-5.5` output: 54.26 → 54.24 (down 0.04%)
- `anthropic/claude-haiku-5.5` sum: 65.12 → 65.09 (down 0.05%)
- `deepseek/deepseek-v4-pro-0813` input: 83.43 → 83.53 (up 0.12%)
- `deepseek/deepseek-v4-pro-0813` output: 250.29 → 303.74 (up 21.36%)
- `deepseek/deepseek-v4-pro-0813` sum: 333.73 → 387.27 (up 16.04%)
- `deepseek/deepseek-v4.1-flash` input: 22.79 → 22.78 (down 0.04%)
- `deepseek/deepseek-v4.1-flash` output: 30.39 → 30.37 (down 0.07%)
- `deepseek/deepseek-v4.1-flash` sum: 53.18 → 53.15 (down 0.06%)
- `deepseek/deepseek-v4.1-flash-1214` input: 12.15 → 5.32 (down 56.21%)
- `deepseek/deepseek-v4.1-flash-1214` output: 15.19 → 33.41 (up 119.95%)
- `deepseek/deepseek-v4.1-flash-1214` sum: 27.35 → 38.73 (up 41.61%)
- `google/gemini-3.8-flash` input: 81.39 → 81.36 (down 0.04%)
- `google/gemini-3.8-flash` output: 406.97 → 406.80 (down 0.04%)
- `google/gemini-3.8-flash` sum: 488.37 → 488.16 (down 0.04%)
- `google/gemini-4-hydrogen` input: 162.79 → 162.72 (down 0.04%)
- `google/gemini-4-hydrogen` output: 813.95 → 813.60 (down 0.04%)
- `google/gemini-4-hydrogen` sum: 976.74 → 976.32 (down 0.04%)
- `meta/muse-ember` output: 54.26 → 54.24 (down 0.04%)
- `meta/muse-ember` sum: 65.12 → 65.09 (down 0.05%)
- `minimax/minimax-m3.1-flash` input: 16.28 → 14.81 (down 9.03%)
- `minimax/minimax-m3.1-flash` output: 65.12 → 59.23 (down 9.04%)
- `minimax/minimax-m3.1-flash` sum: 81.39 → 74.04 (down 9.03%)
- `minimax/minimax-m4` input: 86.82 → 86.78 (down 0.05%)
- `minimax/minimax-m4` output: 336.43 → 336.29 (down 0.04%)
- `minimax/minimax-m4` sum: 423.25 → 423.07 (down 0.04%)
- `moonshotai/kimi-k3.1-pro` input: 146.51 → 146.45 (down 0.04%)
- `moonshotai/kimi-k3.1-pro` output: 732.55 → 732.24 (down 0.04%)
- `moonshotai/kimi-k3.1-pro` sum: 879.06 → 878.68 (down 0.04%)
- `openai/gpt-6-luna` output: 54.26 → 54.24 (down 0.04%)
- `openai/gpt-6-luna` sum: 65.12 → 65.09 (down 0.05%)
- `qwen/qwen3.8-flash` input: 16.28 → 16.27 (down 0.06%)
- `qwen/qwen3.8-flash` output: 51.01 → 50.99 (down 0.04%)
- `qwen/qwen3.8-flash` sum: 67.29 → 67.26 (down 0.04%)
- `qwen/qwen4-35b-a3b` input: 3.65 → 3.64 (down 0.27%)
- `qwen/qwen4-35b-a3b` output: 21.88 → 21.87 (down 0.05%)
- `qwen/qwen4-35b-a3b` sum: 25.53 → 25.51 (down 0.08%)
- `qwen/qwen4-max` input: 154.65 → 154.58 (down 0.05%)
- `qwen/qwen4-max` output: 463.95 → 463.75 (down 0.04%)
- `qwen/qwen4-max` sum: 618.60 → 618.33 (down 0.04%)
- `z-ai/glm-5.3` input: 10.61 → 10.60 (down 0.09%)
- `z-ai/glm-5.3` output: 200.56 → 200.47 (down 0.04%)
- `z-ai/glm-5.3` sum: 211.16 → 211.07 (down 0.04%)
- `z-ai/glm-5.3-flash` input: 5.41 → 6.38 (up 17.93%)
- `z-ai/glm-5.3-flash` output: 14.13 → 27.94 (up 97.74%)
- `z-ai/glm-5.3-flash` sum: 19.54 → 34.32 (up 75.64%)
- `z-ai/glm-5.4` input: 151.94 → 151.87 (down 0.05%)
- `z-ai/glm-5.4` output: 477.52 → 477.31 (down 0.04%)
- `z-ai/glm-5.4` sum: 629.45 → 629.18 (down 0.04%)

## Intraday reprices (same day)

None recorded.

## Selection audit

Every matrix cell with its source: `heuristic` (newest Arena-ranked model of the class), `override` (`tiers.yml`), `unresolved` (bad override id) or `empty`. `Arena board`/`Arena rank` show which board the pick was scored on.

| Tier | Vendor | Source | Resolved id | Model | ₽ sum | Arena board | Arena rank |
|---|---|---|---|---|---|---|---|
| fast | Anthropic | heuristic | anthropic/claude-haiku-5.5 | Claude Haiku 5.5 | 65.09 | agentic | 37 |
| fast | OpenAI | heuristic | openai/gpt-6-luna | GPT-6 Luna | 65.09 | agentic | 50 |
| fast | DeepSeek | heuristic | deepseek/deepseek-v4.1-flash | DeepSeek V4.1 Flash | 53.15 | agentic | 30 |
| fast | Kimi | empty | — | — | — | — | — |
| fast | Meta | empty | — | — | — | — | — |
| fast | Qwen | heuristic | qwen/qwen3.8-flash | Qwen3.8 Flash | 67.26 | agentic | 60 |
| fast | GLM | heuristic | z-ai/glm-5.3-flash | GLM 5.3 Flash | 34.32 | agentic | 57 |
| fast | Google | heuristic | google/gemini-3.8-flash | Gemini 3.8 Flash | 488.16 | agentic | 40 |
| fast | MiniMax | heuristic | minimax/minimax-m3.1-flash | MiniMax M3.1 Flash | 74.04 | agentic | 64 |
| fast | xAI | empty | — | — | — | — | — |
| medium | Anthropic | empty | — | — | — | — | — |
| medium | OpenAI | empty | — | — | — | — | — |
| medium | DeepSeek | empty | — | — | — | — | — |
| medium | Kimi | empty | — | — | — | — | — |
| medium | Meta | empty | — | — | — | — | — |
| medium | Qwen | heuristic | qwen/qwen4-35b-a3b | Qwen4 35B A3B | 25.51 | agentic | 52 |
| medium | GLM | empty | — | — | — | — | — |
| medium | Google | empty | — | — | — | — | — |
| medium | MiniMax | heuristic | minimax/minimax-m4 | MiniMax M4 | 423.07 | agentic | 22 |
| medium | xAI | empty | — | — | — | — | — |
| heavy | Anthropic | empty | — | — | — | — | — |
| heavy | OpenAI | empty | — | — | — | — | — |
| heavy | DeepSeek | empty | — | — | — | — | — |
| heavy | Kimi | heuristic | moonshotai/kimi-k3.1-pro | Kimi K3.1 Pro | 878.68 | agentic | 29 |
| heavy | Meta | empty | — | — | — | — | — |
| heavy | Qwen | heuristic | qwen/qwen4-max | Qwen4 Max | 618.33 | agentic | 28 |
| heavy | GLM | heuristic | z-ai/glm-5.4 | GLM 5.4 | 629.18 | agentic | 34 |
| heavy | Google | heuristic | google/gemini-4-hydrogen | Gemini 4 Hydrogen | 976.32 | agentic | 12 |
| heavy | MiniMax | empty | — | — | — | — | — |
| heavy | xAI | empty | — | — | — | — | — |

## Overrides file

- Path: `providers/routerai/overrides/opencode-model-router.overrides.jsonc` (rewrite of the same file every run)
- Presets written: 8, cheapest first; `activePreset` = `routerai-glm-flash-ds-flash-pro` (460.32 ₽).
- The provider-registration snippet and the `effort` caveat are comments at the top of the file.

```jsonc
// Generated by the provider-monitor skill — do not edit by hand;
// edit pools.yml and re-run `report` instead.
// Copy over ~/.config/opencode/opencode-model-router.overrides.jsonc
// Prices: RUB per 1M tokens (prompt + completion), snapshot 2026-12-21.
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
//   "qwen/qwen4-35b-a3b": {}
//   "z-ai/glm-5.3": {}
//   "z-ai/glm-5.3-flash": {}
//   "~anthropic/claude-haiku-latest": {}
//   "~deepseek/deepseek-v4-flash-latest": {}
//   "~deepseek/deepseek-v4-pro-latest": {}
//   "~z-ai/glm-flash-latest": {}

{
  "presets": {
    // 460.32 ₽ per 1M tokens (34.32 fast + 38.73 medium + 387.27 heavy)
    "routerai-glm-flash-ds-flash-pro": {
      "fast": { "model": "routerai/~z-ai/glm-flash-latest", "reasoning": { "effort": "low" }, "costRatio": 1 },
      "medium": { "model": "routerai/~deepseek/deepseek-v4-flash-latest", "reasoning": { "effort": "high" }, "costRatio": 1.13 },
      "heavy": { "model": "routerai/~deepseek/deepseek-v4-pro-latest", "reasoning": { "effort": "high" }, "costRatio": 11.28 }
    },
    // 464.73 ₽ per 1M tokens (38.73 fast + 38.73 medium + 387.27 heavy)
    "routerai-deepseek-flash-pro": {
      "fast": { "model": "routerai/~deepseek/deepseek-v4-flash-latest", "reasoning": { "effort": "low" }, "costRatio": 1 },
      "medium": { "model": "routerai/~deepseek/deepseek-v4-flash-latest", "reasoning": { "effort": "high" }, "costRatio": 1 },
      "heavy": { "model": "routerai/~deepseek/deepseek-v4-pro-latest", "reasoning": { "effort": "high" }, "costRatio": 10 }
    },
    // 486.68 ₽ per 1M tokens (34.32 fast + 65.09 medium + 387.27 heavy)
    "routerai-glm-flash-ember-ds-pro": {
      "fast": { "model": "routerai/~z-ai/glm-flash-latest", "reasoning": { "effort": "low" }, "costRatio": 1 },
      "medium": { "model": "routerai/meta/muse-ember", "reasoning": { "effort": "high" }, "costRatio": 1.9 },
      "heavy": { "model": "routerai/~deepseek/deepseek-v4-pro-latest", "reasoning": { "effort": "high" }, "costRatio": 11.28 }
    },
    // 486.68 ₽ per 1M tokens (34.32 fast + 65.09 medium + 387.27 heavy)
    "routerai-glm-haiku-ds": {
      "fast": { "model": "routerai/~z-ai/glm-flash-latest", "reasoning": { "effort": "low" }, "costRatio": 1 },
      "medium": { "model": "routerai/~anthropic/claude-haiku-latest", "reasoning": { "effort": "high" }, "costRatio": 1.9 },
      "heavy": { "model": "routerai/~deepseek/deepseek-v4-pro-latest", "reasoning": { "effort": "high" }, "costRatio": 11.28 }
    },
    // 487.31 ₽ per 1M tokens (25.51 fast + 38.73 medium + 423.07 heavy)
    "routerai-qwen-ds-minimax": {
      "fast": { "model": "routerai/qwen/qwen4-35b-a3b", "reasoning": { "effort": "low" }, "costRatio": 1 },
      "medium": { "model": "routerai/~deepseek/deepseek-v4-flash-latest", "reasoning": { "effort": "high" }, "costRatio": 1.52 },
      "heavy": { "model": "routerai/minimax/minimax-m4", "reasoning": { "effort": "high" }, "costRatio": 16.58 }
    },
    // 496.12 ₽ per 1M tokens (34.32 fast + 38.73 medium + 423.07 heavy)
    "routerai-flash-ds-minimax": {
      "fast": { "model": "routerai/z-ai/glm-5.3-flash", "reasoning": { "effort": "low" }, "costRatio": 1 },
      "medium": { "model": "routerai/~deepseek/deepseek-v4-flash-latest", "reasoning": { "effort": "high" }, "costRatio": 1.13 },
      "heavy": { "model": "routerai/minimax/minimax-m4", "reasoning": { "effort": "high" }, "costRatio": 12.33 }
    },
    // 522.48 ₽ per 1M tokens (34.32 fast + 65.09 medium + 423.07 heavy)
    "routerai-glm-flash-ember-minimax": {
      "fast": { "model": "routerai/~z-ai/glm-flash-latest", "reasoning": { "effort": "low" }, "costRatio": 1 },
      "medium": { "model": "routerai/meta/muse-ember", "reasoning": { "effort": "high" }, "costRatio": 1.9 },
      "heavy": { "model": "routerai/minimax/minimax-m4", "reasoning": { "effort": "high" }, "costRatio": 12.33 }
    },
    // 668.46 ₽ per 1M tokens (34.32 fast + 211.07 medium + 423.07 heavy)
    "routerai-flash-glm-minimax": {
      "fast": { "model": "routerai/z-ai/glm-5.3-flash", "reasoning": { "effort": "low" }, "costRatio": 1 },
      "medium": { "model": "routerai/z-ai/glm-5.3", "reasoning": { "effort": "high" }, "costRatio": 6.15 },
      "heavy": { "model": "routerai/minimax/minimax-m4", "reasoning": { "effort": "high" }, "costRatio": 12.33 }
    }
  },
  "activePreset": "routerai-glm-flash-ds-flash-pro",
  "activeMode": "quality"
}
```

## Data quality

- Chat models stored: 311
- Models selected (preset or matrix): 17
- Cells filled: 13 / 30
- Cells empty: 17
- Unresolved overrides: 0
- Distinct snapshot days on record: 9

Gaps — no model of that class under that tier's cap (fast 500.00, medium 500.00, heavy 1000.00 ₽):

- Anthropic: no medium, heavy
- OpenAI: no medium, heavy
- DeepSeek: no medium, heavy
- Kimi: no fast, medium
- Meta: no fast, medium, heavy
- GLM: no medium
- Google: no medium
- MiniMax: no heavy
- xAI: no fast, medium, heavy

