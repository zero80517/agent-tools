# RouterAI model prices — 2026-12-08

- Day (latest snapshot): **2026-12-08**
- Source: https://routerai.ru/api/v1/models
- Rates: RUB per 1M tokens (currency per RouterAI docs, no FX conversion)
- Cost ceiling (preset pools, per tier): fast 500.00, medium 500.00, heavy 1000.00 ₽ per 1M tokens, sum of prompt + completion
- Matrix ceiling (per tier): fast 500.00, medium 500.00, heavy 1000.00 ₽ per 1M tokens
- Ranking source: https://arena.ai/leaderboard/agent — Agent Arena Index (snapshot 2026-12-04)
- Source of truth:
  - routerai.ru/llms-full.txt ~7655: list_models gives ₽ per 1M tokens; get_model / list_model_endpoints give ₽ per pricing_units unit
  - routerai.ru/llms-full.txt ~841: pricing = ₽ for this provider
  - cross-check: aion-labs/aion-2.0 pricing.prompt 8.6580208e-05 × 1e6 = 86.58 ₽, matching the ₽/1M figure published for that model
- Snapshot days on record: 5
- Catalogue: 626 entries fetched, 315 chat models stored, 311 non-chat kept in `data/raw/` only

## Cell format

A cell is filled by the **best Agent Arena Index rank of the right class at or below that tier's matrix cap (fast 500.00, medium 500.00, heavy 1000.00 ₽)** (prompt + completion). Class is declared per provider in `config.json` (`provider_tiers`); a model is eligible only when it has an Agent Arena contender row, and legacy/excluded families never fill a cell.

- `<model>` is the catalogue name with the vendor prefix stripped (e.g. `Claude Haiku 5.5`).
- `<sum>` is that model's sum price, 2 decimals, `₽` per 1M tokens.
- `#rank` is the contender's Agent Arena Index rank; `index` follows in the Alternatives section. Effort (`Max`/`High`/`Low`) is part of a contender's identity, so two efforts of one model compete as two models.
- An empty cell renders as `—`: no Agent Arena-ranked model of that class for that vendor fits under that tier's cap (fast 500.00, medium 500.00, heavy 1000.00 ₽).

## Preset pools — RUB per 1M tokens

| Preset | Models (fast → medium → heavy) | Price |
|---|---|---|
| glm-flash-ds-flash-pro | fast: GLM 5.3 Flash @low → medium: DeepSeek V4.1 Flash 1017 @high → heavy: DeepSeek V4 Pro 0813 @high | 451.25 |
| deepseek-flash-pro | fast: DeepSeek V4.1 Flash 1017 @low → medium: DeepSeek V4.1 Flash 1017 @high → heavy: DeepSeek V4 Pro 0813 @high | 466.66 |
| glm-haiku-ds | fast: GLM 5.3 Flash @low → medium: Claude Haiku 5.5 @high → heavy: DeepSeek V4 Pro 0813 @high | 482.86 |
| flash-glm-minimax | fast: GLM 5.3 Flash @low → medium: GLM 5.3 @high → heavy: MiniMax M4 @high | 590.41 |

> Price is the sum of the three tiers' sum prices. Each tier has its own ceiling (fast 500.00, medium 500.00, heavy 1000.00 ₽); a tier over its ceiling is flagged OVER CEILING but never blocks `report` — the overrides file is still written.

## Sum (prompt + completion) — RUB per 1M tokens

