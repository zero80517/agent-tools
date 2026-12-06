# RouterAI model prices — 2026-12-04

- Day (latest snapshot): **2026-12-04**
- Source: https://routerai.ru/api/v1/models
- Rates: RUB per 1M tokens (currency per RouterAI docs, no FX conversion)
- Cost ceiling (preset pools): 500.00 ₽ per 1M tokens, sum of prompt + completion
- Matrix ceiling: 500.00 ₽ per 1M tokens
- Source of truth:
  - routerai.ru/llms-full.txt ~7655: list_models gives ₽ per 1M tokens; get_model / list_model_endpoints give ₽ per pricing_units unit
  - routerai.ru/llms-full.txt ~841: pricing = ₽ for this provider
  - cross-check: anthropic/claude-fable-5.2 pricing.prompt 0.0008615152 × 1e6 = 861.52 ₽, matching the ₽/1M figure published for that model
- Snapshot days on record: 1
- Catalogue: 628 entries fetched, 322 chat models stored, 306 non-chat kept in `data/raw/` only

> Only 1 snapshot day so far — this is a single date, never a trend.

## Cell format

Matrix cells are picked by **model class, not by price**: a `flash`/`mini` model is `fast`, a `pro`/`max`/`opus`/`r1` model is `heavy`, everything else is `medium`. Within one (tier, vendor) cell the **priciest model at or below 500.00 ₽** wins; `tiers.yml` overrides any cell. Each cell is `<model name> — <median sum> ± <sample sd> (<N> days)`:

- `<model name>` is the catalogue name with the vendor prefix stripped (e.g. `Claude Haiku 5.5`).
- `<median sum>` is that model's median across its recorded days, 2 decimals, no currency symbol (the table header carries `RUB per 1M tokens`).
- With one day the cell is `<model name> — <sum> (1 day)`; with N≥2 days it adds `± <sample sd> (N days)`.
- An empty cell renders as an em dash (`—`): no model of that class for that vendor fits under the 500.00 ₽ ceiling.

## Preset pools — RUB per 1M tokens

| Preset | Models (fast → medium → heavy) | Price |
|---|---|---|
| deepseek-flash-pro | fast: DeepSeek V4.1 Flash 1017 @low → medium: DeepSeek V4.1 Flash 1017 @medium → heavy: DeepSeek V4 Pro 0813 @high | 464.36 |

> Price is the sum of the three tiers' sum prices. Every tier must stay at or below 500.00 ₽; a preset that breaks the ceiling is refused by `report` (the overrides file is not written) but still listed here.

## Sum (prompt + completion) — RUB per 1M tokens

| Tier | Anthropic | OpenAI | DeepSeek | Kimi | Meta | Qwen | GLM | Google | MiniMax | xAI |
|---|---|---|---|---|---|---|---|---|---|---|
| fast | Claude Haiku 5.5 — 64.61 (1 day) | — | DeepSeek V4.1 Flash 1017 — 33.17 (1 day) | — | — | Qwen3.7 Flash — 17.23 (1 day) | GLM 5.3 Flash — 17.65 (1 day) | — | — | — |
| medium | — | GPT-6 Luna — 64.61 (1 day) | — | Kimi K2.6 — 235.84 (1 day) | Muse Ember — 64.61 (1 day) | Qwen3.7 Plus — 172.30 (1 day) | — | — | — | — |
| heavy | — | — | DeepSeek V4 Pro 0813 — 398.02 (1 day) | — | — | — | — | — | — | — |

> Sum is rounded once from the raw per-token prices; adding the rounded Input and Output cells can differ by 0.01.

## Input (prompt) — RUB per 1M tokens

| Tier | Anthropic | OpenAI | DeepSeek | Kimi | Meta | Qwen | GLM | Google | MiniMax | xAI |
|---|---|---|---|---|---|---|---|---|---|---|
| fast | Claude Haiku 5.5 — 10.77 (1 day) | — | DeepSeek V4.1 Flash 1017 — 3.02 (1 day) | — | — | Qwen3.7 Flash — 3.23 (1 day) | GLM 5.3 Flash — 5.37 (1 day) | — | — | — |
| medium | — | GPT-6 Luna — 10.77 (1 day) | — | Kimi K2.6 — 42.00 (1 day) | Muse Ember — 10.77 (1 day) | Qwen3.7 Plus — 34.46 (1 day) | — | — | — | — |
| heavy | — | — | DeepSeek V4 Pro 0813 — 99.51 (1 day) | — | — | — | — | — | — | — |

