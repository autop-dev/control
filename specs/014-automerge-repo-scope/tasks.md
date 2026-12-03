# Tasks: Per-repository automerge configuration

**Input**: spec.md, plan.md, contracts/config.md, research.md and the constitution.
**Prerequisites**: zero unresolved clarifications; atc-only scope confirmed; no shared foundation.

## Story size budget

| Repo/file | Added + deleted production code (low–high) | Evidence / assumptions |
|---|---:|---|
| atc/atc/projectconfig/policy.py | 40–70 | `_repos` helper, use on rules and finalize, object-form `restricted_paths`, messages. |
| atc/atc/flows/mergepolicy.py | 25–45 | `repo_matches`, `candidate_rules`, `restricted_paths_for`, precedence, keyword threading. |
| atc/atc/flows/targetmerge.py | 3–8 | Pass `repo` at three sites. |
| atc/atc/actions.py | 2–5 | Pass `ctx.repo`. |
| atc/atc/verdicts.py | 2–5 | Pass `self.repo`; `restricted_paths_for`. |
| **Combined US1** | **72–133** | Upper bound 133 ≤ 300; 10 tasks ≤ 12. |

Excluded required tests: all named tests below plus the example-configuration regression. Gates and runtime are recorded in plan.md (runtime unknown). Do not run baseline tests, skip database coverage, raise timeouts or use live services.

## Phase 1: User Story 1 — Scope automerge rules and restricted paths to repositories (P2)

**Goal**: Rules and restricted paths can name repositories; unscoped entries keep applying everywhere; consumers select by repository.
**Independent test**: Parse scoped and unscoped configurations, drive `targetmerge.consider`, the verdict handoff and the escalation reviewer for PRs in two repositories, and replay the example configuration unchanged.

- [ ] T001 [US1] Extend atc/tests/test_projectconfig.py with `test_target_rule_repos_are_validated_and_normalised` (S7, S8: omitted, valid full/bare/glob, empty list, non-list, blank entry; problem text), `test_epic_finalize_repos_are_validated` (S4, S7) and `test_restricted_paths_object_form_and_fallbacks` (S5, S6, S7: list unchanged, object stored per key, `*` optional, malformed object → defaults with the extended message).
- [ ] T002 [US1] Add selection coverage in atc/tests/test_epic_routing.py (or a new atc/tests/test_mergepolicy_repos.py): `test_effective_rule_filters_by_repository` (S1), `test_rule_precedence_exact_scoped_order` (S2), `test_no_candidate_rule_waits_and_keeps_automerge_enabled` (S3, FR-008 via the existing queue/sweep enablement checks), `test_epic_finalize_overlay_respects_repos` (S4), `test_restricted_paths_for_unions_star_defaults_and_matching_keys` (S5, S6, S8 case-insensitivity and bare names).
- [ ] T003 [US1] Extend atc/tests/test_verdicts.py with `test_restricted_path_handoff_uses_the_repository_scoped_rule_and_paths` (S9: per-repo paths restrict one repo's PR but not another's; designated human from the scoped rule) and atc/tests/test_gates.py with `test_escalation_designated_human_uses_repository_scoped_rule` (S9).
- [ ] T004 [US1] Add `test_example_configuration_decides_identically_without_repos` to atc/tests/test_projectconfig.py (S10, FR-007): parse control/examples/autop-project-config.json content as a fixture, assert zero problems and that `effective_rule`/`restricted_paths_for` with and without `repo` return equal results for `main` and `epic/x` bases in two repositories.
- [ ] T005 [US1] Implement `_repos` validation and normalisation in atc/atc/projectconfig/policy.py `automerge_config` for target rules (including arming rules) and `epic_finalize`, with the contract's problem messages.
- [ ] T006 [US1] Implement object-form `restricted_paths` validation and storage in atc/atc/projectconfig/policy.py (keys `*` or patterns, values lists of strings; malformed → defaults with the extended message).
- [ ] T007 [US1] Implement `repo_matches`, `candidate_rules`, `restricted_paths_for` and the `repo` keyword on `effective_rule`, `default_human`, `designated_human` and `evaluate` in atc/atc/flows/mergepolicy.py, with the contract's precedence and overlay rule.
- [ ] T008 [US1] Pass the repository in atc/atc/flows/targetmerge.py (`effective_rule`, `evaluate`, `_request_designated_human` restricted check), atc/atc/actions.py `_designated_reviewer` (`ctx.repo`) and atc/atc/verdicts.py restricted-path handoff (`self.repo`, `restricted_paths_for`).
- [ ] T009 [US1] Self-review the complete diff for unchanged mutation/epoch/recording paths, no widening on malformed input, identical behaviour without `repos`, and remeasure added + deleted production lines against the 133 estimate and 300 ceiling.
- [ ] T010 [US1] After implementation, coverage and self-review fixes are complete, run the full atc gates with progress output (`autop-tool-output` in a runner job): ruff format/check, pytest -v with disposable PostgreSQL including canaries, Compose prod config, deploy shellcheck; publish evidence on the PR and propose an example-configuration update (a `repos` example) for control/examples/autop-project-config.json in the PR description.

## Dependencies and delivery

All tasks belong to US1. T001–T004 are file work that may be authored alongside T005–T008; T009 follows complete implementation and coverage; T010 runs the gates last. No shared foundation, blocker, epic branch or cross-repo rollout. One issue, one atc PR against `main`. Implementation belongs to Autop, not the intake session.
