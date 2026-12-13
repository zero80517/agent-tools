# OpenCode Go models — 2026-12-12

- Day (latest snapshot): **2026-12-12**
- Source: https://opencode.ai/inference/go/v1/models — read offline from `providers/opencode-go/data/go.db`
- Pricing model: subscription — prices are USD per 1M tokens as fetched, never rescaled; every number below names its plan
- Plans: go / go-plus / go-teams (configured plan: **go**)
- Provenance: Plan: go. Standard request profile: 10k input / 1k output tokens, no cache, equal effort across tiers. Snapshot day: 2026-12-12. Unit: allowance burn per standard request (fast = 1).
- Effort: emitted verbatim (`max`) — opencode-model-router 2.13.2 forwards reasoning.effort unclamped for non-Claude models (spike 2026-12-12)
- 5-hour rate caps are published estimates (HTML-only) — not scraped, not charted.
- Snapshot days on record: 1
- Catalogue: 38 models stored (32 chat, 3 decision, 3 embedding), 4 free (go.monthly_usage null): beam-contributor, iceman-contributor-free, muse-ember-1.1-free, subq-savant-1.4-free
- Ranking source: https://arena.ai/leaderboard/agent — Agent Arena Index (snapshot 2026-12-04), joined through `providers/opencode-go/data/arena_aliases.csv` (29 rows → 27 resolved ids / 8 unranked)
- Vendor join: canonical_id prefixes from the day's raw archive through the manifest `vendor_map` — never id substrings; a model without a canonical_id resolves to vendor unknown and is never a cell pick.

> Only 1 snapshot day so far — this is a single date, never a trend.

## Cell format

A cell is filled by the **best Agent Arena Index among that vendor's eligible ranked chat/decision models classified into that tier** — no ceilings: a ceiling protects a wallet, and a subscription has none. Class is declared per provider in the shared `data/model_tiers.json` (`tier_keywords` + `provider_tiers`); eligibility is the preset-candidacy predicate: `monthly_usage[go] > 0`, not `limited_regions`, not `training`. Free and region-blocked models never win a cell; they may appear under `## Alternatives` with a hatched ∞ marker.

- A cell is `model (index, #rank)`.
- `<model>` is the catalogue name with the vendor prefix stripped (e.g. `Claude Haiku 5.5`).
- `#rank` is the contender's Agent Arena Index rank; `index` is that contender's Agent Arena Index. Effort (`Max`/`High`/`Low`) is part of a contender's identity, so two efforts of one model compete as two models.
- An empty cell renders as `—`: no Agent Arena-ranked eligible model of that class for that vendor — an honest empty, not a gap.

## Preset pools — standard requests per month (plan go)

| Preset | Models (fast → medium → heavy) | Capacity (go) | Burn vs fast (go) | Notes |
|---|---|---|---|---|
| opencode-go-ds-glm | fast: deepseek-v4.1-flash @low → medium: deepseek-v4.1-flash @max (matrix: fast) → heavy: glm-5.3 @max | 47,619 / 47,619 / 10,870 | 1 : 1 : 4.38 | Cheaper pool, for when glm-5.3 burns the allowance too fast: honest burn on plan go 1 : 1 : 4.38 allowance per standard request (deepseek-v4.1-flash low / deepseek-v4.1-flash max / glm-5.3 max) — fast and medium share one model so the climb to medium costs no extra allowance per request, and heavy glm-5.3 burns ~8x less than minimax-m4. No costRatio is emitted: plugin tier defaults (1/5/20) at the default multiple (4) block every climb, so heavier tiers are explicit opt-in by mention. (2026-12-13) |
| opencode-go-ds-glm-minimax | fast: deepseek-v4.1-flash @max → medium: glm-5.3 @high (matrix: heavy) → heavy: minimax-m4 @high (matrix: medium) | 47,619 / 10,870 / 1,351 | 1 : 4.38 : 35.24 | Honest burn on plan go: 1 : 4.38 : 35.24 allowance per standard request (deepseek-v4.1-flash / glm-5.3 / minimax-m4); burn is price-based, unchanged by the 2026-12-13 effort drop max->high on medium/heavy. No costRatio is emitted: plugin tier defaults (1/5/20) at the default multiple (4) block every climb, so heavier tiers are explicit opt-in by mention. (2026-12-13) |

> Capacity = the go allowance ÷ the profile cost of one standard request (10k in / 1k out) — standard requests per month. Burn is the allowance one standard request eats, as a ratio of the pool's fast tier (unrounded derivation, 2 decimals at emit). A `(matrix: …)` mark names a preset model whose shared-rule tier differs from the tier the preset ships it in — the divergence is stated under `## Notes`.

