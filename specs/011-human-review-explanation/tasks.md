# Tasks: Explain human review requests

**Input**: spec.md, plan.md, research.md, contracts/review-explanation.md and constitution.
**Prerequisites**: zero unresolved clarifications; ATC-only scope confirmed; no shared foundation.

## Story Size Budget

| Repo/file | Added + deleted production code (low–high) | Evidence / assumptions |
|---|---:|---|
| atc/atc/github/issues.py | 75–115 | Existing 24-line shared request helper; extend with reason formatting, bot-scoped marker reconciliation/reuse and failure ordering using existing comment/find/edit helpers. |
| atc/atc/github/pulls.py | 5–10 | Existing thin delegate forwards reason/author context. |
| atc/atc/actions.py | 35–65 | Two existing call sites; obligatory reason plus existing escalation explanation reuse/enrichment, retaining progress and exact-head gates. |
| atc/atc/verdicts.py | 15–30 | Existing restricted-path request supplies known paths and ATC identity without changing substantive verdict. |
| atc/atc/flows/targetmerge.py | 15–30 | Existing restricted/needs-human policy request supplies factual reasons; distinguish unavailable changed-file evidence from conservative synthetic .env. |
| **Combined US1** | **145–250** | Upper bound 250<=300; no other production file, schema, protocol or configuration changes expected. |

Combined US1 upper bound250<=300; ten tasks<=12. Excluded required tests: all named acceptance tests in test_review_requests/test_outcomes/test_verdicts/test_canaries and test-only fake extensions. Full gates and historical runtime are recorded separately in plan.md and issue; current runtime unknown. Do not add baseline test runs, skip database coverage, raise timeouts or use live services.

## Phase 1: User Story 1 — Understand and act on a human review request (P2)

**Goal**: Every actual human reviewer notification carries a factual bot explanation and next action without duplicate retry noise or policy changes.
**Independent test**: Trigger each existing handoff with fake GitHub and inspect comments/recipient writes; parameterized rejection/outage/reconciliation cases prove no inappropriate notification.

- [ ] T001 [US1] Extend atc/tests/test_review_requests.py with test_restricted_handoff_explains_paths_and_action (S1, including unavailable file evidence), test_needshuman_handoff_explains_known_hold (S3), and test_nonready_or_no_reviewer_posts_no_request_explanation (S4), using existing fake GitHub transports.
- [ ] T002 [US1] Extend atc/tests/test_outcomes.py with test_obligatory_review_request_explains_current_head_policy (S2, parametrized with final automated review configured/unconfigured), test_escalation_reuses_explanation_for_human_review (S3), and test_review_explanation_preserves_obligatory_gates (S7, including epic base and moved/lost approval).
- [ ] T003 [US1] Extend atc/tests/test_review_requests.py with test_review_explanation_reconciles_same_identity, test_review_explanation_changes_with_head_reason_or_recipients, and test_foreign_author_marker_cannot_suppress_explanation (S5); normalize @login, casing, ordering and team recipients without changing GitHub translation.
- [ ] T004 [US1] Extend atc/tests/test_review_requests.py and atc/tests/test_verdicts.py with test_explanation_failure_does_not_request_review, test_explanation_landed_before_outage_is_reused, and test_request_failure_has_no_success_claim (S6), distinguishing comment-write and reviewer-request outages with the existing fake transport.
- [ ] T005 [US1] Extend atc/tests/test_verdicts.py, atc/tests/test_outcomes.py and atc/tests/test_canaries.py with test_review_explanation_respects_guarded_refusals and test_review_explanation_bounds_and_redacts_evidence for existing stale-epoch/workspace/ownership/repository refusals and the 2,000-character reason / 20-path limits (S8); retain restricted substantive verdict and current-head approval regression assertions (S1/S7).
- [ ] T006 [US1] Extend the common request boundary in atc/atc/github/issues.py and delegation in atc/atc/github/pulls.py to accept verified reason context and ATC author identity, gate explanations on open/ready plus configured recipients, reconcile a stable head/reason/recipient marker among this bot's comments, and establish or reuse the explanation before requesting reviewers.
- [ ] T007 [US1] Supply factual restricted-path reasons in atc/atc/verdicts.py and restricted/needs-human reasons in atc/atc/flows/targetmerge.py, preserving each caller's failure behavior and policy; distinguish unavailable file evidence from the conservative synthetic fallback used for merge evaluation.
- [ ] T008 [US1] Supply obligatory-review policy reasons and reuse/enrich existing marked PR escalation explanations in atc/atc/actions.py, preserving explanation-before-label ordering, escalation progress reconciliation, routine exact-head approval checks, epic exceptions and all existing action outcomes.
- [ ] T009 [US1] Self-review and finish fixes across atc/atc/github/issues.py, atc/atc/github/pulls.py, atc/atc/actions.py, atc/atc/verdicts.py, atc/atc/flows/targetmerge.py and their named tests for factual wording, bounded safe rendering, identity deduplication, failure order, workspace/epoch boundaries and unchanged review/merge policy; remeasure added+deleted production code against the 250-line estimate and 300-line hard ceiling.
- [ ] T010 [US1] After all implementation, test coverage and self-review fixes are complete, run the complete atc/AGENTS.md and workspace gates with progress output (autop-tool-output in a runner job), record proof in the PR and propose any implementation decision update to control/specs/011-human-review-explanation/DECISIONS.md. Include ruff format/check, pytest -v with disposable PostgreSQL including canaries, Compose prod config and deploy shellcheck; do not change live services or raise timeouts.

## Dependencies and Delivery

All tasks belong to US1. T001–T005 coverage may be authored independently; this is file work only, no permission to start agents. T006 supplies the common boundary; T007/T008 integrate existing callers. T009 follows complete implementation/coverage, then T010 executes final gates and publication. No shared foundation, blocker, epic branch or cross-repo rollout. One issue, one ATC PR. Actual implementation belongs to Autop, not the intake session.
