# Subscription costRatio is an allowance ration, not a price

Status: accepted

The opencode-go pack cannot reuse RouterAI's costRatio. That number is a price
ratio — a tier's ₽ per 1M tokens over the cheapest tier's — and OpenCode Go
sells no per-token price to the subscriber. A plan rations a monthly USD
allowance **per model** plus a rolling 5-hour request cap; only overage is
billed from workspace credit. Mirroring RouterAI's 8.39/23.55 into a manual
preset produced plausible fiction, and its side effect was worse than the
fiction: it let a medium→heavy climb pass the plugin's default
`costCeiling.multiple` of 4, so the router could escalate freely into a model
whose entire monthly allowance is $15.

The decision has two parts.

**Reporting.** Cost economics are measured as *allowance burn per standard
request*: the profile cost of a fixed request profile (10k input / 1k output
tokens, no cache, equal effort across tiers) divided by the model's
`monthly_usage` for the configured plan — equivalently, the fast tier's
monthly standard-request capacity ÷ this tier's. For
`opencode-go-ds-glm-minimax` on plan `go` this is **1 : 4.38 : 35.24**
(capacity 47,619 / 10,870 / 1,351 standard requests). The metric is
plan-dependent (go / go-plus / go-teams) and every emitted number is
provenance-stamped with plan, profile, and snapshot day.

**Presets.** Generated opencode-go presets carry **no costRatio fields**. The
plugin's conventional tier defaults (`fast: 1, medium: 5, heavy: 20`) apply,
and at the default `costCeiling.multiple` 4 every tier climb is blocked
(6 > 4, 25 > 20, 21 > 4, 26 > 4). This is deliberate: the router never spends a
heavier tier's allowance on its own — heavier models are used by explicit
mention. The enforced ceiling is therefore *tighter* than the reported
economics; the honest burn ratios exist for the human reading the report, not
for the router.

## Considered Options

- **Per-request USD price ratio.** Rejected: here it gives 1 : 8.76 : 5.29 —
  heavy cheaper than medium, because minimax-m4 is priced below glm-5.3 while
  its allowance is 13.3× scarcer. The router would read the scarcest model as
  the bargain.
- **Honest burn ratios written into presets.** Rejected: they re-open the
  escalation-ceiling tuning the preset should not carry.
- **Declared-equal `1/1/1`.** Rejected: opens the full fast→heavy ladder.
- **User-level `costCeiling.multiple: 5` + plugin defaults.** Rejected:
  preserves today's ladder exactly, but the user chose manual heavy control
  over any config change.
- **Explicit `1/2/5` at the default multiple.** Rejected: an invented third
  scale, and it opens fast→medium.
- **5-hour rate-cap ratio.** Rejected: the caps are published estimates
  (HTML-only); at the standard profile the allowance binds far earlier. They
  remain a report note, never the ratio.
- **Mirrored RouterAI prices.** Rejected: another provider's ₽ scale says
  nothing about what this subscription rations.

## Consequences

- Every preset header and report table names plan, profile, snapshot day, and
  unit; ratios derive from unrounded values.
- Time-of-day price multipliers (deepseek-v4.1-flash doubles in weekday
  windows) are surfaced as a peak-window note; headline numbers use base
  prices.
- Free models (`monthly_usage: null`) have infinite capacity and are never
  tier candidates.
- Effort is never silently clamped: values validate per model against the
  catalogue and against the spike-verified plugin typing; the emitted value
  is recorded in the pack manifest and report. Spike (2026-12-12,
  opencode-model-router 2.13.2): `reasoning.effort` is forwarded verbatim for
  non-Claude models — the `xhigh`/`max` → `high` downgrade applies only to
  the top-level `effort` field on OpenAI-family models — so opencode-go
  presets emit `reasoning.effort: "max"`.
- Premise: the allowance is metered in USD at effective catalogue prices —
  assumed, not data-verified (consumption import was declined); spot-check in
  the console once.
