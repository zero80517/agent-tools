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

> Only 1 snapshot day so far — this is a single date, never a trend.

## Models — USD per 1M tokens; allowance per plan; capacity on go

Capacity = the go allowance ÷ the profile cost of one standard request (10k in / 1k out) — standard requests per month. Burn = allowance burn per standard request as a ratio of the preset's fast tier (deepseek-v4.1-flash). Prices as fetched; peak multipliers are catalogue entries, never applied to the headline numbers.

| Model | Type | In $/1M | Out $/1M | go $/mo | go-plus $/mo | go-teams $/mo | Capacity (go) | Burn vs fast | Peak | Flags | Effort |
|---|---|---|---|---|---|---|---|---|---|---|---|
| beam-contributor | chat | 0 | 0 | — | — | — | ∞ | — | — | free, limited_regions, training | low/medium/high/xhigh/max |
| claude-haiku-5-5 | chat | 0.1 | 0.5 | 15 | 60 | 20 | 10,000 | 4.76 | — | featured | low/medium/high/xhigh/max |
| deepseek-v4-pro | chat | 0.66 | 1.98 | 15 | 60 | 20 | 1,748 | 27.24 | ×2 weekday UTC 01:00–04:00 and 06:00–10:00 | — | high/max |
| deepseek-v4.1-flash | chat | 0.15 | 0.6 | 100 | 200 | 105 | 47,619 | 1 | ×2 weekday UTC 01:00–04:00 and 06:00–10:00 | featured | low/high/max |
| deepseek-v4.1-flash-fast | chat | 0.3 | 1.2 | 20 | 80 | 25 | 4,762 | 10 | ×2 weekday UTC 01:00–04:00 and 06:00–10:00 | — | low/high/max |
| gemini-4-argon | chat | 4 | 20 | 15 | 60 | 20 | 250 | 190.48 | — | — | low/medium/high |
| gemini-decision-1 | decision | 0.1 | 0 | 10 | 40 | 15 | 10,000 | 4.76 | — | — | — |
| gemini-embedding-2 | embedding | 0.2 | 0 | 10 | 40 | 15 | 5,000 | 9.52 | — | — | — |
| glm-5.3 | chat | 1.4 | 4.4 | 200 | 400 | 205 | 10,870 | 4.38 | — | featured | low/high/max |
| glm-5.3-flash | chat | 0.15 | 0.5 | 60 | 180 | 65 | 30,000 | 1.59 | — | — | low/high/max |
| glm-5.4 | chat | 1.4 | 4.4 | 15 | 60 | 20 | 815 | 58.41 | — | — | low/high/max |
| gpt-5.6-luna | chat | 0.2 | 1.2 | 15 | 60 | 20 | 4,688 | 10.16 | — | — | none/low/medium/high/xhigh/max |
| gpt-6-luna | chat | 0.1 | 0.5 | 15 | 60 | 20 | 10,000 | 4.76 | — | featured | none/low/medium/high/xhigh/max |
| gpt-6-luna-decision | decision | 0.1 | 0 | 10 | 40 | 15 | 10,000 | 4.76 | — | — | — |
| grok-4.7 | chat | 2 | 6 | 15 | 60 | 20 | 577 | 82.54 | — | — | low/medium/high/xhigh |
| hy4 | chat | 0.834 | 2.501 | 60 | 240 | 65 | 5,535 | 8.60 | — | — | none/high |
| hy4-flash | chat | 0.07 | 0.281 | 100 | 200 | 105 | 101,937 | 0.47 | — | featured | none/high |
| iceman-contributor-free | chat | 0 | 0 | — | — | — | ∞ | — | — | free, training | — |
| jev-1.14 | decision | 0.042 | 0 | 10 | 40 | 15 | 23,810 | 2 | — | limited_regions | — |
| kimi-k3 | chat | 3 | 15 | 15 | 60 | 20 | 333 | 142.86 | — | — | max |
| kimi-k3.1-pro | chat | 2 | 10 | 60 | 120 | 65 | 2,000 | 23.81 | — | featured | low/high/max |
| longcat-2.5 | chat | 0.3 | 1.2 | 60 | 240 | 65 | 14,286 | 3.33 | — | — | — |
| mimo-v2.6-flash | chat | 0.14 | 0.28 | 60 | 120 | 65 | 35,714 | 1.33 | — | — | — |
| mimo-v2.6-pro | chat | 0.435 | 0.87 | 15 | 60 | 20 | 2,874 | 16.57 | — | — | — |
| minimax-m3 | chat | 0.3 | 1.2 | 60 | 180 | 65 | 14,286 | 3.33 | — | — | — |
| minimax-m3.1-flash | chat | 0.15 | 0.6 | 20 | 80 | 25 | 9,524 | 5 | — | — | low/medium/high/xhigh/max |
| minimax-m4 | chat | 0.8 | 3.1 | 15 | 60 | 20 | 1,351 | 35.24 | — | — | low/medium/high/xhigh/max |
| muse-ember-1.1-free | chat | 0 | 0 | — | — | — | ∞ | — | — | free, limited_regions | minimal/low/medium/high/xhigh/max |
| muse-spark-1.2-contributor | chat | 0.1 | 0.2 | 60 | 120 | 65 | 50,000 | 0.95 | — | limited_regions, training | minimal/low/medium/high/xhigh |
| muse-spark-1.3-contributor | chat | 0.1 | 0.2 | 60 | 120 | 65 | 50,000 | 0.95 | — | limited_regions, training | minimal/low/medium/high/xhigh |
| qwen3-embedding-8b | embedding | 0.01 | 0 | 10 | 40 | 15 | 100,000 | 0.48 | — | — | — |
| qwen3.7-plus | chat | 0.4 | 1.6 | 60 | 180 | 65 | 10,714 | 4.44 | — | — | — |
| qwen3.8-flash | chat | 0.15 | 0.47 | 30 | 90 | 35 | 15,228 | 3.13 | — | — | low/medium/xhigh |
| qwen3.8-max | chat | 2 | 6 | 15 | 60 | 20 | 577 | 82.54 | — | — | low/medium/xhigh |
| qwen4-max | chat | 1.5 | 4.5 | 15 | 60 | 20 | 769 | 61.90 | — | — | low/high/xhigh |
| step-5 | chat | 1 | 2.7 | 60 | 180 | 65 | 4,724 | 10.08 | — | featured | low/medium/high/xhigh/max |
| subq-savant-1.4-free | chat | 0 | 0 | — | — | — | ∞ | — | — | free, limited_regions, featured, beta | low/high/max |
| text-embedding-3-small | embedding | 0.02 | 0 | 10 | 40 | 15 | 50,000 | 0.95 | — | — | — |

