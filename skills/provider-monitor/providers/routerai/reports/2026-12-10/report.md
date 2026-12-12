# RouterAI model prices — 2026-12-10

- Day (latest snapshot): **2026-12-10**
- Source: https://routerai.ru/api/v1/models
- Rates: RUB per 1M tokens (currency per RouterAI docs, no FX conversion)
- Cost ceiling (preset pools, per tier): fast 500.00, medium 500.00, heavy 1000.00 ₽ per 1M tokens, sum of prompt + completion
- Matrix ceiling (per tier): fast 500.00, medium 500.00, heavy 1000.00 ₽ per 1M tokens
- Ranking source: https://arena.ai/leaderboard/agent — Agent Arena Index (snapshot 2026-12-04)
- Source of truth:
  - routerai.ru/llms-full.txt ~7655: list_models gives ₽ per 1M tokens; get_model / list_model_endpoints give ₽ per pricing_units unit
  - routerai.ru/llms-full.txt ~841: pricing = ₽ for this provider
  - cross-check: aion-labs/aion-2.0 pricing.prompt 8.6107944e-05 × 1e6 = 86.11 ₽, matching the ₽/1M figure published for that model
- Snapshot days on record: 7
- Catalogue: 629 entries fetched, 314 chat models stored, 315 non-chat kept in `data/raw/` only

## Cell format

A cell is filled by the **best Agent Arena Index rank of the right class at or below that tier's matrix cap (fast 500.00, medium 500.00, heavy 1000.00 ₽)** (prompt + completion). Class is declared per provider in the shared `data/model_tiers.json` (`tier_keywords` + `provider_tiers`); a model is eligible only when it has an Agent Arena contender row, and legacy/excluded families never fill a cell.

- `<model>` is the catalogue name with the vendor prefix stripped (e.g. `Claude Haiku 5.5`).
- `<sum>` is that model's sum price, 2 decimals, `₽` per 1M tokens.
- `#rank` is the contender's Agent Arena Index rank; `index` follows in the Alternatives section. Effort (`Max`/`High`/`Low`) is part of a contender's identity, so two efforts of one model compete as two models.
- An empty cell renders as `—`: no Agent Arena-ranked model of that class for that vendor fits under that tier's cap (fast 500.00, medium 500.00, heavy 1000.00 ₽).

## Preset pools — RUB per 1M tokens

| Preset | Models (fast → medium → heavy) | Price | Notes |
|---|---|---|---|
| routerai-glm-flash-ds-flash-pro | fast: GLM 5.3 Flash @low → medium: DeepSeek V4.1 Flash 1017 @high → heavy: DeepSeek V4 Pro 0813 @high | 137.05 | DeepSeek V4 Flash as medium tier is solid: it does not drop connections and reasons well. (2026-12-08) |
| routerai-deepseek-flash-pro | fast: DeepSeek V4.1 Flash 1017 @low → medium: DeepSeek V4.1 Flash 1017 @high → heavy: DeepSeek V4 Pro 0813 @high | 153.02 |  |
| routerai-glm-flash-ember-ds-pro | fast: GLM 5.3 Flash @low → medium: Muse Ember @high → heavy: DeepSeek V4 Pro 0813 @high | 168.48 |  |
| routerai-glm-haiku-ds | fast: GLM 5.3 Flash @low → medium: Claude Haiku 5.5 @high → heavy: DeepSeek V4 Pro 0813 @high | 168.48 | Claude Haiku as medium tier is the weakest link; it reasons noticeably poorly. (2026-12-08) |
| routerai-glm-flash-ember-minimax | fast: GLM 5.3 Flash @low → medium: Muse Ember @high → heavy: MiniMax M4 @high | 501.54 |  |
| routerai-flash-glm-minimax | fast: GLM 5.3 Flash @low → medium: GLM 5.3 @high → heavy: MiniMax M4 @high | 586.55 | GLM 5.3 as medium tier is strong, but the provider intermittently drops the connection. (2026-12-08) |

> Price is the sum of the three tiers' sum prices. Each tier has its own ceiling (fast 500.00, medium 500.00, heavy 1000.00 ₽); a tier over its ceiling is flagged OVER CEILING but never blocks `report` — the overrides file is still written.

## Sum (prompt + completion) — RUB per 1M tokens

