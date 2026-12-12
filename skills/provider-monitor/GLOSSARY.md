# RouterAI Monitor — Glossary

**Agent Arena Index**:
The ranking metric published by Arena's Agent leaderboard
(`https://arena.ai/leaderboard/agent`). It is derived from per-contender `avgScore`
as `index = 1100 + 1000 × avgScore`, and it is the skill's **only** ranking source:
eligibility and the matrix pick both come from it. Higher is better; it is an index,
not an Elo.
_Avoid_: Elo, arena score, rating

**Contender**:
One ranked entry on the Agent Arena board, identified by `(catalogue id, effort)` —
e.g. `openai/gpt-6-luna` at `Max` and the same id at `Low` are two contenders. The
board ranks efforts separately while RouterAI sells one model at one price, so
contenders, not models, compete for a cell.
_Avoid_: model, candidate, variant

**Model**:
A RouterAI catalogue entry, identified by its id (`z-ai/glm-5.4`). One model is
priced once and may back several contenders.
_Avoid_: contender, family

**Matrix pick**:
The model that fills a matrix cell: the **best Agent Arena Index rank** among the
contenders of the right class at or below that tier's cap for one vendor. One per
filled `(tier, vendor)` cell, carrying its effort and rank.
_Avoid_: winner, selection, newest model

**Candidate**:
Any model the catalogue offers for a vendor that is of the right class and at or
below the tier's cap, before ranking narrows the field. A candidate need not be
ranked, so it may never fill a cell.
_Avoid_: pick, alternative

**Alternative**:
A same-tier, under-cap contender that lost a cell to a better-ranked pick and is
listed under the report's `## Alternatives` section. Alternatives are ranked and
priced, but they are not the pick.
_Avoid_: runner-up, fallback, backup

**Unranked**:
A model with no Agent Arena contender row at all. It is never eligible for a cell,
however cheap or fast. Distinct from **Excluded**, which is a deliberate rule hit.
_Avoid_: excluded, missing, unlisted

**Excluded**:
A model blocked by an explicit rule — `exclude_families` or `exclude_id_tokens` in
`config.json` — regardless of its rank. Distinct from **Unranked**.
_Avoid_: unranked, filtered

**Rank-only contender**:
A contender on the Agent Arena board with no matching RouterAI catalogue id. It is
ranked and displayed for completeness, but has no price and can never fill a cell.
_Avoid_: unmapped, orphan

**Over-budget model**:
A model of a tier whose sum price exceeds that tier's cap. Over-budget models are
excluded from the alternatives list and are surfaced as the reason under an Empty
cell and as an `Over cap:` flag when a better-ranked contender was blocked by the cap.
_Avoid_: expensive model, over-cap alternative

**Preset**:
A named assignment of one model to each of the three tiers (fast / medium / heavy),
each with a reasoning effort. It is the unit the user selects and runs.
_Avoid_: pool, profile, bundle

**Mode**:
A named routing policy that changes how work is delegated across tiers and how much
each subagent may explore. It does not change which models the tiers use.
_Avoid_: preset, setting, profile

**Escalation cost ceiling**:
The bound on how much more than the first attempt the escalation ladder may spend
before it stops and reports the work unmet.
_Avoid_: budget cap, price limit, cost ceiling

**Stale snapshot**:
An Agent Arena snapshot older than `stale_after_days` (28). Ranks are still used, but
the report and chart say so explicitly.
_Avoid_: outdated, old data
