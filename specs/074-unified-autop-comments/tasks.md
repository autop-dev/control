# Tasks: Unified Autop comments

**Input**: spec.md, plan.md, contracts/comment-routing.md. Every task is assigned to one story; all implementation remains future work.

## Sizing method and feasibility

Upper bounds count added + deleted nonblank production-code lines, including SQL and configuration; comments, docstrings, documentation and tests are excluded. New paths below are proposed files, not claims of existing implementations. Estimates use the inspected builders/stores and deliberately reuse their behavior; detailed evidence is in plan.md. No compression or gate reduction may be used to meet a bound. If implementation cannot remain within its listed aggregate, stop and request a split/re-pin before publishing expanded scope.

All verification runtimes are **unknown** for this feature. No product baseline suites were run during authoring. Preserve time for implementation, self-review/fixes, full gates and PR publication; do not fit the story by extending timeouts or omitting checks. The smallest stories are wiring/contract increments; the larger ones are isolated modules below 300 lines. Test construction is excluded from code sizing but is fully required.

## Required gates

- **ATC**: `autop-tool-output .venv/bin/ruff format --check .`; `autop-tool-output .venv/bin/ruff check .`; `ATC_TEST_DATABASE_URL=<disposable-local-database> autop-tool-output .venv/bin/pytest -v` (full suite including secret-canary tests); `autop-tool-output docker compose -f deploy/compose.yml --env-file deploy/.env --profile prod config -q`. Use only checkout-local non-production configuration.
- **Runner**: full `autop-tool-output .venv/bin/pytest -v`, ruff format/check, bash syntax and ShellCheck warning gates on tracked hooks/scripts; skill manifest/frontmatter checks, read any changed skill, platform service-file validation under AGENTS.md. No deployment files change, so Docker image rebuild is not a new story-local requirement beyond repository CI/release.
- Each verification command is its own foreground tool call, with verbose/progress output and no pipelines/redirection. Run only after implementation plus self-review/fixes; rerun only affected failed gates after a fix batch. Record runtime/evidence in the story PR. Do not modify installed runners or live plane state.

## Story size budgets

| Story | Repo/file | Low–high changed code lines | Basis / assumptions |
|---|---|---:|---|
| US1 | `atc/db/migrations/0019_comment_requests.sql` | 50–75 | New additive request/step tables; composite workspace foreign keys and unique comment identity. |
| US1 | `atc/atc/store/comment_requests.py` | 140–205 | New scoped insert/read/locked-transition/link helpers following authoring store transactions. |
| US2 | `atc/atc/flows/comment_intake.py` | 100–155 | New bounded lexical scanner and normalization; no job dispatch. |
| US2 | `atc/atc/flows/intake.py` | 15–30 | Early unified-consumption seam and multi-project refusal. |
| US2 | `atc/atc/flows/intake_pr.py` | 20–40 | Intercept before legacy human rearm, mentions and feedback. |
| US2 | `atc/atc/flows/comment_activation.py` | 5–15 | New internal disabled constant until US14; not an operator config API. |
| US3 | `atc/atc/flows/comment_guard.py` | 155–235 | New readback/policy projection using Reads, has_write_access, existing hold helpers. |
| US3 | `atc/atc/flows/comment_intake.py` | 15–35 | Attach safe normalized source identity and validation result. |
| US4 | `atc/atc/flows/comment_contract.py` | 65–100 | New strict enumerated template/result validator. |
| US4 | `atc/atc/flows/comment_interpret.py` | 90–135 | New bounded context builder, job builder and validated settle handler. |
| US4 | `atc/atc/flows/followups.py` | 5–10 | Register job builder. |
| US4 | `atc/atc/flows/outcomes.py` | 8–15 | Register effect-free interpretation settlement. |
| US4 | `atc/atc/protocol.py` | 3–6 | New feature minimum and increased maximum; minimum stays compatible. |
| US4 | `atc/atc/api/runner_v1.py` | 3–9 | Deny interpreter publication-token issuance. |
| US5 | `runner/autop_runner/executor/comment_contract.py` | 100–165 | New strict packet/result parser with exact fields, bounds and identity binding. |
| US5 | `runner/autop_runner/protocol.py` | 5–12 | Mirror ATC feature protocol maximum/minimum and new flow name. |
| US6 | `runner/autop_runner/executor/comment_interpret.py` | 150–245 | New small executor; reuse retro.analyst_env/run_analyst, runtime limits, cancellation and structured outcomes. |
| US6 | `runner/autop_runner/executor/registry.py` | 4–10 | Register executor factory. |
| US6 | `runner/autop_runner/__init__.py` | 1–2 | Normal patch release; pyproject.toml already derives its version from this attribute. |
| US7 | `atc/atc/flows/comment_issue.py` | 95–180 | New issue adapter; reuse issue_mention packet/publication, checking the normal issue-comment cap under the target lock before creation. |
| US7 | `atc/atc/flows/issue_mention.py` | 30–65 | Internal validated-source hook; keep legacy regex and behavior unchanged. |
| US8 | `atc/atc/flows/comment_pr.py` | 110–180 | New PR adapter with source binding and normal gated builder reuse. |
| US8 | `atc/atc/flows/pr_jobs.py` | 25–65 | Allow validated original source/instruction; no unguarded synthetic reviewer feedback. |
| US9 | `atc/atc/flows/comment_review.py` | 135–215 | New draft/ready review adapter and existing-work lookup. |
| US9 | `atc/atc/flows/intake_review.py` | 10–30 | Extract only non-forcing shared decision logic where needed. |
| US10 | `atc/atc/flows/comment_coordinator.py` | 150–230 | New fixed-template progression reducer and scoped serialized dispatch. |
| US10 | `atc/atc/flows/comment_commands.py` | 20–40 | Exact deterministic shortcuts for review, status, code and declared chains. |
| US11 | `atc/atc/flows/comment_observe.py` | 150–220 | New verified outcome projection from jobs, review posts and publication evidence. |
| US11 | `atc/atc/store/comment_requests.py` | 15–35 | Bounded indexed lookup/link helpers for stage evidence. |
| US11 | `atc/atc/flows/followups.py` | 20–40 | Shared target/purpose serialization and transactional request-origin attachment for unified jobs and their descendants. |
| US12 | `atc/atc/flows/comment_replies.py` | 110–175 | New bounded deterministic renderers and marker-backed reply intents. |
| US12 | `atc/atc/flows/comment_facts.py` | 55–95 | New allowlisted public-target fact projection for status/explanations. |
| US13 | `atc/atc/flows/comment_recovery.py` | 100–155 | New due-request recovery, source invalidation and durable advance handler. |
| US13 | `atc/atc/scheduler.py` | 6–15 | Invoke bounded recovery from the existing tick. |
| US13 | `atc/atc/actions.py` | 15–35 | Register durable advancement and guard request-owned actions. |
| US13 | `atc/atc/api/runner_v1.py` | 10–25 | Revalidate source authority before issuing request-owned publishing credentials. |
| US13 | `atc/atc/verdicts.py` | 10–25 | Guard request-owned review posts while retaining existing epoch checks. |
| US13 | `atc/atc/flows/outcomes.py` | 10–20 | Wake linked requests from terminal/cancel hooks; recovery remains sufficient. |
| US14 | `atc/atc/flows/comment_activation.py` | 1–2 | Enable the completed path only after all integrations exist. |
| US14 | `atc/atc/flows/comment_intake.py` | 15–35 | Connect normalization to guard, commands/interpreter and durable advance. |
| US14 | `atc/atc/flows/intake.py` | 5–15 | Final created-event consumption wiring. |
| US14 | `atc/atc/flows/intake_pr.py` | 5–15 | Final review/inline wiring before legacy effects. |

