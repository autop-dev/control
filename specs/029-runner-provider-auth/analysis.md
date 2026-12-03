# Cross-artifact analysis: 029-runner-provider-auth

Run 2026-10-09 over spec.md, plan.md, tasks.md and the constitution. Non-destructive; every finding below was fixed in the artifacts before filing.

## Coverage

| Requirement | Scenario(s) | Task(s) |
|---|---|---|
| FR-001 | S1.1 | T003, T004, T006 |
| FR-002 | S1.1, S1.2, S1.6 | T003, T006, T007 |
| FR-003 | S1.3, S1.6 | T002, T007 |
| FR-004 | S1.4 | T002, T007 |
| FR-005 | S2.1–S2.3, S2.8 | T011, T012, T015, T017, T019 |
| FR-006 | S2.1, S2.4, S2.5 | T010, T011, T017, T018 |
| FR-007 | S2.1, S2.6 | T010, T011, T014, T017, T019 |
| FR-008 | S2.2, S2.3, S2.8 | T015, T019 |
| FR-009 | S1.1, S2.7 | T001, T016, T006, T019 |
| FR-010 | S1.5, S2.6 | T002, T006, T010, T017 |
| FR-011 | S3.1, S3.2 | T022, T023, T026, T027 |
| FR-012 | S3.1, S3.4, S3.5 | T021, T024, T025, T027 |
| FR-013 | S3.3 | T025, T027 |
| FR-014 | S4.1–S4.3, S4.6 | T029, T030, T031, T032, T033 |
| FR-015 | S4.1, S4.6 | T029, T032 |
| FR-016 | S4.1, S4.2 | T029, T032 |
| FR-017 | S4.4 | T029, T031, T032 |
| FR-018 | S4.5 | T029, T032 |
| FR-019 | S5.1, S5.2 | T036, T037, T040, T041 |
| FR-020 | S5.1 | T037, T039, T041 |
| FR-021 | S5.3 | T038, T040, T041 |
| FR-022 | S5.4 | T041 |

Every FR has at least one scenario and every scenario has a named test task. Success criteria: SC-001 ← S2.2/S3.3; SC-002 ← S4.6; SC-003 ← S5.1/S5.3; SC-004 ← S1.3/S1.4; SC-005 ← S2.2/S2.6; SC-006 ← S4.4/S1.2.

## Findings and resolutions

1. **Requeue inside the terminal transaction (plan §US4.1).** The first draft created the follow-up job with `LeaseStore.create_job_in(replace_terminal=True)` inside `settle`; at that point the current row is still live, so the call would return it and queue nothing. Resolved: the requeue is an outbox `enqueue` action (the pattern `review_runtime._requeue` already uses), with `followups.build` copying `auth_faults` into the packet (T029, T031).
2. **Where the fault bound lives.** Spec FR-017/FR-018 count faults "per logical key"; the plan keeps the count on the requeued job's packet so it survives a plane restart and is visible on the job. A job that ends any other way is not requeued by this path, which is the reset the spec's Key Entities describe. Consistent.
3. **Probe in container mode.** Spec S2.1 says "in the environment jobs run with"; the plan runs the probe in the worker's own process (the container's, or the host's), not through `docker compose run` as `autop agent status` does from the host. Research.md records why; `agentauth.check` keeps its own path. Consistent after the research note.
4. **Exhaustion wins over login patterns (FR-011, FR-006).** Both the probe classifier and the run reclassifier check exhaustion first (`inconclusive` for probes; unchanged subtype for runs). `routing._NOT_PROVIDER_EXHAUSTION` already excludes "unauthorized", so a 401 can never be both. Consistent.
5. **`failed_since` is plane time.** Data-model keeps the first-seen time on the plane's clock; the runner's `checked_at` is shown as "checked". Spec S1.3 says "the time the failure was first seen" — plane time. Consistent.
6. **Protocol number.** Spec, plan, tasks and contracts all say 18 with the "next free value at merge" fallback (DECISIONS F029-7). Consistent with specs 027 (16) and 028 (17).
7. **Terminology.** "login state" (per runtime), "provider login fault" (run subtype `provider_auth_fault`), "login escalation" (`runner-provider-auth`) used consistently; "auth" appears only in identifiers.
8. **Size.** Every story's combined upper bound is ≤ 300 (157, 258, 88, 149, 110) and ≤ 12 tasks (9, 11, 8, 8, 7 counting review and decision tasks). US2 is the largest; its budget assumes no worker refactor beyond the prober hooks (T015), stated in the budget table.

## Constitution check

No contradiction. I: workspace-scoped queries only. II: the probe reads exit code and output, never a credential value; one redacted line leaves the probe; the plane redacts again and logs nothing. III: inventory + escalation in one transaction; the fault settle in the lease's transaction; requeue through the epoch-checked outbox. IV: a runner's report narrows only itself. V: protocol 18 both sides, one epic; the charging change is a recorded decision (F029-5). VI: fakes and the disposable database only.