| Tier | Anthropic | OpenAI | DeepSeek | Kimi | Meta | Qwen | GLM | Google | MiniMax | xAI |
|---|---|---|---|---|---|---|---|---|---|---|
| fast | Claude Haiku 5.5 (64.94, #34) | GPT-6 Luna (64.94, #38) | DeepSeek V4.1 Flash (66.67, #35) | — | Muse Ember (64.94, #40) | Qwen3.8 Flash (67.10, #59) | GLM 5.3 Flash (17.92, #55) | Gemini 3.8 Flash (487.01, #28) | MiniMax M3.1 Flash (71.02, #56) | — |
| medium | — | — | — | — | — | Qwen4 35B A3B (35.61, #46) | — | — | MiniMax M4 (422.08, #17) | — |
| heavy | — | — | DeepSeek V4 Pro 0813 (400.00, #49) | Kimi K3.1 Pro (870.13, #25) | — | Qwen4 Max (616.88, #22) | GLM 5.4 (562.77, #27) | Gemini 4 Hydrogen (974.03, #9) | — | — |

> Each cell is `model (sum, #rank)`. Sum is rounded once from the raw per-token prices. Full picks, Agent Arena Index and priced alternatives are under `## Alternatives`.

## Alternatives

### Anthropic

- **fast** — Claude Haiku 5.5 High — 64.94 ₽ — index 1101.8 — #34

- **medium** — Empty — cheapest over budget: Claude Sonnet 5 1298.70 ₽

- **heavy** — Empty — cheapest over budget: Claude Opus 5.5 2597.41 ₽


### OpenAI

- **fast** — GPT-6 Luna Max — 64.94 ₽ — index 1098.8 — #38
  - GPT-6 Luna Medium — 64.94 ₽ — index 1060.5 — #52
  - GPT-5.6 Luna xHigh — 151.52 ₽ — index 1048.8 — #54
  - GPT-6 Luna Low — 64.94 ₽ — index 1015.1 — #61

- **medium** — Empty — cheapest over budget: GPT-6.1 Terra 649.35 ₽

- **heavy** — Empty — cheapest over budget: GPT-6 Sol 1298.70 ₽


### DeepSeek

- **fast** — DeepSeek V4.1 Flash Max — 66.67 ₽ — index 1101.3 — #35

- **medium** — Empty — no ranked model under 500

- **heavy** — DeepSeek V4 Pro 0813 High — 400.00 ₽ — index 1073.4 — #49


### Kimi

- **fast** — Empty — no ranked model under 500

- **medium** — Empty — cheapest over budget: Kimi K3 1228.36 ₽

- **heavy** — Kimi K3.1 Pro Max — 870.13 ₽ — index 1145.8 — #25


### Meta

- **fast** — Muse Ember Max — 64.94 ₽ — index 1096.0 — #40

- **medium** — Empty — cheapest over budget: Muse Spark 1.3 595.24 ₽

- **heavy** — Empty — cheapest over budget: Muse Wonder 2597.41 ₽


### Qwen

- **fast** — Qwen3.8 Flash — 67.10 ₽ — index 1038.2 — #59

- **medium** — Qwen4 35B A3B — 35.61 ₽ — index 1086.5 — #46
  - Qwen3.8 27B — 132.58 ₽ — index 1030.7 — #60
  - Qwen3.7 Plus — 173.16 ₽ — index 992.8 — #66

- **heavy** — Qwen4 Max xHigh — 616.88 ₽ — index 1170.9 — #22
  - Qwen3.8 Max (0902) — 865.80 ₽ — index 1087.8 — #44
  - Qwen3.7 Max — 638.53 ₽ — index 994.9 — #65


### GLM

- **fast** — GLM 5.3 Flash — 17.92 ₽ — index 1047.5 — #55

- **medium** — Empty — no ranked model under 500

- **heavy** — GLM 5.4 Max — 562.77 ₽ — index 1130.1 — #27
  - GLM 5.3 Max — 150.41 ₽ — index 1095.5 — #41
  - GLM 5.2 Max — 248.92 ₽ — index 1086.7 — #45


### Google

- **fast** — Gemini 3.8 Flash High — 487.01 ₽ — index 1119.6 — #28
  - Gemini 3.7 Flash High — 487.01 ₽ — index 1059.6 — #53

- **medium** — Empty — no ranked model under 500

- **heavy** — Gemini 4 Hydrogen xHigh — 974.03 ₽ — index 1261.6 — #9
  - ⚠ Over cap: Gemini 4 Neon 1948.05 (#3) ranks better than this pick but exceeds the heavy ceiling of 1000 ₽


### MiniMax

- **fast** — MiniMax M3.1 Flash — 71.02 ₽ — index 1043.2 — #56

- **medium** — MiniMax M4 — 422.08 ₽ — index 1193.5 — #17
  - MiniMax M3 — 128.79 ₽ — index 970.0 — #70

- **heavy** — Empty — no ranked model under 1000


### xAI

- **fast** — Empty — no ranked model under 500

- **medium** — Empty — cheapest over budget: Grok 4.6 865.80 ₽

- **heavy** — Empty — no ranked model under 1000


## Unranked

Models within their tier's cap (fast 500.00, medium 500.00, heavy 1000.00 ₽) with no Agent Arena contender row — never eligible for a cell:

- deepseek/deepseek-chat — 130.95 ₽ — DeepSeek V3 — tier medium
- deepseek/deepseek-chat-v3-0324 — 135.28 ₽ — DeepSeek V3 0324 — tier medium
- deepseek/deepseek-chat-v3.1 — 129.87 ₽ — DeepSeek V3.1 — tier medium
- deepseek/deepseek-r1-0528 — 286.80 ₽ — R1 0528 — tier heavy
- deepseek/deepseek-v3.1-terminus — 137.45 ₽ — DeepSeek V3.1 Terminus — tier medium
- deepseek/deepseek-v3.1-terminus:exacto — 137.45 ₽ — DeepSeek V3.1 Terminus (exacto) — tier medium
- 💩 deepseek/deepseek-v3.2 — 69.26 ₽ — DeepSeek V3.2 — tier medium
- deepseek/deepseek-v3.2-exp — 73.59 ₽ — DeepSeek V3.2 Exp — tier medium
- deepseek/deepseek-v4-flash — 31.82 ₽ — DeepSeek V4 Flash 0423 — tier fast
- deepseek/deepseek-v4-flash-0731 — 28.57 ₽ — DeepSeek V4 Flash 0731 — tier fast
- deepseek/deepseek-v4-flash-vision-exp — 93.33 ₽ — DeepSeek V4 Flash Vision Exp — tier fast
- deepseek/deepseek-v4-pro — 363.17 ₽ — DeepSeek V4 Pro 0423 — tier heavy
- deepseek/deepseek-v4.1-flash-1017 — 33.33 ₽ — DeepSeek V4.1 Flash 1017 — tier fast
- z-ai/glm-4.5 — 303.03 ₽ — GLM 4.5 — tier heavy
- z-ai/glm-4.5-air — 108.23 ₽ — GLM 4.5 Air — tier heavy
- z-ai/glm-4.5v — 259.74 ₽ — GLM 4.5V — tier heavy
- z-ai/glm-4.6 — 270.56 ₽ — GLM 4.6 — tier heavy
- z-ai/glm-4.6:exacto — 270.56 ₽ — GLM 4.6 (exacto) — tier heavy
- z-ai/glm-4.6v — 129.87 ₽ — GLM 4.6V — tier heavy
- z-ai/glm-4.7 — 232.68 ₽ — GLM 4.7 — tier heavy
- z-ai/glm-4.7-flash — 49.84 ₽ — GLM 4.7 Flash — tier fast
- z-ai/glm-5 — 272.73 ₽ — GLM 5 — tier heavy
- z-ai/glm-5-turbo — 562.77 ₽ — GLM 5 Turbo — tier heavy
- z-ai/glm-5.1 — 389.61 ₽ — GLM 5.1 — tier heavy
- z-ai/glm-5.3-flashx — 192.86 ₽ — GLM 5.3 FlashX — tier fast
- z-ai/glm-5.3-flashx-legal — 175.32 ₽ — GLM 5.3 FlashX Legal — tier fast
- z-ai/glm-5.3-prime — 753.25 ₽ — GLM 5.3 Prime — tier heavy
- z-ai/glm-5v-turbo — 562.77 ₽ — GLM 5V Turbo — tier heavy
- google/gemini-2.5-flash-lite — 54.11 ₽ — Gemini 2.5 Flash Lite — tier fast
- google/gemini-3-flash-preview — 378.79 ₽ — Gemini 3 Flash Preview — tier fast
- google/gemini-3.1-flash-lite — 189.39 ₽ — Gemini 3.1 Flash Lite — tier fast
- google/gemini-3.1-flash-lite-preview — 189.39 ₽ — Gemini 3.1 Flash Lite Preview — tier fast
- google/gemini-3.5-flash-lite — 303.03 ₽ — Gemini 3.5 Flash Lite — tier fast
- google/gemini-3.6-flash — 487.01 ₽ — Gemini 3.6 Flash — tier fast
- google/gemma-2-27b-it — 140.69 ₽ — Gemma 2 27B — tier medium
- google/gemma-3-12b-it — 21.65 ₽ — Gemma 3 12B — tier medium
- google/gemma-3-27b-it — 25.97 ₽ — Gemma 3 27B — tier medium
- google/gemma-3-4b-it — 9.74 ₽ — Gemma 3 4B — tier medium
- google/gemma-4-26b-a4b-it — 22.50 ₽ — Gemma 4 26B A4B — tier medium
- google/gemma-4-31b-it — 42.42 ₽ — Gemma 4 31B — tier medium
- moonshotai/kimi-k2.5 — 324.68 ₽ — Kimi K2.5 — tier medium
- moonshotai/kimi-k2.6 — 305.20 ₽ — Kimi K2.6 — tier medium
- moonshotai/kimi-k2.7-code — 389.61 ₽ — Kimi K2.7 Code — tier medium
- meta-llama/llama-3.1-70b-instruct — 155.84 ₽ — Llama 3.1 70B Instruct — tier medium
- meta-llama/llama-3.1-8b-instruct — 6.49 ₽ — Llama 3.1 8B Instruct — tier medium
- meta-llama/llama-3.2-3b-instruct — 41.13 ₽ — Llama 3.2 3B Instruct — tier medium
- meta-llama/llama-3.3-70b-instruct — 45.45 ₽ — Llama 3.3 70B Instruct — tier medium
- meta-llama/llama-4-maverick — 146.10 ₽ — Llama 4 Maverick — tier medium
- meta-llama/llama-4-scout — 43.29 ₽ — Llama 4 Scout — tier medium
- meta-llama/llama-guard-4-12b — 38.96 ₽ — Llama Guard 4 12B — tier medium
- meta/muse-glimmer-30b — 146.10 ₽ — Muse Glimmer 30B — tier medium
- meta/muse-spark-1.2-contributor — 32.47 ₽ — Muse Spark 1.2 Contributor — tier medium
- meta/muse-spark-1.3-contributor — 32.47 ₽ — Muse Spark 1.3 Contributor — tier medium
- minimax/minimax-m2.5 — 162.34 ₽ — MiniMax M2.5 — tier medium
- minimax/minimax-m2.7 — 259.74 ₽ — MiniMax M2.7 — tier medium
- openai/gpt-4.1-mini — 216.45 ₽ — GPT-4.1 Mini — tier fast
- openai/gpt-4o-mini — 81.17 ₽ — GPT-4o-mini — tier fast
- openai/gpt-4o-mini-2024-07-18 — 81.17 ₽ — GPT-4o-mini (2024-07-18) — tier fast
- openai/gpt-5-mini — 243.51 ₽ — GPT-5 Mini — tier fast
- openai/gpt-5-nano — 48.70 ₽ — GPT-5 Nano — tier fast
- openai/gpt-5.1-codex-mini — 243.51 ₽ — GPT-5.1-Codex-Mini — tier fast
- openai/gpt-5.4-nano — 164.77 ₽ — GPT-5.4 Nano — tier fast
- openai/gpt-5.6-luna-pro — 151.52 ₽ — GPT-5.6 Luna Pro — tier fast
- openai/gpt-6-luna-pro — 64.94 ₽ — GPT-6 Luna Pro — tier fast
- openai/gpt-oss-120b — 19.48 ₽ — gpt-oss-120b — tier medium
- openai/gpt-oss-120b:exacto — 19.48 ₽ — gpt-oss-120b (exacto) — tier medium
- openai/gpt-oss-20b — 11.04 ₽ — gpt-oss-20b — tier medium
- openai/gpt-oss-safeguard-20b — 29.22 ₽ — gpt-oss-safeguard-20b — tier medium
- qwen/qwen-2.5-72b-instruct — 82.25 ₽ — Qwen2.5 72B Instruct — tier medium
- qwen/qwen-2.5-coder-32b-instruct — 179.65 ₽ — Qwen2.5 Coder 32B Instruct — tier medium
- qwen/qwen-plus — 112.55 ₽ — Qwen-Plus — tier medium
- qwen/qwen2.5-vl-72b-instruct — 194.81 ₽ — Qwen2.5 VL 72B Instruct — tier medium
- qwen/qwen3-14b — 38.96 ₽ — Qwen3 14B — tier medium
- qwen/qwen3-235b-a22b-2507 — 69.26 ₽ — Qwen3 235B A22B Instruct 2507 — tier medium
- qwen/qwen3-30b-a3b — 67.10 ₽ — Qwen3 30B A3B — tier medium
- qwen/qwen3-30b-a3b-instruct-2507 — 42.21 ₽ — Qwen3 30B A3B Instruct 2507 — tier medium
- qwen/qwen3-32b — 38.96 ₽ — Qwen3 32B — tier medium
- qwen/qwen3-coder — 140.69 ₽ — Qwen3 Coder 480B A35B — tier medium
- qwen/qwen3-coder-30b-a3b-instruct — 37.88 ₽ — Qwen3 Coder 30B A3B Instruct — tier medium
- qwen/qwen3-coder-flash — 126.62 ₽ — Qwen3 Coder Flash — tier fast
- qwen/qwen3-coder-next — 99.57 ₽ — Qwen3 Coder Next — tier medium
- qwen/qwen3-coder:exacto — 140.69 ₽ — Qwen3 Coder 480B A35B (exacto) — tier medium
- qwen/qwen3-next-80b-a3b-instruct — 128.79 ₽ — Qwen3 Next 80B A3B Instruct — tier medium
- qwen/qwen3-vl-235b-a22b-instruct — 116.88 ₽ — Qwen3 VL 235B A22B Instruct — tier medium
- qwen/qwen3-vl-30b-a3b-instruct — 81.17 ₽ — Qwen3 VL 30B A3B Instruct — tier medium
- qwen/qwen3-vl-8b-instruct — 108.23 ₽ — Qwen3 VL 8B Instruct — tier medium
- qwen/qwen3.5-122b-a10b — 253.25 ₽ — Qwen3.5-122B-A10B — tier medium
- qwen/qwen3.5-27b — 181.82 ₽ — Qwen3.5-27B — tier medium
- qwen/qwen3.5-35b-a3b — 88.20 ₽ — Qwen3.5-35B-A3B — tier medium
- qwen/qwen3.5-397b-a17b — 295.45 ₽ — Qwen3.5 397B A17B — tier medium
- qwen/qwen3.5-9b — 20.36 ₽ — Qwen3.5-9B — tier medium
- qwen/qwen3.5-flash-02-23 — 35.17 ₽ — Qwen3.5-Flash — tier fast
- qwen/qwen3.5-plus-02-15 — 196.97 ₽ — Qwen3.5 Plus 2026-02-15 — tier medium
- qwen/qwen3.5-plus-20260420 — 227.27 ₽ — Qwen3.5 Plus 2026-04-20 — tier medium
- qwen/qwen3.6-27b — 290.04 ₽ — Qwen3.6 27B — tier medium
- qwen/qwen3.6-35b-a3b — 81.17 ₽ — Qwen3.6 35B A3B — tier medium
- qwen/qwen3.6-flash — 142.05 ₽ — Qwen3.6 Flash — tier fast
- qwen/qwen3.6-plus — 246.21 ₽ — Qwen3.6 Plus — tier medium
- qwen/qwen3.7-flash — 17.32 ₽ — Qwen3.7 Flash — tier fast
- qwen/qwen3.8-omni-flash — 67.10 ₽ — Qwen3.8 Omni Flash — tier fast
- x-ai/grok-4.20 — 405.84 ₽ — Grok 4.20 — tier medium
- x-ai/grok-4.20-multi-agent — 405.84 ₽ — Grok 4.20 Multi-Agent — tier medium
- x-ai/grok-4.3 — 446.43 ₽ — Grok 4.3 — tier medium

### Rank-only contenders

Ranked by arena.ai but absent from the RouterAI catalogue, so they have no price and can never fill a cell:

- MiMo-V2.5-Pro — #71 — index 965.6
- Spark-X2.6 — #72 — index 942.4

## Notes

- heavy / Google — Over cap: Gemini 4 Neon 1948.05 (#3) ranks better than this pick but exceeds the heavy ceiling of 1000 ₽

## Charts

- `charts.html` — the only chart artifact: interactive preset charts plus two index-vs-price scatter panels (matrix picks; matrix picks + the `## Alternatives` models). Points are positioned by the Agent Arena Index and coloured by vendor; the dashed frontier is computed over matrix picks only.
- A shared fast/medium/heavy filter grays out non-selected tiers on both scatter panels without removing any dot; unchecked-all shows everything.

## Changes since previous snapshot

Comparing **2026-12-07** → **2026-12-08**. Only models selected by a preset or a matrix cell are compared; the rest of the 315 stored models is catalogue churn, not a price signal.

### New selected models

- none

### Removed selected models

- none

### Price changes

- `anthropic/claude-haiku-5.5` input: 10.84 → 10.82 (down 0.18%)
- `anthropic/claude-haiku-5.5` output: 54.20 → 54.11 (down 0.17%)
- `anthropic/claude-haiku-5.5` sum: 65.03 → 64.94 (down 0.14%)
- `deepseek/deepseek-v4-pro-0813` input: 45.47 → 100.00 (up 119.93%)
- `deepseek/deepseek-v4-pro-0813` output: 136.41 → 300.00 (up 119.93%)
- `deepseek/deepseek-v4-pro-0813` sum: 181.88 → 400.00 (up 119.93%)
- `deepseek/deepseek-v4.1-flash` input: 16.69 → 16.67 (down 0.12%)
- `deepseek/deepseek-v4.1-flash` output: 50.08 → 50.00 (down 0.16%)
- `deepseek/deepseek-v4.1-flash` sum: 66.77 → 66.67 (down 0.15%)
- `deepseek/deepseek-v4.1-flash-1017` output: 30.35 → 30.30 (down 0.16%)
- `deepseek/deepseek-v4.1-flash-1017` sum: 33.38 → 33.33 (down 0.15%)
- `google/gemini-3.8-flash` input: 81.29 → 81.17 (down 0.15%)
- `google/gemini-3.8-flash` output: 406.47 → 405.84 (down 0.15%)
- `google/gemini-3.8-flash` sum: 487.76 → 487.01 (down 0.15%)
- `google/gemini-4-hydrogen` input: 162.59 → 162.34 (down 0.15%)
- `google/gemini-4-hydrogen` output: 812.94 → 811.69 (down 0.15%)
- `google/gemini-4-hydrogen` sum: 975.52 → 974.03 (down 0.15%)
- `meta/muse-ember` input: 10.84 → 10.82 (down 0.18%)
- `meta/muse-ember` output: 54.20 → 54.11 (down 0.17%)
- `meta/muse-ember` sum: 65.03 → 64.94 (down 0.14%)
- `minimax/minimax-m3.1-flash` input: 14.63 → 14.20 (down 2.94%)
- `minimax/minimax-m3.1-flash` output: 58.53 → 56.82 (down 2.92%)
- `minimax/minimax-m3.1-flash` sum: 73.16 → 71.02 (down 2.93%)
- `minimax/minimax-m4` input: 86.71 → 86.58 (down 0.15%)
- `minimax/minimax-m4` output: 336.01 → 335.50 (down 0.15%)
- `minimax/minimax-m4` sum: 422.73 → 422.08 (down 0.15%)
- `moonshotai/kimi-k3.1-pro` input: 145.24 → 145.02 (down 0.15%)
- `moonshotai/kimi-k3.1-pro` output: 726.22 → 725.11 (down 0.15%)
- `moonshotai/kimi-k3.1-pro` sum: 871.47 → 870.13 (down 0.15%)
- `openai/gpt-6-luna` input: 10.84 → 10.82 (down 0.18%)
- `openai/gpt-6-luna` output: 54.20 → 54.11 (down 0.17%)
- `openai/gpt-6-luna` sum: 65.03 → 64.94 (down 0.14%)
- `qwen/qwen3.8-flash` input: 16.26 → 16.23 (down 0.18%)
- `qwen/qwen3.8-flash` output: 50.94 → 50.87 (down 0.14%)
- `qwen/qwen3.8-flash` sum: 67.20 → 67.10 (down 0.15%)
- `qwen/qwen4-35b-a3b` input: 4.34 → 4.22 (down 2.76%)
- `qwen/qwen4-35b-a3b` output: 27.10 → 31.39 (up 15.83%)
- `qwen/qwen4-35b-a3b` sum: 31.43 → 35.61 (up 13.30%)
- `qwen/qwen4-max` input: 154.46 → 154.22 (down 0.16%)
- `qwen/qwen4-max` output: 463.37 → 462.66 (down 0.15%)
- `qwen/qwen4-max` sum: 617.83 → 616.88 (down 0.15%)
- `z-ai/glm-5.3` input: 7.57 → 7.55 (down 0.26%)
- `z-ai/glm-5.3` output: 143.08 → 142.86 (down 0.15%)
- `z-ai/glm-5.3` sum: 150.64 → 150.41 (down 0.15%)
- `z-ai/glm-5.3-flash` input: 5.40 → 6.05 (up 12.04%)
- `z-ai/glm-5.3-flash` output: 12.37 → 11.88 (down 3.96%)
- `z-ai/glm-5.3-flash` sum: 17.77 → 17.92 (up 0.84%)
- `z-ai/glm-5.4` input: 130.07 → 129.87 (down 0.15%)
- `z-ai/glm-5.4` output: 433.57 → 432.90 (down 0.15%)
- `z-ai/glm-5.4` sum: 563.64 → 562.77 (down 0.15%)

## Intraday reprices (same day)

None recorded.

## Selection audit

Every matrix cell with its source: `heuristic` (newest Arena-ranked model of the class), `override` (`tiers.yml`), `unresolved` (bad override id) or `empty`. `Arena board`/`Arena rank` show which board the pick was scored on.

| Tier | Vendor | Source | Resolved id | Model | ₽ sum | Arena board | Arena rank |
|---|---|---|---|---|---|---|---|
| fast | Anthropic | heuristic | anthropic/claude-haiku-5.5 | Claude Haiku 5.5 | 64.94 | agentic | 34 |
| fast | OpenAI | heuristic | openai/gpt-6-luna | GPT-6 Luna | 64.94 | agentic | 38 |
| fast | DeepSeek | heuristic | deepseek/deepseek-v4.1-flash | DeepSeek V4.1 Flash | 66.67 | agentic | 35 |
| fast | Kimi | empty | — | — | — | — | — |
| fast | Meta | heuristic | meta/muse-ember | Muse Ember | 64.94 | agentic | 40 |
| fast | Qwen | heuristic | qwen/qwen3.8-flash | Qwen3.8 Flash | 67.10 | agentic | 59 |
| fast | GLM | heuristic | z-ai/glm-5.3-flash | GLM 5.3 Flash | 17.92 | agentic | 55 |
| fast | Google | heuristic | google/gemini-3.8-flash | Gemini 3.8 Flash | 487.01 | agentic | 28 |
| fast | MiniMax | heuristic | minimax/minimax-m3.1-flash | MiniMax M3.1 Flash | 71.02 | agentic | 56 |
| fast | xAI | empty | — | — | — | — | — |
| medium | Anthropic | empty | — | — | — | — | — |
| medium | OpenAI | empty | — | — | — | — | — |
| medium | DeepSeek | empty | — | — | — | — | — |
| medium | Kimi | empty | — | — | — | — | — |
| medium | Meta | empty | — | — | — | — | — |
| medium | Qwen | heuristic | qwen/qwen4-35b-a3b | Qwen4 35B A3B | 35.61 | agentic | 46 |
| medium | GLM | empty | — | — | — | — | — |
| medium | Google | empty | — | — | — | — | — |
| medium | MiniMax | heuristic | minimax/minimax-m4 | MiniMax M4 | 422.08 | agentic | 17 |
| medium | xAI | empty | — | — | — | — | — |
| heavy | Anthropic | empty | — | — | — | — | — |
| heavy | OpenAI | empty | — | — | — | — | — |
| heavy | DeepSeek | heuristic | deepseek/deepseek-v4-pro-0813 | DeepSeek V4 Pro 0813 | 400.00 | agentic | 49 |
| heavy | Kimi | heuristic | moonshotai/kimi-k3.1-pro | Kimi K3.1 Pro | 870.13 | agentic | 25 |
| heavy | Meta | empty | — | — | — | — | — |
| heavy | Qwen | heuristic | qwen/qwen4-max | Qwen4 Max | 616.88 | agentic | 22 |
| heavy | GLM | heuristic | z-ai/glm-5.4 | GLM 5.4 | 562.77 | agentic | 27 |
| heavy | Google | heuristic | google/gemini-4-hydrogen | Gemini 4 Hydrogen | 974.03 | agentic | 9 |
| heavy | MiniMax | empty | — | — | — | — | — |
| heavy | xAI | empty | — | — | — | — | — |

## Overrides file

- Path: `opencode-model-router.overrides.jsonc` (skill root; rewrite of the same file every run)
- Presets written: 4, cheapest first; `activePreset` = `glm-flash-ds-flash-pro` (451.25 ₽).
- The provider-registration snippet and the `effort` caveat are comments at the top of the file.

```jsonc
// Generated by the routerai-monitor skill — do not edit by hand;
// edit pools.yml and re-run `report` instead.
// Copy over ~/.config/opencode/opencode-model-router.overrides.jsonc
// Prices: RUB per 1M tokens (prompt + completion), snapshot 2026-12-08.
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
//   "minimax/minimax-m4": {}
//   "z-ai/glm-5.3": {}
//   "z-ai/glm-5.3-flash": {}
//   "~anthropic/claude-haiku-latest": {}
//   "~deepseek/deepseek-v4-flash-latest": {}
//   "~deepseek/deepseek-v4-pro-latest": {}
//   "~z-ai/glm-flash-latest": {}

{
  "presets": {
    // 451.25 ₽ per 1M tokens (17.92 fast + 33.33 medium + 400.00 heavy)
    "glm-flash-ds-flash-pro": {
      "fast": { "model": "routerai/~z-ai/glm-flash-latest", "reasoning": { "effort": "low" }, "costRatio": 1 },
      "medium": { "model": "routerai/~deepseek/deepseek-v4-flash-latest", "reasoning": { "effort": "high" }, "costRatio": 1.86 },
      "heavy": { "model": "routerai/~deepseek/deepseek-v4-pro-latest", "reasoning": { "effort": "high" }, "costRatio": 22.32 }
    },
    // 466.66 ₽ per 1M tokens (33.33 fast + 33.33 medium + 400.00 heavy)
    "deepseek-flash-pro": {
      "fast": { "model": "routerai/~deepseek/deepseek-v4-flash-latest", "reasoning": { "effort": "low" }, "costRatio": 1 },
      "medium": { "model": "routerai/~deepseek/deepseek-v4-flash-latest", "reasoning": { "effort": "high" }, "costRatio": 1 },
      "heavy": { "model": "routerai/~deepseek/deepseek-v4-pro-latest", "reasoning": { "effort": "high" }, "costRatio": 12 }
    },
    // 482.86 ₽ per 1M tokens (17.92 fast + 64.94 medium + 400.00 heavy)
    "glm-haiku-ds": {
      "fast": { "model": "routerai/~z-ai/glm-flash-latest", "reasoning": { "effort": "low" }, "costRatio": 1 },
      "medium": { "model": "routerai/~anthropic/claude-haiku-latest", "reasoning": { "effort": "high" }, "costRatio": 3.62 },
      "heavy": { "model": "routerai/~deepseek/deepseek-v4-pro-latest", "reasoning": { "effort": "high" }, "costRatio": 22.32 }
    },
    // 590.41 ₽ per 1M tokens (17.92 fast + 150.41 medium + 422.08 heavy)
    "flash-glm-minimax": {
      "fast": { "model": "routerai/z-ai/glm-5.3-flash", "reasoning": { "effort": "low" }, "costRatio": 1 },
      "medium": { "model": "routerai/z-ai/glm-5.3", "reasoning": { "effort": "high" }, "costRatio": 8.39 },
      "heavy": { "model": "routerai/minimax/minimax-m4", "reasoning": { "effort": "high" }, "costRatio": 23.55 }
    }
  },
  "activePreset": "glm-flash-ds-flash-pro"
}
```

## Data quality

- Chat models stored: 315
- Models selected (preset or matrix): 17
- Cells filled: 15 / 30
- Cells empty: 15
- Unresolved overrides: 0
- Distinct snapshot days on record: 5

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

