# Tasks: Native issue and PR linkage

**Input**: spec.md, plan.md, research.md, data-model.md, contracts/native-link.md.
**Delivery**: One independently shippable P1 ATC fix; one issue/PR, no blockers. No shared foundation phase outside US1.

## Story size budget

| Story | Repo/file | Added + deleted production lines | Basis |
|---|---|---|---|
| US1 | `atc/atc/github/pulls.py` | 40–60 | Existing GraphQL client; pair read/mutation |
| US1 | `atc/atc/flows/pr_linkage.py` (new) | 55–80 | Focused validate/ensure/proof behavior |
| US1 | `atc/atc/actions.py` | 25–45 | Critical handler and shared ready/card guards |
| US1 | `atc/atc/flows/outcomes_implement.py` | 5–10 | Publication ordering/pair context |
| US1 | `atc/atc/flows/boardrules.py` | 15–25 | Provenance, repairs, readiness predicate |
| US1 | `atc/atc/flows/sweep.py` | 30–50 | Repair planning/pending dedup/live backstop proof |
| US1 | `atc/atc/store/actions.py` | 10–20 | Current-claim/pending-pair helpers |

**Combined US1: 180–290**, upper bound 290 <=300. Replacement counts include removed code. Excluded but mandatory: tests/fakes, comments/docstrings/documentation. No migration, broader refactor or runner changes. Stop and split/re-pin if a credible actual upper bound cannot be maintained.

**Verification**: Full ATC ruff format/check, pytest -v with disposable PostgreSQL and secret canaries, compose prod config. Observed full ATC gate runtime is unknown. Reserve implementation/self-review/gates/publication headroom within existing deadline; no timeout increase/gate skip.

## Phase 1: User Story 1 — Native visible attachment and review-readiness proof

**Goal**: Establish verified GitHub native linkage for new/existing eligible Autop PRs while preserving epic bases and lifecycle state.
**Independent test**: Fake incident issue #11 / PR #18 becomes natively attached through publication or one sweep/action cycle; ready/card writes require proof and repeat processing is idempotent.

- [ ] T001 [US1] Extend native relationship/mutation and existing Linked pull requests fake state in `atc/tests/fakegithub.py` and `atc/tests/fake_plane.py`; add named `test_epic_publication_links_before_followups` and `test_default_link_is_noop` coverage in `atc/tests/test_pr_linkage.py` and `atc/tests/test_outcomes.py` for scenarios 1–2 (FR-001/002/004/006).
- [ ] T002 [US1] Implement bounded scoped native read/add/readback in `atc/atc/github/pulls.py` and pair validation/reconciliation/proof in new `atc/atc/flows/pr_linkage.py`; use the supported one-pair GraphQL mutation, unknown/partial failure semantics and sanitized diagnostics.
- [ ] T003 [US1] Add current scoped action-claim and pending/running repair-pair checks in `atc/atc/store/actions.py`; preserve existing terminal epoch acceptance, retry caps and durable outbox authority.
- [ ] T004 [US1] Integrate critical `link_issue_pr` handler and shared live proof checks before `_ready` / Ready for Review `_card` mutations in `atc/atc/actions.py`; linkage failure must not pass through BEST_EFFORT; retain approved-head and implementation holds.
- [ ] T005 [US1] Schedule linkage before dependent publication followups in `atc/atc/flows/outcomes_implement.py`, supplying known pair context to card-ready actions; existing alternative planners must be covered by the common action guards.
- [ ] T006 [US1] Preserve native/inferred provenance under open-row enrichment, define eligible missing-pair repair effects and require native evidence for readiness in `atc/atc/flows/boardrules.py`; retain existing fallback association semantics for other rules.
- [ ] T007 [US1] Plan bounded scoped/deduplicated durable repairs for existing open Autop pairs including Ready for Review cards and drafts in `atc/atc/flows/sweep.py`; allow repair after later observed removal and live-read proof before backstop board mutation.
- [ ] T008 [US1] Add named `test_sweep_repairs_existing_ready_card`, `test_link_removed_repairs_again`, `test_linking_timeout_or_held_draft_does_not_promote` and `test_multiple_candidates_require_native_proof` in `atc/tests/test_sweep.py` and `atc/tests/test_boardrules.py` for scenarios 3/7 and draft/hold edge cases (FR-002/003/004/006).
- [ ] T009 [US1] Add named `test_link_failure_blocks_ready_and_card`, `test_partial_link_read_is_unknown` and `test_ambiguous_write_reconciles_without_replay` in `atc/tests/test_pr_linkage.py`, `atc/tests/test_outcomes.py` and `atc/tests/test_local_pre_review.py` for scenarios 4–5, all shared ready planner paths, unchanged standalone no-issue readiness and credential-safe failure evidence (FR-002/004/005).
- [ ] T010 [US1] Add named `test_linkage_rejects_foreign_scope_and_stale_claim` in `atc/tests/test_pr_linkage.py` and `atc/tests/test_outcomes.py` for scenario 6 (FR-005/007), including wrong workspace/project/repo/org and stale action/sweep authority; extend `atc/tests/test_canaries.py` if new diagnostic surfaces require it.
- [ ] T011 [US1] Self-review/fix the complete production and test diff in the files above for tenancy/org scoping, claim/epoch fencing, reconciliation, error handling, inferred/native separation, preserved epic/default-base behavior and actual <=300 added+deleted production-code count; record implementation decision followup in the PR body for `control/specs/007-native-pr-linkage/DECISIONS.md`.
- [ ] T012 [US1] Once code/coverage/self-review are complete, run ATC gates separately with `autop-tool-output`: ruff format/check, full PostgreSQL pytest -v including `atc/tests/test_canaries.py`, compose config using `atc/deploy/compose.yml`; record observed runtime/proof in the PR body before PR creation/publication.

## Dependencies and delivery

T001–T007 build code and its coverage; T008–T010 finish acceptance coverage; T011 completes review/fixes; T012 executes gates only after readiness. No baseline or intermediate test runs. Test files/fake files must coordinate shared edits; no competing authoring agent is required. One story/12 tasks, one ATC PR; the ticket itself targets ATC's default branch according to current policy, while affected customer PR epic bases remain unchanged. No API/schema/runner consumers change. Main CI may deploy under D90 after gates; no direct deployment action is part of implementation.
