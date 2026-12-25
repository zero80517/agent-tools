# Agent Tools

A personal collection of skills, agents, scripts and similar tools, shared across harnesses and PCs.

## Language

**Harness**:
An application that runs AI agents and loads their skills, such as Claude Code or OpenCode.
_Avoid_: Client, tool, IDE

**Usage**:
A short, reusable label saying what a skill or agent is used for, such as `plan` or `commit`. One item can have several.
_Avoid_: Tag, category

**Source**:
Where a skill or agent comes from.
_Avoid_: Origin

**DIY**:
Written and edited by the owner of this collection. Applies to skills and agents.
_Avoid_: Own, custom

**Third-party skill**:
A skill written by someone else, kept in this collection exactly as its author published it.
_Avoid_: Fork

**Required skill**:
A skill included because another skill does not work without it. A package or CLI is a **Required tool** instead.
_Avoid_: Dependency

**Required tool**:
An external package or CLI a skill needs before it can be installed; the install instructions refuse to copy a skill whose required tools are missing. Unlike a **Required skill**, it is not text stored in this project.
_Avoid_: Dependency

**External project**:
Someone else's whole collection that is used in full, so this collection only says how to install it.
_Avoid_: Vendored project

**Model Router plugin**:
An OpenCode plugin that generates the `@fast`, `@medium` and `@heavy` agents and routes work between them. An alternative to this project's agents, never used with them.
_Avoid_: Router, tier plugin

**Tier**:
One of `@fast`, `@medium`, `@heavy`: an agent that the Model Router plugin generates and delegates to.
_Avoid_: Level, class

## Provider monitoring

**Provider**:
A service that sells access to AI models, such as RouterAI or OpenCode Go.
_Avoid_: Source, service

**Pricing model**:
How a provider charges for its models: per token, by subscription, or a mix of both.
_Avoid_: Price list, billing

**Per-token provider**:
A provider that bills every request by its token count.
_Avoid_: Pay-as-you-go, metered provider

**Subscription provider**:
A provider paid a recurring fee that includes an allowance of usage.
_Avoid_: Plan provider, flat rate

**Pack**:
A bundle of models that one subscription covers at a shared allowance.
_Avoid_: Bundle, group

**Cost Ratio**:
What one tier costs relative to the cheapest tier of the same preset: a ₽ price ratio for RouterAI; for OpenCode Go, left out of presets and reported instead as allowance burn.
_Avoid_: Price ratio, burn rate

**Allowance**:
The amount of usage a subscription includes before extra charges or slower service apply.
_Avoid_: Quota, budget

**Burn**:
The allowance one standard request to a model consumes, as a ratio of its preset's fast tier (fast = 1; the go preset burns 1 : 4.38 : 35.24). Reported in tables and preset headers — never a chart axis.
_Avoid_: Burn rate, spend

**Plan**:
A subscription level (go / go-plus / go-teams) that sets the allowance and the packs included.
_Avoid_: Subscription, tier

**Standard request profile**:
A reference request of 10k input and 1k output tokens with no cached tokens, used to compare what models cost.
_Avoid_: Default request, sample request

**Capacity**:
How many standard requests a model's monthly allowance serves — allowance ÷ the profile cost of one standard request (e.g. 47,619 requests/month). The go report's `Capacity` column and the charts' x-axis carry this number, log-scaled and reversed so fewer requests sit further right.
_Avoid_: Cost, weight, burn

**Peak multiplier**:
A factor that makes one request consume several allowance units during the provider's busiest hours.
_Avoid_: Surge pricing, busy-hour factor

**Agent Arena Index**:
The ranking metric published by Arena's Agent leaderboard
(`https://arena.ai/leaderboard/agent`). Each contender carries a payload
`indexScore` equal to `1000 + 1000 × avgScore` (that formula is the importer's
fallback when `indexScore` is absent), and it is the skill's **only** ranking
source: eligibility and the matrix pick both come from it. Higher is better; it
is an index, not an Elo.
_Avoid_: Elo, arena score, rating

**Contender**:
One ranked entry on the Agent Arena board, identified by `(catalogue id, effort)` —
e.g. `openai/gpt-6-luna` at `Max` and the same id at `Low` are two contenders. The
board ranks efforts separately while RouterAI sells one model at one price, so
contenders, not models, compete for a cell.
_Avoid_: model, candidate, variant

**Arena aliases**:
A pack-local mapping file (`arena_name → catalogue id`) that joins the shared leaderboard table to one provider's catalogue. The shared table's own id column belongs to RouterAI, so a pack without an alias gets Unranked — never a foreign id.
_Avoid_: mapping, lookup

**Model**:
A RouterAI catalogue entry, identified by its id (`z-ai/glm-5.4`). One model is
priced once and may back several contenders.
_Avoid_: contender, family

**Vendor slug**:
The canonical vendor key the shared tier rules are keyed by, resolved from a model's `canonical_id` prefix through the pack's `vendor_map` — never from id substrings. A model with no `canonical_id` resolves to vendor `unknown` and is never a pick.
_Avoid_: vendor id, prefix map

**Matrix cell**:
One `(tier, vendor)` slot of the pick table. A vendor with no eligible ranked model of that tier's class leaves the cell empty — an honest empty, not a gap.
_Avoid_: column, category

**Matrix pick**:
The model that fills a matrix cell: the **best Agent Arena Index** among the
contenders of the right class for one vendor — at or below that tier's cap for
a per-token provider; uncapped for a subscription provider, where eligibility
is the preset-candidacy predicate (paid allowance, not region-blocked, not
training). One per filled `(tier, vendor)` cell, carrying its effort and rank.
_Avoid_: winner, selection, newest model

**Candidate**:
Any model the catalogue offers for a vendor that is of the right class and at or
below the tier's cap, before ranking narrows the field. A candidate need not be
ranked, so it may never fill a cell.
_Avoid_: pick, alternative

**Alternative**:
A same-vendor, same-tier ranked contender that lost a cell to a better-ranked
pick and is listed under the report's `## Alternatives` section. On a
subscription provider a free or region-blocked model may be listed there with a
hatched `∞` marker — it never won a cell. Alternatives are ranked and priced,
but they are not the pick.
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
the report and chart say so explicitly, and the preview header marks it stale next
to the **Refresh Arena** button.
_Avoid_: outdated, old data

**Board date**:
The snapshot day stamped on the Agent Arena page itself, stored as
`snapshot_date` (`YYYY-MM-DD`). It drives staleness and the refresh guard: an older
board is refused (`OLDER_BOARD`), an equal date is rewritten only when the rendered
CSV differs (identical content is `unchanged`), and a page with no
board date still imports but warns because the staleness check cannot age it.
_Avoid_: fetch date, download date

**Arena refresh**:
Fetching the live Agent Arena board (`https://arena.ai/leaderboard/agent`) through
the user's system browser (Edge, Chrome, or Brave — non-headless) driven over CDP on
a loopback port, then parsing, guarding and atomically rewriting the shared
`data/arena/arena_agentic.csv`. Started by `arena_import.py refresh` or the preview's
**Refresh Arena** button; opens a visible browser window for about 10–20 s and
touches only the board page, never `/api/` or `/nextjs-api/`.
_Avoid_: scrape, auto-sync, headless fetch

**Arena artifact**:
A saved Agent Arena board page (`.html`) or extracted payload (`.json`, imported
with `--json`) that `arena_import.py` parses offline with no browser or network —
the fallback when a refresh cannot run. Undated artifacts still import with a
warning; an older board is refused.
_Avoid_: upload, snapshot file
