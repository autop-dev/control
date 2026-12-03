# Analysis: 034 project onboarding interview (2026-10-10)

Cross-artifact check of spec.md, plan.md, tasks.md and contracts/project-profile.md against the constitution (v1.1.2).

## Coverage: requirements → scenarios → tasks

| FR | Scenarios | Tasks |
|---|---|---|
| FR-001, FR-002 | S1.1 | T001, T008 |
| FR-003 | S1.2 | T002, T008 |
| FR-004 | S1.3 | T003, T007 |
| FR-005 | S1.4 | T004, T008 |
| FR-006 | S1.5 | T005, T007 |
| FR-007 | S1.6 | T006 |
| FR-008 | S2.1 | T009, T011 |
| FR-009 | S2.2 | T009, T010, T011 |
| FR-010 | S2.3 | T009, T010, T011 |
| FR-011 | S2.4 | T010, T011 |
| FR-012 | S2.5 | T009, T010, T011 |
| FR-013 | S2.6 | T009, T011 |
| FR-014 | S3.1 | T013, T014, T018 |
| FR-015 | S3.2 | T013, T014, T018 |
| FR-016 | S3.3 | T015, T018 |
| FR-017 | S3.3, S3.4 | T015, T018 |
| FR-018 | S3.4 | T014, T015, T018 |
| FR-019 | S3.5 | T016, T018 |
| FR-020 | S3.6 | T017, T018 |
| FR-021 | S4.1 | T020, T024 |
| FR-022 | S4.2 | T021, T022, T024 |
| FR-023 | S4.3 | T023, T024 |
| FR-024 | S1.5, S4.4 | T007, T012, T019, T024 |

Every FR has at least one scenario; every scenario has a named test task (T007, T011, T018, T024; the read-in-full tasks T008, T012, T019, T024 are the documentation gate from control `AGENTS.md`).

## Consistency findings and fixes

1. **Contract vs reference** — spec FR-003/S1.2, plan §US1 item 2 and T002 all require `references/profile-format.md` to be a restatement with no extra key or rule; the CI check (FR-006, T005) validates the example, not the reference, so divergence is caught by T008's read. Accepted: a reference-vs-contract diff tool would be runtime code in a Markdown repository.
2. **Required keys** — contract §Front matter, FR-006 and plan §US1 item 5 list the same eleven dotted paths. OK.
3. **Enumerations** — `branches.model` (trunk, git-flow, release-branches, other), `ci.system` (github-actions, gitlab-ci, jenkins, cloud-build, circleci, other, none), `deploy[].kind`, `deploy[].trigger` appear identically in the contract and are referenced, not restated, in the spec. OK.
4. **Branch base** — spec S4.2/FR-022, research §7, plan §US4 item 2 and T022 agree: `autop-add-issue` keeps the default branch and states the profile's develop branch as information (F034-3, F034-8). OK.
5. **Write targets** — S3.3/S3.4, FR-017/FR-018, plan §US3 item 2 and T015 agree on `onboard/profile-<repo>` (control, PR by default, direct push on request), `onboard/agents-<repo>` (product, PR), `profile/README.md` once. OK.
6. **Forbidden files and names-only** — S2.5/FR-012, research §5, plan §US2 and T010 list the same file set and the same secret-name rule; the contract's "What must never appear" matches. OK.
7. **Length** — FR-001's 160-line cap is checked by T001 (room reserved), T012 and T017. OK.
8. **Blockers** — spec §Assumptions, plan §Rollout and tasks §Dependencies: US4 ← US3 and `skills#2`. `skills#1` (spec 033 US8) touches other sections of both files; no blocker, a release-time merge of unrelated hunks. OK.
9. **Story independence** — US1 ships a usable contract (hand-written profiles validate); US2 ships a usable read-only inspection; US3 the full flow; US4 the links. Each is one PR on one repository. OK.
10. **Constitution** — no plane path, no credential handling, no protocol change; D16 (Markdown only, CI validation) holds; the single code change is the CI check. OK.

No unresolved inconsistency. No `[NEEDS CLARIFICATION]` marker remains.
