# Implementation Plan: Explain human review requests

**Branch**: `011-human-review-explanation` | **Date**: 2026-10-05 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `specs/011-human-review-explanation/spec.md`

## Summary

Add factual explanation at the common human-review request boundary and pass reason context from all four existing callers. Reconcile bot-authored explanations before notifying reviewers and reuse existing escalation comments. Preserve policy and runtime boundaries.

## Technical Context

**Language/Version**: Python 3.13.
**Primary Dependencies**: Existing FastAPI/psycopg/httpx GitHub client and pytest/ruff tooling; add no dependency.
**Storage**: Existing PostgreSQL action/verdict bookkeeping remains authoritative; comment markers are external mutation evidence, not a new runtime store.
**Testing**: Fake GitHub transport, existing World fixture and disposable PostgreSQL; no live GitHub/provider I/O.
**Target Platform**: Existing ATC service.
**Project Type**: Control-plane service.
**Performance Goals**: Reuse one explanation per handoff identity; no polling loop or new scheduler work.
**Constraints**: One ATC PR, 250 estimated upper-bound changed production lines, hard ceiling300, ten tasks, unchanged wire/schema/config/merge contracts.
**Scale/Scope**: Four existing request callers through a single guarded helper.

## Constitution Check

PASS before and after design: existing workspace/organisation/repository selection and verdict epoch checks remain owners of mutation authorization. New comments execute under the same ATC identity and caller context. No provider calls, new credentials, raw transcripts, state authority, protocol change or live deployment. Existing C15/C19 review lifecycle, substantive verdicts and merge rules remain unchanged. Decisions live in control. Full gates follow complete implementation/coverage/self-review.

## Verified Source and Integration Points

- atc/atc/github/issues.py:request_reviewers performs fresh open/ready read and user/team translation; its comment/find_comment/edit_comment helpers already support reconciliation and author matching.
- atc/atc/github/pulls.py:request_reviewers delegates.
- atc/atc/verdicts.py:_Poster.pr_review requests restricted-path configured/fallback target humans while retaining substantive approval/changes-requested and existing rejection/outage handling.
- atc/atc/actions.py:_reviewers guards obligatory requests with live open/ready, approved head, automated current-head approval and non-epic base checks. _escalate already posts a marked explanation before labels and optional reviewer request, with progress reconciliation.
- atc/atc/flows/targetmerge.py:_request_designated_human handles restricted/needs-human target policy; detail conservatively uses synthetic .env when changed files are unavailable.
- atc/atc/flows/outcomes_pr.py:obligatory_reviewers schedules routine requests after automated approval, or at ready when no final-review route exists; inspect and preserve, no expected code change.
- Actual acceptance surfaces are tests/test_review_requests.py, test_outcomes.py, test_verdicts.py and test_canaries.py. There is no test_actions.py/test_targetmerge.py in this checkout. Existing test_review_runtime.py and test_review_mentions.py cover related semantics and must remain passing.

## Design

1. Extend the existing common helper rather than creating a second request path. Require caller-supplied factual reason context, acting bot identity and optional known escalation-comment marker/reference. Keep GitHub user/team translation.
2. At live open/ready and configured-recipient boundary, render factual reason + next action + relevant head/recipients. Cap new reason text at 2,000 characters (the existing escalation-evidence bound), and show at most 20 restricted paths with an omitted count (the existing review-abort display precedent). Use existing redaction/path-display utilities where applicable; do not copy full review/provider/PR bodies into prose. Keep prose prospective ('Your review is needed because…') so request failures cannot leave false success claims.
3. Compute an opaque stable marker from repository/PR, current head, canonical reason/context and normalized recipient set. Restriction reason identity should be canonical across the verdict/policy routes when the evidence is the same; different configured reasons are genuinely different handoffs. Search only acting bot comments. Reuse a matching marked explanation; otherwise create one. Where caller already has an escalation explanation, enrich that comment with this handoff explanation/marker rather than post a second comment. Keep old escalation marker/progress and original reason so existing reconciliation still works.
4. Explanation must exist before reviewer POST. Read/write failure propagates into each existing caller's outage/rejection behavior. A landed comment with a lost response is found on retry. No new background retry/state or request-success prose.
5. Keep policy guards ahead of helper invocation. Provide restricted matching paths using each caller's existing patterns; add an internal evidence-availability distinction to targetmerge.detail without changing conservative evaluation. Needs-human-only reason says what is known and asks for a human decision. Obligation reason says project policy requires approval; only verified automatic approval may be described.
6. Reuse existing authorization/lease/action bookkeeping. Do not widen scope, modify route/SQL/config/labels, weaken gates or claim new distributed exactly-once guarantees; this feature requires deterministic reconciliation of retries through established serialized decision paths.