| Story | Combined upper bound | Excluded test work | Gate/runtime |
|---|---:|---|---|
| US1 | 280 | `atc/tests/test_comment_requests.py`, fixtures and supporting test helpers | ATC full gates; unknown |
| US2 | 240 | `atc/tests/test_comment_intake.py`, fixtures and supporting test helpers | ATC full gates; unknown |
| US3 | 270 | `atc/tests/test_comment_guard.py`, fixtures and supporting test helpers | ATC full gates; unknown |
| US4 | 275 | `atc/tests/test_comment_interpret.py`, fixtures and supporting test helpers | ATC full gates; unknown |
| US5 | 177 | `runner/tests/test_comment_contract.py`, fixtures and supporting test helpers | RUNNER full gates; unknown |
| US6 | 257 | `runner/tests/test_comment_interpret.py`, fixtures and supporting test helpers | RUNNER full gates; unknown |
| US7 | 245 | `atc/tests/test_comment_issue.py`, fixtures and supporting test helpers | ATC full gates; unknown |
| US8 | 245 | `atc/tests/test_comment_pr.py`, fixtures and supporting test helpers | ATC full gates; unknown |
| US9 | 245 | `atc/tests/test_comment_review.py`, fixtures and supporting test helpers | ATC full gates; unknown |
| US10 | 270 | `atc/tests/test_comment_coordinator.py`, fixtures and supporting test helpers | ATC full gates; unknown |
| US11 | 295 | `atc/tests/test_comment_observe.py`, fixtures and supporting test helpers | ATC full gates; unknown |
| US12 | 270 | `atc/tests/test_comment_replies.py`, fixtures and supporting test helpers | ATC full gates; unknown |
| US13 | 275 | `atc/tests/test_comment_recovery.py`, fixtures and supporting test helpers | ATC full gates; unknown |
| US14 | 67 | `atc/tests/test_unified_comments_seam.py`, fixtures and supporting test helpers | ATC full gates; unknown |

## Phase 1: Foundational — US1 (P1)

US1 owns the shared request ledger; **every later story is blocked by US1**. No unowned setup/polish tasks exist. All stories target the same integration branch and remain inactive externally until US14.

### Foundation delivery US1 — Persist unified comment requests and action progress

**Goal**: Add the request and step ledger described in contracts/comment-routing.md, with audit events in the same transaction, unique source identity, compare-and-set revisions and workspace-scoped access.

**Depends on**: none.
**Independent acceptance**: S1.1–S1.3 via `atc/tests/test_comment_requests.py`.

- [ ] T001 [US1] Implement the story-owned part of `atc/db/migrations/0019_comment_requests.sql`: New additive request/step tables; composite workspace foreign keys and unique comment identity. Follow the behavior above and contracts/comment-routing.md; preserve existing callers.
- [ ] T002 [US1] Implement the story-owned part of `atc/atc/store/comment_requests.py`: New scoped insert/read/locked-transition/link helpers following authoring store transactions. Follow the behavior above and contracts/comment-routing.md; preserve existing callers.
- [ ] T003 [US1] Add acceptance coverage in `atc/tests/test_comment_requests.py`: `test_request_identity_restart` (S1.1; FR-007); `test_request_workspace_links` (S1.2; FR-005); `test_request_transition_race` (S1.3; FR-007). Use fake GitHub/CLIs and disposable PostgreSQL where applicable; include negative and concurrency assertions without live services.
- [ ] T004 [US1] Self-review the full diff in `atc/db/migrations/0019_comment_requests.sql`, `atc/atc/store/comment_requests.py` and `atc/tests/test_comment_requests.py` for tenancy, fencing, concurrency and secrets; finish fixes, then run all ATC gates listed above and record observed runtime and evidence in the PR before publication. Verify native issue–PR association through the authorized plane/publication path; stop at the verified PR.

