# One pack per provider

Status: accepted

The monitor began as a RouterAI price tracker. With OpenCode Go added — a
subscription that rations monthly USD allowances per model rather than selling
tokens — there is no shared axis between providers: ₽ per 1M tokens says
nothing about a $15 monthly allowance, and requests-per-window says nothing
about a price. Presets and overrides also live per workstation: a machine with
only the Go subscription cannot use RouterAI-priced presets, and vice versa.

We give each provider a self-contained pack under `providers/<id>/` —
manifest, config, data, reports, presets, overrides — generated and previewed
on demand via a `--provider` selector. The provider registry is directory
discovery (`providers/*/manifest.json`); adding a provider is a new folder, not
an engine change. No chart or view compares providers.

## Considered Options

- **One combined report for all providers.** Rejected: the scales are
  incomparable; any shared axis would fabricate comparability between ₽ prices
  and USD rations.
- **Shared preset/override files.** Rejected: workstations run different
  providers; a live config should only ever contain presets that machine can
  actually use.
- **A central registry file.** Rejected: directory discovery removes a schema
  to maintain and a file to keep in sync with the folders.

## Consequences

- `reports/<day>` artifacts are per-provider; a tiny auto-generated index lists
  the latest pack per provider, links only, no comparisons.
- The routerai pack keeps its semantics unchanged; ADR-0001 and ADR-0002 hold
  within it.
- Each pack's numbers name their own scale and plan; the shared domain
  vocabulary (Provider, Pricing model, Pack, Allowance…) lives in the root
  `GLOSSARY.md`, not in the packs.
