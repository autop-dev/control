# Research: Console operations

2026-10-09, read-only sibling checkout evidence; no baseline tests or product edits.

- Decision: add bounded list attribution. Evidence: atc/atc/api/v1_runners.py list_jobs uses `_job` with no runner metadata; get_job/JobStore.attempt_records_for_job joins runners by workspace. Job listing actually lives in atc/atc/store/leases.py; keep new display helper separate. Rationale: latest/current distinction is truthful, joins must be workspace-scoped. Rejected: per-row get_job fanout or treating first/historical runner as current.
- Decision: workspace sweep read. Evidence: atc/atc/api/v1.py existing list_sweeps queries sweep_runs per project limit20; Sweep now mutates due time and rejects paused projects. Rationale: all-project default without N+1. Rejected: one request per project or moving Sweep now contrary to clarification.
- Decision: reuse shared table in place. Evidence: web/src/pages/Jobs.tsx owns JobTable, also consumed by ProjectDetail and Overview. Rationale: US3 covers its remaining consumers; US5 removes Overview recent jobs. Rejected: copying/reformatting entire table, which consumes diff budget.
- Decision: problem hierarchy and no positive dashboard. Evidence: Overview.tsx has equal-width attention groups ordered escalation/paused/offline, cap5, all-clear copy, recent jobs and inventory stats. Rationale: lead escalation width and10 visible entries operationalize most space; remove healthy-only data. Rejected: generic palette/layout redesign or hiding failed sources.
- Decision: browser-local appearance preference. Evidence: App.tsx useState(false) resets collapse; spec015 forbids storage; web security.spec.ts blanket-greps storage and shell tests assert reload expansion. Rationale: explicit user instruction supersedes only this appearance behaviour. Rejected: storing tokens, API/SQL preference machinery, or deleting security assertions.
- Decision: global single-select CSS treatment. Evidence: App.css supplies native selects with0.45rem/0.6rem padding; Jobs adds width only. Rationale: consistent right inset preserves native semantics. Rejected: moving chevron to left or replacing selects with custom menus.

No unresolved technical research questions remain. All choices use existing code and no new library/API version assumption.