## Phase 2: US2 — Recognize the unified handle on existing comment surfaces

**Goal**: Normalize issue comments, PR conversation comments, submitted review bodies and created inline comments. Add a disabled integration seam before legacy routing/rearm. Persist one request and its initial advancement action transactionally. A matched unified invocation is consumed even when refused; ambiguity in project ownership never fans out.

**Depends on**: US1.
**Independent acceptance**: S2.1–S2.3 via `atc/tests/test_comment_intake.py`.

- [ ] T005 [US2] Implement the story-owned part of `atc/atc/flows/comment_intake.py`: New bounded lexical scanner and normalization; no job dispatch. Follow the behavior above and contracts/comment-routing.md; preserve existing callers.
- [ ] T006 [US2] Implement the story-owned part of `atc/atc/flows/intake.py`: Early unified-consumption seam and multi-project refusal. Follow the behavior above and contracts/comment-routing.md; preserve existing callers.
- [ ] T007 [US2] Implement the story-owned part of `atc/atc/flows/intake_pr.py`: Intercept before legacy human rearm, mentions and feedback. Follow the behavior above and contracts/comment-routing.md; preserve existing callers.
- [ ] T008 [US2] Implement the story-owned part of `atc/atc/flows/comment_activation.py`: New internal disabled constant until US14; not an operator config API. Follow the behavior above and contracts/comment-routing.md; preserve existing callers.
- [ ] T009 [US2] Add acceptance coverage in `atc/tests/test_comment_intake.py`: `test_unified_surfaces` (S2.1; FR-001); `test_unified_boundaries_aliases` (S2.2; FR-001); `test_unified_ambiguous_intake` (S2.3; FR-004). Use fake GitHub/CLIs and disposable PostgreSQL where applicable; include negative and concurrency assertions without live services.
- [ ] T010 [US2] Self-review the full diff in `atc/atc/flows/comment_intake.py`, `atc/atc/flows/intake.py`, `atc/atc/flows/intake_pr.py`, `atc/atc/flows/comment_activation.py` and `atc/tests/test_comment_intake.py` for tenancy, fencing, concurrency and secrets; finish fixes, then run all ATC gates listed above and record observed runtime and evidence in the PR before publication. Verify native issue–PR association through the authorized plane/publication path; stop at the verified PR.

## Phase 3: US3 — Validate each request against current authority and target

**Goal**: Implement live source/author/target validation and a reusable authorization result. Require current repository write access and eligible project/App coverage; enforce issue/PR and parent holds, closed/fork/default-head restrictions, existing attempt caps and unambiguous same-repository targets. Redact and restrict explanation facts to the public target's evidence; never expose private console configuration.

**Depends on**: US1, US2.
**Independent acceptance**: S3.1–S3.3 via `atc/tests/test_comment_guard.py`.

- [ ] T011 [US3] Implement the story-owned part of `atc/atc/flows/comment_guard.py`: New readback/policy projection using Reads, has_write_access, existing hold helpers. Follow the behavior above and contracts/comment-routing.md; preserve existing callers.
- [ ] T012 [US3] Implement the story-owned part of `atc/atc/flows/comment_intake.py`: Attach safe normalized source identity and validation result. Follow the behavior above and contracts/comment-routing.md; preserve existing callers.
- [ ] T013 [US3] Add acceptance coverage in `atc/tests/test_comment_guard.py`: `test_comment_current_authority` (S3.1; FR-005); `test_comment_policy_refusal` (S3.2; FR-005 FR-007); `test_comment_source_revision` (S3.3; FR-008). Use fake GitHub/CLIs and disposable PostgreSQL where applicable; include negative and concurrency assertions without live services.
- [ ] T014 [US3] Self-review the full diff in `atc/atc/flows/comment_guard.py`, `atc/atc/flows/comment_intake.py` and `atc/tests/test_comment_guard.py` for tenancy, fencing, concurrency and secrets; finish fixes, then run all ATC gates listed above and record observed runtime and evidence in the PR before publication. Verify native issue–PR association through the authorized plane/publication path; stop at the verified PR.

## Phase 4: US4 — Build and validate runner interpretation jobs on ATC

**Goal**: Add comment_interpret jobs using the existing isolated retro analyst model route and the declared contract. Freeze bounded, redacted source context and allowlisted public facts; use the existing job/lease system. Validate the returned template and source digest again on ATC, store no raw model result, and record effect-free failure on malformed output. Add the feature protocol minimum and refuse tokens for this tool-free kind.

**Depends on**: US1, US3.
**Independent acceptance**: S4.1–S4.3 via `atc/tests/test_comment_interpret.py`.

