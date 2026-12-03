# Tasks: Let every project owner add members

**Input**: spec.md, plan.md, contracts/exact-member-add.md and declared inputs/*.md.
**Delivery**: two P2 stories under one ATC epic; one PR per story/repository into `epic/076-owner-project-members`. No shared Foundational phase; source foundation is already merged and both stories can be developed independently against the contract. Release ATC before web.

## Story size budgets

Counts are added + deleted nonblank production-code lines; exclude comments, docstrings, documentation and tests. Include production SQL/configuration, scripts, UI markup/styles and conservatively the generated ATC OpenAPI contract. Do not count only net additions. Each row's upper bound is allocated, not a measured implementation diff.

| Story | Repo/file | Changed code lines (low–high) | Evidence and assumptions |
|---|---|---|---|
| US1 | atc/atc/store/project_members.py | 80–145 | Existing locked `_change` owns mutation/audit; add a login entry path and reuse it, with bounded ambiguous-name detection, lock/revalidation and owner check. No duplicate grant implementation or migration. |
| US1 | atc/atc/api/v1_members.py | 35–70 | Existing 110-line router; exclusive selector validation and username branch, retain numeric path/response. |
| US1 | atc/openapi.json | 25–70 | Regenerate only MemberAdd's additive fields/validation schema; no new route. Counts include both removed required-only schema and new schema lines. |
| **US1 total** | **autop-dev/atc** | **140–285** | **upper bound 285**, 11 tasks. |
| US2 | web/src/components/ProjectMembers.tsx | 70–150 | Existing approximately 140-line component; replace select markup/state, retain list/remove logic, add validated form/help and failure handling. Includes deleted select code. |
| US2 | web/src/api/endpoints.ts | 4–15 | Add typed login helper beside existing numeric helper; response types remain unchanged. |
| US2 | web/src/styles/projects.css | 5–25 | Replace/extend only select-specific add-field selectors for input and mobile layout. |
| **US2 total** | **autop-dev/web** | **79–190** | **upper bound 190**, 9 tasks. |

Excluded but required: US1 approximately 250–400 lines of store/API regression tests in existing test files, parameterized fixtures, existing member/admin/canary suites and OpenAPI test; US2 approximately 160–260 lines of Playwright/mock coverage, test-only OpenAPI fixture and ignored screenshots. Those estimates are effort notes, not permission to omit coverage. No blanket exclusion for generated production files. If actual scope cannot fit its cap, stop and request a re-scoped automated story through the authorized handoff before exceeding it.

## Setup and foundation

No new setup or shared foundation tasks. Before code work in each repository, read its AGENTS.md and the four pinned documents plus declared inputs; verify the assigned integration base contains its required spec 061 release SHA from plan.md using `git merge-base --is-ancestor`. Do not run baseline tests. A missing ancestor is an automated prerequisite handoff with owning repo and exact required SHA, not a human-task or permission to import foundation code. Keep work within the assigned task branch.

## Phase 1: US1 — Add members as any project owner (P2, atc)

**Goal**: an owner other than example-user adds an admitted account by exact name, preserving privacy, immutable identity, project scope and backward compatibility.
**Independent test**: store/API fixtures exercise all seven US1 scenarios, including a non-admin owner with no personally admitted candidates. Requires no web implementation.

- [ ] T001 [US1] Extend atc/atc/store/project_members.py with the workspace/project-scoped transactional username grant path from contracts/exact-member-add.md. Reuse mutation/audit; check owner and target eligibility under locks, reject ambiguous/stale identity, preserve Viewer/owner exclusion and revoke cleanup (FR-001–FR-004, FR-006).
- [ ] T002 [US1] Extend atc/atc/api/v1_members.py to accept exactly one login/numeric selector, normalize and validate login, call the transactional path, map generic unavailable/409 outcomes, and preserve legacy request/response behavior (FR-002, FR-003, FR-006, FR-007).
- [ ] T003 [US1] Add S1.1 `test_non_admin_owner_adds_admitted_login` in atc/tests/test_project_members_api.py; cover admission by example-user for a different owner and confirm 201, identity, persisted membership and grant audit (FR-001, FR-002).
- [ ] T004 [US1] Add S1.2 `test_login_add_rejects_non_owner_and_foreign_scope` in atc/tests/test_project_members_api.py, covering member, Viewer, other workspace and mismatched project with no lookup disclosure or mutation (FR-001, FR-003).
- [ ] T005 [US1] Add S1.3 `test_login_grant_remains_project_scoped_and_revocable` in atc/tests/test_member_api.py and atc/tests/test_project_members.py: project/job access remains limited, revoke removes it and preserves attached-runner cleanup (FR-003).
- [ ] T006 [US1] Add S1.4 `test_login_grant_is_atomic_and_serialized` in atc/tests/test_project_members.py and `test_login_add_conflicts_and_request_guards` in atc/tests/test_project_members_api.py: concurrent/repeated grants yield one row/audit; rollback has neither; owner, Viewer, CSRF and Origin refusals write nothing (FR-003).
- [ ] T007 [US1] Add S1.5 `test_login_add_unavailable_targets_share_refusal` in atc/tests/test_project_members_api.py and retain/add `test_grant_guards_csrf_origin_and_non_admin` in atc/tests/test_admin_waitlist.py: unknown, pending and non-admitted tenants share refusal, no auto-admission or platform authority (FR-002, FR-004).
- [ ] T008 [US1] Add S1.6 `test_login_normalization_identity_and_ambiguity` and `test_login_identity_change_before_grant_is_revalidated` in atc/tests/test_project_members.py plus `test_login_selector_validation` in atc/tests/test_project_members_api.py: case/space, empty/partial/invalid names, both/neither/null selectors, rename, duplicate names even when only one is admitted, concurrent deletion/approval loss and locked revalidation (FR-002, FR-006).
- [ ] T009 [US1] Add S1.7 `test_numeric_member_api_remains_compatible` in atc/tests/test_project_members_api.py: legacy example-user candidates and numeric grant unchanged, another owner never receives the full admitted directory, member listing/removal unchanged (FR-007).
- [ ] T010 [US1] Regenerate atc/openapi.json using atc/scripts/export_openapi.py and keep atc/tests/test_openapi_snapshot.py current; review the generated production diff within the 70-line allocation (FR-007).
- [ ] T011 [US1] Self-review the full atc/atc/store/project_members.py and atc/atc/api/v1_members.py diff for scope, lock order, races, audit, authentication and secrets; finish fixes, then run all ATC gates below. Publish one issue-associated PR into the assigned epic base, recording full local gate outcomes, size count, runtimes and main CI deployment consequence in its body.

## Phase 2: US2 — Add a person from the project Members tab (P2, web)

**Goal**: every owner can type an approved username and see persisted membership, with actionable refusals and no account directory.
**Independent test**: stateful Playwright mocks implement the declared additive contract, so work need not wait on US1's PR. API release must precede the web release.

- [ ] T012 [US2] Add a typed username-add helper to web/src/api/endpoints.ts beside the numeric helper, using existing credentials/CSRF/error machinery and the same Member response (FR-005, FR-007).
- [ ] T013 [US2] Replace the candidate select with the labeled exact-name form in web/src/components/ProjectMembers.tsx; include rename help, no typeahead, empty/invalid guard, keyboard submit, single-flight add/remove, error retention, deduplicated success and unchanged removal confirmation (FR-002, FR-005, FR-006).
- [ ] T014 [P] [US2] Adjust only input-related layout in web/src/styles/projects.css for desktop/mobile wrapping and focus visibility; preserve the Members tab and owner gating (FR-005).
- [ ] T015 [US2] Update web/tests/support/mockApi.ts and web/tests/support/openapi.json to the declared additive request. Use a non-example-user owner whose legacy candidates list is empty, an admitted account, unavailable targets and unchanged existing members. Apply the exact MemberAdd schema in the pinned contract and validate through existing contract tests; no sibling clone write or unmerged sibling source is needed (FR-002, FR-007).
- [ ] T016 [US2] Add S2.1 `owner_adds_approved_username_and_reload_retains_member` in web/tests/project-members.spec.ts: one request with login, no suggestions requests, returned identity rendered once, reload persists, successful input clears and remove still confirms (FR-002, FR-005).
- [ ] T017 [US2] Add S2.2 `username_add_failure_retains_input_and_members` in web/tests/project-members.spec.ts: unknown/unapproved generic refusal, 409, network/server failure, correction/retry and already-member idempotency never duplicate or falsely show success (FR-005, FR-006).
- [ ] T018 [US2] Retain and extend S2.3 `members_and_viewers_cannot_manage_members` in web/tests/project-members.spec.ts: no owner form or member requests and no non-admin waitlist access (FR-003, FR-005).
- [ ] T019 [US2] Add S2.4 `username_form_keyboard_mobile_and_single_flight` and local screenshot cases in web/tests/project-members.spec.ts: blank/invalid refusal, Enter submission, focus, pending double-submit prevention, error/retry and no overflow at 1280×900 and 390×844 (FR-005, FR-006).
- [ ] T020 [US2] Self-review web/src/components/ProjectMembers.tsx, web/src/api/endpoints.ts and web/src/styles/projects.css for contract compatibility, owner gating, escaped text, race handling and accessibility; finish fixes, then run all web gates below and inspect the local captures. Publish one issue-associated PR into the assigned epic base with local evidence, size count, runtimes and main CI deployment consequence.

## Required gates and runtime

These are future story gates; product suites were not executed in this read-only planning session. Observed runtime for every product command is **unknown**, so proposal verification_minutes is null. Allow runtime for full suites and inspection rather than substituting only targeted tests. Install dependencies per the target AGENTS.md when needed. All commands are separate foreground shell calls, use the wrapper and preserve its final exit status. Put any environment assignment before the wrapper. No pipelines, redirection, detached processes or evidence-file polling.

### US1 ATC

- `autop-tool-output .venv/bin/ruff format --check .`
- `autop-tool-output .venv/bin/ruff check .`
- `ATC_TEST_DATABASE_URL=<disposable-local-database-url> autop-tool-output .venv/bin/pytest -v` — full suite, including test_project_members, test_project_members_api, test_member_api, test_admin_waitlist, test_openapi_snapshot and test_canaries; database-backed tests must run rather than skip. Use a disposable PostgreSQL 17 instance on a non-production port. The placeholder is a locally generated test database URL, never production credentials.
- `autop-tool-output docker compose -f deploy/compose.yml --env-file deploy/.env --profile prod config -q` — a local non-secret test env populated from the repository example; do not read production env.
- `autop-tool-output shellcheck -S warning deploy/*.sh deploy/backup/*.sh scripts/*.sh` — target AGENTS.md shell gate. No deployment rehearsal required because deployment files are unchanged.
- OpenAPI generation `autop-tool-output .venv/bin/python scripts/export_openapi.py` is a generation step before the final gates, not a substitute for snapshot validation. No separate canary rerun is needed after the full pytest suite passes with it included.

### US2 web

- `autop-tool-output npm run lint`
- `autop-tool-output npm run typecheck`
- `autop-tool-output npm run build:prod`
- `CI=true SCREENSHOTS=1 autop-tool-output npm test -- --reporter=line` — the full Playwright suite against its production build; include the new Members-tab captures at both specified dimensions. Inspect the ignored screenshot files locally. No repeated screenshot suite is necessary when this run captures both required states/viewports. Browser execution remains local under control C80.
- `autop-tool-output npm run test:hosting -- --reporter=line` — existing hosting-emulator gate required by the web AGENTS.md release discipline; use local emulator fixtures and no deployment. Runtime unknown.

### Control authoring publication

The authoring gates are `autop-tool-output python3 -m unittest discover -s tests -v`, Bash syntax checks and ShellCheck 0.11.0 on tracked shell scripts, and declared raw-byte sha256 verification. These validate the spec tooling/provenance; they do not verify the unimplemented product behavior. Observed on 2026-11-14: unittest 8.021 seconds, 48/50 passed and 2 fixture-push guard failures; Bash 0.02 seconds and ShellCheck 1.87 seconds, both passed for 9 scripts. The user explicitly waived the two known authoring test failures for this spec publication and issue proposal (D076-8); do not rerun the failed suite for this documentation-only waiver update or claim it passed. Verify the input hashes and final document consistency before publishing. Product implementation gates above remain required. These are authoring timings, not product verification estimates.

## Traceability

| Requirement | Scenarios | Coverage tasks |
|---|---|---|
| FR-001 any project owner | S1.1, S1.2 | T003, T004 |
| FR-002 exact admitted identity/no directory | S1.1, S1.5, S1.6, S2.1 | T003, T007, T008, T016 |
| FR-003 existing authority and atomicity | S1.2, S1.3, S1.4, S2.3 | T004, T005, T006, T018 |
| FR-004 admission boundary | S1.5 | T007 |
| FR-005 usable owner flow | S2.1–S2.4 | T016–T019 |
| FR-006 input and identity handling | S1.6, S2.2, S2.4 | T008, T017, T019 |
| FR-007 rolling compatibility | S1.7 | T009, T010, T015 |
| SC-001 persistence | S1.1, S2.1 | T003, T016 |
| SC-002 denials | S1.2–S1.5, negative S1.6 cases, S2.3 | T004–T008, T018 |
| SC-003 honest errors and usable layouts | S2.2, S2.4 | T017, T019 |

## Dependencies, parallel work and completion

US1 and US2 are independent development stories because the foundation is merged and the declared contract is sufficient for web mocks. No non-empty Foundational phase, no P1 prerequisite and no external blocker. US1 is the API capability milestone; the user-facing outcome requires both. Each story belongs to the ATC epic; integration repositories are atc and web; release order is atc → web. Preserve native parent and issue–PR links; no invented issue association.

Production file work inside each story is primarily sequential. T014 can be developed in parallel with T012/T015 in separate files once the contract is read; task markers do not authorize concurrent agents. Across repositories the two story PRs can progress independently. Final gates wait for each story's complete implementation, coverage and self-review fixes. No unowned polish phase and no implementation task is complete in this document.