## Output (completion) — RUB per 1M tokens

| Tier | Anthropic | OpenAI | DeepSeek | Kimi | Meta | Qwen | GLM | Google | MiniMax | xAI |
|---|---|---|---|---|---|---|---|---|---|---|
| fast | Claude Haiku 5.5 — 53.84 (1 day) | — | DeepSeek V4.1 Flash 1017 — 30.15 (1 day) | — | — | Qwen3.7 Flash — 14.00 (1 day) | GLM 5.3 Flash — 12.29 (1 day) | — | — | — |
| medium | — | GPT-6 Luna — 53.84 (1 day) | — | Kimi K2.6 — 193.84 (1 day) | Muse Ember — 53.84 (1 day) | Qwen3.7 Plus — 137.84 (1 day) | — | — | — | — |
| heavy | — | — | DeepSeek V4 Pro 0813 — 298.52 (1 day) | — | — | — | — | — | — | — |

## Cache read — RUB per 1M tokens

| Tier | Anthropic | OpenAI | DeepSeek | Kimi | Meta | Qwen | GLM | Google | MiniMax | xAI |
|---|---|---|---|---|---|---|---|---|---|---|
| fast | Claude Haiku 5.5 — 1.08 (1 day) | — | DeepSeek V4.1 Flash 1017 — 0.15 (1 day) | — | — | Qwen3.7 Flash — 0.65 (1 day) | GLM 5.3 Flash — 4.52 (1 day) | — | — | — |
| medium | — | GPT-6 Luna — 1.08 (1 day) | — | Kimi K2.6 — 4.20 (1 day) | Muse Ember — 0.43 (1 day) | Qwen3.7 Plus — 6.89 (1 day) | — | — | — | — |
| heavy | — | — | DeepSeek V4 Pro 0813 — 3.32 (1 day) | — | — | — | — | — | — | — |

## Cache write — RUB per 1M tokens

| Tier | Anthropic | OpenAI | DeepSeek | Kimi | Meta | Qwen | GLM | Google | MiniMax | xAI |
|---|---|---|---|---|---|---|---|---|---|---|
| fast | Claude Haiku 5.5 — 13.46 (1 day) | — | — | — | — | Qwen3.7 Flash — 4.09 (1 day) | — | — | — | — |
| medium | — | GPT-6 Luna — 13.46 (1 day) | — | — | Muse Ember — 13.46 (1 day) | Qwen3.7 Plus — 43.08 (1 day) | — | — | — | — |
| heavy | — | — | — | — | — | — | — | — | — | — |

## Charts

- `charts.html` — interactive charts, one panel per preset (hover for the value, click a point to pin its model name, click the legend to hide a line).
- `chart_deepseek-flash-pro.svg` — static sum-price twin of `deepseek-flash-pro`.

## Changes since previous snapshot

No previous snapshot day yet.

## Intraday reprices (same day)

None recorded.

## Selection audit

Every matrix cell with its source: `heuristic` (filled by model class), `override` (`tiers.yml`), `unresolved` (bad override id) or `empty`.

| Tier | Vendor | Source | Resolved id | Model | ₽ sum |
|---|---|---|---|---|---|
| fast | Anthropic | heuristic | anthropic/claude-haiku-5.5 | Claude Haiku 5.5 | 64.61 |
| fast | OpenAI | empty | — | — | — |
| fast | DeepSeek | heuristic | deepseek/deepseek-v4.1-flash-1017 | DeepSeek V4.1 Flash 1017 | 33.17 |
| fast | Kimi | empty | — | — | — |
| fast | Meta | empty | — | — | — |
| fast | Qwen | heuristic | qwen/qwen3.7-flash | Qwen3.7 Flash | 17.23 |
| fast | GLM | heuristic | z-ai/glm-5.3-flash | GLM 5.3 Flash | 17.65 |
| fast | Google | empty | — | — | — |
| fast | MiniMax | empty | — | — | — |
| fast | xAI | empty | — | — | — |
| medium | Anthropic | empty | — | — | — |
| medium | OpenAI | heuristic | openai/gpt-6-luna | GPT-6 Luna | 64.61 |
| medium | DeepSeek | empty | — | — | — |
| medium | Kimi | heuristic | moonshotai/kimi-k2.6 | Kimi K2.6 | 235.84 |
| medium | Meta | heuristic | meta/muse-ember | Muse Ember | 64.61 |
| medium | Qwen | heuristic | qwen/qwen3.7-plus | Qwen3.7 Plus | 172.30 |
| medium | GLM | empty | — | — | — |
| medium | Google | empty | — | — | — |
| medium | MiniMax | empty | — | — | — |
| medium | xAI | empty | — | — | — |
| heavy | Anthropic | empty | — | — | — |
| heavy | OpenAI | empty | — | — | — |
| heavy | DeepSeek | heuristic | deepseek/deepseek-v4-pro-0813 | DeepSeek V4 Pro 0813 | 398.02 |
| heavy | Kimi | empty | — | — | — |
| heavy | Meta | empty | — | — | — |
| heavy | Qwen | empty | — | — | — |
| heavy | GLM | empty | — | — | — |
| heavy | Google | empty | — | — | — |
| heavy | MiniMax | empty | — | — | — |
| heavy | xAI | empty | — | — | — |