- [ ] T015 [US4] Implement the story-owned part of `atc/atc/flows/comment_contract.py`: New strict enumerated template/result validator. Follow the behavior above and contracts/comment-routing.md; preserve existing callers.
- [ ] T016 [US4] Implement the story-owned part of `atc/atc/flows/comment_interpret.py`: New bounded context builder, job builder and validated settle handler. Follow the behavior above and contracts/comment-routing.md; preserve existing callers.
- [ ] T017 [US4] Implement the story-owned part of `atc/atc/flows/followups.py`: Register job builder. Follow the behavior above and contracts/comment-routing.md; preserve existing callers.
- [ ] T018 [US4] Implement the story-owned part of `atc/atc/flows/outcomes.py`: Register effect-free interpretation settlement. Follow the behavior above and contracts/comment-routing.md; preserve existing callers.
- [ ] T019 [US4] Implement the story-owned part of `atc/atc/protocol.py`: New feature minimum and increased maximum; minimum stays compatible. Follow the behavior above and contracts/comment-routing.md; preserve existing callers.
- [ ] T020 [US4] Implement the story-owned part of `atc/atc/api/runner_v1.py`: Deny interpreter publication-token issuance. Follow the behavior above and contracts/comment-routing.md; preserve existing callers.
- [ ] T021 [US4] Add acceptance coverage in `atc/tests/test_comment_interpret.py`: `test_comment_interpret_packet` (S4.1; FR-002 FR-009); `test_comment_interpret_reject` (S4.2; FR-004 FR-008); `test_comment_interpret_unavailable` (S4.3; FR-010 FR-013). Use fake GitHub/CLIs and disposable PostgreSQL where applicable; include negative and concurrency assertions without live services.
- [ ] T022 [US4] Self-review the full diff in `atc/atc/flows/comment_contract.py`, `atc/atc/flows/comment_interpret.py`, `atc/atc/flows/followups.py`, `atc/atc/flows/outcomes.py`, `atc/atc/protocol.py`, `atc/atc/api/runner_v1.py` and `atc/tests/test_comment_interpret.py` for tenancy, fencing, concurrency and secrets; finish fixes, then run all ATC gates listed above and record observed runtime and evidence in the PR before publication. Verify native issue–PR association through the authorized plane/publication path; stop at the verified PR.

## Phase 5: US5 — Validate the unified interpretation contract on runners

**Goal**: Implement the declared strict request/result parser and protocol constants, including template/target restrictions, whole-input bounds and unknown-field refusal. This is the runner half of the same epic's protocol change; do not introduce another wire format.

**Depends on**: US1, US4.
**Independent acceptance**: S5.1–S5.3 via `runner/tests/test_comment_contract.py`.

- [ ] T023 [US5] Implement the story-owned part of `runner/autop_runner/executor/comment_contract.py`: New strict packet/result parser with exact fields, bounds and identity binding. Follow the behavior above and contracts/comment-routing.md; preserve existing callers.
- [ ] T024 [US5] Implement the story-owned part of `runner/autop_runner/protocol.py`: Mirror ATC feature protocol maximum/minimum and new flow name. Follow the behavior above and contracts/comment-routing.md; preserve existing callers.
- [ ] T025 [US5] Add acceptance coverage in `runner/tests/test_comment_contract.py`: `test_comment_contract_valid` (S5.1; FR-004 FR-013); `test_comment_contract_invalid` (S5.2; FR-004); `test_comment_contract_compatibility` (S5.3; FR-013). Use fake GitHub/CLIs and disposable PostgreSQL where applicable; include negative and concurrency assertions without live services.
- [ ] T026 [US5] Self-review the full diff in `runner/autop_runner/executor/comment_contract.py`, `runner/autop_runner/protocol.py` and `runner/tests/test_comment_contract.py` for tenancy, fencing, concurrency and secrets; finish fixes, then run all RUNNER gates listed above and record observed runtime and evidence in the PR before publication. Verify native issue–PR association through the authorized plane/publication path; stop at the verified PR.

## Phase 6: US6 — Interpret conversational comments without mutation tools

**Goal**: Run one interpretation session in an empty temporary directory with the existing tool-free analyst runtime (Claude/Codex), no broker or GitHub access, no clone/worktree, and a prompt forbidding tools. Permit at most one format-reminder retry. Feed the strict parser and return only validated data; preserve provider fault/cancellation handling and never emit transcripts.

**Depends on**: US1, US5.
**Independent acceptance**: S6.1–S6.3 via `runner/tests/test_comment_interpret.py`.

- [ ] T027 [US6] Implement the story-owned part of `runner/autop_runner/executor/comment_interpret.py`: New small executor; reuse retro.analyst_env/run_analyst, runtime limits, cancellation and structured outcomes. Follow the behavior above and contracts/comment-routing.md; preserve existing callers.
- [ ] T028 [US6] Implement the story-owned part of `runner/autop_runner/executor/registry.py`: Register executor factory. Follow the behavior above and contracts/comment-routing.md; preserve existing callers.
- [ ] T029 [US6] Implement the story-owned part of `runner/autop_runner/__init__.py`: Normal patch release; pyproject.toml already derives its version from this attribute. Follow the behavior above and contracts/comment-routing.md; preserve existing callers.
- [ ] T030 [US6] Add acceptance coverage in `runner/tests/test_comment_interpret.py`: `test_comment_interpreter_templates` (S6.1; FR-002 FR-006); `test_comment_interpreter_untrusted` (S6.2; FR-004 FR-009); `test_comment_interpreter_failure` (S6.3; FR-009 FR-010). Use fake GitHub/CLIs and disposable PostgreSQL where applicable; include negative and concurrency assertions without live services.
- [ ] T031 [US6] Self-review the full diff in `runner/autop_runner/executor/comment_interpret.py`, `runner/autop_runner/executor/registry.py`, `runner/autop_runner/__init__.py` and `runner/tests/test_comment_interpret.py` for tenancy, fencing, concurrency and secrets; finish fixes, then run all RUNNER gates listed above and record observed runtime and evidence in the PR before publication. Verify native issue–PR association through the authorized plane/publication path; stop at the verified PR.

