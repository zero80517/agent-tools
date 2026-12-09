# RouterAI model prices — 2026-12-09

- Day (latest snapshot): **2026-12-09**
- Source: https://routerai.ru/api/v1/models
- Rates: RUB per 1M tokens (currency per RouterAI docs, no FX conversion)
- Cost ceiling (preset pools, per tier): fast 500.00, medium 500.00, heavy 1000.00 ₽ per 1M tokens, sum of prompt + completion
- Matrix ceiling (per tier): fast 500.00, medium 500.00, heavy 1000.00 ₽ per 1M tokens
- Ranking source: https://arena.ai/leaderboard/agent — Agent Arena Index (snapshot 2026-12-04)
- Source of truth:
  - routerai.ru/llms-full.txt ~7655: list_models gives ₽ per 1M tokens; get_model / list_model_endpoints give ₽ per pricing_units unit
  - routerai.ru/llms-full.txt ~841: pricing = ₽ for this provider
  - cross-check: aion-labs/aion-2.0 pricing.prompt 8.715148e-05 × 1e6 = 87.15 ₽, matching the ₽/1M figure published for that model
- Snapshot days on record: 6
- Catalogue: 628 entries fetched, 315 chat models stored, 313 non-chat kept in `data/raw/` only

## Cell format

A cell is filled by the **best Agent Arena Index rank of the right class at or below that tier's matrix cap (fast 500.00, medium 500.00, heavy 1000.00 ₽)** (prompt + completion). Class is declared per provider in `config.json` (`provider_tiers`); a model is eligible only when it has an Agent Arena contender row, and legacy/excluded families never fill a cell.

- `<model>` is the catalogue name with the vendor prefix stripped (e.g. `Claude Haiku 5.5`).
- `<sum>` is that model's sum price, 2 decimals, `₽` per 1M tokens.
- `#rank` is the contender's Agent Arena Index rank; `index` follows in the Alternatives section. Effort (`Max`/`High`/`Low`) is part of a contender's identity, so two efforts of one model compete as two models.
- An empty cell renders as `—`: no Agent Arena-ranked model of that class for that vendor fits under that tier's cap (fast 500.00, medium 500.00, heavy 1000.00 ₽).

## Preset pools — RUB per 1M tokens

| Preset | Models (fast → medium → heavy) | Price | Notes |
|---|---|---|---|
| glm-flash-ember-minimax | fast: GLM 5.3 Flash @low → medium: Muse Ember @high → heavy: MiniMax M4 @high | 508.26 |  |
| flash-glm-minimax | fast: GLM 5.3 Flash @low → medium: GLM 5.3 @high → heavy: MiniMax M4 @high | 594.30 | GLM 5.3 as medium tier is strong, but the provider intermittently drops the connection. (2026-12-08) |
| glm-flash-ds-flash-pro | fast: GLM 5.3 Flash @low → medium: DeepSeek V4.1 Flash 1017 @high → heavy: DeepSeek V4 Pro 0813 @high | 646.40 | DeepSeek V4 Flash as medium tier is solid: it does not drop connections and reasons well. (2026-12-08) |
| deepseek-flash-pro | fast: DeepSeek V4.1 Flash 1017 @low → medium: DeepSeek V4.1 Flash 1017 @high → heavy: DeepSeek V4 Pro 0813 @high | 661.91 |  |
| glm-flash-ember-ds-pro | fast: GLM 5.3 Flash @low → medium: Muse Ember @high → heavy: DeepSeek V4 Pro 0813 @high | 678.21 |  |
| glm-haiku-ds | fast: GLM 5.3 Flash @low → medium: Claude Haiku 5.5 @high → heavy: DeepSeek V4 Pro 0813 @high | 678.21 | Claude Haiku as medium tier is the weakest link; it reasons noticeably poorly. (2026-12-08) |

> Price is the sum of the three tiers' sum prices. Each tier has its own ceiling (fast 500.00, medium 500.00, heavy 1000.00 ₽); a tier over its ceiling is flagged OVER CEILING but never blocks `report` — the overrides file is still written.

## Sum (prompt + completion) — RUB per 1M tokens

