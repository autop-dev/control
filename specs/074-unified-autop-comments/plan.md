# Implementation Plan: Unify comment handling behind @autop

**Authoring branch**: authoring/a0717fae-0633-44e6-a15b-c121822d9578
**Integration branch**: epic/074-unified-autop-comments
**Date**: 2026-11-13
**Spec**: [spec.md](spec.md)

## Summary

Add one comment entry point with deterministic shortcuts, isolated runner interpretation and ATC validation/orchestration. Clear authorized requests start automatically. Role combinations are fixed bounded templates, reusing existing coding/review/repair lifecycle jobs and verified outcomes. This is additive intake, not a new unrestricted agent or administrative command surface.

## Technical context

Python 3.13 in ATC and runner; existing FastAPI, psycopg 3/PostgreSQL 17, httpx, pytest and ruff. ATC stores requests/steps and executes durable plane actions; runner invokes the existing provider CLI through the isolated analyst executor. No new service, model API SDK, browser UI or dependency is planned. Scale and latency targets were not supplied; bounded context, three logical stages and existing timeout/attempt limits are correctness/resource constraints, not invented performance goals.

Source snapshots inspected read-only:
- atc a95bd1bc49a3a7508a89d076541a247e3d1872a1
- runner 6fa4aa8363a903e036d68630e215e6a300ca04d4
- control authoring base a83bc0cc837b980f3b9aa467d405087f6a2e04ab

## Evidence and reuse decisions

| Observed surface | Implication for this design |
|---|---|
| atc/flows/issue_mention.py: coder_pattern, intake, build_job, on_claim | Existing coder and /autop behavior remains; unified issue builder needs a validated-source seam and capped path rather than legacy hold/cap bypass. |
| atc/flows/intake_pr.py: dispatch_review, review_event, review_comment_event | Four comment surfaces; unified consumption must precede human terminal rearm and legacy force/feedback routing. |
| atc/flows/intake_review.py: forced_review, _vouched_pre_review, _build_review | Forced review clears terminal state and can remove holds. Use normal gated builders, never generic force routing. |
| atc/flows/pr_jobs.py: build_address_review_job, _mention | Existing PR repair carries original instructions and focus across conversation, inline and review-body sources. |
| atc/flows/followups.py: build, create_in; atc/flows/gates.py | Reuse creation transaction and existing cap checks. Add common serialization for equivalence checking rather than a second scheduler. |
| atc/flows/outcomes.py; atc/verdicts.py | Settle/claim/cancel hooks and verified review/publication evidence exist; a process success alone is insufficient completion evidence. |
| atc/store/actions.py; atc/actions.py; atc/scheduler.py | Existing durable outbox and scheduler tick can advance/recover requests without a new polling service. |
| atc/github/reads.py: has_write_access; review/issue Reads helpers | Live write standing and scoped target readback are available; payload association and model choices grant no authority. |
| atc/api/runner_v1.py: publishing_token | Add request-origin validation before minting credentials and deny credentials to the interpreter. Existing epoch checks remain. |
| runner executor/retro.py and human_followups.py | Tool-free analyst_env/run_analyst already support Claude/Codex and strict result validation; generic review_only still allows read tools and is not equivalent isolation. |
| Both protocol.py files have max 25, min 16 | Add next feature version in both repos, preserve old floor and gate new jobs with min_protocol. |
| runner pyproject.toml derives version from autop_runner/__init__.py | Only the version attribute needs a patch bump; no extra version/config edit. |
| atc/db/migrations/0011_authoring_sessions.sql | Scoped composite foreign keys and durable session/message pattern are a small precedent for new request/step tables. |

These are code observations, not claims of live configuration. No external prerequisite issue or new human-only boundary has been established.

## Constitution check — before and after design

PASS: tenancy is structural in both tables and all stores; source targets stay within one owned organisation/project/repository; model calls remain on runners; interpreter has no publication credentials; dispatch and publications retain current-epoch checks and transaction/audit boundaries. Signed webhook intake and its dedup stay unchanged. No console auth/session/CSRF changes. All policy holds, native PR links, attempt caps, review gates and existing merge behavior remain.

PASS: wire contract is delivered across both repos in this epic, with feature-minimum gating and compatible expansion. D6–D9 in DECISIONS.md record bounded templates, compatibility, analyst-route reuse and guard semantics. Implementation jobs receive those operative rules here and in the declared contract; they need not fetch the decision file.

