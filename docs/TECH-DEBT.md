# Tech debt — recorded, not scheduled

Deferred test assertions. User ruling at the 2026-12-12 pack checkpoint:
"mark that as tech debt, and do not waste tokens on TDD" — these pins are
**not** written; they are recorded so they are not forgotten. The 117-test
suite remains the regression net and runs at every commit; every item below
was verified at least once by direct evidence (gate run, scratch run, or
checkpoint inspection).

## provider-monitor — deferred pins

1. **go matrix** — shared classification → best-index pick; default-medium;
   unfilled cells. Verified at the 4.5c checkpoint by inspection of the
   generated matrix (19/51 cells, deterministic generator).
2. **Arena alias resolution** — Unranked fallback; zero foreign ids
   (`owns_arena_catalogue_ids: false`). Verified by the 4.5ab gate run.
3. **Shared-file reads** — `data/model_tiers.json` and
   `data/arena/arena_agentic.csv` after the moves. Verified by the routerai
   byte-identity regeneration gate.
4. **Chart grammar** — panel titles, the reversed-log capacity x-axis, the
   preset-trend reversed y-axis, ∞ marker, exclusion counts. Verified by
   inspection of the regenerated charts + double-run sha256 determinism.
5. **Report section list** — the §4.2 spine; Arena Index + Rank columns; R13
   byte-identity (report ↔ preset header in the same commit).
6. **No-costRatio emission** — covered indirectly by the 3b-era goldens;
   deserves a direct pin.
7. **Merge-only apply goldens** — foreign-block survival; proven in the
   Phase 4 scratch runs, not pinned in the suite.
8. **`--migrate-manual`** — replace + switch + refuse-absent; proven in
   scratch, not pinned.
9. **Preview provider param + `index.html` generation** — smoke-proven in
   Phase 4, not pinned.
10. **Routerai byte-identity rerun** after the arena/tier extraction — proven
    once at 4.5(a) and re-proven in the Phase-6 sweep; deserves a standing test
    in a new `test_determinism.py` (which does not exist yet — determinism is
    currently evidenced by the double-regeneration sha256 runs).

File-layout deviation, recorded: the plan's `test_ladder.py` was folded into
`test_opencode_go.py` (all four ladder climbs pinned there); `test_determinism.py`
is not created per the checkpoint ruling — the suite is the net.

Pick these up before the next behavior change to the engine, or when CI is
added (out of scope for 1.0.0).
