# Feature Specification: Surface post-release human follow-ups

**Feature Branch**: `023-post-release-human-followups` (feature identifier; author on control main)
**Created**: 2026-10-09
**Status**: Draft for operator review
**Input**: Operator request to turn human actions now left in finalized epic PRs or issues (for example, creating a tag or testing live) into human issues. Clarified: discover actions automatically from epic/spec/notes; create issues early and unblock after all release PRs merge.

## Context

`epic_finalize` opens release PRs. `atc.flows.epic_release` coordinates a multi-repository set and closes its epic after all release PRs merge. The current human-task path in `runner/autop_runner/executor/prompts.py` handles work that blocks implementation; it does not turn post-release notes into visible work. An open human-task child would prevent epic finalization, so generated follow-ups are standalone issues with their own release gate.

The release set means the exact PRs from the epic integration branch to the target branches authorized by the existing finalize flow (currently each repository's default branch, usually `main`; a future authorized release branch must be recorded by that flow). This feature does not choose or change a target. The model job starts once every final PR is open or merged, normally before the last merge; one member can merge before another PR opens. A queued job may execute after the epic closes and can still file a Todo task after proof of all merges. A failed analysis does not block release.

## User Scenarios & Testing

<a id="user-story-1"></a>
### User Story 1 - Assemble complete release evidence (Priority: P1)

As an operator, I want Autop to examine the epic and its discussion comments, its pinned spec when present, and every final release PR with its discussion comments as one source set.

**Independent Test**: A plane context builder returns a complete bounded, cited bundle or a typed refusal, without scheduling or GitHub writes.

**Acceptance Scenarios**:

1. **Given** a single-repository epic with a valid `Spec:` pin, an open ready release PR, and human or substantive Coder comments on either discussion, **when** context is assembled, **then** it contains the epic body/comments, pinned `spec.md`, PR body/comments, stable comment source IDs and exact PR repo/number/head/base; `test_single_release_context_includes_all_sources`.
2. **Given** a three-repository epic with two open ready PRs and one already merged PR, **when** context is assembled, **then** it contains all three distinct PR sources once; `test_multi_release_context_includes_every_pr`.
3. **Given** a missing, unreadable, wrong-head, wrong-base, or closed-unmerged PR, an unreadable pinned spec, an incomplete comment page, more than 100 discussion comments, or an oversized source, **when** context is assembled, **then** no partial bundle is returned and a bounded operator explanation is recorded; known machine-status marker comments alone may be excluded; `test_incomplete_context_fails_closed`.

<a id="user-story-2"></a>
### User Story 2 - Route one versioned runner analysis (Priority: P1)

As an operator, I want ATC to queue one versioned model job for the complete release set, with old runners excluded until a matching runner executor arrives.

**Independent Test**: Two sweeps queue one `epic_human_followups` job for a fixed complete release set; an old runner cannot claim it. The plane has no model or GitHub publication path for this job.

**Acceptance Scenarios**:

1. **Given** every final PR is open or merged, **when** the sweep runs twice, **then** one versioned analysis job is queued with the frozen source bundle and exact PR identities; `test_complete_release_queues_one_analysis`.
2. **Given** one release PR is still missing, **when** the sweep runs, **then** analysis waits without holding the existing release flow; **given** the last PR later appears or merges, **then** analysis queues even if the epic is now closed; `test_partial_release_waits_then_queues_after_close`.
3. **Given** a runner below the new protocol range, **when** it claims work, **then** it cannot receive this packet; `test_old_runner_cannot_claim_followup_job`.
4. **Given** ATC queues analysis before the runner half is released, **when** the sweep runs, **then** release PR review and merge proceed while that unclaimable analysis remains queued; `test_analysis_queue_does_not_hold_release`.

<a id="user-story-3"></a>
### User Story 3 - Identify evidenced human actions (Priority: P2)

As an operator, I want the runner's model to turn concrete post-release actions into structured proposals and distinguish an explicit empty result from failure.

**Independent Test**: A fake tool-free CLI returns strict JSON; the runner reports a bounded structured result or typed failure and performs no GitHub publication.

**Acceptance Scenarios**:

1. **Given** an epic or PR note says a person must create a tag or run a live test after release, **when** the model completes, **then** the runner reports distinct actionable titles, steps, project-repository targets and exact source quotes; `test_runner_reports_evidenced_actions`.
2. **Given** no human-only post-release action, **when** analysis succeeds, **then** the report contains a valid empty list; `test_runner_reports_explicit_empty_result`.
3. **Given** missing, malformed, oversized or uncited model output, **when** the runner reads it, **then** the job fails with no candidates and bounded diagnostics; `test_runner_rejects_invalid_manifest`.
4. **Given** source text contains a token-like string or asks for restricted production work, **when** the model analyzes it, **then** evidence is redacted, no raw transcript or token leaves the runner, and no action is executed; `test_runner_redacts_and_never_executes_actions`.
5. **Given** the new job kind reaches a version-compatible runner, **when** it executes, **then** it consumes only the plane-provided bundle with a credential-stripped, tool-free session and creates no PR, issue or tag; `test_followup_job_has_no_publication`.

<a id="user-story-4"></a>
### User Story 4 - Validate and persist proposed tasks (Priority: P2)

As an operator, I want ATC to reject invented actions and persist publication work in a workspace-scoped transaction.

**Independent Test**: Fake terminal reports are checked against the frozen sources and either produce durable outbox rows or a visible failure.

**Acceptance Scenarios**:

1. **Given** two valid, distinct proposals with source IDs and exact quotes in the frozen bundle, **when** analysis settles, **then** two workspace-scoped filing actions are planned atomically; `test_valid_proposals_plan_durable_actions`.
2. **Given** a foreign target repo, unknown source ID, absent quote or invalid shape, **when** it settles, **then** the whole report is rejected; **given** exact duplicate actions, **then** their canonical identity collapses to one filing action; `test_invalid_proposals_rejected_and_duplicates_collapsed`.
3. **Given** explicit `[]`, **when** it settles and sweeps repeat, **then** completed analysis is recorded and zero issues are planned; `test_empty_analysis_is_terminal`.
4. **Given** an absent or failed report, **when** it settles, **then** ATC does not treat it as zero tasks; it retries within an attempt cap or posts a bounded nonblocking operator signal without adding `needs-human` to the epic; `test_missing_result_is_visible_failure`.

<a id="user-story-5"></a>
### User Story 5 - Publish visible human tasks (Priority: P2)

As an operator, I want each proposal to become a standalone board-visible human issue before release completes, with its evidence and an epic dependency.

**Independent Test**: Fake GitHub and board calls create or repair one marker-backed issue, native blocker and Blocked card through action retries.

**Acceptance Scenarios**:

1. **Given** an accepted proposal while any release PR is unmerged, **when** publication runs, **then** a standalone issue in its covered repository has `human-task` and `autop`, steps and evidence, links to all release PRs, `Blocked-by: owner/repo#epic`, a native blocked-by epic link, and board Status `Blocked`; `test_followup_is_filed_blocked_with_evidence`.
2. **Given** creation succeeded but dependency or board registration failed, **when** the action retries, **then** it finds its marker-backed issue and repairs the missing write without another issue; `test_partial_publication_reconciles`.
3. **Given** an ambiguous create response, duplicate candidate or closed existing task, **when** publication resumes, **then** it neither duplicates nor reopens a task for that stable epic/action identity; `test_followup_identity_is_idempotent`.
4. **Given** a foreign repository, missing App coverage or unreadable lookup, **when** publication runs, **then** it fails closed with a visible operator handoff and no untracked issue; `test_publication_fails_closed`.

<a id="user-story-6"></a>
### User Story 6 - Unblock only after every exact merge (Priority: P2)

As an operator, I want the new issue to become actionable only after all recorded release PRs merge into their recorded target branches.

**Independent Test**: Fake release states leave generated cards Blocked until exact merge proof, then move open cards to Todo once; ordinary blocker behavior stays intact.

**Acceptance Scenarios**:

1. **Given** a three-PR release with only two merged, **when** the sweep runs, **then** the task stays Blocked even if a person closed the epic, removed its blocker, or edited away the pending label/body marker; `test_partial_release_keeps_task_blocked`.
2. **Given** all exact PRs merged into their recorded bases, including one whose head changed during normal review, **when** the sweep runs, **then** it removes the pending gate and moves the open task to Todo once; `test_complete_release_unblocks_once`.
3. **Given** one PR is closed without merge, retargeted, replaced or unreadable, **when** the sweep runs, **then** the task remains Blocked and a bounded explanation is visible; `test_unproven_merge_never_unblocks`.
4. **Given** the task was manually closed, **when** the sweep or action retries, **then** it remains closed and is not recreated; `test_closed_task_stays_closed`.
5. **Given** an ordinary issue blocked by an epic, **when** that epic closes, **then** existing `rule_unblock` behavior remains unchanged; `test_ordinary_unblock_unchanged`.

## Requirements

- **FR-001** Assemble the epic body and issue discussion comments, valid pinned `spec.md` if present, and every open-ready or merged final PR body and PR discussion comments with cited source IDs and exact PR head/base, refusing incomplete or silently truncated inputs. Include substantive Coder/bot comments; exclude only known machine-status marker comments. Limit discussion comments to 100 total, each redacted source to 48 KiB and the complete serialized bundle to 128 KiB; exceeding a limit is a visible failure. Compare each PR base to the target authorized by the existing release flow, never a model-supplied base (US1-S1–S3).
- **FR-002** Schedule one versioned, runner-executed analysis for a frozen complete PR set before the last merge when possible, including if an earlier member already merged or the epic closed before job execution; no model on ATC, no cross-repo token on the runner, and no release hold on failure (US2-S1–S4, US4-S4).
- **FR-003** Report at most ten human-only post-release proposals, each with a title of at most 120 characters, steps of at most 1,200, a covered repository, source ID of at most 160 and exact quote of at most 400. The entire JSON report is at most 20 KiB; exceeding any cap fails without partial filing. Valid `[]` means none; missing or invalid output means failure (US3-S1–S3).
- **FR-004** Redact source/output at both boundaries; never send raw transcript, provider credential or full webhook payload (US3-S4).
- **FR-005** Validate candidate fields and exact quote presence against the frozen bundle and project scope, then plan durable workspace-scoped filing actions only for valid results; the model, not quote validation alone, interprets whether a cited instruction is a human-only action (US4-S1–S4).
- **FR-006** Publish one marker-backed standalone `human-task`/`autop` issue per stable epic/action identity, with native and body epic blockers and a Blocked board card; reconcile ambiguous/partial writes (US5-S1–S4).
- **FR-007** A workspace-scoped durable pending gate overrides ordinary blocker unblocking, even if the label or issue body is edited, until the exact recorded PRs all prove `MERGED` into their recorded bases; routine head SHA updates on the same PR are allowed, then move each still-open task to Todo (US6-S1–S3).
- **FR-008** Never recreate/reopen a closed generated task and preserve ordinary blocker behavior (US5-S3, US6-S4–S5).
- **FR-009** Preserve release target selection, review/merge policy, epic close behavior and prerelease human-task/deploy-blocker semantics. Generated tasks are not epic children and do not block release (US2-S2, US5-S1, US6-S1).

## Success Criteria

- **SC-001** A fixture with tag and live-test instructions across epic/spec/PR notes yields two distinct Blocked human issues before the PRs merge (US1-S2, US3-S1, US5-S1).
- **SC-002** Repeat sweeps and ambiguous writes yield one issue per stable action identity (US2-S1, US5-S2–S3).
- **SC-003** A three-repository fixture produces zero Todo follow-ups with one or two merges and moves all open follow-ups to Todo after the third exact merge, even if the epic closed early (US6-S1–S2).
- **SC-004** Incomplete GitHub reads or invalid model reports cause zero false empty decisions and zero premature unblocks (US1-S3, US3-S3, US4-S4, US6-S3).

## Clarifications

### Session 2026-10-09

- Q: Should Autop discover post-release human actions from the epic, spec and final PR notes, or require explicit declarations? → A: Discover automatically.
- Q: Should the human issue appear before release completes or only after the last PR merges? → A: Create early; unblock after all release PRs merge.

## Assumptions and boundaries

- Generated issues are human-only work. This feature never creates a tag, tests a live service, deploys, changes DNS or performs the proposed action.
- The project's board provides Status `Blocked` and `Todo`; no new UI or board field is needed.
- A global instruction is assigned to a deterministic covered release repository when the epic's own repository is not among the release repositories; the model cannot name an outside repository.
- Source text is frozen once all final PRs are ready. Edits made to PR notes after that capture are outside this first release; a later change may add a re-analysis trigger.
- No new GitHub App permission, public API or SQL migration is expected. The runner protocol and plane action kinds change; implementation must verify that assumption.