## Contract Changes and Compatibility

New PR explanation comments and their opaque hidden marker; optional internal Python reason/author/reuse arguments used by all current request callers. No schema migration, public API, runner protocol, config key, label or board-field changes, and no new consumer rollout. Existing recorded actions must be supported by deriving their reasons from existing payload/config fields. Backwards compatible rollout in ATC alone.

## Project Structure

Documentation: spec.md, plan.md, tasks.md, research.md, data-model.md, contracts/review-explanation.md, quickstart.md, analysis.md, DECISIONS.md, checklists/requirements.md and checklists/autop-readiness.md in this feature directory.
Production: only the five budgeted paths below.
Tests: named files above plus existing fakes if test-only extension is required.

## Size Budget

| Repo/file | Added + deleted production code (low–high) | Evidence / assumptions |
|---|---:|---|
| atc/atc/github/issues.py | 75–115 | Existing 24-line shared request helper; extend with reason formatting, bot-scoped marker reconciliation/reuse and failure ordering using existing comment/find/edit helpers. |
| atc/atc/github/pulls.py | 5–10 | Existing thin delegate forwards reason/author context. |
| atc/atc/actions.py | 35–65 | Two existing call sites; obligatory reason plus existing escalation explanation reuse/enrichment, retaining progress and exact-head gates. |
| atc/atc/verdicts.py | 15–30 | Existing restricted-path request supplies known paths and ATC identity without changing substantive verdict. |
| atc/atc/flows/targetmerge.py | 15–30 | Existing restricted/needs-human policy request supplies factual reasons; distinguish unavailable changed-file evidence from conservative synthetic .env. |
| **Combined US1** | **145–250** | Upper bound 250<=300; no other production file, schema, protocol or configuration changes expected. |

Count added+deleted nonblank production code; replacement counts both sides. Exclude comments/docstrings/docs/tests/test-only fixtures. No shared foundation, migration or new production module. Bounds assume existing comment lookup/edit, redaction/path display and caller guards are reused. Test work remains required and is excluded only from line sizing. Recheck after planning, analysis, implementation and scope changes; split if >300 or no credible bound.

## Verification and Runtime

Run separately, after implementation and self-review fixes:

- `.venv/bin/ruff format --check .`
- `.venv/bin/ruff check .`
- `ATC_TEST_DATABASE_URL=<disposable PostgreSQL URL> .venv/bin/pytest -v`; store/API tests must run, including `tests/test_canaries.py`, rather than skip.
- `docker compose -f deploy/compose.yml --env-file deploy/.env --profile prod config -q`
- `shellcheck -S warning deploy/*.sh deploy/backup/*.sh`

Use progress-emitting output and `autop-tool-output` for each test command in runner jobs; no output pipelines or redirection. No baseline/test-between-step runs. Rerun only affected gates after a completed fix batch. Existing deploy rehearsal remains conditional on deploy/Dockerfile changes, which this story does not plan.

Historical observation only: control/DECISIONS.md C20 records the atc#21 foreground full suite completing 1,180 tests in 486.39 seconds against disposable PostgreSQL on 2026-10-05. The current suite/runtime is unknown; reserve at least that observed gate time plus setup and implementation/self-review/publication headroom within the configured job deadline. Do not omit gates, restart the active runner/plane or raise a timeout to fit. Existing ATC main CI may deploy under D84/D90; the PR must state this consequence.

## Delivery

One standalone P2 issue in autop-dev/atc; no epic or blocker. One ATC PR against its assigned default-branch route; no implementation during authoring. Publish this control spec before pinning its SHA. No live service restart, deployment, new infrastructure or historical PR backfill. If dispatched implementation cannot write control, put proposed decision proof in the PR for authorized transfer.