## Overrides file

- Path: `opencode-model-router.overrides.jsonc` (skill root; rewrite of the same file every run)
- Presets written: 1, cheapest first; `activePreset` = `deepseek-flash-pro` (464.36 ₽).
- The provider-registration snippet and the `effort` caveat are comments at the top of the file.

```jsonc
// Generated by the routerai-monitor skill — do not edit by hand;
// edit pools.yml and re-run `report` instead.
// Copy over ~/.config/opencode/opencode-model-router.overrides.jsonc
// Prices: RUB per 1M tokens (prompt + completion), snapshot 2026-12-04.
//
// IMPORTANT: a tier's `effort` field is IGNORED for provider families the
// plugin does not recognise, and `routerai` is one of them: isOpenAIModel()
// only matches openai/, gpt-, o1/o3/o4, so `effort` is dropped with a
// warning and the tier silently runs at the provider default.
// `reasoning: { effort: ... }` is NOT family-gated: it sets
// agent.options.reasoningEffort, which is why every tier below uses it.
//
// Required provider registration in opencode.jsonc:
//   "~deepseek/deepseek-v4-flash-latest": {}
//   "~deepseek/deepseek-v4-pro-latest": {}

{
  "presets": {
    // 464.36 ₽ per 1M tokens (33.17 fast + 33.17 medium + 398.02 heavy)
    "deepseek-flash-pro": {
      "fast": { "model": "routerai/~deepseek/deepseek-v4-flash-latest", "reasoning": { "effort": "low" }, "costRatio": 1 },
      "medium": { "model": "routerai/~deepseek/deepseek-v4-flash-latest", "reasoning": { "effort": "medium" }, "costRatio": 1 },
      "heavy": { "model": "routerai/~deepseek/deepseek-v4-pro-latest", "reasoning": { "effort": "high" }, "costRatio": 12.0 }
    }
  },
  "activePreset": "deepseek-flash-pro"
}
```

## Data quality

- Chat models stored: 23
- Models selected (preset or matrix): 9
- Cells filled: 9 / 30
- Cells empty: 21
- Unresolved overrides: 0
- Distinct snapshot days on record: 1

Gaps — no model of that class under 500.00 ₽:

- Anthropic has no heavy model at or below 500.00 ₽
- Anthropic has no medium model at or below 500.00 ₽
- DeepSeek has no medium model at or below 500.00 ₽
- GLM has no heavy model at or below 500.00 ₽
- GLM has no medium model at or below 500.00 ₽
- Google has no fast model at or below 500.00 ₽
- Google has no heavy model at or below 500.00 ₽
- Google has no medium model at or below 500.00 ₽
- Kimi has no fast model at or below 500.00 ₽
- Kimi has no heavy model at or below 500.00 ₽
- Meta has no fast model at or below 500.00 ₽
- Meta has no heavy model at or below 500.00 ₽
- MiniMax has no fast model at or below 500.00 ₽
- MiniMax has no heavy model at or below 500.00 ₽
- MiniMax has no medium model at or below 500.00 ₽
- OpenAI has no fast model at or below 500.00 ₽
- OpenAI has no heavy model at or below 500.00 ₽
- Qwen has no heavy model at or below 500.00 ₽
- xAI has no fast model at or below 500.00 ₽
- xAI has no heavy model at or below 500.00 ₽
- xAI has no medium model at or below 500.00 ₽

