# RouterAI Monitor — Glossary

**Matrix pick**:
The model that fills a matrix cell: the newest Arena-ranked model of the right class
at or below its tier's cap for one vendor. One per filled `(tier, vendor)` cell.
_Avoid_: winner, selection

**Candidate**:
Any model the catalogue offers for a vendor that is of the right class and at or below
the tier's cap, before Arena ranking narrows the field. A candidate need not be ranked,
so it may never fill a cell.
_Avoid_: pick, alternative

**Alternative**:
A same-tier, under-cap model that lost a matrix cell to a newer pick and is listed
under the report's `## Alternatives` section. Alternatives are ranked and priced, but
they are not the pick.
_Avoid_: runner-up, fallback, backup

**Over-budget model**:
A model of a tier whose sum price exceeds that tier's cap. Over-budget models are
excluded from the alternatives list and are surfaced only as the stated reason under an
Empty cell.
_Avoid_: expensive model, over-cap alternative
