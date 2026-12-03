# Analysis: 054 console shell, organisations and runner detail layout

Run 2026-10-20 after tasks.md, read-only against spec.md, plan.md, tasks.md
and the constitution (v1.1.2).

## Findings and resolution

| ID | Severity | Finding | Resolution |
|---|---|---|---|
| U1 | MEDIUM | T022 named `human-attention.spec.ts` "as fits" | Split: Overview link in human-attention.spec.ts, delete/create in projects.spec.ts |
| U2 | LOW | T025 fixture did not state the partial project's size behind T026's "2 of 3" | Fixture now has three repositories, two ready |
| A1 | LOW | T007 "collapse-free last control" | "last navigation link" |
| I1 | LOW | Plan marked Organisations current on `/projects/new`; spec silent | FR-014 and an edge case now say so |

Coverage: FR-001..FR-019 each map to implementation and test tasks; SC-006
maps to the four gate tasks. 29 tasks, none unmapped. No constitution
conflict: no mutation, tenancy, credential, protocol or merge-semantics
change; gates follow implementation and self-review.

## Authoring evidence

Web evidence base `97c09171e9e5437638574950915c6cc2fdf8ae4a`, read-only.
No product gates were run; control gates run before the spec commit.
