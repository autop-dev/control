# Tasks: Job service information

**Input**: spec.md, plan.md, research.md, data-model.md and contracts/service-information.md.
**Prerequisites**: Console scope confirmed by the user on 2026-09-30; no product implementation during authoring.

## User Story 1 — Understand a job's execution and consumption (P2)

**Goal**: Four visible service categories, accurate durable attempt accounting and explicit unknown/partial provenance.
**Independent test**: Recorded fake-provider job through runner, workspace API and console; S1–S7 below.

### Acceptance tests — write before implementing

- [ ] T001 [US1] Add failing `test_service_info_presence_and_pricing` and `test_service_info_resume_fallback_dedup` cases for S1/S3/S4/S5 in `runner/tests/test_service_info.py` (new), and parser fixtures in `runner/tests/test_run_agent.py` and `runner/tests/test_external.py`: explicit zero vs omission, 10→14 session continuation plus 6 retry tokens, cache pricing, actual/configured identities and multiple efforts.
- [ ] T002 [US1] Add failing `test_job_service_info_lifecycle_and_retention` for S2/S3/S6 in `atc/tests/test_store_jobs.py` and `atc/tests/test_api_console.py`: claim/finish/loss/cancel/revoke paths, frozen duration across reconciliation, durable summary after >500 events and pruning/restart, retry gap exclusion and separate rerun totals.
- [ ] T003 [US1] Add failing `test_service_info_tenant_fencing_validation` and `test_service_info_protocol_compatibility` for S7 in `atc/tests/test_runner_protocol.py` and `runner/tests/test_worker.py`: foreign 404, stale lease, replay no-op, bounded allowlist/nonfinite/negative/bool rejection, secret canaries and new-runner/old-plane gating.
- [ ] T004 [US1] Add failing `job service information is readable and truthful` Playwright fixtures for S1/S2/S3/S4/S5 in `web/tests/runners-jobs.spec.ts` and `web/tests/support/mockApi.ts`: direct summary, accessible labels, live/partial and old-response fallbacks, all model settings, source labels, 65-second duration and small positive USD values; desktop 1280×900/mobile 390×844 screenshots.

### Implementation

- [ ] T005 [US1] Introduce normalized presence-aware accumulator and frozen reported/rate-table estimates in `runner/autop_runner/executor/service_info.py` and `runner/autop_runner/executor/pricing.py` (new); document exact supported models, official source URLs and dated rate conventions in `runner/docs/service-information.md` (new). Keep counters non-overlapping; missing prices unavailable; cap detail while retaining exact totals.
- [ ] T006 [US1] Connect invocation lifecycle, configured/actual identity, effort/thinking budget and provider usage presence across launches/resumes/fallbacks in `runner/autop_runner/executor/telemetry.py`, `runner/autop_runner/executor/external.py`, `runner/autop_runner/executor/runtime.py`, `runner/autop_runner/executor/routing.py` and `runner/autop_runner/worker.py`; preserve prompts, argv, outcomes and guards, never read provider credentials.
- [ ] T007 [US1] Bump mirrored protocol max 5→6/min 1 and add service-info capability in `atc/atc/protocol.py` and `runner/autop_runner/protocol.py`; gate SessionSink emission by negotiated version in `runner/autop_runner/worker.py` and validate gated plane handling in `atc/atc/store/leases.py`.
- [ ] T008 [US1] Add nullable durable attempt summary and frozen execution-end timestamp with `atc/db/migrations/0006_job_service_information.sql` (new); cover additive migration/old rows in `atc/tests/test_migrate.py`. Do not rewrite existing migrations or fabricate historical usage.
- [ ] T009 [US1] Implement workspace-scoped validated snapshot persistence/aggregation in `atc/atc/store/service_info.py` (new), `atc/atc/store/leases.py` and `atc/atc/store/jobs.py`; share sequenced event transactions and lease checks, and freeze end time on every terminal/lost path including runner revocation cleanup delegated from `atc/atc/store/runners.py`.
- [ ] T010 [US1] Extend detail serialization with nullable attempt information, job aggregate and plane clock reference in `atc/atc/api/v1_runners.py`; extend optional consumer types in `web/src/api/types.ts`, preserving existing outcomes/actions and old response compatibility.
- [ ] T011 [US1] Render accessible service summary and attempt/invocation breakdown with truthful duration/tokens/estimate/source states in `web/src/pages/JobDetail.tsx`, `web/src/lib/format.ts`, `web/src/App.css` and `web/src/components/LogStream.tsx`; refresh while active with bounded detail refresh/elapsed timer, preserving logs and job controls.
- [ ] T012 [US1] Run all affected AGENTS gates and self-review the complete diff for `atc/atc/store/service_info.py`, `runner/autop_runner/executor/service_info.py`, both protocol files and `web/src/pages/JobDetail.tsx`; capture web screenshots using `web/tests/runners-jobs.spec.ts`, and document coordinated API→runner→web rollout/verification in the three PR descriptions. Do not change installed runner, live scheduling or infrastructure.

## Dependencies and delivery

No Foundational phase, other stories, issue blockers or human-only setup. One issue in `autop-dev/atc` names `autop-dev/runner` and `autop-dev/web`; one PR per repository, coordinated under the canonical control playbook. Additive ATC schema/API/protocol support lands first, gated runner second, compatible console third. Existing ATC/web main CI deployments are the D84/D90 exception; PRs never deploy. Keep main releasable.

T001–T004 precede their implementation. T005→T006, T007/T008→T009→T010→T011→T012. Test files in distinct repositories can be edited independently after the shared contract is fixed; [P] flags are omitted where named files overlap.

## Scenario and requirement coverage

| Scenario | Named test tasks | Requirements |
| --- | --- | --- |
| S1 | T001, T004 | FR-001–004; SC-001/005 |
| S2 | T002, T004 | FR-002/005 |
| S3 | T001, T002, T004 | FR-002/003/006; SC-002 |
| S4 | T001, T004 | FR-001/004/005; SC-003 |
| S5 | T001, T004 | FR-003/004 |
| S6 | T002 | FR-007; SC-004 |
| S7 | T003 | FR-005/008/009; SC-004 |

## Implementation strategy

Single outcome,12 tasks. Use fakes and disposable databases; no implementation is performed by this authoring session. Follow rollout rather than starting an epic or filing tasks as separate issues.