## Phase 7: US7 — Route unified coding requests on issues

**Goal**: Adapt a validated code stage on a plain open issue to issue_mention without rewriting the GitHub comment. Preserve the original instruction/context, branch/publication rules and reply-only epic behavior. Reject issue code+review on a reply-only epic because no PR can satisfy it. Link the job transactionally and retain existing native issue/PR readiness checks.

**Depends on**: US1, US3, US4.
**Independent acceptance**: S7.1–S7.3 via `atc/tests/test_comment_issue.py`.

- [ ] T032 [US7] Implement the story-owned part of `atc/atc/flows/comment_issue.py`: New issue adapter; reuse issue_mention packet/publication, checking the normal issue-comment cap under the target lock before creation. Follow the behavior above and contracts/comment-routing.md; preserve existing callers.
- [ ] T033 [US7] Implement the story-owned part of `atc/atc/flows/issue_mention.py`: Internal validated-source hook; keep legacy regex and behavior unchanged. Follow the behavior above and contracts/comment-routing.md; preserve existing callers.
- [ ] T034 [US7] Add acceptance coverage in `atc/tests/test_comment_issue.py`: `test_unified_issue_code` (S7.1; FR-003 FR-006 FR-012); `test_unified_issue_constraints` (S7.2; FR-007); `test_unified_issue_dedup` (S7.3; FR-007). Use fake GitHub/CLIs and disposable PostgreSQL where applicable; include negative and concurrency assertions without live services.
- [ ] T035 [US7] Self-review the full diff in `atc/atc/flows/comment_issue.py`, `atc/atc/flows/issue_mention.py` and `atc/tests/test_comment_issue.py` for tenancy, fencing, concurrency and secrets; finish fixes, then run all ATC gates listed above and record observed runtime and evidence in the PR before publication. Verify native issue–PR association through the authorized plane/publication path; stop at the verified PR.

## Phase 8: US8 — Route unified coding requests on pull requests

**Goal**: Route a code stage to the existing address_review builder for conversation, inline and review-body sources; retain anchors, findings policy, pinned specification, publication verification and NO_CHANGE handling. Conditional repairs use the verified reviewer findings as evidence and the originating request as authorization. Keep legacy source behavior and keys intact.

**Depends on**: US1, US3, US4.
**Independent acceptance**: S8.1–S8.3 via `atc/tests/test_comment_pr.py`.

- [ ] T036 [US8] Implement the story-owned part of `atc/atc/flows/comment_pr.py`: New PR adapter with source binding and normal gated builder reuse. Follow the behavior above and contracts/comment-routing.md; preserve existing callers.
- [ ] T037 [US8] Implement the story-owned part of `atc/atc/flows/pr_jobs.py`: Allow validated original source/instruction; no unguarded synthetic reviewer feedback. Follow the behavior above and contracts/comment-routing.md; preserve existing callers.
- [ ] T038 [US8] Add acceptance coverage in `atc/tests/test_comment_pr.py`: `test_unified_pr_code_surfaces` (S8.1; FR-003 FR-006); `test_unified_pr_code_refusals` (S8.2; FR-007); `test_unified_pr_no_change` (S8.3; FR-010 FR-011). Use fake GitHub/CLIs and disposable PostgreSQL where applicable; include negative and concurrency assertions without live services.
- [ ] T039 [US8] Self-review the full diff in `atc/atc/flows/comment_pr.py`, `atc/atc/flows/pr_jobs.py` and `atc/tests/test_comment_pr.py` for tenancy, fencing, concurrency and secrets; finish fixes, then run all ATC gates listed above and record observed runtime and evidence in the PR before publication. Verify native issue–PR association through the authorized plane/publication path; stop at the verified PR.

## Phase 9: US9 — Route review requests without legacy force semantics

**Goal**: Select pre_review for eligible drafts and pr_review for eligible ready PRs using existing gates. Reuse verified current-head results or matching in-flight work. Refuse unchanged terminal/capped/held targets without calling forced_review, clearing counters, removing labels or promoting readiness. A review requested on an issue needs exactly one verifiable linked PR; otherwise clarify.

**Depends on**: US1, US3, US4.
**Independent acceptance**: S9.1–S9.3 via `atc/tests/test_comment_review.py`.

- [ ] T040 [US9] Implement the story-owned part of `atc/atc/flows/comment_review.py`: New draft/ready review adapter and existing-work lookup. Follow the behavior above and contracts/comment-routing.md; preserve existing callers.
- [ ] T041 [US9] Implement the story-owned part of `atc/atc/flows/intake_review.py`: Extract only non-forcing shared decision logic where needed. Follow the behavior above and contracts/comment-routing.md; preserve existing callers.
- [ ] T042 [US9] Add acceptance coverage in `atc/tests/test_comment_review.py`: `test_unified_review_draft_ready` (S9.1; FR-002 FR-003 FR-012); `test_unified_review_no_force` (S9.2; FR-007); `test_unified_review_target_ambiguity` (S9.3; FR-004). Use fake GitHub/CLIs and disposable PostgreSQL where applicable; include negative and concurrency assertions without live services.
- [ ] T043 [US9] Self-review the full diff in `atc/atc/flows/comment_review.py`, `atc/atc/flows/intake_review.py` and `atc/tests/test_comment_review.py` for tenancy, fencing, concurrency and secrets; finish fixes, then run all ATC gates listed above and record observed runtime and evidence in the PR before publication. Verify native issue–PR association through the authorized plane/publication path; stop at the verified PR.

