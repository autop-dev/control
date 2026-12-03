# Decisions: Compact entity lists

## D049-01 — Separate detail pages (2026-10-15)

Decision: full-row summary links open separate pages. The requester chose
“Separate detail page (recommended)” after intake. Reject inline expansion and
side panels: neither matches that choice. Retain project URLs; propose
`/orgs/:id` using existing organisation identity.

## D049-02 — Two independent web stories (2026-10-15)

Decision: one organisation story (240 production-line upper bound) and one
project story (150). Reuse organisation detail helpers in Orgs.tsx and existing
ProjectDetail; keep narrowly scoped per-screen CSS. Reject moving the existing
organisation tables into a new file because added+deleted movement alone would
consume much of the budget; reject a shared component foundation because these
two small summaries can each ship independently. A single combined story lacks
a credible combined bound below 300 (estimated maximum 390).

## D049-03 — Preserve existing details through navigation (2026-10-15)

Decision: call existing workspace-scoped org detail endpoint; preserve verify
refresh, unlink confirmation/refusal and return on successful unlink. Move
project Updated display to its Summary because it would otherwise disappear.
Reject dropping low-frequency detail fields or management controls: the request
asks to make full details available after selection. No new server behavior.

## D049-04 — Summary defaults and scope (2026-10-15)

Decision: retain intake assumptions: organisation name/readiness/ownership;
project name/organisation/status/repository count, current order and theme. P2,
web-only, automated work; no external blockers known. These are explicit planning
assumptions derived from existing values and no reported urgency, not claims of
separate product decisions. Reject adding search, new metrics or redesigning
management flows without a request. Reviewer approval of readiness certifies
requirements quality, not product implementation.
