# Charts format — the pinned panel grammar

ADR-0001 invariants hold for both packs: one self-contained `charts.html` per
day per pack — vanilla JS, all data inlined as JSON, no CDN or external
references, byte-deterministic regeneration.

## Panels, in order

1. **Picks scatter** — titled *Index vs price — matrix picks* (routerai) /
   *Index vs capacity — matrix picks* (go):
   - x: routerai `Sum RUB per 1M tokens (prompt + completion)`; go
     `standard requests per month (plan go)` on a **log scale, REVERSED** —
     fewer requests sit further right, with the subtitle "right = heavier burn
     per request".
   - y: `Agent Arena Index`.
   - one point per filled matrix cell; vendor-colored from the pack's
     `vendor_colors` (a vendor missing from the palette renders neutral grey,
     never a colliding default); label `model #rank` — go appends `· tier` so
     the tier filter greys rather than reveals.
   - dashed Pareto frontier over picks only: routerai by ascending price; go by
     ascending capacity (ties: descending index), drawn right-to-left on the
     reversed axis.
   - the fast/medium/heavy filter greys points, never removes them.
2. **Picks + alternatives scatter** — same axes; alternatives (same-vendor,
   same-tier, non-pick) as smaller solid dots; the frontier stays picks-only.
   Free or region-blocked models (go) render as a hatched `∞` marker at the
   left edge, never as points.
3. **One trend panel per preset** (alphabetical) — x `Date`; y the pack's price
   unit: routerai `RUB per 1M tokens (prompt + completion)`; go `Standard
   requests per month — plan <plan>` on a **log axis, reversed** — more
   requests sit lower, so up = heavier burn per request, matching the scatter
   panels' value direction (47,619 → 1,351 spans two orders; linear would
   flatten the heavy tier into the axis). One polyline per tier model with
   the manifest `vendor_styles`. A single snapshot day draws the banner
   `Only 1 snapshot day - not a trend.`. A manifest
   `plan`/`profile` change between days **breaks the series** (visible gap +
   note) — capacity moves with allowances and prices (market moves) and with
   config edits (not market moves); it is never spliced.
4. **Caveat block** — capacity is allowance-limited, not throughput; 5-hour
   rate caps are published estimates and are not charted; the free/∞ and
   unranked exclusion counts.

## Historical note

routerai's hollow "webdev board" point class never renders (`webdev_cells` is
never appended). Its legend sentence is intentionally left untouched so
historical packs regenerate byte-identically.
