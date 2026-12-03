# Tasks: Epic merging follows project config

**Input**: spec.md, plan.md, research.md, data-model.md, quickstart.md.
**Prerequisites**: clarified spec; constitution check passed.

## Story size budgets

| Story | Repo/file | Changed code estimate | Evidence / assumptions |
|---|---|---:|---|
| US1 | atc/atc/flows/mergepolicy.py | 4–8 | Remove consent parameter/check |
| US1 | atc/atc/flows/targetmerge.py | 85–140 | Remove consent lookup and legacy executor; reuse consider |
| US1 | atc/atc/flows/intake_pr.py | 25–40 | Remove producer and invocation |
| US1 total | All production files | 114–188 | Added + deleted, comments/tests/docs excluded |

The control/README.md correction and active-doc/skill corrections are
excluded documentation. No active obsolete-label catalog definition was found;
refresh the combined code estimate before any newly discovered executable
catalog change. Excluded test work remains required in atc/tests/test_epic_routing.py and
atc/tests/test_intake.py. Full ATC gates are required; runtime unknown.
Allow implementation, gate, review and publication headroom without increasing
the configured deadline. Recount after implementation and any scope change.

## User Story 1 — Configured epic-child merging

Goal: one authoritative configured merge path with label-independent eligibility.
Independent test: S1–S8, including current-head approvals, config modes and guards.

- [ ] T001 [US1] Remove consent-only policy input/reason in
  `atc/atc/flows/mergepolicy.py`.
- [ ] T002 [US1] Remove consent lookup from `consider()` and replace legacy
  action execution with a configured `consider()` delegate in
  `atc/atc/flows/targetmerge.py`; preserve action registration and `_arm`.
- [ ] T003 [US1] Retire unconditional legacy action production in
  `atc/atc/flows/intake_pr.py`; preserve normal review dispatch. Remove the
  obsolete label opt-in instruction from `control/README.md`, describe
  configuration as the authority and preserve other merge checks/holds.
  Perform named audit `audit_obsolete_epic_merge_label_references` across
  tracked active files in `atc/`, `runner/`, `web/`, `landing/` and `control/`;
  remove any discovered obsolete label definitions or active instructions,
  and record results in the ATC PR body. Existing durable internal
  `epic_automerge` action identifiers, historical decision/spec records and
  explicit legacy-label regression cases may remain; ordinary fixtures must
  not imply the label is required. If the job cannot publish control docs,
  include the exact README correction in its PR for authorized control
  publication rather than widen its token scope.
- [ ] T004 [US1] Add S1/S2/S3 coverage in
  `atc/tests/test_epic_routing.py`:
  `test_epic_child_merge_ignores_consent_label`,
  `test_epic_child_keeps_configured_human_approval`,
  `test_epic_child_requires_current_head_bot_approval`.
- [ ] T005 [US1] Add parameterized S4 coverage in
  `atc/tests/test_epic_routing.py`:
  `test_epic_child_keeps_receiver_owned_merge_guards`.
- [ ] T006 [US1] Add S5 coverage in
  `atc/tests/test_epic_routing.py`:
  `test_queued_epic_action_uses_current_target_config`; cover disabled,
  nonmatching, receiver-owned and native-arming rules.
- [ ] T007 [US1] Adapt S6 and add S7 coverage in
  `atc/tests/test_epic_routing.py`:
  `test_epic_merge_entrypoints_preserve_routing_guards`,
  `test_epic_release_keeps_finalize_human_requirement`.
- [ ] T008 [US1] Replace legacy consent-intake expectations with S8 coverage
  in `atc/tests/test_intake.py`:
  `test_epic_child_intake_uses_configured_merge_path`; cover open, reopen and
  ready events, absence of legacy action production and review dispatch.
- [ ] T009 [US1] Self-review the complete changes in
  `atc/atc/flows/mergepolicy.py`, `atc/atc/flows/targetmerge.py`,
  `atc/atc/flows/intake_pr.py`, `atc/tests/test_epic_routing.py`,
  `atc/tests/test_intake.py` and `control/README.md`; fix tenancy, fencing,
  stale-state, obsolete active guidance and policy
  regressions before any gate run and recount production changes.
- [ ] T010 [US1] Run complete ATC gates prescribed by `atc/AGENTS.md` and the
  control constitution, including `atc/deploy/compose.yml` validation,
  disposable-database tests and secret-canary coverage; record results and
  actual runtime in the ATC PR body and publish only after gates pass.
  For `control/README.md` publication run the control gates from
  `control/AGENTS.md`, including `python3 -m unittest discover -s tests -v`,
  shell syntax/shellcheck and provenance validation; read all changed skills
  if the active-reference audit discovers any skill corrections.

## Dependencies and delivery

No shared foundational phase or inter-story dependency. T001–T003 plus
T004–T008 form one implementation/coverage batch; do not execute tests between
steps. T003 also owns the control README and active-reference audit. T009
precedes T010. Publish one ATC PR after gates pass, plus authorized control doc
publication; if the job lacks control access, provide the exact correction
in its PR for follow-up without widening credentials.
Every task belongs to US1; task count 10. No parallel-agent work is needed.