## Phase 10: US10 — Coordinate bounded role sequences from one request

**Goal**: Expand only the declared templates into at most three stages. Resolve code->review output from verified publication, and review->conditional repair->review from authoritative posted findings. Commit stage advance and dispatch intent atomically; use role adapters and existing scoped target locking. A clear plan proceeds without confirmation; no speculative parallel role jobs or arbitrary DAGs.

**Depends on**: US1, US3, US4, US7, US8, US9.
**Independent acceptance**: S10.1–S10.3 via `atc/tests/test_comment_coordinator.py`.

- [ ] T044 [US10] Implement the story-owned part of `atc/atc/flows/comment_coordinator.py`: New fixed-template progression reducer and scoped serialized dispatch. Follow the behavior above and contracts/comment-routing.md; preserve existing callers.
- [ ] T045 [US10] Implement the story-owned part of `atc/atc/flows/comment_commands.py`: Exact deterministic shortcuts for review, status, code and declared chains. Follow the behavior above and contracts/comment-routing.md; preserve existing callers.
- [ ] T046 [US10] Add acceptance coverage in `atc/tests/test_comment_coordinator.py`: `test_unified_code_then_review` (S10.1; FR-006 FR-011 FR-012); `test_unified_review_repair_review` (S10.2; FR-011); `test_unified_sequence_blocked` (S10.3; FR-004 FR-011). Use fake GitHub/CLIs and disposable PostgreSQL where applicable; include negative and concurrency assertions without live services.
- [ ] T047 [US10] Self-review the full diff in `atc/atc/flows/comment_coordinator.py`, `atc/atc/flows/comment_commands.py` and `atc/tests/test_comment_coordinator.py` for tenancy, fencing, concurrency and secrets; finish fixes, then run all ATC gates listed above and record observed runtime and evidence in the PR before publication. Verify native issue–PR association through the authorized plane/publication path; stop at the verified PR.

## Phase 11: US11 — Associate existing lifecycle work with coordinated requests

**Goal**: Observe existing pre-review, final review, repairs and arbitration by exact workspace/project/repository/target/head and purpose. Associate matching work without altering its authority. Serialize with creation paths, and treat only verified publication/posted complete review as success. A different instruction's mutating job is busy, not equivalent; observe lifecycle progression through existing limits without creating a competing review loop. The shared create path links request-owned jobs/descendants before commit; legacy independently authorized jobs remain unowned. Coordinate the target lock with every existing competing creation path.

**Depends on**: US1, US7, US8, US9, US10.
**Independent acceptance**: S11.1–S11.3 via `atc/tests/test_comment_observe.py`.

- [ ] T048 [US11] Implement the story-owned part of `atc/atc/flows/comment_observe.py`: New verified outcome projection from jobs, review posts and publication evidence. Follow the behavior above and contracts/comment-routing.md; preserve existing callers.
- [ ] T049 [US11] Implement the story-owned part of `atc/atc/store/comment_requests.py`: Bounded indexed lookup/link helpers for stage evidence. Follow the behavior above and contracts/comment-routing.md; preserve existing callers.
- [ ] T050 [US11] Implement the story-owned part of `atc/atc/flows/followups.py`: Shared target/purpose serialization and transactional request-origin attachment for unified jobs and their descendants. Follow the behavior above and contracts/comment-routing.md; preserve existing callers.
- [ ] T051 [US11] Add acceptance coverage in `atc/tests/test_comment_observe.py`: `test_unified_lifecycle_reuse` (S11.1; FR-007 FR-011); `test_unified_verified_outcome` (S11.2; FR-010 FR-011); `test_unified_lifecycle_conflict` (S11.3; FR-005 FR-011). Use fake GitHub/CLIs and disposable PostgreSQL where applicable; include negative and concurrency assertions without live services.
- [ ] T052 [US11] Self-review the full diff in `atc/atc/flows/comment_observe.py`, `atc/atc/store/comment_requests.py`, `atc/atc/flows/followups.py` and `atc/tests/test_comment_observe.py` for tenancy, fencing, concurrency and secrets; finish fixes, then run all ATC gates listed above and record observed runtime and evidence in the PR before publication. Verify native issue–PR association through the authorized plane/publication path; stop at the verified PR.

## Phase 12: US12 — Explain routing, clarification and outcomes in the thread

**Goal**: Render selected roles, waiting status, focused clarification, refusal and per-stage terminal results through existing comment_once actions. Reply on the containing issue/PR with a source permalink. Explain only allowlisted public-target facts with observation references and unknowns; never post raw model answers or private console state. A clarification tells the author to send a fresh @autop comment with the resolved request.

**Depends on**: US1, US3, US4, US10, US11.
**Independent acceptance**: S12.1–S12.3 via `atc/tests/test_comment_replies.py`.