| Tier | Anthropic | OpenAI | DeepSeek | Kimi | Meta | Qwen | GLM | Google | MiniMax | xAI |
|---|---|---|---|---|---|---|---|---|---|---|
| fast | Claude Haiku 5.5 (64.58, #34) | GPT-6 Luna (64.58, #38) | DeepSeek V4.1 Flash (37.52, #35) | — | Muse Ember (64.58, #40) | Qwen3.8 Flash (53.28, #59) | GLM 5.3 Flash (17.18, #55) | Gemini 3.8 Flash (484.36, #28) | MiniMax M3.1 Flash (70.64, #56) | — |
| medium | — | — | — | — | — | Qwen4 35B A3B (18.08, #46) | — | — | MiniMax M4 (419.78, #17) | — |
| heavy | — | — | DeepSeek V4 Pro 0813 (86.72, #49) | Kimi K3.1 Pro (899.07, #25) | — | Qwen4 Max (613.52, #22) | GLM 5.4 (559.70, #27) | Gemini 4 Hydrogen (968.71, #9) | — | — |

> Each cell is `model (sum, #rank)`. Sum is rounded once from the raw per-token prices. Full picks, Agent Arena Index and priced alternatives are under `## Alternatives`.

## Alternatives

### Anthropic

- **fast** — Claude Haiku 5.5 High — 64.58 ₽ — index 1101.8 — #34

- **medium** — Empty — cheapest over budget: Claude Sonnet 5 1291.62 ₽

- **heavy** — Empty — cheapest over budget: Claude Opus 5.5 2583.24 ₽


### OpenAI

- **fast** — GPT-6 Luna Max — 64.58 ₽ — index 1098.8 — #38
  - GPT-6 Luna Medium — 64.58 ₽ — index 1060.5 — #52
  - GPT-5.6 Luna xHigh — 150.69 ₽ — index 1048.8 — #54
  - GPT-6 Luna Low — 64.58 ₽ — index 1015.1 — #61

- **medium** — Empty — cheapest over budget: GPT-6.1 Terra 645.81 ₽

- **heavy** — Empty — cheapest over budget: GPT-6 Sol 1291.62 ₽


### DeepSeek

- **fast** — DeepSeek V4.1 Flash Max — 37.52 ₽ — index 1101.3 — #35

- **medium** — Empty — no ranked model under 500

- **heavy** — DeepSeek V4 Pro 0813 High — 86.72 ₽ — index 1073.4 — #49


### Kimi

- **fast** — Empty — no ranked model under 500

- **medium** — Empty — cheapest over budget: Kimi K3 1221.66 ₽

- **heavy** — Kimi K3.1 Pro Max — 899.07 ₽ — index 1145.8 — #25


### Meta

- **fast** — Muse Ember Max — 64.58 ₽ — index 1096.0 — #40

- **medium** — Empty — cheapest over budget: Muse Spark 1.3 591.99 ₽

- **heavy** — Empty — cheapest over budget: Muse Wonder 2583.24 ₽


### Qwen

- **fast** — Qwen3.8 Flash — 53.28 ₽ — index 1038.2 — #59

- **medium** — Qwen4 35B A3B — 18.08 ₽ — index 1086.5 — #46
  - Qwen3.8 27B — 131.85 ₽ — index 1030.7 — #60
  - Qwen3.7 Plus — 118.57 ₽ — index 992.8 — #66

- **heavy** — Qwen4 Max xHigh — 613.52 ₽ — index 1170.9 — #22
  - Qwen3.8 Max (0902) — 861.08 ₽ — index 1087.8 — #44
  - Qwen3.7 Max — 635.05 ₽ — index 994.9 — #65


### GLM

- **fast** — GLM 5.3 Flash — 17.18 ₽ — index 1047.5 — #55

- **medium** — Empty — no ranked model under 500

- **heavy** — GLM 5.4 Max — 559.70 ₽ — index 1130.1 — #27
  - GLM 5.3 Max — 149.59 ₽ — index 1095.5 — #41
  - GLM 5.2 Max — 84.28 ₽ — index 1086.7 — #45


### Google

- **fast** — Gemini 3.8 Flash High — 484.36 ₽ — index 1119.6 — #28
  - Gemini 3.7 Flash High — 484.36 ₽ — index 1059.6 — #53

- **medium** — Empty — no ranked model under 500

- **heavy** — Gemini 4 Hydrogen xHigh — 968.71 ₽ — index 1261.6 — #9
  - ⚠ Over cap: Gemini 4 Neon 1937.43 (#3) ranks better than this pick but exceeds the heavy ceiling of 1000 ₽


### MiniMax

- **fast** — MiniMax M3.1 Flash — 70.64 ₽ — index 1043.2 — #56

- **medium** — MiniMax M4 — 419.78 ₽ — index 1193.5 — #17
  - MiniMax M3 — 128.09 ₽ — index 970.0 — #70

- **heavy** — Empty — no ranked model under 1000


### xAI

- **fast** — Empty — no ranked model under 500

- **medium** — Empty — cheapest over budget: Grok 4.6 861.08 ₽

- **heavy** — Empty — no ranked model under 1000


## Unranked

Models within their tier's cap (fast 500.00, medium 500.00, heavy 1000.00 ₽) with no Agent Arena contender row — never eligible for a cell:

- deepseek/deepseek-chat — 130.24 ₽ — DeepSeek V3 — tier medium
- deepseek/deepseek-chat-v3-0324 — 134.54 ₽ — DeepSeek V3 0324 — tier medium
- deepseek/deepseek-chat-v3.1 — 129.16 ₽ — DeepSeek V3.1 — tier medium
- deepseek/deepseek-r1-0528 — 285.23 ₽ — R1 0528 — tier heavy
- deepseek/deepseek-v3.1-terminus — 136.70 ₽ — DeepSeek V3.1 Terminus — tier medium
- deepseek/deepseek-v3.1-terminus:exacto — 136.70 ₽ — DeepSeek V3.1 Terminus (exacto) — tier medium
- 💩 deepseek/deepseek-v3.2 — 68.89 ₽ — DeepSeek V3.2 — tier medium
- deepseek/deepseek-v3.2-exp — 73.19 ₽ — DeepSeek V3.2 Exp — tier medium
- deepseek/deepseek-v4-flash — 31.58 ₽ — DeepSeek V4 Flash 0423 — tier fast
- deepseek/deepseek-v4-flash-0731 — 28.42 ₽ — DeepSeek V4 Flash 0731 — tier fast
- deepseek/deepseek-v4-flash-vision-exp — 92.82 ₽ — DeepSeek V4 Flash Vision Exp — tier fast
- deepseek/deepseek-v4-pro — 195.58 ₽ — DeepSeek V4 Pro 0423 — tier heavy
- deepseek/deepseek-v4.1-flash-1017 — 33.15 ₽ — DeepSeek V4.1 Flash 1017 — tier fast
- z-ai/glm-4.5 — 301.38 ₽ — GLM 4.5 — tier heavy
- z-ai/glm-4.5-air — 107.63 ₽ — GLM 4.5 Air — tier heavy
- z-ai/glm-4.5v — 258.32 ₽ — GLM 4.5V — tier heavy
- z-ai/glm-4.6 — 269.09 ₽ — GLM 4.6 — tier heavy
- z-ai/glm-4.6:exacto — 269.09 ₽ — GLM 4.6 (exacto) — tier heavy
- z-ai/glm-4.6v — 129.16 ₽ — GLM 4.6V — tier heavy
- z-ai/glm-4.7 — 231.42 ₽ — GLM 4.7 — tier heavy
- z-ai/glm-4.7-flash — 49.57 ₽ — GLM 4.7 Flash — tier fast
- z-ai/glm-5 — 271.24 ₽ — GLM 5 — tier heavy
- z-ai/glm-5-turbo — 559.70 ₽ — GLM 5 Turbo — tier heavy
- z-ai/glm-5.1 — 418.70 ₽ — GLM 5.1 — tier heavy
- z-ai/glm-5.3-flashx — 191.81 ₽ — GLM 5.3 FlashX — tier fast
- z-ai/glm-5.3-flashx-legal — 174.37 ₽ — GLM 5.3 FlashX Legal — tier fast
- z-ai/glm-5.3-prime — 749.14 ₽ — GLM 5.3 Prime — tier heavy
- z-ai/glm-5v-turbo — 559.70 ₽ — GLM 5V Turbo — tier heavy
- google/gemini-2.5-flash-lite — 53.82 ₽ — Gemini 2.5 Flash Lite — tier fast
- google/gemini-3-flash-preview — 376.72 ₽ — Gemini 3 Flash Preview — tier fast
- google/gemini-3.1-flash-lite — 188.36 ₽ — Gemini 3.1 Flash Lite — tier fast
- google/gemini-3.1-flash-lite-preview — 188.36 ₽ — Gemini 3.1 Flash Lite Preview — tier fast
- google/gemini-3.5-flash-lite — 301.38 ₽ — Gemini 3.5 Flash Lite — tier fast
- google/gemini-3.6-flash — 484.36 ₽ — Gemini 3.6 Flash — tier fast
- google/gemma-2-27b-it — 139.93 ₽ — Gemma 2 27B — tier medium
- google/gemma-3-12b-it — 21.53 ₽ — Gemma 3 12B — tier medium
- google/gemma-3-27b-it — 25.83 ₽ — Gemma 3 27B — tier medium
- google/gemma-3-4b-it — 9.69 ₽ — Gemma 3 4B — tier medium
- google/gemma-4-26b-a4b-it — 21.77 ₽ — Gemma 4 26B A4B — tier medium
- google/gemma-4-31b-it — 42.19 ₽ — Gemma 4 31B — tier medium
- moonshotai/kimi-k2.5 — 322.90 ₽ — Kimi K2.5 — tier medium
- moonshotai/kimi-k2.6 — 319.68 ₽ — Kimi K2.6 — tier medium
- moonshotai/kimi-k2.7-code — 387.49 ₽ — Kimi K2.7 Code — tier medium
- meta-llama/llama-3.1-70b-instruct — 154.99 ₽ — Llama 3.1 70B Instruct — tier medium
- meta-llama/llama-3.1-8b-instruct — 6.46 ₽ — Llama 3.1 8B Instruct — tier medium
- meta-llama/llama-3.2-3b-instruct — 40.90 ₽ — Llama 3.2 3B Instruct — tier medium
- meta-llama/llama-3.3-70b-instruct — 45.21 ₽ — Llama 3.3 70B Instruct — tier medium
- meta-llama/llama-4-maverick — 145.31 ₽ — Llama 4 Maverick — tier medium
- meta-llama/llama-4-scout — 43.05 ₽ — Llama 4 Scout — tier medium
- meta-llama/llama-guard-4-12b — 38.75 ₽ — Llama Guard 4 12B — tier medium
- meta/muse-glimmer-30b — 145.31 ₽ — Muse Glimmer 30B — tier medium
- meta/muse-spark-1.2-contributor — 32.29 ₽ — Muse Spark 1.2 Contributor — tier medium
- meta/muse-spark-1.3-contributor — 32.29 ₽ — Muse Spark 1.3 Contributor — tier medium
- minimax/minimax-m2.5 — 161.45 ₽ — MiniMax M2.5 — tier medium
- minimax/minimax-m2.7 — 258.32 ₽ — MiniMax M2.7 — tier medium
- openai/gpt-4.1-mini — 215.27 ₽ — GPT-4.1 Mini — tier fast
- openai/gpt-4o-mini — 80.73 ₽ — GPT-4o-mini — tier fast
- openai/gpt-4o-mini-2024-07-18 — 80.73 ₽ — GPT-4o-mini (2024-07-18) — tier fast
- openai/gpt-5-mini — 242.18 ₽ — GPT-5 Mini — tier fast
- openai/gpt-5-nano — 48.44 ₽ — GPT-5 Nano — tier fast
- openai/gpt-5.1-codex-mini — 242.18 ₽ — GPT-5.1-Codex-Mini — tier fast
- openai/gpt-5.4-nano — 163.87 ₽ — GPT-5.4 Nano — tier fast
- openai/gpt-5.6-luna-pro — 150.69 ₽ — GPT-5.6 Luna Pro — tier fast
- openai/gpt-6-luna-pro — 64.58 ₽ — GPT-6 Luna Pro — tier fast
- openai/gpt-oss-120b — 19.37 ₽ — gpt-oss-120b — tier medium
- openai/gpt-oss-120b:exacto — 19.37 ₽ — gpt-oss-120b (exacto) — tier medium
- openai/gpt-oss-20b — 10.98 ₽ — gpt-oss-20b — tier medium
- openai/gpt-oss-safeguard-20b — 29.06 ₽ — gpt-oss-safeguard-20b — tier medium
- qwen/qwen-2.5-72b-instruct — 81.80 ₽ — Qwen2.5 72B Instruct — tier medium
- qwen/qwen-2.5-coder-32b-instruct — 178.67 ₽ — Qwen2.5 Coder 32B Instruct — tier medium
- qwen/qwen-plus — 111.94 ₽ — Qwen-Plus — tier medium
- qwen/qwen2.5-vl-72b-instruct — 193.74 ₽ — Qwen2.5 VL 72B Instruct — tier medium
- qwen/qwen3-14b — 38.75 ₽ — Qwen3 14B — tier medium
- qwen/qwen3-235b-a22b-2507 — 68.89 ₽ — Qwen3 235B A22B Instruct 2507 — tier medium
- qwen/qwen3-30b-a3b — 66.73 ₽ — Qwen3 30B A3B — tier medium
- qwen/qwen3-30b-a3b-instruct-2507 — 41.98 ₽ — Qwen3 30B A3B Instruct 2507 — tier medium
- qwen/qwen3-32b — 38.75 ₽ — Qwen3 32B — tier medium
- qwen/qwen3-coder — 139.93 ₽ — Qwen3 Coder 480B A35B — tier medium
- qwen/qwen3-coder-30b-a3b-instruct — 37.67 ₽ — Qwen3 Coder 30B A3B Instruct — tier medium
- qwen/qwen3-coder-flash — 125.93 ₽ — Qwen3 Coder Flash — tier fast
- qwen/qwen3-coder-next — 99.02 ₽ — Qwen3 Coder Next — tier medium
- qwen/qwen3-coder:exacto — 139.93 ₽ — Qwen3 Coder 480B A35B (exacto) — tier medium
- qwen/qwen3-next-80b-a3b-instruct — 128.09 ₽ — Qwen3 Next 80B A3B Instruct — tier medium
- qwen/qwen3-vl-235b-a22b-instruct — 116.25 ₽ — Qwen3 VL 235B A22B Instruct — tier medium
- qwen/qwen3-vl-30b-a3b-instruct — 80.73 ₽ — Qwen3 VL 30B A3B Instruct — tier medium
- qwen/qwen3-vl-8b-instruct — 107.63 ₽ — Qwen3 VL 8B Instruct — tier medium
- qwen/qwen3.5-122b-a10b — 251.87 ₽ — Qwen3.5-122B-A10B — tier medium
- qwen/qwen3.5-27b — 188.90 ₽ — Qwen3.5-27B — tier medium
- qwen/qwen3.5-35b-a3b — 87.72 ₽ — Qwen3.5-35B-A3B — tier medium
- qwen/qwen3.5-397b-a17b — 293.84 ₽ — Qwen3.5 397B A17B — tier medium
- qwen/qwen3.5-9b — 20.25 ₽ — Qwen3.5-9B — tier medium
- qwen/qwen3.5-flash-02-23 — 34.98 ₽ — Qwen3.5-Flash — tier fast
- qwen/qwen3.5-plus-02-15 — 195.90 ₽ — Qwen3.5 Plus 2026-02-15 — tier medium
- qwen/qwen3.5-plus-20260420 — 226.03 ₽ — Qwen3.5 Plus 2026-04-20 — tier medium
- qwen/qwen3.6-27b — 288.35 ₽ — Qwen3.6 27B — tier medium
- qwen/qwen3.6-35b-a3b — 80.73 ₽ — Qwen3.6 35B A3B — tier medium
- qwen/qwen3.6-flash — 141.27 ₽ — Qwen3.6 Flash — tier fast
- qwen/qwen3.6-plus — 244.87 ₽ — Qwen3.6 Plus — tier medium
- qwen/qwen3.7-flash — 17.22 ₽ — Qwen3.7 Flash — tier fast
- qwen/qwen3.8-omni-flash — 66.73 ₽ — Qwen3.8 Omni Flash — tier fast
- x-ai/grok-4.20 — 403.63 ₽ — Grok 4.20 — tier medium
- x-ai/grok-4.20-multi-agent — 403.63 ₽ — Grok 4.20 Multi-Agent — tier medium
- x-ai/grok-4.3 — 443.99 ₽ — Grok 4.3 — tier medium

### Rank-only contenders

Ranked by arena.ai but absent from the RouterAI catalogue, so they have no price and can never fill a cell:

- MiMo-V2.5-Pro — #71 — index 965.6
- Spark-X2.6 — #72 — index 942.4

## Notes

- heavy / Google — Over cap: Gemini 4 Neon 1937.43 (#3) ranks better than this pick but exceeds the heavy ceiling of 1000 ₽

## Charts

- `charts.html` — the only chart artifact: interactive preset charts plus two index-vs-price scatter panels (matrix picks; matrix picks + the `## Alternatives` models). Points are positioned by the Agent Arena Index and coloured by vendor; the dashed frontier is computed over matrix picks only.
- A shared fast/medium/heavy filter grays out non-selected tiers on both scatter panels without removing any dot; unchecked-all shows everything.

## Changes since previous snapshot

Comparing **2026-12-09** → **2026-12-10**. Only models selected by a preset or a matrix cell are compared; the rest of the 314 stored models is catalogue churn, not a price signal.

### New selected models

- none

### Removed selected models

- none

### Price changes

- `anthropic/claude-haiku-5.5` input: 10.89 → 10.76 (down 1.19%)
- `anthropic/claude-haiku-5.5` output: 54.47 → 53.82 (down 1.19%)
- `anthropic/claude-haiku-5.5` sum: 65.36 → 64.58 (down 1.19%)
- `deepseek/deepseek-v4-pro-0813` input: 198.27 → 21.68 (down 89.07%)
- `deepseek/deepseek-v4-pro-0813` output: 396.54 → 65.04 (down 83.60%)
- `deepseek/deepseek-v4-pro-0813` sum: 594.81 → 86.72 (down 85.42%)
- `deepseek/deepseek-v4.1-flash` input: 16.78 → 7.50 (down 55.30%)
- `deepseek/deepseek-v4.1-flash` output: 50.33 → 30.02 (down 40.35%)
- `deepseek/deepseek-v4.1-flash` sum: 67.11 → 37.52 (down 44.09%)
- `deepseek/deepseek-v4.1-flash-1017` input: 3.05 → 3.01 (down 1.31%)
- `deepseek/deepseek-v4.1-flash-1017` output: 30.50 → 30.14 (down 1.18%)
- `deepseek/deepseek-v4.1-flash-1017` sum: 33.55 → 33.15 (down 1.19%)
- `google/gemini-3.8-flash` input: 81.70 → 80.73 (down 1.19%)
- `google/gemini-3.8-flash` output: 408.52 → 403.63 (down 1.20%)
- `google/gemini-3.8-flash` sum: 490.23 → 484.36 (down 1.20%)
- `google/gemini-4-hydrogen` input: 163.41 → 161.45 (down 1.20%)
- `google/gemini-4-hydrogen` output: 817.05 → 807.26 (down 1.20%)
- `google/gemini-4-hydrogen` sum: 980.45 → 968.71 (down 1.20%)
- `meta/muse-ember` input: 10.89 → 10.76 (down 1.19%)
- `meta/muse-ember` output: 54.47 → 53.82 (down 1.19%)
- `meta/muse-ember` sum: 65.36 → 64.58 (down 1.19%)
- `minimax/minimax-m3.1-flash` input: 14.30 → 14.13 (down 1.19%)
- `minimax/minimax-m3.1-flash` output: 57.19 → 56.51 (down 1.19%)
- `minimax/minimax-m3.1-flash` sum: 71.49 → 70.64 (down 1.19%)
- `minimax/minimax-m4` input: 87.15 → 86.11 (down 1.19%)
- `minimax/minimax-m4` output: 337.71 → 333.67 (down 1.20%)
- `minimax/minimax-m4` sum: 424.86 → 419.78 (down 1.20%)
- `moonshotai/kimi-k3.1-pro` input: 27.56 → 27.23 (down 1.20%)
- `moonshotai/kimi-k3.1-pro` output: 882.41 → 871.84 (down 1.20%)
- `moonshotai/kimi-k3.1-pro` sum: 909.97 → 899.07 (down 1.20%)
- `openai/gpt-6-luna` input: 10.89 → 10.76 (down 1.19%)
- `openai/gpt-6-luna` output: 54.47 → 53.82 (down 1.19%)
- `openai/gpt-6-luna` sum: 65.36 → 64.58 (down 1.19%)
- `qwen/qwen3.8-flash` input: 12.31 → 12.16 (down 1.22%)
- `qwen/qwen3.8-flash` output: 41.61 → 41.12 (down 1.18%)
- `qwen/qwen3.8-flash` sum: 53.92 → 53.28 (down 1.19%)
- `qwen/qwen4-35b-a3b` input: 4.25 → 2.58 (down 39.29%)
- `qwen/qwen4-35b-a3b` output: 31.59 → 15.50 (down 50.93%)
- `qwen/qwen4-35b-a3b` sum: 35.84 → 18.08 (down 49.55%)
- `qwen/qwen4-max` input: 155.24 → 153.38 (down 1.20%)
- `qwen/qwen4-max` output: 465.72 → 460.14 (down 1.20%)
- `qwen/qwen4-max` sum: 620.95 → 613.52 (down 1.20%)
- `z-ai/glm-5.3` input: 7.60 → 7.51 (down 1.18%)
- `z-ai/glm-5.3` output: 143.80 → 142.08 (down 1.20%)
- `z-ai/glm-5.3` sum: 151.40 → 149.59 (down 1.20%)
- `z-ai/glm-5.3-flash` input: 6.09 → 5.36 (down 11.99%)
- `z-ai/glm-5.3-flash` output: 11.96 → 11.81 (down 1.25%)
- `z-ai/glm-5.3-flash` sum: 18.04 → 17.18 (down 4.77%)
- `z-ai/glm-5.4` input: 130.73 → 129.16 (down 1.20%)
- `z-ai/glm-5.4` output: 435.76 → 430.54 (down 1.20%)
- `z-ai/glm-5.4` sum: 566.48 → 559.70 (down 1.20%)

## Intraday reprices (same day)

None recorded.

## Selection audit

Every matrix cell with its source: `heuristic` (newest Arena-ranked model of the class), `override` (`tiers.yml`), `unresolved` (bad override id) or `empty`. `Arena board`/`Arena rank` show which board the pick was scored on.

| Tier | Vendor | Source | Resolved id | Model | ₽ sum | Arena board | Arena rank |
|---|---|---|---|---|---|---|---|
| fast | Anthropic | heuristic | anthropic/claude-haiku-5.5 | Claude Haiku 5.5 | 64.58 | agentic | 34 |
| fast | OpenAI | heuristic | openai/gpt-6-luna | GPT-6 Luna | 64.58 | agentic | 38 |
| fast | DeepSeek | heuristic | deepseek/deepseek-v4.1-flash | DeepSeek V4.1 Flash | 37.52 | agentic | 35 |
| fast | Kimi | empty | — | — | — | — | — |
| fast | Meta | heuristic | meta/muse-ember | Muse Ember | 64.58 | agentic | 40 |
| fast | Qwen | heuristic | qwen/qwen3.8-flash | Qwen3.8 Flash | 53.28 | agentic | 59 |
| fast | GLM | heuristic | z-ai/glm-5.3-flash | GLM 5.3 Flash | 17.18 | agentic | 55 |
| fast | Google | heuristic | google/gemini-3.8-flash | Gemini 3.8 Flash | 484.36 | agentic | 28 |
| fast | MiniMax | heuristic | minimax/minimax-m3.1-flash | MiniMax M3.1 Flash | 70.64 | agentic | 56 |
| fast | xAI | empty | — | — | — | — | — |
| medium | Anthropic | empty | — | — | — | — | — |
| medium | OpenAI | empty | — | — | — | — | — |
| medium | DeepSeek | empty | — | — | — | — | — |
| medium | Kimi | empty | — | — | — | — | — |
| medium | Meta | empty | — | — | — | — | — |
| medium | Qwen | heuristic | qwen/qwen4-35b-a3b | Qwen4 35B A3B | 18.08 | agentic | 46 |
| medium | GLM | empty | — | — | — | — | — |
| medium | Google | empty | — | — | — | — | — |
| medium | MiniMax | heuristic | minimax/minimax-m4 | MiniMax M4 | 419.78 | agentic | 17 |
| medium | xAI | empty | — | — | — | — | — |
| heavy | Anthropic | empty | — | — | — | — | — |
| heavy | OpenAI | empty | — | — | — | — | — |
| heavy | DeepSeek | heuristic | deepseek/deepseek-v4-pro-0813 | DeepSeek V4 Pro 0813 | 86.72 | agentic | 49 |
| heavy | Kimi | heuristic | moonshotai/kimi-k3.1-pro | Kimi K3.1 Pro | 899.07 | agentic | 25 |
| heavy | Meta | empty | — | — | — | — | — |
| heavy | Qwen | heuristic | qwen/qwen4-max | Qwen4 Max | 613.52 | agentic | 22 |
| heavy | GLM | heuristic | z-ai/glm-5.4 | GLM 5.4 | 559.70 | agentic | 27 |
| heavy | Google | heuristic | google/gemini-4-hydrogen | Gemini 4 Hydrogen | 968.71 | agentic | 9 |
| heavy | MiniMax | empty | — | — | — | — | — |
| heavy | xAI | empty | — | — | — | — | — |

## Overrides file

- Path: `providers/routerai/overrides/opencode-model-router.overrides.jsonc` (rewrite of the same file every run)
- Presets written: 6, cheapest first; `activePreset` = `routerai-glm-flash-ds-flash-pro` (137.05 ₽).
- The provider-registration snippet and the `effort` caveat are comments at the top of the file.

```jsonc
// Generated by the provider-monitor skill — do not edit by hand;
// edit pools.yml and re-run `report` instead.
// Copy over ~/.config/opencode/opencode-model-router.overrides.jsonc
// Prices: RUB per 1M tokens (prompt + completion), snapshot 2026-12-10.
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
    // 137.05 ₽ per 1M tokens (17.18 fast + 33.15 medium + 86.72 heavy)
    "routerai-glm-flash-ds-flash-pro": {
      "fast": { "model": "routerai/~z-ai/glm-flash-latest", "reasoning": { "effort": "low" }, "costRatio": 1 },
      "medium": { "model": "routerai/~deepseek/deepseek-v4-flash-latest", "reasoning": { "effort": "high" }, "costRatio": 1.93 },
      "heavy": { "model": "routerai/~deepseek/deepseek-v4-pro-latest", "reasoning": { "effort": "high" }, "costRatio": 5.05 }
    },
    // 153.02 ₽ per 1M tokens (33.15 fast + 33.15 medium + 86.72 heavy)
    "routerai-deepseek-flash-pro": {
      "fast": { "model": "routerai/~deepseek/deepseek-v4-flash-latest", "reasoning": { "effort": "low" }, "costRatio": 1 },
      "medium": { "model": "routerai/~deepseek/deepseek-v4-flash-latest", "reasoning": { "effort": "high" }, "costRatio": 1 },
      "heavy": { "model": "routerai/~deepseek/deepseek-v4-pro-latest", "reasoning": { "effort": "high" }, "costRatio": 2.62 }
    },
    // 168.48 ₽ per 1M tokens (17.18 fast + 64.58 medium + 86.72 heavy)
    "routerai-glm-flash-ember-ds-pro": {
      "fast": { "model": "routerai/~z-ai/glm-flash-latest", "reasoning": { "effort": "low" }, "costRatio": 1 },
      "medium": { "model": "routerai/meta/muse-ember", "reasoning": { "effort": "high" }, "costRatio": 3.76 },
      "heavy": { "model": "routerai/~deepseek/deepseek-v4-pro-latest", "reasoning": { "effort": "high" }, "costRatio": 5.05 }
    },
    // 168.48 ₽ per 1M tokens (17.18 fast + 64.58 medium + 86.72 heavy)
    "routerai-glm-haiku-ds": {
      "fast": { "model": "routerai/~z-ai/glm-flash-latest", "reasoning": { "effort": "low" }, "costRatio": 1 },
      "medium": { "model": "routerai/~anthropic/claude-haiku-latest", "reasoning": { "effort": "high" }, "costRatio": 3.76 },
      "heavy": { "model": "routerai/~deepseek/deepseek-v4-pro-latest", "reasoning": { "effort": "high" }, "costRatio": 5.05 }
    },
    // 501.54 ₽ per 1M tokens (17.18 fast + 64.58 medium + 419.78 heavy)
    "routerai-glm-flash-ember-minimax": {
      "fast": { "model": "routerai/~z-ai/glm-flash-latest", "reasoning": { "effort": "low" }, "costRatio": 1 },
      "medium": { "model": "routerai/meta/muse-ember", "reasoning": { "effort": "high" }, "costRatio": 3.76 },
      "heavy": { "model": "routerai/minimax/minimax-m4", "reasoning": { "effort": "high" }, "costRatio": 24.43 }
    },
    // 586.55 ₽ per 1M tokens (17.18 fast + 149.59 medium + 419.78 heavy)
    "routerai-flash-glm-minimax": {
      "fast": { "model": "routerai/z-ai/glm-5.3-flash", "reasoning": { "effort": "low" }, "costRatio": 1 },
      "medium": { "model": "routerai/z-ai/glm-5.3", "reasoning": { "effort": "high" }, "costRatio": 8.71 },
      "heavy": { "model": "routerai/minimax/minimax-m4", "reasoning": { "effort": "high" }, "costRatio": 24.43 }
    }
  },
  "activePreset": "routerai-glm-flash-ds-flash-pro",
  "activeMode": "quality"
}
```

## Data quality

- Chat models stored: 314
- Models selected (preset or matrix): 17
- Cells filled: 15 / 30
- Cells empty: 15
- Unresolved overrides: 0
- Distinct snapshot days on record: 7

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

