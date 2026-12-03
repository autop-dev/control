# Feature specifications

New AUTOP work lives in `NNN-<slug>/`, sequentially numbered by spec-kit.
The number is a spec ID, not a GitHub issue number. Author on control's main;
the helper stores local feature selection in ignored `.specify/feature.json`
and does not need an implementation branch here.

Each ready feature contains `spec.md`, `plan.md`, `tasks.md`, a checked readiness
checklist, and decisions when needed. Optional research, contracts and data
models belong beside them. Scenarios and `[USn]` tasks define story boundaries.

Commit and push before pinning `autop-dev/control@<full-sha>:specs/.../spec.md#user-story-N`.
ATC fetches spec, plan, tasks and `.specify/memory/constitution.md` from that
commit. Updates after filing require a new commit and explicit re-pinning.

The old core's backlog is not copied. The pre-alpha platform design is a
historical snapshot in `docs/platform-baseline/`, outside this new numbering.
