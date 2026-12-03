# Implementation Plan: Native issue and PR linkage

**Date**: 2026-10-03 | **Spec**: [spec.md](spec.md)
**Delivery**: One P1 fix story in `autop-dev/atc`, one PR; no epic or blockers.

## Summary and technical context

Python 3.13, existing GitHub GraphQL/REST client, PostgreSQL plane-actions outbox, fake GitHub pytest coverage. ATC inspected HEAD: `c60cb52c5db1cc172e6f78118fce68ecfbf72af7`; runner HEAD: `151a632e3b0f683dff2e396a369097c93ee6a7b7`. No dependency, schema, runner protocol, public API, config, label or board-field change. The runner contract stays unchanged.

On 2026-10-03 web #11 is open at Ready for Review on organisation project 1; open non-draft web #18 targets `epic/006-console-design` and says `Closes #11`. Issue closedByPullRequestsReferences including closed PRs has totalCount=0; PR closingIssuesReferences is empty; its issue cross-reference says willCloseTarget=false; the board has Linked pull requests but no relationship value for this issue. GitHub ignores closing keywords for non-default-base PRs. `flows/boardrules.py:attach_unlinked_prs` fills this known hole only in memory, and `rule_ready_for_review_backstop` then treats those inferred rows as attached. `flows/outcomes_implement.py:_published` schedules publication actions without native linkage. `actions.py:_ready` and `_card` do not require it; card is normally best effort.

## Design

1. Add a bounded GraphQL native association reader/writer in `atc/github/pulls.py`. Live schema introspection confirmed `addCloseIssueReferences(input:{issueId,pullRequestIds})`; use one issue/one PR per call, never a guessed REST endpoint. Resolve/read node identities through the known same-repository owner/name/numbers, verify returned repository identities, and use a complete paginated/capped native relationship read. A partial/null/unreadable result is unknown, not absent. Mutation success is not sufficient: reread native association before returning success. GitHub owns the existing board Linked pull requests field; do not synthesize a custom field or merely edit the PR body.
2. Put common pair validation/ensure/proof behavior in a focused `atc/flows/pr_linkage.py`. Use `_Context`'s validated workspace/project/repo and ATC-App token. Explicit worked-issue payloads identify the pair; existing ready planners without one may use the current same-repository body-reference parser. Apply this guard to issue-backed PRs: a known/expected pair with malformed, unreadable or ambiguous evidence fails closed, while an unrelated standalone PR with no worked-issue mapping retains current readiness behavior and never receives an invented issue association. Do not accept arbitrary node ids from runner details. Keep current approved-head/hold checks. Attachment does not imply draft approval, closure, or merge eligibility.
3. Add a critical `link_issue_pr` plane action in `actions.py`, outside BEST_EFFORT, before dependent pre-review/ready/card publication steps in `_published`. Permanent failure must hold/suppress dependent publication work through existing group semantics; transient failure uses the existing six-attempt outbox policy. Recheck live native proof in shared `_ready` and `_card` Ready for Review boundaries so alternate planners and pre-review card outcomes cannot bypass it. A proof failure must escape the cosmetic card exception path. Carry the known PR number in card-ready payloads where needed. Preserve an already-ready PR and existing human status; this fix never demotes it solely to attach a link.
4. Keep native/inferred provenance distinct in `boardrules.py`: native list members retain their provenance when enriched with open-PR rows; inferred members remain discovery/repair evidence. Preserve internal fallback mapping for existing scheduling/closure semantics, but readiness requires native evidence. A repair rule selects only missing proven same-repository pairs for eligible open Autop PRs and board issues. Use existing project/coder bot/Autop eligibility checks; do not claim all human PRs.
5. `sweep.py` plans bounded durable repair actions for those candidates, including cards already Ready for Review. Deduplicate pending/running repair work per workspace/project/repo/issue/PR, while allowing a new observed removal after a previous completed repair. Reuse scoped outbox transactions; no new runtime cache. Backstop promotion rereads the relevant native pair before its board mutation, and withheld/failed proof is recorded. Use existing sweep mutation authority and check it at the new boundary. A completed repair becomes eligible for readiness on a subsequent refreshed sweep; no speculative mutation from stale in-memory inference.
6. Preserve terminal-report lease/epoch acceptance. For the new link mutation and dependent readiness boundaries, validate the current plane-action claim (workspace/project/id/running/attempt and unexpired claim) immediately before acting; add a small scoped helper in `store/actions.py` if needed. Do not add a broad scheduler/fencing redesign. Reconciliation rereads GitHub before retry after ambiguous response; confirmed native presence is success without another mutation. Missing/unavailable proof records bounded sanitized reasons through established outbox/sweep reporting.

## Constitution check

Pass before research and after design: tenant/project/org/repo authority remains structural; existing App credentials stay on the plane; only deterministic API calls run here; outbox is durable authority; mutation/retry fencing and reconciliation are explicit; no wire change or provider credential access; existing epic/default-base merge semantics stay intact. Deliberate correction of the core's inference-only linkage is recorded in DECISIONS.md. No production repair, deploy or live scheduler action during ticket preparation.

## Source structure and size budget

Added + deleted nonblank production-code lines; replacements count both sides. Excludes comments/docstrings/docs/tests only.

| File | Low–high | Basis |
|---|---|---|
| `atc/atc/github/pulls.py` | 40–60 | One bounded native read and one pair mutation using existing client |
| `atc/atc/flows/pr_linkage.py` (new) | 55–80 | Pair scope validation, ensure/reconcile/proof helper |
| `atc/atc/actions.py` | 25–45 | Critical handler plus shared ready/card boundary checks |
| `atc/atc/flows/outcomes_implement.py` | 5–10 | Link-before-followup ordering and PR context |
| `atc/atc/flows/boardrules.py` | 15–25 | Native provenance, candidate repair rule, backstop predicate |
| `atc/atc/flows/sweep.py` | 30–50 | Bounded repair planning/dedup and live backstop proof |
| `atc/atc/store/actions.py` | 10–20 | Scoped current-claim and pending-pair check helpers |
| **Combined US1** | **180–290** | Reuse existing reads/outbox/error paths; no migration/refactor |

These are evidence-based planning ranges, not a runtime guarantee. Verify actual added+deleted code before publication; exceeding 300 or discovering an unbounded design requires splitting/re-pinning, never compressed formatting. Excluded required test work: native-link fake endpoints and fixtures; new linkage unit/action regressions; existing outcome/pre-review/board/sweep tests; tenancy/stale claim/transient/partial read coverage and canaries.

## Verification and feasibility

Required ATC gates: `.venv/bin/ruff format --check .`; `.venv/bin/ruff check .`; full `.venv/bin/pytest -v` with disposable PostgreSQL including secret canaries; `docker compose -f deploy/compose.yml --env-file deploy/.env --profile prod config -q`. No deploy scripts change. All GitHub tests use fakes; no live mutation is needed. Observed full ATC gate runtime is unknown. Reserve implementation, self-review, complete gates and PR publication within configured job deadline; do not skip gates or increase timeout to accommodate size. Control package gates are its full unit/provenance suite plus shell syntax/shellcheck. Successful ATC main CI may deploy under D90; PRs are test-only.
