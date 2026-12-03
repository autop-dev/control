# Autop Readiness Checklist: Render production configuration from GitHub variables and Secret Manager

**Purpose**: One PR per story, at most 300 changed production lines excluding comments/tests, complete FR/scenario/test coverage.
**Created**: 2026-10-08
**Feature**: [spec.md](../spec.md)
**Review Ownership**: Checked items mean reviewed requirements quality and filing readiness, not completed implementation.

## Completeness and Coverage

- [x] CHK001 — Does spec.md contain zero unresolved clarification markers? [Completeness, Spec §Clarifications]
- [x] CHK002 — Is each story independently testable and shippable as one PR in its repository (US2 atc against the epic branch) or, for US1, as operator work with recorded manual checks? [Coverage, Spec §User Scenarios]
- [x] CHK003 — Does every FR-001–FR-012 appear in a Given/When/Then scenario? [Coverage, Spec §Requirements]
- [x] CHK004 — Does each of the eleven scenarios have a named test task (US2-S1–S4 T010, US2-S5 T009, US2-S6 T008, US2-S7 T011 review) or, for US1, a manual-check task (T001–T004) tagged with its story? [Coverage, Tasks]
- [x] CHK005 — Does every task name exact target file paths or, for operator tasks, the exact commands and resources? [Clarity, Tasks T001–T013]
- [x] CHK006 — Does each story have at most 12 tasks (4, 9) and pass the production-line budget (0, 224)? [Scope, Tasks §Story size budgets]
- [x] CHK007 — Is the absence of a foundational phase explicit, with the only ordering (US1 before the epic's release, through the epic's `Blocked-by:` and the deploy gate) stated in tasks.md and FR-011? [Consistency, Tasks §Phase 2, §Dependencies]
- [x] CHK008 — Does plan.md name every contract change (variable source and names, nine secret ids, release-managed names, `release.sh` argv, CI step, rendered file layout, startup line, documentation) and its consumers, and the absence of schema/API/wire/label/board/console changes? [Completeness, Plan §Contract Changes]
- [x] CHK009 — Is the spec consistent with the constitution (credentials stay on the plane's side and never enter GitHub, logs or packets; the production change is the epic release under D90 held by a human-task gate; operator-only IAM/VM work filed as human-task; dated decisions with rejected alternatives)? [Consistency, Plan §Constitution Check, DECISIONS.md]
- [x] CHK010 — Can a fresh implementer build US2 from spec.md, plan.md, contracts/config.md and its `[US2]` tasks without chat history, and can the operator perform US1 from the RUNBOOK section and quickstart.md? [Clarity, Contracts]

## Sizing and Feasibility

- [x] CHK011 — Do tasks.md and the US2 issue body carry evidence-based per-file added+deleted production ranges (175–200, 6–10, 7–10, 1–4) with a combined upper bound 224 ≤ 300, measured on the reference commit and excluding only blanks/comments/docstrings/docs/tests? [Scope, Tasks §Story size budgets]
- [x] CHK012 — Is the work split into an epic with bounded, non-overlapping sub-issues (one human task, one code story) that preserve every scenario, the shared contract and the explicit release ordering? [Coverage, Spec, Dependencies]
- [x] CHK013 — Are the required gates (ruff, pytest, Compose config, shellcheck, `rehearse.sh`) and their observed runtime (about 2 min suite, about 1 min rehearsal) recorded separately, with no gate skipped or timeout raised? [Feasibility, Plan §Verification and Runtime]

## Notes

Epic in `autop-dev/atc` with `Integration branch: epic/021-production-config-sources` (branch in atc only); US1 `human-task` P2 in atc, no blocker, named as the epic's `Blocked-by:`; US2 P2 in atc, no blocker, one PR against the epic branch. Analysis of 2026-10-08: no CRITICAL or HIGH findings; two LOW items fixed (an unverified assumption about the Secret Manager API state softened; the deploy identity's VM-side reach recorded as a known boundary in research.md).
