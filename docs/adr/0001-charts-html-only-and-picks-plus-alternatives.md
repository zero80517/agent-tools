# charts.html is the only chart artifact; the alternatives chart plots picks + report alternatives

Status: accepted

`report <day>` used to write a self-contained `charts.html` *and* a set of static
`chart_<preset>.svg` twins. Nothing outside the skill consumed those SVGs: the HTML
already draws every preset client-side, so the twins were a second, drifting renderer
of the same data plus the only place that could disagree with the interactive charts.
We removed them. `charts.html` is now the single chart artifact; `chart` writes it,
deletes the legacy per-tier charts and any stale `chart_*.svg` in the day it rewrites,
and leaves every other day's files alone.

The second decision is what the new combined chart plots. A wider-catalogue scatter
would need an extra data path and would drown the matrix in models the matrix never
considered, so the second panel is deliberately narrow: the matrix picks plus exactly
the same-tier, under-cap models that lost a cell and are listed under the report's
`## Alternatives` (`fill_matrix`'s `alts`). Over-budget models are not added — they
only surface as the reason under an Empty cell. The Pareto frontier is still computed
over picks only, because the alternatives are, by construction, dominated within their
cell and letting them shape the frontier would draw a line through models the matrix
did not choose.

## Considered Options

- **Keep both artifacts.** Rejected: two renderers over one dataset, and the SVG was
  unread by anything.
- **Plot the whole under-cap catalogue on the second panel.** Rejected: it needs a new
  query path and shows many models the matrix never ranked against each other; the
  report's `## Alternatives` section is already the curated answer.
- **Compute the frontier over picks + alternatives.** Rejected: alternatives lost their
  cell, so a frontier through them is not a frontier of choices.

## Consequences

- A day regenerated after this change loses its `chart_*.svg` twins; older days keep
  theirs, so the reports directory is intentionally heterogeneous by date.
- Any future consumer that wants a static image must re-add an exporter rather than
  scrape the old files.
