# Specification Quality Checklist: Runner maintenance from the console — upgrade, restart, load view and Docker disk hygiene

**Purpose**: Validate specification completeness and quality before proceeding to planning
**Created**: 2026-10-09 · **Re-run**: 2026-10-11 (amendment)
**Feature**: [spec.md](../spec.md)

## Content Quality

- [x] No implementation details beyond what the outcome depends on — the spec names observable behaviour (fields on the wire and in the console JSON, the marker and helper files, the exact Docker and installer commands the helper runs, states and their texts, timeouts, sample shapes); module names, functions and SQL live in plan.md and tasks.md
- [x] Focused on user value and business needs (one-click update and restart that never interrupt a job unless the operator chooses force, rollback on failure, a load view that shows a disk filling before a job fails, an engine disk that does not fill with Autop's history)
- [x] Written for non-technical stakeholders where possible; commands and field names are quoted because they are what the operator and the machine see
- [x] All mandatory sections completed

## Requirement Completeness

- [x] No [NEEDS CLARIFICATION] markers remain (the only occurrence is the sentence stating none remain)
- [x] Requirements are testable and unambiguous (every FR has scenarios with concrete fields, states, texts, commands, exit codes, thresholds or timeouts)
- [x] Success criteria are measurable (SC-001…SC-007)
- [x] Success criteria are technology-agnostic where the outcome allows (SC-004 names the three installers because the outcome is per installer; SC-005 names images because the outcome is the engine disk's content)
- [x] All acceptance scenarios are defined (S1.1–S1.10, S2.1–S2.4, S3.1–S3.3, S4.1–S4.7, S5.1–S5.6, S6.1–S6.7, S7.1–S7.5, S8.1–S8.5, S9.1–S9.4, S10.1–S10.6, S11.1–S11.6, S12.1–S12.4)
- [x] Edge cases are identified and each is mapped to a story or marked out of scope (incl. force versus in-flight leases, dead/426 runners, another project filling the disk)
- [x] Scope is clearly bounded (container installs; per runner; Autop-owned Docker resources only; no "update all", no direct-host console actions, no plane-side job refusal, no install.sh or release workflow change)
- [x] Dependencies and assumptions identified (story chain; protocol 19 on runner main first; PyPI JSON shape; installer listing output; Docker CLI output shapes; compose restart policy; procfs semantics in containers; user services without sudo)

## Feature Readiness

- [x] All functional requirements have clear acceptance criteria
- [x] User scenarios cover primary flows (available → update → drain → helper → success; restart safe and force; every failure cause → rollback and reason; cancel; timeouts; dead runner; direct-host and helper-less runners; manual upgrade; load and disk view; hygiene on its five triggers and by hand)
- [x] Feature meets measurable outcomes defined in Success Criteria
- [x] No implementation details leak into specification beyond the observable commands, files and fields

## Notes

Operator decisions (host-side helper, the drain → marker → helper → rollback flow, container-only scope, PyPI as the version source, the four actions, Autop-owned-only hygiene, the load view's cadence and retention) and the inferred choices (control request with action and mode, force semantics via lease expiry and reconciliation, safe-after-five-unseen-minutes, the helper's plane poll, pure GET, who samples what, the samples table, hygiene filters and triggers, offline runners allowed, the Emergency disclosure, console wording, the low-disk threshold) are recorded in spec.md §Clarifications and DECISIONS.md F028-1…F028-30 for veto at confirmation.