- [ ] T053 [US12] Implement the story-owned part of `atc/atc/flows/comment_replies.py`: New bounded deterministic renderers and marker-backed reply intents. Follow the behavior above and contracts/comment-routing.md; preserve existing callers.
- [ ] T054 [US12] Implement the story-owned part of `atc/atc/flows/comment_facts.py`: New allowlisted public-target fact projection for status/explanations. Follow the behavior above and contracts/comment-routing.md; preserve existing callers.
- [ ] T055 [US12] Add acceptance coverage in `atc/tests/test_comment_replies.py`: `test_unified_explanation_facts` (S12.1; FR-003 FR-010); `test_unified_clarification_reply` (S12.2; FR-004 FR-010); `test_unified_reply_reconcile` (S12.3; FR-007 FR-010). Use fake GitHub/CLIs and disposable PostgreSQL where applicable; include negative and concurrency assertions without live services.
- [ ] T056 [US12] Self-review the full diff in `atc/atc/flows/comment_replies.py`, `atc/atc/flows/comment_facts.py` and `atc/tests/test_comment_replies.py` for tenancy, fencing, concurrency and secrets; finish fixes, then run all ATC gates listed above and record observed runtime and evidence in the PR before publication. Verify native issue–PR association through the authorized plane/publication path; stop at the verified PR.

## Phase 13: US13 — Recover requests safely and recheck publication boundaries

**Goal**: Recover due requests via the existing scheduler and plane action outbox, with revision-scoped dedup and request locking. Revalidate current source, actor and policy before request-owned dispatch, token issuance and plane publication; keep existing fencing and ambiguous-write reconciliation. Supersede unfinished intent on comment changes, distinguish deletion/403 from transient reads, and stop dependent progression after refusal. Never cancel reused jobs authorized independently.

**Depends on**: US1, US3, US4, US10, US11, US12.
**Independent acceptance**: S13.1–S13.3 via `atc/tests/test_comment_recovery.py`.

- [ ] T057 [US13] Implement the story-owned part of `atc/atc/flows/comment_recovery.py`: New due-request recovery, source invalidation and durable advance handler. Follow the behavior above and contracts/comment-routing.md; preserve existing callers.
- [ ] T058 [US13] Implement the story-owned part of `atc/atc/scheduler.py`: Invoke bounded recovery from the existing tick. Follow the behavior above and contracts/comment-routing.md; preserve existing callers.
- [ ] T059 [US13] Implement the story-owned part of `atc/atc/actions.py`: Register durable advancement and guard request-owned actions. Follow the behavior above and contracts/comment-routing.md; preserve existing callers.
- [ ] T060 [US13] Implement the story-owned part of `atc/atc/api/runner_v1.py`: Revalidate source authority before issuing request-owned publishing credentials. Follow the behavior above and contracts/comment-routing.md; preserve existing callers.
- [ ] T061 [US13] Implement the story-owned part of `atc/atc/verdicts.py`: Guard request-owned review posts while retaining existing epoch checks. Follow the behavior above and contracts/comment-routing.md; preserve existing callers.
- [ ] T062 [US13] Implement the story-owned part of `atc/atc/flows/outcomes.py`: Wake linked requests from terminal/cancel hooks; recovery remains sufficient. Follow the behavior above and contracts/comment-routing.md; preserve existing callers.
- [ ] T063 [US13] Add acceptance coverage in `atc/tests/test_comment_recovery.py`: `test_unified_restart_recovery` (S13.1; FR-007 FR-008); `test_unified_boundary_revalidation` (S13.2; FR-005 FR-008 FR-009); `test_unified_recovery_unknown` (S13.3; FR-007 FR-010). Use fake GitHub/CLIs and disposable PostgreSQL where applicable; include negative and concurrency assertions without live services.
- [ ] T064 [US13] Self-review the full diff in `atc/atc/flows/comment_recovery.py`, `atc/atc/scheduler.py`, `atc/atc/actions.py`, `atc/atc/api/runner_v1.py`, `atc/atc/verdicts.py`, `atc/atc/flows/outcomes.py` and `atc/tests/test_comment_recovery.py` for tenancy, fencing, concurrency and secrets; finish fixes, then run all ATC gates listed above and record observed runtime and evidence in the PR before publication. Verify native issue–PR association through the authorized plane/publication path; stop at the verified PR.

## Phase 14: US14 — Enable unified routing with end-to-end compatibility coverage

**Goal**: Enable the completed unified path, document user examples and compatible ATC->runner rollout, and verify all surfaces, legacy aliases, role chains and mixed protocol versions with the existing fake GitHub/disposable database approach. No console UI, new App, manual production action or administrative commands are introduced.

**Depends on**: US1, US2, US3, US4, US5, US6, US7, US8, US9, US10, US11, US12, US13.
**Independent acceptance**: S14.1–S14.3 via `atc/tests/test_unified_comments_seam.py`.

- [ ] T065 [US14] Implement the story-owned part of `atc/atc/flows/comment_activation.py`: Enable the completed path only after all integrations exist. Follow the behavior above and contracts/comment-routing.md; preserve existing callers.
- [ ] T066 [US14] Implement the story-owned part of `atc/atc/flows/comment_intake.py`: Connect normalization to guard, commands/interpreter and durable advance. Follow the behavior above and contracts/comment-routing.md; preserve existing callers.
- [ ] T067 [US14] Implement the story-owned part of `atc/atc/flows/intake.py`: Final created-event consumption wiring. Follow the behavior above and contracts/comment-routing.md; preserve existing callers.
- [ ] T068 [US14] Implement the story-owned part of `atc/atc/flows/intake_pr.py`: Final review/inline wiring before legacy effects. Follow the behavior above and contracts/comment-routing.md; preserve existing callers.
- [ ] T069 [US14] Add acceptance coverage in `atc/tests/test_unified_comments_seam.py`: `test_unified_comments_end_to_end` (S14.1; FR-001 FR-002 FR-003 FR-006 FR-011 FR-012); `test_unified_comments_rollout` (S14.2; FR-001 FR-013); `test_unified_comments_adversarial` (S14.3; FR-004 FR-005 FR-007 FR-008 FR-009 FR-010). Use fake GitHub/CLIs and disposable PostgreSQL where applicable; include negative and concurrency assertions without live services.
- [ ] T070 [US14] Document request examples, limits, aliases, waiting/clarification and compatible deployment in `atc/docs/unified-comments.md`; retain the plan's CI deployment consequence and rollback limits.
- [ ] T071 [US14] Self-review the full diff in `atc/atc/flows/comment_activation.py`, `atc/atc/flows/comment_intake.py`, `atc/atc/flows/intake.py`, `atc/atc/flows/intake_pr.py` and `atc/tests/test_unified_comments_seam.py` for tenancy, fencing, concurrency and secrets; finish fixes, then run all ATC gates listed above and record observed runtime and evidence in the PR before publication. Verify native issue–PR association through the authorized plane/publication path; stop at the verified PR.