### Ladder — plugin defaults block every climb

With plugin tier defaults (fast 1/medium 5/heavy 20 weighted requests) at the default `costCeiling.multiple` (4), all climbs are blocked — heavier tiers are explicit opt-in by mention:

| Climb | Weighted cost | Ceiling | Allowed |
|---|---|---|---|
| fast → medium | 6 | 4 | NO (6 > 4) |
| medium → heavy | 25 | 20 | NO (25 > 20) |
| fast → heavy | 21 | 4 | NO (21 > 4) |
| fast → medium → heavy | 26 | 4 | NO (26 > 4) |

> The generated presets carry no costRatio keys, so these plugin defaults are exactly what the router enforces; the burn ratios above are the honest economics for the human reading this report, not a router input. No config is set or suggested anywhere.

## Capacity matrix — tier × vendor picks

| Tier | Anthropic | OpenAI | DeepSeek | Kimi | Meta | Qwen | GLM | Google | MiniMax | xAI | Meituan | Reflection | StepFun | Subquadratic | Tencent | TypeSafe | Xiaomi |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fast | Claude Haiku 5.5 (1101.8, #34) | GPT-6 Luna (1098.8, #38) | DeepSeek V4.1 Flash 1017 (1101.3, #35) | — | — | Qwen3.8 Flash (1038.2, #59) | GLM-5.3-Flash (1047.5, #55) | — | MiniMax M3.1 Flash (1043.2, #56) | — | — | — | — | — | — | — | MiMo-V2.6-Flash (1079.3, #48) |
| medium | — | — | — | Kimi K3 (1095.1, #42) | — | Qwen3.7 Plus (992.8, #66) | — | — | MiniMax M4 (1193.5, #17) | Grok 4.7 (1114.9, #29) | — | — | Step 5 (1043.2, #57) | — | Hy4 (1166.3, #23) | — | — |
| heavy | — | — | DeepSeek V4 Pro (1073.4, #49) | Kimi K3.1 Pro (1145.8, #25) | — | Qwen4 Max (1170.9, #22) | GLM-5.4 (1130.1, #27) | Gemini 4 Argon (1230.8, #13) | — | — | — | — | — | — | — | — | MiMo-V2.6-Pro (1101.2, #36) |

> Each cell is `model (index, #rank)` — the best Agent Arena Index among that vendor's eligible ranked chat/decision models classified into that tier. Cells filled: 19 / 51; a vendor with no such model in a tier is an honest empty (`—`). Full picks, priced alternatives and the ∞ models are under `## Alternatives`.

## Models

Capacity = the go allowance ÷ the profile cost of one standard request (10k in / 1k out) — standard requests per month. Burn = allowance burn per standard request as a ratio of the preset's fast tier (deepseek-v4.1-flash). Prices as fetched; peak multipliers are catalogue entries, never applied to the headline numbers.

| Model | Type | In $/1M | Out $/1M | go $/mo | go-plus $/mo | go-teams $/mo | Capacity (go) | Burn vs fast | Peak | Flags | Effort | Arena Index | Rank |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| beam-contributor | chat | 0 | 0 | — | — | — | ∞ | — | — | free, limited_regions, training | low/medium/high/xhigh/max | 992.0 | 67 |
| claude-haiku-5-5 | chat | 0.1 | 0.5 | 15 | 60 | 20 | 10,000 | 4.76 | — | featured | low/medium/high/xhigh/max | 1101.8 | 34 |
| deepseek-v4-pro | chat | 0.66 | 1.98 | 15 | 60 | 20 | 1,748 | 27.24 | ×2 weekday UTC 01:00–04:00 and 06:00–10:00 | — | high/max | 1073.4 | 49 |
| deepseek-v4.1-flash | chat | 0.15 | 0.6 | 100 | 200 | 105 | 47,619 | 1 | ×2 weekday UTC 01:00–04:00 and 06:00–10:00 | featured | low/high/max | 1101.3 | 35 |
| deepseek-v4.1-flash-fast | chat | 0.3 | 1.2 | 20 | 80 | 25 | 4,762 | 10 | ×2 weekday UTC 01:00–04:00 and 06:00–10:00 | — | low/high/max | — | — |
| gemini-4-argon | chat | 4 | 20 | 15 | 60 | 20 | 250 | 190.48 | — | — | low/medium/high | 1230.8 | 13 |
| gemini-decision-1 | decision | 0.1 | 0 | 10 | 40 | 15 | 10,000 | 4.76 | — | — | — | — | — |
| gemini-embedding-2 | embedding | 0.2 | 0 | 10 | 40 | 15 | 5,000 | 9.52 | — | — | — | — | — |
| glm-5.3 | chat | 1.4 | 4.4 | 200 | 400 | 205 | 10,870 | 4.38 | — | featured | low/high/max | 1095.5 | 41 |
| glm-5.3-flash | chat | 0.15 | 0.5 | 60 | 180 | 65 | 30,000 | 1.59 | — | — | low/high/max | 1047.5 | 55 |
| glm-5.4 | chat | 1.4 | 4.4 | 15 | 60 | 20 | 815 | 58.41 | — | — | low/high/max | 1130.1 | 27 |
| gpt-5.6-luna | chat | 0.2 | 1.2 | 15 | 60 | 20 | 4,688 | 10.16 | — | — | none/low/medium/high/xhigh/max | 1048.8 | 54 |
| gpt-6-luna | chat | 0.1 | 0.5 | 15 | 60 | 20 | 10,000 | 4.76 | — | featured | none/low/medium/high/xhigh/max | 1098.8 | 38 |
| gpt-6-luna-decision | decision | 0.1 | 0 | 10 | 40 | 15 | 10,000 | 4.76 | — | — | — | — | — |
| grok-4.7 | chat | 2 | 6 | 15 | 60 | 20 | 577 | 82.54 | — | — | low/medium/high/xhigh | 1114.9 | 29 |
| hy4 | chat | 0.834 | 2.501 | 60 | 240 | 65 | 5,535 | 8.60 | — | — | none/high | 1166.3 | 23 |
| hy4-flash | chat | 0.07 | 0.281 | 100 | 200 | 105 | 101,937 | 0.47 | — | featured | none/high | — | — |
| iceman-contributor-free | chat | 0 | 0 | — | — | — | ∞ | — | — | free, training | — | — | — |
| jev-1.14 | decision | 0.042 | 0 | 10 | 40 | 15 | 23,810 | 2 | — | limited_regions | — | — | — |
| kimi-k3 | chat | 3 | 15 | 15 | 60 | 20 | 333 | 142.86 | — | — | max | 1095.1 | 42 |
| kimi-k3.1-pro | chat | 2 | 10 | 60 | 120 | 65 | 2,000 | 23.81 | — | featured | low/high/max | 1145.8 | 25 |
| longcat-2.5 | chat | 0.3 | 1.2 | 60 | 240 | 65 | 14,286 | 3.33 | — | — | — | — | — |
| mimo-v2.6-flash | chat | 0.14 | 0.28 | 60 | 120 | 65 | 35,714 | 1.33 | — | — | — | 1079.3 | 48 |
| mimo-v2.6-pro | chat | 0.435 | 0.87 | 15 | 60 | 20 | 2,874 | 16.57 | — | — | — | 1101.2 | 36 |
| minimax-m3 | chat | 0.3 | 1.2 | 60 | 180 | 65 | 14,286 | 3.33 | — | — | — | 970.0 | 70 |
| minimax-m3.1-flash | chat | 0.15 | 0.6 | 20 | 80 | 25 | 9,524 | 5 | — | — | low/medium/high/xhigh/max | 1043.2 | 56 |
| minimax-m4 | chat | 0.8 | 3.1 | 15 | 60 | 20 | 1,351 | 35.24 | — | — | low/medium/high/xhigh/max | 1193.5 | 17 |
| muse-ember-1.1-free | chat | 0 | 0 | — | — | — | ∞ | — | — | free, limited_regions | minimal/low/medium/high/xhigh/max | 1096.0 | 40 |
| muse-spark-1.2-contributor | chat | 0.1 | 0.2 | 60 | 120 | 65 | 50,000 | 0.95 | — | limited_regions, training | minimal/low/medium/high/xhigh | 979.9 | 68 |
| muse-spark-1.3-contributor | chat | 0.1 | 0.2 | 60 | 120 | 65 | 50,000 | 0.95 | — | limited_regions, training | minimal/low/medium/high/xhigh | 1111.2 | 30 |
| qwen3-embedding-8b | embedding | 0.01 | 0 | 10 | 40 | 15 | 100,000 | 0.48 | — | — | — | — | — |
| qwen3.7-plus | chat | 0.4 | 1.6 | 60 | 180 | 65 | 10,714 | 4.44 | — | — | — | 992.8 | 66 |
| qwen3.8-flash | chat | 0.15 | 0.47 | 30 | 90 | 35 | 15,228 | 3.13 | — | — | low/medium/xhigh | 1038.2 | 59 |
| qwen3.8-max | chat | 2 | 6 | 15 | 60 | 20 | 577 | 82.54 | — | — | low/medium/xhigh | 1087.8 | 44 |
| qwen4-max | chat | 1.5 | 4.5 | 15 | 60 | 20 | 769 | 61.90 | — | — | low/high/xhigh | 1170.9 | 22 |
| step-5 | chat | 1 | 2.7 | 60 | 180 | 65 | 4,724 | 10.08 | — | featured | low/medium/high/xhigh/max | 1043.2 | 57 |
| subq-savant-1.4-free | chat | 0 | 0 | — | — | — | ∞ | — | — | free, limited_regions, featured, beta | low/high/max | — | — |
| text-embedding-3-small | embedding | 0.02 | 0 | 10 | 40 | 15 | 50,000 | 0.95 | — | — | — | — | — |

> Peak column: time-of-day multipliers as fetched (deepseek-v4-pro, deepseek-v4.1-flash, deepseek-v4.1-flash-fast) — the headline numbers use base prices.

## Alternatives

Same-vendor, same-tier, ranked, non-pick models. Eligible alternatives lost their cell to a better-ranked pick; free and region-blocked models appear with a hatched ∞ marker and never won a cell.

### Anthropic

- **fast** — Claude Haiku 5.5 High — 10,000 req/mo — index 1101.8 — #34

- **medium** — Empty — no eligible ranked model of this class for this vendor.

- **heavy** — Empty — no eligible ranked model of this class for this vendor.


### OpenAI

- **fast** — GPT-6 Luna Max — 10,000 req/mo — index 1098.8 — #38
  - GPT-6 Luna Medium — 10,000 req/mo — index 1060.5 — #52
  - GPT-5.6 Luna xHigh — 4,688 req/mo — index 1048.8 — #54
  - GPT-6 Luna Low — 10,000 req/mo — index 1015.1 — #61

- **medium** — Empty — no eligible ranked model of this class for this vendor.

- **heavy** — Empty — no eligible ranked model of this class for this vendor.


### DeepSeek

- **fast** — DeepSeek V4.1 Flash 1017 Max — 47,619 req/mo — index 1101.3 — #35

- **medium** — Empty — no eligible ranked model of this class for this vendor.

- **heavy** — DeepSeek V4 Pro High — 1,748 req/mo — index 1073.4 — #49


### Kimi

- **fast** — Empty — no eligible ranked model of this class for this vendor.

- **medium** — Kimi K3 Max — 333 req/mo — index 1095.1 — #42

- **heavy** — Kimi K3.1 Pro Max — 2,000 req/mo — index 1145.8 — #25


### Meta

- **fast** — Empty — no eligible ranked model of this class for this vendor.
  - ∞ Muse Ember 1.1 Free Max — free, limited_regions — index 1096.0 — #40

- **medium** — Empty — no eligible ranked model of this class for this vendor.

- **heavy** — Empty — no eligible ranked model of this class for this vendor.


### Qwen

- **fast** — Qwen3.8 Flash — 15,228 req/mo — index 1038.2 — #59

- **medium** — Qwen3.7 Plus — 10,714 req/mo — index 992.8 — #66

- **heavy** — Qwen4 Max xHigh — 769 req/mo — index 1170.9 — #22
  - Qwen3.8 Max — 577 req/mo — index 1087.8 — #44


### GLM

- **fast** — GLM-5.3-Flash — 30,000 req/mo — index 1047.5 — #55

- **medium** — Empty — no eligible ranked model of this class for this vendor.

- **heavy** — GLM-5.4 Max — 815 req/mo — index 1130.1 — #27
  - GLM-5.3 Max — 10,870 req/mo — index 1095.5 — #41


### Google

- **fast** — Empty — no eligible ranked model of this class for this vendor.

- **medium** — Empty — no eligible ranked model of this class for this vendor.

- **heavy** — Gemini 4 Argon High — 250 req/mo — index 1230.8 — #13


### MiniMax

- **fast** — MiniMax M3.1 Flash — 9,524 req/mo — index 1043.2 — #56

- **medium** — MiniMax M4 — 1,351 req/mo — index 1193.5 — #17
  - MiniMax-M3 — 14,286 req/mo — index 970.0 — #70

- **heavy** — Empty — no eligible ranked model of this class for this vendor.


### xAI

- **fast** — Empty — no eligible ranked model of this class for this vendor.

- **medium** — Grok 4.7 xHigh — 577 req/mo — index 1114.9 — #29

- **heavy** — Empty — no eligible ranked model of this class for this vendor.


### Meituan

- **fast** — Empty — no eligible ranked model of this class for this vendor.

- **medium** — Empty — no eligible ranked model of this class for this vendor.

- **heavy** — Empty — no eligible ranked model of this class for this vendor.


### Reflection

- **fast** — Empty — no eligible ranked model of this class for this vendor.

- **medium** — Empty — no eligible ranked model of this class for this vendor.

- **heavy** — Empty — no eligible ranked model of this class for this vendor.


### StepFun

- **fast** — Empty — no eligible ranked model of this class for this vendor.

- **medium** — Step 5 — 4,724 req/mo — index 1043.2 — #57

- **heavy** — Empty — no eligible ranked model of this class for this vendor.


### Subquadratic

- **fast** — Empty — no eligible ranked model of this class for this vendor.

- **medium** — Empty — no eligible ranked model of this class for this vendor.

- **heavy** — Empty — no eligible ranked model of this class for this vendor.


### Tencent

- **fast** — Empty — no eligible ranked model of this class for this vendor.

- **medium** — Hy4 — 5,535 req/mo — index 1166.3 — #23

- **heavy** — Empty — no eligible ranked model of this class for this vendor.


### TypeSafe

- **fast** — Empty — no eligible ranked model of this class for this vendor.

- **medium** — Empty — no eligible ranked model of this class for this vendor.

- **heavy** — Empty — no eligible ranked model of this class for this vendor.


### Xiaomi

- **fast** — MiMo-V2.6-Flash — 35,714 req/mo — index 1079.3 — #48

- **medium** — Empty — no eligible ranked model of this class for this vendor.

- **heavy** — MiMo-V2.6-Pro — 2,874 req/mo — index 1101.2 — #36


## Unranked

Chat and decision models with no Agent Arena contender row — never eligible for a cell (embeddings are not ranked against the board):

- deepseek-v4.1-flash-fast — DeepSeek — tier fast
- gemini-decision-1 — Google — tier medium
- longcat-2.5 — Meituan — tier medium
- gpt-6-luna-decision — OpenAI — tier fast
- subq-savant-1.4-free — Subquadratic — tier medium
- hy4-flash — Tencent — tier fast
- jev-1.14 — TypeSafe — tier medium
- iceman-contributor-free — unknown — tier medium

### Rank-only contenders

Ranked by arena.ai but absent from the opencode-go catalogue, so they have no capacity and can never fill a cell:

- Claude Fable 5.2 (Max) — #1 — index 1434.1
- Claude Opus 5.5 (Max) — #2 — index 1347.1
- Gemini 4 Neon (xHigh) — #3 — index 1313.1
- Gemini 4 Carbon (High) — #4 — index 1304.2
- GPT-6 Astra (Max) — #5 — index 1281.2
- Claude Sonnet 5.5 (Max) — #6 — index 1280.5
- Claude Opus 5.5 (High) — #7 — index 1275.4
- Claude Fable 5.1 (Max) — #8 — index 1271.7
- Gemini 4 Hydrogen (xHigh) — #9 — index 1261.6
- GPT-6.1 Sol (Max) — #10 — index 1237.2
- GPT-6.2 Astra (Max) — #11 — index 1235.5
- GPT-6.1 Terra (Max) — #12 — index 1231.1
- GPT-6.2 Sol (Max) — #14 — index 1213.5
- GPT-6.1 Sol (Medium) — #15 — index 1206.5
- Muse Wonder Full (Max) — #16 — index 1199.0
- Claude Sonnet 5.5 (High) — #18 — index 1189.8
- Claude Opus 5 (Max) — #19 — index 1178.6
- Claude Fable 5 (High) — #20 — index 1177.8
- GPT-6 Sol (Max) — #21 — index 1175.1
- GPT-6.1 Terra (Medium) — #24 — index 1152.0
- GPT-5.6 Sol (xHigh) — #26 — index 1144.1
- Gemini 3.8 Flash (High) — #28 — index 1119.6
- Claude Sonnet 5 (High) — #31 — index 1111.0
- Muse Wonder (Max) — #32 — index 1103.5
- Inkling 2 Small — #33 — index 1103.3
- Grok 4.6 (xHigh) — #37 — index 1099.8
- Ergo — #39 — index 1098.5
- GPT-5.5 (xHigh) — #43 — index 1095.0
- GLM-5.2 (Max) — #45 — index 1086.7
- Qwen4-35B-A3B — #46 — index 1086.5
- GPT-5.4 (High) — #47 — index 1085.5
- GPT-5.5 — #50 — index 1064.3
- GPT-5.6 Terra (xHigh) — #51 — index 1063.0
- Gemini 3.7 Flash (High) — #53 — index 1059.6
- Gemini 3.1 Pro Preview — #58 — index 1039.1
- Qwen3.8-27B — #60 — index 1030.7
- Mistral Large 4 — #62 — index 1013.1
- Hy3 — #63 — index 1004.8
- Inkling 2 Mini — #64 — index 1002.1
- Qwen3.7-Max — #65 — index 994.9
- Muse Spark 1.1 — #69 — index 978.6
- MiMo-V2.5-Pro — #71 — index 965.6
- Spark-X2.6 — #72 — index 942.4
- Mistral Medium 3.5 — #73 — index 938.3
- NVIDIA-Nemotron-3.5-Super-VL-120B-A12B (NVFP4) — #74 — index 898.0
- Nemotron 3 Ultra — #75 — index 870.0
- Inkling — #76 — index 867.6
- Inkling-Small — #77 — index 867.5
- Solar Pro 4 — #78 — index 821.6

## Notes

- 5-hour rate caps are published estimates (HTML-only) — not scraped, not charted; capacity is allowance-limited, not throughput.
- Peak multipliers: deepseek-v4-pro, deepseek-v4.1-flash, deepseek-v4.1-flash-fast double their catalogue price in weekday UTC windows — in those windows the affected capacity halves; headline numbers stay base-price.
- No ceilings for go: a ceiling protects a wallet, and a subscription has none — matrix cells admit the best Agent Arena Index unconditionally, and no `tiers.yml` exists for this pack.
- Shared-rule divergence (known, disclosed): the shared `data/model_tiers.json` is routerai-shaped — vendor-keyed with an empty-`contains` catch-all under `z-ai` — so applied verbatim to go ids it classifies `glm-5.3` as heavy (the `z-ai` catch-all) and `minimax-m4` as medium (`contains: m4`), while the shipped preset assigns them medium/heavy. The matrix is a landscape; pools/presets are commitments — a model may sit matrix-heavy yet preset-medium. Tuning the shared rules is a checkpoint decision, not a build step.

## Charts

- `charts.html` — the only chart artifact, self-contained (data inlined, no CDN):
  - *Index vs capacity — matrix picks*: x = standard requests per month (plan go), log scale, REVERSED — right = heavier burn per request; y = Agent Arena Index; one point per filled cell, vendor-coloured, labelled `model #rank · tier`; dashed Pareto frontier over picks only.
  - *Index vs capacity — matrix picks + alternatives*: same axes; eligible alternatives as smaller solid dots; free/region models as hatched ∞ markers at the left edge, never points.
  - one trend panel per preset: y = standard requests per month (log, reversed — more requests sit lower, up = heavier burn), one polyline per tier model with the manifest `vendor_styles`; a manifest plan/profile change between days breaks the series (gap + note), never splices it.
- A shared fast/medium/heavy filter grays out non-selected tiers on both scatter panels without removing any dot; unchecked-all shows everything.

## Changes since previous snapshot

No previous snapshot day yet.

## Selection audit

Every matrix cell with its source: `heuristic` (best Agent Arena Index of the class) or `empty` — go carries no tiers.yml overrides. `Preset tier` names the tier the active preset ships a pick in; `Capacity (go)` is standard requests per month on the configured plan.

| Tier | Vendor | Source | Resolved id | Model | Preset tier | Capacity (go) | Arena board | Rank | Arena index |
|---|---|---|---|---|---|---|---|---|---|
| fast | Anthropic | heuristic | anthropic/claude-haiku-5-5 | Claude Haiku 5.5 | — | 10,000 | agentic | 34 | 1101.8 |
| fast | OpenAI | heuristic | openai/gpt-6-luna | GPT-6 Luna | — | 10,000 | agentic | 38 | 1098.8 |
| fast | DeepSeek | heuristic | deepseek/deepseek-v4.1-flash | DeepSeek V4.1 Flash 1017 | fast | 47,619 | agentic | 35 | 1101.3 |
| fast | Kimi | empty | — | — | — | — | — | — | — |
| fast | Meta | empty | — | — | — | — | — | — | — |
| fast | Qwen | heuristic | qwen/qwen3.8-flash | Qwen3.8 Flash | — | 15,228 | agentic | 59 | 1038.2 |
| fast | GLM | heuristic | z-ai/glm-5.3-flash | GLM-5.3-Flash | — | 30,000 | agentic | 55 | 1047.5 |
| fast | Google | empty | — | — | — | — | — | — | — |
| fast | MiniMax | heuristic | minimax/minimax-m3.1-flash | MiniMax M3.1 Flash | — | 9,524 | agentic | 56 | 1043.2 |
| fast | xAI | empty | — | — | — | — | — | — | — |
| fast | Meituan | empty | — | — | — | — | — | — | — |
| fast | Reflection | empty | — | — | — | — | — | — | — |
| fast | StepFun | empty | — | — | — | — | — | — | — |
| fast | Subquadratic | empty | — | — | — | — | — | — | — |
| fast | Tencent | empty | — | — | — | — | — | — | — |
| fast | TypeSafe | empty | — | — | — | — | — | — | — |
| fast | Xiaomi | heuristic | xiaomi/mimo-v2.6-flash | MiMo-V2.6-Flash | — | 35,714 | agentic | 48 | 1079.3 |
| medium | Anthropic | empty | — | — | — | — | — | — | — |
| medium | OpenAI | empty | — | — | — | — | — | — | — |
| medium | DeepSeek | empty | — | — | — | — | — | — | — |
| medium | Kimi | heuristic | moonshotai/kimi-k3 | Kimi K3 | — | 333 | agentic | 42 | 1095.1 |
| medium | Meta | empty | — | — | — | — | — | — | — |
| medium | Qwen | heuristic | qwen/qwen3.7-plus | Qwen3.7 Plus | — | 10,714 | agentic | 66 | 992.8 |
| medium | GLM | empty | — | — | — | — | — | — | — |
| medium | Google | empty | — | — | — | — | — | — | — |
| medium | MiniMax | heuristic | minimax/minimax-m4 | MiniMax M4 | heavy | 1,351 | agentic | 17 | 1193.5 |
| medium | xAI | heuristic | x-ai/grok-4.7 | Grok 4.7 | — | 577 | agentic | 29 | 1114.9 |
| medium | Meituan | empty | — | — | — | — | — | — | — |
| medium | Reflection | empty | — | — | — | — | — | — | — |
| medium | StepFun | heuristic | stepfun/step-5 | Step 5 | — | 4,724 | agentic | 57 | 1043.2 |
| medium | Subquadratic | empty | — | — | — | — | — | — | — |
| medium | Tencent | heuristic | tencent/hy4 | Hy4 | — | 5,535 | agentic | 23 | 1166.3 |
| medium | TypeSafe | empty | — | — | — | — | — | — | — |
| medium | Xiaomi | empty | — | — | — | — | — | — | — |
| heavy | Anthropic | empty | — | — | — | — | — | — | — |
| heavy | OpenAI | empty | — | — | — | — | — | — | — |
| heavy | DeepSeek | heuristic | deepseek/deepseek-v4-pro | DeepSeek V4 Pro | — | 1,748 | agentic | 49 | 1073.4 |
| heavy | Kimi | heuristic | moonshotai/kimi-k3.1-pro | Kimi K3.1 Pro | — | 2,000 | agentic | 25 | 1145.8 |
| heavy | Meta | empty | — | — | — | — | — | — | — |
| heavy | Qwen | heuristic | qwen/qwen4-max | Qwen4 Max | — | 769 | agentic | 22 | 1170.9 |
| heavy | GLM | heuristic | z-ai/glm-5.4 | GLM-5.4 | — | 815 | agentic | 27 | 1130.1 |
| heavy | Google | heuristic | google/gemini-4-argon | Gemini 4 Argon | — | 250 | agentic | 13 | 1230.8 |
| heavy | MiniMax | empty | — | — | — | — | — | — | — |
| heavy | xAI | empty | — | — | — | — | — | — | — |
| heavy | Meituan | empty | — | — | — | — | — | — | — |
| heavy | Reflection | empty | — | — | — | — | — | — | — |
| heavy | StepFun | empty | — | — | — | — | — | — | — |
| heavy | Subquadratic | empty | — | — | — | — | — | — | — |
| heavy | Tencent | empty | — | — | — | — | — | — | — |
| heavy | TypeSafe | empty | — | — | — | — | — | — | — |
| heavy | Xiaomi | heuristic | xiaomi/mimo-v2.6-pro | MiMo-V2.6-Pro | — | 2,874 | agentic | 36 | 1101.2 |

## Overrides file

- Path: `providers/opencode-go/overrides/opencode-model-router.overrides.jsonc` (rewrite of the same file every run)
- Presets written: 2, cheapest honest burn first; `activePreset` = `opencode-go-ds-glm`.
- The preset object carries only model + reasoning per tier — no costRatio keys anywhere (ADR-0004).

```jsonc
// Generated by the provider-monitor skill — do not edit by hand;
// edit pools.yml and re-run `report --provider opencode-go` instead.
// Copy over ~/.config/opencode/opencode-model-router.overrides.jsonc
// Plan: go. Standard request profile: 10k input / 1k output tokens, no cache, equal effort across tiers. Snapshot day: 2026-12-12. Unit: allowance burn per standard request (fast = 1).
// opencode-go-ds-glm — honest burn on plan go: 1 : 1 : 4.38 per standard request.
// opencode-go-ds-glm-minimax — honest burn on plan go: 1 : 4.38 : 35.24 per standard request.
// costRatio omitted — plugin tier defaults (1/5/20) apply at the default costCeiling.multiple (4): no tier auto-escalates; mention heavier models explicitly when needed.
//
// Required provider registration in opencode.jsonc:
//   "opencode-go": {}

{
  "presets": {
    // burn 1 : 1 : 4.38 per standard request on go (deepseek-v4.1-flash / deepseek-v4.1-flash / glm-5.3)
    "opencode-go-ds-glm": {
      "fast": { "model": "opencode-go/deepseek-v4.1-flash", "reasoning": { "effort": "low" } },
      "medium": { "model": "opencode-go/deepseek-v4.1-flash", "reasoning": { "effort": "max" } },
      "heavy": { "model": "opencode-go/glm-5.3", "reasoning": { "effort": "max" } }
    },
    // burn 1 : 4.38 : 35.24 per standard request on go (deepseek-v4.1-flash / glm-5.3 / minimax-m4)
    "opencode-go-ds-glm-minimax": {
      "fast": { "model": "opencode-go/deepseek-v4.1-flash", "reasoning": { "effort": "max" } },
      "medium": { "model": "opencode-go/glm-5.3", "reasoning": { "effort": "high" } },
      "heavy": { "model": "opencode-go/minimax-m4", "reasoning": { "effort": "high" } }
    }
  },
  "activePreset": "opencode-go-ds-glm",
  "activeMode": "quality"
}
```

## Data quality

- Chat/decision models stored: 35 (32 chat, 3 decision); embeddings: 3 (excluded from the matrix and charts)
- Arena staleness: snapshot 2026-12-04 is 8 days old — fresh (threshold 28 days)
- Arena aliases: 29 rows → 27 resolved ids / 8 unranked; zero foreign ids (the row-catalogue_id fallback is routerai-only: `owns_arena_catalogue_ids: false`)
- Unranked ids: deepseek-v4.1-flash-fast, gemini-decision-1, longcat-2.5, gpt-6-luna-decision, subq-savant-1.4-free, hy4-flash, jev-1.14, iceman-contributor-free
- Free models (go.monthly_usage null): 4 — beam-contributor, iceman-contributor-free, muse-ember-1.1-free, subq-savant-1.4-free (∞, never points)
- limited_regions models: beam-contributor, jev-1.14, muse-ember-1.1-free, muse-spark-1.2-contributor, muse-spark-1.3-contributor, subq-savant-1.4-free
- Models without a resolvable vendor: 1 — iceman-contributor-free (no canonical_id → vendor unknown, never a cell pick)
- Vendor map (canonical_id prefix → vendor slug): alibaba→qwen, anthropic→anthropic, deepseek→deepseek, google→google, meituan→meituan, meta→meta, minimax→minimax, moonshotai→moonshotai, openai→openai, reflection→reflection, stepfun→stepfun, subquadratic→subquadratic, tencent→tencent, typesafe→typesafe, xai→x-ai, xiaomi→xiaomi, zhipuai→z-ai
- Cells filled: 19 / 51
- Gaps — no eligible ranked model of that class for that vendor: Anthropic: no medium, heavy; OpenAI: no medium, heavy; DeepSeek: no medium; Kimi: no fast; Meta: no fast, medium, heavy; GLM: no medium; Google: no fast, medium; MiniMax: no heavy; xAI: no fast, heavy; Meituan: no fast, medium, heavy; Reflection: no fast, medium, heavy; StepFun: no fast, heavy; Subquadratic: no fast, medium, heavy; Tencent: no fast, heavy; TypeSafe: no fast, medium, heavy; Xiaomi: no medium
- Intraday reprices: not applicable — no same-day re-snapshots yet.