| Tier | Anthropic | OpenAI | DeepSeek | Kimi | Meta | Qwen | GLM | Google | MiniMax | xAI |
|---|---|---|---|---|---|---|---|---|---|---|
| fast | Claude Haiku 5.5 (65.36, #34) | GPT-6 Luna (65.36, #38) | DeepSeek V4.1 Flash (67.11, #35) | — | Muse Ember (65.36, #40) | Qwen3.8 Flash (53.92, #59) | GLM 5.3 Flash (18.04, #55) | Gemini 3.8 Flash (490.23, #28) | MiniMax M3.1 Flash (71.49, #56) | — |
| medium | — | — | — | — | — | Qwen4 35B A3B (35.84, #46) | — | — | MiniMax M4 (424.86, #17) | — |
| heavy | — | — | DeepSeek V4 Pro 0813 (594.81, #49) | Kimi K3.1 Pro (909.97, #25) | — | Qwen4 Max (620.95, #22) | GLM 5.4 (566.48, #27) | Gemini 4 Hydrogen (980.45, #9) | — | — |

> Each cell is `model (sum, #rank)`. Sum is rounded once from the raw per-token prices. Full picks, Agent Arena Index and priced alternatives are under `## Alternatives`.

## Alternatives

### Anthropic

- **fast** — Claude Haiku 5.5 High — 65.36 ₽ — index 1101.8 — #34

- **medium** — Empty — cheapest over budget: Claude Sonnet 5 1307.27 ₽

- **heavy** — Empty — cheapest over budget: Claude Opus 5.5 2614.54 ₽


### OpenAI

- **fast** — GPT-6 Luna Max — 65.36 ₽ — index 1098.8 — #38
  - GPT-6 Luna Medium — 65.36 ₽ — index 1060.5 — #52
  - GPT-5.6 Luna xHigh — 152.52 ₽ — index 1048.8 — #54
  - GPT-6 Luna Low — 65.36 ₽ — index 1015.1 — #61

- **medium** — Empty — cheapest over budget: GPT-6.1 Terra 653.64 ₽

- **heavy** — Empty — cheapest over budget: GPT-6 Sol 1307.27 ₽


### DeepSeek

- **fast** — DeepSeek V4.1 Flash Max — 67.11 ₽ — index 1101.3 — #35

- **medium** — Empty — no ranked model under 500

- **heavy** — DeepSeek V4 Pro 0813 High — 594.81 ₽ — index 1073.4 — #49


### Kimi

- **fast** — Empty — no ranked model under 500

- **medium** — Empty — cheapest over budget: Kimi K3 1236.46 ₽

- **heavy** — Kimi K3.1 Pro Max — 909.97 ₽ — index 1145.8 — #25


### Meta

- **fast** — Muse Ember Max — 65.36 ₽ — index 1096.0 — #40

- **medium** — Empty — cheapest over budget: Muse Spark 1.3 599.17 ₽

- **heavy** — Empty — cheapest over budget: Muse Wonder 2614.54 ₽


### Qwen

- **fast** — Qwen3.8 Flash — 53.92 ₽ — index 1038.2 — #59

- **medium** — Qwen4 35B A3B — 35.84 ₽ — index 1086.5 — #46
  - Qwen3.8 27B — 133.45 ₽ — index 1030.7 — #60
  - Qwen3.7 Plus — 120.01 ₽ — index 992.8 — #66

- **heavy** — Qwen4 Max xHigh — 620.95 ₽ — index 1170.9 — #22
  - Qwen3.8 Max (0902) — 871.51 ₽ — index 1087.8 — #44
  - Qwen3.7 Max — 642.74 ₽ — index 994.9 — #65


### GLM

- **fast** — GLM 5.3 Flash — 18.04 ₽ — index 1047.5 — #55

- **medium** — Empty — no ranked model under 500

- **heavy** — GLM 5.4 Max — 566.48 ₽ — index 1130.1 — #27
  - GLM 5.3 Max — 151.40 ₽ — index 1095.5 — #41
  - GLM 5.2 Max — 257.37 ₽ — index 1086.7 — #45


### Google

- **fast** — Gemini 3.8 Flash High — 490.23 ₽ — index 1119.6 — #28
  - Gemini 3.7 Flash High — 490.23 ₽ — index 1059.6 — #53

- **medium** — Empty — no ranked model under 500

- **heavy** — Gemini 4 Hydrogen xHigh — 980.45 ₽ — index 1261.6 — #9
  - ⚠ Over cap: Gemini 4 Neon 1960.91 (#3) ranks better than this pick but exceeds the heavy ceiling of 1000 ₽


### MiniMax

- **fast** — MiniMax M3.1 Flash — 71.49 ₽ — index 1043.2 — #56

- **medium** — MiniMax M4 — 424.86 ₽ — index 1193.5 — #17
  - MiniMax M3 — 129.64 ₽ — index 970.0 — #70

- **heavy** — Empty — no ranked model under 1000


### xAI

- **fast** — Empty — no ranked model under 500

- **medium** — Empty — cheapest over budget: Grok 4.6 871.51 ₽

- **heavy** — Empty — no ranked model under 1000


## Unranked

Models within their tier's cap (fast 500.00, medium 500.00, heavy 1000.00 ₽) with no Agent Arena contender row — never eligible for a cell:

- deepseek/deepseek-chat — 131.82 ₽ — DeepSeek V3 — tier medium
- deepseek/deepseek-chat-v3-0324 — 136.17 ₽ — DeepSeek V3 0324 — tier medium
- deepseek/deepseek-chat-v3.1 — 130.73 ₽ — DeepSeek V3.1 — tier medium
- deepseek/deepseek-r1-0528 — 288.69 ₽ — R1 0528 — tier heavy
- deepseek/deepseek-v3.1-terminus — 138.35 ₽ — DeepSeek V3.1 Terminus — tier medium
- deepseek/deepseek-v3.1-terminus:exacto — 138.35 ₽ — DeepSeek V3.1 Terminus (exacto) — tier medium
- 💩 deepseek/deepseek-v3.2 — 69.72 ₽ — DeepSeek V3.2 — tier medium
- deepseek/deepseek-v3.2-exp — 74.08 ₽ — DeepSeek V3.2 Exp — tier medium
- deepseek/deepseek-v4-flash — 32.03 ₽ — DeepSeek V4 Flash 0423 — tier fast
- deepseek/deepseek-v4-flash-0731 — 28.76 ₽ — DeepSeek V4 Flash 0731 — tier fast
- deepseek/deepseek-v4-flash-vision-exp — 93.95 ₽ — DeepSeek V4 Flash Vision Exp — tier fast
- deepseek/deepseek-v4-pro — 365.56 ₽ — DeepSeek V4 Pro 0423 — tier heavy
- deepseek/deepseek-v4.1-flash-1017 — 33.55 ₽ — DeepSeek V4.1 Flash 1017 — tier fast
- z-ai/glm-4.5 — 305.03 ₽ — GLM 4.5 — tier heavy
- z-ai/glm-4.5-air — 108.94 ₽ — GLM 4.5 Air — tier heavy
- z-ai/glm-4.5v — 261.45 ₽ — GLM 4.5V — tier heavy
- z-ai/glm-4.6 — 272.35 ₽ — GLM 4.6 — tier heavy
- z-ai/glm-4.6:exacto — 272.35 ₽ — GLM 4.6 (exacto) — tier heavy
- z-ai/glm-4.6v — 130.73 ₽ — GLM 4.6V — tier heavy
- z-ai/glm-4.7 — 234.22 ₽ — GLM 4.7 — tier heavy
- z-ai/glm-4.7-flash — 50.17 ₽ — GLM 4.7 Flash — tier fast
- z-ai/glm-5 — 274.53 ₽ — GLM 5 — tier heavy
- z-ai/glm-5-turbo — 566.48 ₽ — GLM 5 Turbo — tier heavy
- z-ai/glm-5.1 — 423.77 ₽ — GLM 5.1 — tier heavy
- z-ai/glm-5.3-flashx — 194.13 ₽ — GLM 5.3 FlashX — tier fast
- z-ai/glm-5.3-flashx-legal — 176.48 ₽ — GLM 5.3 FlashX Legal — tier fast
- z-ai/glm-5.3-prime — 758.22 ₽ — GLM 5.3 Prime — tier heavy
- z-ai/glm-5v-turbo — 566.48 ₽ — GLM 5V Turbo — tier heavy
- google/gemini-2.5-flash-lite — 54.47 ₽ — Gemini 2.5 Flash Lite — tier fast
- google/gemini-3-flash-preview — 381.29 ₽ — Gemini 3 Flash Preview — tier fast
- google/gemini-3.1-flash-lite — 190.64 ₽ — Gemini 3.1 Flash Lite — tier fast
- google/gemini-3.1-flash-lite-preview — 190.64 ₽ — Gemini 3.1 Flash Lite Preview — tier fast
- google/gemini-3.5-flash-lite — 305.03 ₽ — Gemini 3.5 Flash Lite — tier fast
- google/gemini-3.6-flash — 490.23 ₽ — Gemini 3.6 Flash — tier fast
- google/gemma-2-27b-it — 141.62 ₽ — Gemma 2 27B — tier medium
- google/gemma-3-12b-it — 21.79 ₽ — Gemma 3 12B — tier medium
- google/gemma-3-27b-it — 26.15 ₽ — Gemma 3 27B — tier medium
- google/gemma-3-4b-it — 9.80 ₽ — Gemma 3 4B — tier medium
- google/gemma-4-26b-a4b-it — 22.04 ₽ — Gemma 4 26B A4B — tier medium
- google/gemma-4-31b-it — 42.70 ₽ — Gemma 4 31B — tier medium
- moonshotai/kimi-k2.5 — 326.82 ₽ — Kimi K2.5 — tier medium
- moonshotai/kimi-k2.6 — 323.55 ₽ — Kimi K2.6 — tier medium
- moonshotai/kimi-k2.7-code — 392.18 ₽ — Kimi K2.7 Code — tier medium
- meta-llama/llama-3.1-70b-instruct — 156.87 ₽ — Llama 3.1 70B Instruct — tier medium
- meta-llama/llama-3.1-8b-instruct — 6.54 ₽ — Llama 3.1 8B Instruct — tier medium
- meta-llama/llama-3.2-3b-instruct — 41.40 ₽ — Llama 3.2 3B Instruct — tier medium
- meta-llama/llama-3.3-70b-instruct — 45.75 ₽ — Llama 3.3 70B Instruct — tier medium
- meta-llama/llama-4-maverick — 147.07 ₽ — Llama 4 Maverick — tier medium
- meta-llama/llama-4-scout — 43.58 ₽ — Llama 4 Scout — tier medium
- meta-llama/llama-guard-4-12b — 39.22 ₽ — Llama Guard 4 12B — tier medium
- meta/muse-glimmer-30b — 147.07 ₽ — Muse Glimmer 30B — tier medium
- meta/muse-spark-1.2-contributor — 32.68 ₽ — Muse Spark 1.2 Contributor — tier medium
- meta/muse-spark-1.3-contributor — 32.68 ₽ — Muse Spark 1.3 Contributor — tier medium
- minimax/minimax-m2.5 — 163.41 ₽ — MiniMax M2.5 — tier medium
- minimax/minimax-m2.7 — 261.45 ₽ — MiniMax M2.7 — tier medium
- openai/gpt-4.1-mini — 217.88 ₽ — GPT-4.1 Mini — tier fast
- openai/gpt-4o-mini — 81.70 ₽ — GPT-4o-mini — tier fast
- openai/gpt-4o-mini-2024-07-18 — 81.70 ₽ — GPT-4o-mini (2024-07-18) — tier fast
- openai/gpt-5-mini — 245.11 ₽ — GPT-5 Mini — tier fast
- openai/gpt-5-nano — 49.02 ₽ — GPT-5 Nano — tier fast
- openai/gpt-5.1-codex-mini — 245.11 ₽ — GPT-5.1-Codex-Mini — tier fast
- openai/gpt-5.4-nano — 165.86 ₽ — GPT-5.4 Nano — tier fast
- openai/gpt-5.6-luna-pro — 152.52 ₽ — GPT-5.6 Luna Pro — tier fast
- openai/gpt-6-luna-pro — 65.36 ₽ — GPT-6 Luna Pro — tier fast
- openai/gpt-oss-120b — 19.61 ₽ — gpt-oss-120b — tier medium
- openai/gpt-oss-120b:exacto — 19.61 ₽ — gpt-oss-120b (exacto) — tier medium
- openai/gpt-oss-20b — 11.11 ₽ — gpt-oss-20b — tier medium
- openai/gpt-oss-safeguard-20b — 29.41 ₽ — gpt-oss-safeguard-20b — tier medium
- qwen/qwen-2.5-72b-instruct — 82.79 ₽ — Qwen2.5 72B Instruct — tier medium
- qwen/qwen-2.5-coder-32b-instruct — 180.84 ₽ — Qwen2.5 Coder 32B Instruct — tier medium
- qwen/qwen-plus — 113.30 ₽ — Qwen-Plus — tier medium
- qwen/qwen2.5-vl-72b-instruct — 196.09 ₽ — Qwen2.5 VL 72B Instruct — tier medium
- qwen/qwen3-14b — 39.22 ₽ — Qwen3 14B — tier medium
- qwen/qwen3-235b-a22b-2507 — 69.72 ₽ — Qwen3 235B A22B Instruct 2507 — tier medium
- qwen/qwen3-30b-a3b — 67.54 ₽ — Qwen3 30B A3B — tier medium
- qwen/qwen3-30b-a3b-instruct-2507 — 42.49 ₽ — Qwen3 30B A3B Instruct 2507 — tier medium
- qwen/qwen3-32b — 39.22 ₽ — Qwen3 32B — tier medium
- qwen/qwen3-coder — 141.62 ₽ — Qwen3 Coder 480B A35B — tier medium
- qwen/qwen3-coder-30b-a3b-instruct — 38.13 ₽ — Qwen3 Coder 30B A3B Instruct — tier medium
- qwen/qwen3-coder-flash — 127.46 ₽ — Qwen3 Coder Flash — tier fast
- qwen/qwen3-coder-next — 100.22 ₽ — Qwen3 Coder Next — tier medium
- qwen/qwen3-coder:exacto — 141.62 ₽ — Qwen3 Coder 480B A35B (exacto) — tier medium
- qwen/qwen3-next-80b-a3b-instruct — 129.64 ₽ — Qwen3 Next 80B A3B Instruct — tier medium
- qwen/qwen3-vl-235b-a22b-instruct — 117.65 ₽ — Qwen3 VL 235B A22B Instruct — tier medium
- qwen/qwen3-vl-30b-a3b-instruct — 81.70 ₽ — Qwen3 VL 30B A3B Instruct — tier medium
- qwen/qwen3-vl-8b-instruct — 108.94 ₽ — Qwen3 VL 8B Instruct — tier medium
- qwen/qwen3.5-122b-a10b — 254.92 ₽ — Qwen3.5-122B-A10B — tier medium
- qwen/qwen3.5-27b — 183.02 ₽ — Qwen3.5-27B — tier medium
- qwen/qwen3.5-35b-a3b — 88.79 ₽ — Qwen3.5-35B-A3B — tier medium
- qwen/qwen3.5-397b-a17b — 297.40 ₽ — Qwen3.5 397B A17B — tier medium
- qwen/qwen3.5-9b — 20.50 ₽ — Qwen3.5-9B — tier medium
- qwen/qwen3.5-flash-02-23 — 35.41 ₽ — Qwen3.5-Flash — tier fast
- qwen/qwen3.5-plus-02-15 — 198.27 ₽ — Qwen3.5 Plus 2026-02-15 — tier medium
- qwen/qwen3.5-plus-20260420 — 228.77 ₽ — Qwen3.5 Plus 2026-04-20 — tier medium
- qwen/qwen3.6-27b — 291.85 ₽ — Qwen3.6 27B — tier medium
- qwen/qwen3.6-35b-a3b — 81.70 ₽ — Qwen3.6 35B A3B — tier medium
- qwen/qwen3.6-flash — 142.98 ₽ — Qwen3.6 Flash — tier fast
- qwen/qwen3.6-plus — 247.84 ₽ — Qwen3.6 Plus — tier medium
- qwen/qwen3.7-flash — 17.43 ₽ — Qwen3.7 Flash — tier fast
- qwen/qwen3.8-omni-flash — 67.54 ₽ — Qwen3.8 Omni Flash — tier fast
- x-ai/grok-4.20 — 408.52 ₽ — Grok 4.20 — tier medium
- x-ai/grok-4.20-multi-agent — 408.52 ₽ — Grok 4.20 Multi-Agent — tier medium
- x-ai/grok-4.3 — 449.37 ₽ — Grok 4.3 — tier medium

### Rank-only contenders

Ranked by arena.ai but absent from the RouterAI catalogue, so they have no price and can never fill a cell:

- MiMo-V2.5-Pro — #71 — index 965.6
- Spark-X2.6 — #72 — index 942.4

## Notes

- heavy / Google — Over cap: Gemini 4 Neon 1960.91 (#3) ranks better than this pick but exceeds the heavy ceiling of 1000 ₽

## Charts

- `charts.html` — the only chart artifact: interactive preset charts plus two index-vs-price scatter panels (matrix picks; matrix picks + the `## Alternatives` models). Points are positioned by the Agent Arena Index and coloured by vendor; the dashed frontier is computed over matrix picks only.
- A shared fast/medium/heavy filter grays out non-selected tiers on both scatter panels without removing any dot; unchecked-all shows everything.

## Changes since previous snapshot

Comparing **2026-12-08** → **2026-12-09**. Only models selected by a preset or a matrix cell are compared; the rest of the 315 stored models is catalogue churn, not a price signal.

### New selected models

- none

### Removed selected models

- none

### Price changes

- `anthropic/claude-haiku-5.5` input: 10.82 → 10.89 (up 0.65%)
- `anthropic/claude-haiku-5.5` output: 54.11 → 54.47 (up 0.67%)
- `anthropic/claude-haiku-5.5` sum: 64.94 → 65.36 (up 0.65%)
- `deepseek/deepseek-v4-pro-0813` input: 100.00 → 198.27 (up 98.27%)
- `deepseek/deepseek-v4-pro-0813` output: 300.00 → 396.54 (up 32.18%)
- `deepseek/deepseek-v4-pro-0813` sum: 400.00 → 594.81 (up 48.70%)
- `deepseek/deepseek-v4.1-flash` input: 16.67 → 16.78 (up 0.66%)
- `deepseek/deepseek-v4.1-flash` output: 50.00 → 50.33 (up 0.66%)
- `deepseek/deepseek-v4.1-flash` sum: 66.67 → 67.11 (up 0.66%)
- `deepseek/deepseek-v4.1-flash-1017` input: 3.03 → 3.05 (up 0.66%)
- `deepseek/deepseek-v4.1-flash-1017` output: 30.30 → 30.50 (up 0.66%)
- `deepseek/deepseek-v4.1-flash-1017` sum: 33.33 → 33.55 (up 0.66%)
- `google/gemini-3.8-flash` input: 81.17 → 81.70 (up 0.65%)
- `google/gemini-3.8-flash` output: 405.84 → 408.52 (up 0.66%)
- `google/gemini-3.8-flash` sum: 487.01 → 490.23 (up 0.66%)
- `google/gemini-4-hydrogen` input: 162.34 → 163.41 (up 0.66%)
- `google/gemini-4-hydrogen` output: 811.69 → 817.05 (up 0.66%)
- `google/gemini-4-hydrogen` sum: 974.03 → 980.45 (up 0.66%)
- `meta/muse-ember` input: 10.82 → 10.89 (up 0.65%)
- `meta/muse-ember` output: 54.11 → 54.47 (up 0.67%)
- `meta/muse-ember` sum: 64.94 → 65.36 (up 0.65%)
- `minimax/minimax-m3.1-flash` input: 14.20 → 14.30 (up 0.70%)
- `minimax/minimax-m3.1-flash` output: 56.82 → 57.19 (up 0.65%)
- `minimax/minimax-m3.1-flash` sum: 71.02 → 71.49 (up 0.66%)
- `minimax/minimax-m4` input: 86.58 → 87.15 (up 0.66%)
- `minimax/minimax-m4` output: 335.50 → 337.71 (up 0.66%)
- `minimax/minimax-m4` sum: 422.08 → 424.86 (up 0.66%)
- `moonshotai/kimi-k3.1-pro` input: 145.02 → 27.56 (down 81.00%)
- `moonshotai/kimi-k3.1-pro` output: 725.11 → 882.41 (up 21.69%)
- `moonshotai/kimi-k3.1-pro` sum: 870.13 → 909.97 (up 4.58%)
- `openai/gpt-6-luna` input: 10.82 → 10.89 (up 0.65%)
- `openai/gpt-6-luna` output: 54.11 → 54.47 (up 0.67%)
- `openai/gpt-6-luna` sum: 64.94 → 65.36 (up 0.65%)
- `qwen/qwen3.8-flash` input: 16.23 → 12.31 (down 24.15%)
- `qwen/qwen3.8-flash` output: 50.87 → 41.61 (down 18.20%)
- `qwen/qwen3.8-flash` sum: 67.10 → 53.92 (down 19.64%)
- `qwen/qwen4-35b-a3b` input: 4.22 → 4.25 (up 0.71%)
- `qwen/qwen4-35b-a3b` output: 31.39 → 31.59 (up 0.64%)
- `qwen/qwen4-35b-a3b` sum: 35.61 → 35.84 (up 0.65%)
- `qwen/qwen4-max` input: 154.22 → 155.24 (up 0.66%)
- `qwen/qwen4-max` output: 462.66 → 465.72 (up 0.66%)
- `qwen/qwen4-max` sum: 616.88 → 620.95 (up 0.66%)
- `z-ai/glm-5.3` input: 7.55 → 7.60 (up 0.66%)
- `z-ai/glm-5.3` output: 142.86 → 143.80 (up 0.66%)
- `z-ai/glm-5.3` sum: 150.41 → 151.40 (up 0.66%)
- `z-ai/glm-5.3-flash` input: 6.05 → 6.09 (up 0.66%)
- `z-ai/glm-5.3-flash` output: 11.88 → 11.96 (up 0.67%)
- `z-ai/glm-5.3-flash` sum: 17.92 → 18.04 (up 0.67%)
- `z-ai/glm-5.4` input: 129.87 → 130.73 (up 0.66%)
- `z-ai/glm-5.4` output: 432.90 → 435.76 (up 0.66%)
- `z-ai/glm-5.4` sum: 562.77 → 566.48 (up 0.66%)

## Intraday reprices (same day)

| model | dim | old ₽ | new ₽ | detected (UTC) |
| --- | --- | --- | --- | --- |
| deepseek/deepseek-v4-pro-0813 | sum | 402.64 | 594.81 | 2026-12-09T07:12:20Z |
| deepseek/deepseek-v4-pro-0813 | input | 100.66 | 198.27 | 2026-12-09T07:12:20Z |
| deepseek/deepseek-v4-pro-0813 | output | 301.98 | 396.54 | 2026-12-09T07:12:20Z |
| deepseek/deepseek-v4-pro-0813 | cache_read | 3.36 | 15.25 | 2026-12-09T07:12:20Z |
| qwen/qwen4-35b-a3b | sum | 18.30 | 35.84 | 2026-12-09T07:12:20Z |
| qwen/qwen4-35b-a3b | input | 2.61 | 4.25 | 2026-12-09T07:12:20Z |
| qwen/qwen4-35b-a3b | output | 15.69 | 31.59 | 2026-12-09T07:12:20Z |
| qwen/qwen4-35b-a3b | cache_read | 0.13 | 0.32 | 2026-12-09T07:12:20Z |

## Selection audit

Every matrix cell with its source: `heuristic` (newest Arena-ranked model of the class), `override` (`tiers.yml`), `unresolved` (bad override id) or `empty`. `Arena board`/`Arena rank` show which board the pick was scored on.

| Tier | Vendor | Source | Resolved id | Model | ₽ sum | Arena board | Arena rank |
|---|---|---|---|---|---|---|---|
| fast | Anthropic | heuristic | anthropic/claude-haiku-5.5 | Claude Haiku 5.5 | 65.36 | agentic | 34 |
| fast | OpenAI | heuristic | openai/gpt-6-luna | GPT-6 Luna | 65.36 | agentic | 38 |
| fast | DeepSeek | heuristic | deepseek/deepseek-v4.1-flash | DeepSeek V4.1 Flash | 67.11 | agentic | 35 |
| fast | Kimi | empty | — | — | — | — | — |
| fast | Meta | heuristic | meta/muse-ember | Muse Ember | 65.36 | agentic | 40 |
| fast | Qwen | heuristic | qwen/qwen3.8-flash | Qwen3.8 Flash | 53.92 | agentic | 59 |
| fast | GLM | heuristic | z-ai/glm-5.3-flash | GLM 5.3 Flash | 18.04 | agentic | 55 |
| fast | Google | heuristic | google/gemini-3.8-flash | Gemini 3.8 Flash | 490.23 | agentic | 28 |
| fast | MiniMax | heuristic | minimax/minimax-m3.1-flash | MiniMax M3.1 Flash | 71.49 | agentic | 56 |
| fast | xAI | empty | — | — | — | — | — |
| medium | Anthropic | empty | — | — | — | — | — |
| medium | OpenAI | empty | — | — | — | — | — |
| medium | DeepSeek | empty | — | — | — | — | — |
| medium | Kimi | empty | — | — | — | — | — |
| medium | Meta | empty | — | — | — | — | — |
| medium | Qwen | heuristic | qwen/qwen4-35b-a3b | Qwen4 35B A3B | 35.84 | agentic | 46 |
| medium | GLM | empty | — | — | — | — | — |
| medium | Google | empty | — | — | — | — | — |
| medium | MiniMax | heuristic | minimax/minimax-m4 | MiniMax M4 | 424.86 | agentic | 17 |
| medium | xAI | empty | — | — | — | — | — |
| heavy | Anthropic | empty | — | — | — | — | — |
| heavy | OpenAI | empty | — | — | — | — | — |
| heavy | DeepSeek | heuristic | deepseek/deepseek-v4-pro-0813 | DeepSeek V4 Pro 0813 | 594.81 | agentic | 49 |
| heavy | Kimi | heuristic | moonshotai/kimi-k3.1-pro | Kimi K3.1 Pro | 909.97 | agentic | 25 |
| heavy | Meta | empty | — | — | — | — | — |
| heavy | Qwen | heuristic | qwen/qwen4-max | Qwen4 Max | 620.95 | agentic | 22 |
| heavy | GLM | heuristic | z-ai/glm-5.4 | GLM 5.4 | 566.48 | agentic | 27 |
| heavy | Google | heuristic | google/gemini-4-hydrogen | Gemini 4 Hydrogen | 980.45 | agentic | 9 |
| heavy | MiniMax | empty | — | — | — | — | — |
| heavy | xAI | empty | — | — | — | — | — |

## Overrides file

- Path: `opencode-model-router.overrides.jsonc` (skill root; rewrite of the same file every run)
- Presets written: 6, cheapest first; `activePreset` = `glm-flash-ember-minimax` (508.26 ₽).
- The provider-registration snippet and the `effort` caveat are comments at the top of the file.

```jsonc
// Generated by the routerai-monitor skill — do not edit by hand;
// edit pools.yml and re-run `report` instead.
// Copy over ~/.config/opencode/opencode-model-router.overrides.jsonc
// Prices: RUB per 1M tokens (prompt + completion), snapshot 2026-12-09.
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
    // 508.26 ₽ per 1M tokens (18.04 fast + 65.36 medium + 424.86 heavy)
    "glm-flash-ember-minimax": {
      "fast": { "model": "routerai/~z-ai/glm-flash-latest", "reasoning": { "effort": "low" }, "costRatio": 1 },
      "medium": { "model": "routerai/meta/muse-ember", "reasoning": { "effort": "high" }, "costRatio": 3.62 },
      "heavy": { "model": "routerai/minimax/minimax-m4", "reasoning": { "effort": "high" }, "costRatio": 23.55 }
    },
    // 594.30 ₽ per 1M tokens (18.04 fast + 151.40 medium + 424.86 heavy)
    "flash-glm-minimax": {
      "fast": { "model": "routerai/z-ai/glm-5.3-flash", "reasoning": { "effort": "low" }, "costRatio": 1 },
      "medium": { "model": "routerai/z-ai/glm-5.3", "reasoning": { "effort": "high" }, "costRatio": 8.39 },
      "heavy": { "model": "routerai/minimax/minimax-m4", "reasoning": { "effort": "high" }, "costRatio": 23.55 }
    },
    // 646.40 ₽ per 1M tokens (18.04 fast + 33.55 medium + 594.81 heavy)
    "glm-flash-ds-flash-pro": {
      "fast": { "model": "routerai/~z-ai/glm-flash-latest", "reasoning": { "effort": "low" }, "costRatio": 1 },
      "medium": { "model": "routerai/~deepseek/deepseek-v4-flash-latest", "reasoning": { "effort": "high" }, "costRatio": 1.86 },
      "heavy": { "model": "routerai/~deepseek/deepseek-v4-pro-latest", "reasoning": { "effort": "high" }, "costRatio": 32.97 }
    },
    // 661.91 ₽ per 1M tokens (33.55 fast + 33.55 medium + 594.81 heavy)
    "deepseek-flash-pro": {
      "fast": { "model": "routerai/~deepseek/deepseek-v4-flash-latest", "reasoning": { "effort": "low" }, "costRatio": 1 },
      "medium": { "model": "routerai/~deepseek/deepseek-v4-flash-latest", "reasoning": { "effort": "high" }, "costRatio": 1 },
      "heavy": { "model": "routerai/~deepseek/deepseek-v4-pro-latest", "reasoning": { "effort": "high" }, "costRatio": 17.73 }
    },
    // 678.21 ₽ per 1M tokens (18.04 fast + 65.36 medium + 594.81 heavy)
    "glm-flash-ember-ds-pro": {
      "fast": { "model": "routerai/~z-ai/glm-flash-latest", "reasoning": { "effort": "low" }, "costRatio": 1 },
      "medium": { "model": "routerai/meta/muse-ember", "reasoning": { "effort": "high" }, "costRatio": 3.62 },
      "heavy": { "model": "routerai/~deepseek/deepseek-v4-pro-latest", "reasoning": { "effort": "high" }, "costRatio": 32.97 }
    },
    // 678.21 ₽ per 1M tokens (18.04 fast + 65.36 medium + 594.81 heavy)
    "glm-haiku-ds": {
      "fast": { "model": "routerai/~z-ai/glm-flash-latest", "reasoning": { "effort": "low" }, "costRatio": 1 },
      "medium": { "model": "routerai/~anthropic/claude-haiku-latest", "reasoning": { "effort": "high" }, "costRatio": 3.62 },
      "heavy": { "model": "routerai/~deepseek/deepseek-v4-pro-latest", "reasoning": { "effort": "high" }, "costRatio": 32.97 }
    }
  },
  "activePreset": "glm-flash-ember-minimax",
  "activeMode": "quality"
}
```

## Data quality

- Chat models stored: 315
- Models selected (preset or matrix): 17
- Cells filled: 15 / 30
- Cells empty: 15
- Unresolved overrides: 0
- Distinct snapshot days on record: 6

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

