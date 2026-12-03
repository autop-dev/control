# Data model: approval gate

No stored entity changes. The gate is derived from the existing project configuration JSON on every read.

## Approval gate (value)

- Type: one of `blocking`, `should`, `nit` (lower-case after normalisation).
- Meaning: the lowest finding severity that withholds approval.
- Gated severities: `blocking` → {BLOCKING}; `should` → {BLOCKING, SHOULD}; `nit` → {BLOCKING, SHOULD, NIT}.
- Default: `blocking`.

## `review.approval_gate` (configuration)

- String form: one gate for every repository of the project.
- Object form: keys are `*` or repository patterns (spec 014 FR-006), values are gates; object order is significant for ties.
- Parsed representation on `ProjectConfig.review_approval_gate`: the string, or `{key: gate}` in object order; `"blocking"` when absent or malformed.
- Resolution (`approval_gate_for(repo)`): first matching key without glob characters → first matching glob key → `*` → `blocking`.

## `pr_review` job packet (wire)

- `approval_gate`: the resolved gate string of the PR's repository (always present at protocol 13).
- `min_protocol`: `13` when `approval_gate != "blocking"`, absent otherwise.

## Posted verdict record

- `Posted.note` gains the suffix ` (approval gate: <gate>)` when the gate changed an `APPROVE` into `REQUEST_CHANGES`; `Posted.verdict` carries the posted event. No new columns.