## Dependencies and delivery

Epic repository: autop-dev/atc. Integration repositories: autop-dev/atc, autop-dev/runner.
Integration branch in both: `epic/074-unified-autop-comments`. One repo-local PR per story; every child targets that branch. No story needs a sibling-repository token. ATC and runner protocol changes are delivered as one coordinated epic change set.

- US1 (atc): foundation; 4 tasks; upper bound 280.
- US2 (atc): blocked by US1; 6 tasks; upper bound 240.
- US3 (atc): blocked by US1, US2; 4 tasks; upper bound 270.
- US4 (atc): blocked by US1, US3; 8 tasks; upper bound 275.
- US5 (runner): blocked by US1, US4; 4 tasks; upper bound 177.
- US6 (runner): blocked by US1, US5; 5 tasks; upper bound 257.
- US7 (atc): blocked by US1, US3, US4; 4 tasks; upper bound 245.
- US8 (atc): blocked by US1, US3, US4; 4 tasks; upper bound 245.
- US9 (atc): blocked by US1, US3, US4; 4 tasks; upper bound 245.
- US10 (atc): blocked by US1, US3, US4, US7, US8, US9; 4 tasks; upper bound 270.
- US11 (atc): blocked by US1, US7, US8, US9, US10; 5 tasks; upper bound 295.
- US12 (atc): blocked by US1, US3, US4, US10, US11; 4 tasks; upper bound 270.
- US13 (atc): blocked by US1, US3, US4, US10, US11, US12; 8 tasks; upper bound 275.
- US14 (atc): blocked by US1, US2, US3, US4, US5, US6, US7, US8, US9, US10, US11, US12, US13; 7 tasks; upper bound 67.

US5/US6 may proceed on runner after declared dependencies while ATC adapters US7/US8/US9 are developed on separate task branches. Merge dependencies before dependent branches are based on the integration head. Within each story test-file drafting can proceed independently of a new module against the fixed contract; no suites run until implementation and review finish. This is scheduling guidance, not permission to spawn agents.

Intermediate builders/reducers accept fixture-supplied validated facts/outcomes so they are testable before US11/US12 integration. Do not import unfinished later modules from active code. US14 connects the complete pipeline and owns final documentation; no unassigned polish phase.

Release order: **atc → runner**. Existing main CI can deploy ATC and publish the runner patch; state that consequence in release PRs. Old jobs retain their existing negotiated minimum; interpretation is offered only at the new feature version. No unrelated prerequisite release or integration refresh is currently required. If one becomes necessary, author an explicit ancestry-preserving refresh prerequisite rather than instructing a child to push shared branches.

## Scenario and requirement coverage

- S1.1–S1.3 → T003 [US1], `atc/tests/test_comment_requests.py`; named tests are listed in that task.
- S2.1–S2.3 → T009 [US2], `atc/tests/test_comment_intake.py`; named tests are listed in that task.
- S3.1–S3.3 → T013 [US3], `atc/tests/test_comment_guard.py`; named tests are listed in that task.
- S4.1–S4.3 → T021 [US4], `atc/tests/test_comment_interpret.py`; named tests are listed in that task.
- S5.1–S5.3 → T025 [US5], `runner/tests/test_comment_contract.py`; named tests are listed in that task.
- S6.1–S6.3 → T030 [US6], `runner/tests/test_comment_interpret.py`; named tests are listed in that task.
- S7.1–S7.3 → T034 [US7], `atc/tests/test_comment_issue.py`; named tests are listed in that task.
- S8.1–S8.3 → T038 [US8], `atc/tests/test_comment_pr.py`; named tests are listed in that task.
- S9.1–S9.3 → T042 [US9], `atc/tests/test_comment_review.py`; named tests are listed in that task.
- S10.1–S10.3 → T046 [US10], `atc/tests/test_comment_coordinator.py`; named tests are listed in that task.
- S11.1–S11.3 → T051 [US11], `atc/tests/test_comment_observe.py`; named tests are listed in that task.
- S12.1–S12.3 → T055 [US12], `atc/tests/test_comment_replies.py`; named tests are listed in that task.
- S13.1–S13.3 → T063 [US13], `atc/tests/test_comment_recovery.py`; named tests are listed in that task.
- S14.1–S14.3 → T069 [US14], `atc/tests/test_unified_comments_seam.py`; named tests are listed in that task.

All FR-001–FR-013 appear in named scenarios; SC-001–SC-005 are checked by the US14 seam matrix and owning story tests. Tasks bind only to the three core documents, constitution, and the hashed contract in inputs.json. Supporting research/data-model/quickstart documents are authoring notes, not hidden implementation prerequisites.