> Peak column: time-of-day multipliers as fetched (deepseek-v4-pro, deepseek-v4.1-flash, deepseek-v4.1-flash-fast) — the headline numbers use base prices.

## Presets — pools.yml on plan go

| Preset | Models (fast → medium → heavy) | Burn vs fast (go) | Notes |
|---|---|---|---|
| opencode-go-ds-glm-minimax | fast: deepseek-v4.1-flash @max → medium: glm-5.3 @max → heavy: minimax-m4 @max | 1 : 4.38 : 35.24 | Honest burn on plan go: 1 : 4.38 : 35.24 allowance per standard request (deepseek-v4.1-flash / glm-5.3 / minimax-m4). No costRatio is emitted: plugin tier defaults (1/5/20) at the default multiple (4) block every climb, so heavier tiers are explicit opt-in by mention. (2026-12-12) |

### Ladder — plugin defaults block every climb

With plugin tier defaults (fast 1/medium 5/heavy 20 weighted requests) at the default `costCeiling.multiple` (4), all climbs are blocked — heavier tiers are explicit opt-in by mention:

| Climb | Weighted cost | Ceiling | Allowed |
|---|---|---|---|
| fast → medium | 6 | 4 | NO (6 > 4) |
| medium → heavy | 25 | 20 | NO (25 > 20) |
| fast → heavy | 21 | 4 | NO (21 > 4) |
| fast → medium → heavy | 26 | 4 | NO (26 > 4) |

> The generated presets carry no costRatio keys, so these plugin defaults are exactly what the router enforces; the burn ratios above are the honest economics for the human reading this report, not a router input.

## Overrides file

- Path: `providers/opencode-go/overrides/opencode-model-router.overrides.jsonc` (rewrite of the same file every run)
- Presets written: 1, cheapest honest burn first; `activePreset` = `opencode-go-ds-glm-minimax`.
- The preset object carries only model + reasoning per tier — no costRatio keys anywhere (ADR-0004).

```jsonc
// Generated by the provider-monitor skill — do not edit by hand;
// edit pools.yml and re-run `report --provider opencode-go` instead.
// Copy over ~/.config/opencode/opencode-model-router.overrides.jsonc
// Plan: go. Standard request profile: 10k input / 1k output tokens, no cache, equal effort across tiers. Snapshot day: 2026-12-12. Unit: allowance burn per standard request (fast = 1).
// opencode-go-ds-glm-minimax — honest burn on plan go: 1 : 4.38 : 35.24 per standard request.
// costRatio omitted — plugin tier defaults (1/5/20) apply at the default costCeiling.multiple (4): no tier auto-escalates; mention heavier models explicitly when needed.
//
// Required provider registration in opencode.jsonc:
//   "opencode-go": {}

{
  "presets": {
    // burn 1 : 4.38 : 35.24 per standard request on go (deepseek-v4.1-flash / glm-5.3 / minimax-m4)
    "opencode-go-ds-glm-minimax": {
      "fast": { "model": "opencode-go/deepseek-v4.1-flash", "reasoning": { "effort": "max" } },
      "medium": { "model": "opencode-go/glm-5.3", "reasoning": { "effort": "max" } },
      "heavy": { "model": "opencode-go/minimax-m4", "reasoning": { "effort": "max" } }
    }
  },
  "activePreset": "opencode-go-ds-glm-minimax",
  "activeMode": "quality"
}
```

## Charts

- `charts.html` — the only chart artifact, self-contained (data inlined, no CDN):
  - monthly allowance by model × plan — grouped bars, linear USD axis; free models as hatched ∞ markers
  - standard-request capacity — log-scale dot plot; solid dot = go, hollow = go-plus / go-teams; rows labelled ×N vs deepseek-v4.1-flash
  - price vs ration — log-log bubbles (area ∝ go allowance) with the inversion callout: minimax-m4 is cheaper per token on both axes, yet its monthly allowance is 13.3× smaller ($15 vs $200)
- Rate-cap caveat (inside the HTML too): capacity is allowance-limited, not throughput; the 5-hour caps are published estimates and are not charted.

## Changes since previous snapshot

No previous snapshot day yet.

