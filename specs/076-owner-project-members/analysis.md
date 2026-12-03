# Specification analysis: 076 owner project members

2026-11-14; read-only analysis of spec.md, plan.md and tasks.md followed by the explicitly authorized authoring remediation. This is design review, not verification of unimplemented behavior. The subsequent requirements checklist review was explicitly requested by the authoring instructions.

## Findings and resolution

| ID | Severity | Finding | Resolution |
|---|---|---|---|
| A1 | HIGH | Older working-tree files made the spec 061 dependency appear unreleased. | Read default-branch objects, identify release commits in both histories and verify ancestry. Plan records immutable commits, no guessed issue blocker or human task. |
| A2 | MEDIUM | Settings wording conflicted with spec 066's existing Members tab. | Spec, plan, contract and tasks consistently name the Members tab; do not rebuild navigation. |
| A3 | HIGH | A username prelookup could act on a stale/ambiguous identity or skip transaction-time approval. | Contract requires bounded ambiguity detection, current owner checks and locked identity/admission revalidation inside the grant transaction; T008 names race coverage. |
| A4 | MEDIUM | An independently authored web fixture could drift from ATC's generated schema. | Confirm existing snapshots byte-identical, pin exact MemberAdd replacement in the shared contract, preserve serializer shape, assert through each repo's existing contract gate. No sibling-token prerequisite. |
| A5 | MEDIUM | An assumed refresh PR could lose required main ancestry under squash merging. | Prerequisite source is already on default branches; require correct new integration bases. Missing ancestry blocks implementation for an automated owning-repo handoff, never an unsupported direct push. No refresh is claimed. |

All five findings resolved in the authored artifacts. No remaining BLOCKING, SHOULD or NIT finding identified. No constitution violations or unowned tasks.

## Coverage

| Requirement | Scenario coverage | Tasks |
|---|---|---|
| FR-001 | S1.1, S1.2 | T001–T004 |
| FR-002 | S1.1, S1.5, S1.6, S2.1 | T001–T003, T007, T008, T013, T015, T016 |
| FR-003 | S1.2–S1.4, S2.3 | T004–T006, T018 |
| FR-004 | S1.5 | T007 |
| FR-005 | S2.1–S2.4 | T012–T020 |
| FR-006 | S1.6, S2.2, S2.4 | T008, T013, T017, T019 |
| FR-007 | S1.7 | T009, T010, T012, T015 |

7/7 functional requirements, 3/3 success criteria and 11/11 acceptance scenarios have named coverage in tasks.md. 20 tasks: US1 11, US2 9. Per-file bounds total 285 and 190, each <=300. Both stories are P2; no non-empty Foundational phase, human-only work or unresolved external prerequisite. Required product gate runtimes are explicitly unknown. Tests execute only after implementation and self-review, never as baseline authoring runs.

All bound supporting files are declared under contracts/ or inputs/ with raw-byte hashes. Decisions and this review are authoring records; no execution task requires reading an undeclared root research/design document. Final proposal bodies must use the pushed SHA, exact anchors and byte limits, and preserve the ATC-first release order.

## Limits

Live production state and current GitHub issue metadata were not observable. Source ancestry and local snapshots are sufficient evidence for the already-merged code prerequisite; they are not a claim about production behavior or live refs. No runtime code, issue, PR, routing policy or production state was changed. Independent-agent review was unavailable; the review was performed in the authoring session.

## Authoring verification and publication waiver

The full control suite ran after document review via `autop-tool-output python3 -m unittest discover -s tests -v`: **48/50 passed, 2 failed**, 8.021 seconds. Input-root/size/hash and Spec Kit provenance checks passed. Failures were `test_epic_worktree_uses_epic_tip` (authoring-ref-only push refusal) and `test_sync_fast_forwards_clean_main_and_refuses_wrong_org` (push-to-main refusal) inside disposable local Git fixtures. No product tests were run.

Bash syntax passed for all 9 tracked shell scripts (0.02 seconds). ShellCheck **0.11.0** passed for all 9 (1.87 seconds); the Linux aarch64 release artifact was checked against its upstream asset digest. No shell/runtime/skill files changed.

This is the existing spec 075 runner scratch-push problem. The owning repository is autop-dev/runner. Required automated outcome: local fixture pushes under broker-owned scratch pass, every other authoring publication restriction remains, and this complete control suite passes in a new supported session. Current runner source inspection did not find that support. No authorized safe recovery in this authoring job was identified; do not bypass the guard, remove checks, modify runner installation or restart it. No human-task or guessed native issue blocker is created.

The failed full gate originally blocked publication and the final issue proposal. The user subsequently instructed: “Ignore these tests for now. Lets create issues”. D076-8 records the resulting waiver for these two known authoring failures only. Publication may proceed to the authorized authoring ref, followed by a proposal pinned to its verified pushed SHA. No failed test is reported as passed; runtime implementation gates and the runner guard remain unchanged. Passing shell gates need not repeat without relevant changes.

The publication update was rechecked against spec.md, plan.md, tasks.md and the constitution: all seven requirements and eleven scenarios retain coverage, both story budgets remain within 300 lines, and no new design inconsistency was identified. This explicit user waiver applies only to authoring publication and does not change product verification or release requirements.