PASS: fourteen stories have explicit per-file bounds <=300, named scenario tests and at most twelve tasks each. All foundation belongs to US1 and all later stories block on it. Product suites remain future story gates; this authoring session modifies control only.

## Project structure and ownership

ATC additions: store/comment_requests.py, flows/comment_{intake,activation,guard,contract,interpret,issue,pr,review,commands,coordinator,observe,replies,facts,recovery}.py; additive SQL migration; focused test modules. Existing integration points are listed above and in tasks.md. New migration 0019_comment_requests.sql is the next free name at the snapshot; if occupied when the story starts, select the next free migration number, preserve its exact schema, and record the rename in the PR. No other change may hide inside that numbering adjustment.

Runner additions: executor/comment_contract.py and executor/comment_interpret.py, executor registry entry, protocol constants, version attribute and focused tests. No changes to provider logins, global installation, hooks or machine configuration.

Control artifacts: spec.md, plan.md, tasks.md; one declared normative contracts/comment-routing.md; inputs.json; decisions, research/data-model/quickstart authoring notes; requirements/readiness checklists and analysis report. Only the contract is a non-core task input. No task binds to an undeclared root research file.

## Design and contracts

[contracts/comment-routing.md](contracts/comment-routing.md) fully defines invocation grammar, source identity, public facts, source-edit handling, target resolution, current authority, durable request/stage state, transaction/locking behavior, interpreter packet/report fields, bounds, supported templates, revalidation and replies. Both parsers must consume its acceptance matrix and reject unknown fields/types.

The only new external wire message is the comment_interpret job packet/result on the existing runner protocol. Consumers: ATC builder/settler, runner parser/executor and existing claim negotiation. No new REST endpoint, label, board field or user-facing configuration key is needed. New storage is additive and ATC-only. Existing role packet shapes remain; plane-side ledger associations identify request provenance without trusting an optional runner authority flag.

Interpretation reuses the configured retro analyst route, a technical inference from existing isolated execution. It does not enable retrospective scheduling or run the retrospective prompt. If the route is not usable, the request is visibly unavailable; shortcuts remain independent. A separate interpretation model configuration can be a later feature, not an implicit product decision here.

Public status uses structured observed facts and deterministic rendering. The model selects supported intents/facts, not new operations or invented status prose. Full request instructions remain original, with thread text marked as evidence. No per-request raw transcript is persisted.

## Execution and dependencies

US1 foundation → US2 intake → US3 validation → US4 plane contract.
Runner: US4 → US5 parser/version → US6 interpreter.
ATC adapters: US3/US4 → US7 issue coding, US8 PR coding, US9 review → US10 sequence reduction → US11 lifecycle association → US12 replies → US13 recovery/publication guards.
US14 depends on all stories and enables the feature with seam coverage. Every later story also explicitly blocks on US1.

All stories are independently testable increments behind disabled intake, not separately released incomplete end-user behavior. One issue and one task-branch PR per story, in its owning repository; every PR targets epic/074-unified-autop-comments. The epic lives in autop-dev/atc and lists both integration repositories. No cross-repository publication is required from a dispatched child.

## Verification and rollout

Every scenario has named tests in tasks.md, using fake GitHub/CLIs and disposable databases. Full target-repository gates run after story implementation and self-review. Their observed feature runtime is unknown; authoring does not run product baseline tests. US14 adds end-to-end fake-transport coverage of both templates, all surfaces, protocol compatibility, concurrent lifecycle reuse, holds and source changes. These are required future tests, not claimed passing product behavior.

Final release order is atc → runner. ATC's existing main CI may deploy; the runner's existing patch release may publish to PyPI/GHCR. State those consequences in the release PRs. Feature protocol gating means old runners cannot claim interpretation during rollout. Deterministic role jobs retain their established compatibility. No production migration/secret/deploy step outside approved automation is necessary, so there is no invented human task.

Keep additive tables through rollback; a reviewed code repair can disable intake. Existing pending requests remain durable and cannot be replayed as new requests. No destructive contraction or automatic database rollback is planned.

## Complexity tracking

No constitution exception. A durable request ledger and bounded templates are necessary to survive restarts and coordinate more than a renamed alias. An arbitrary DAG planner, new execution service, new App and duplicated role implementations were rejected as unnecessary scope.
