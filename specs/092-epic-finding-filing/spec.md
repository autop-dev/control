# Feature Specification: A finalize finding becomes a blocking bug or one visible stop

**Feature Branch**: `092-epic-finding-filing` (spec identifier; authoring on control main)
**Created**: 2026-11-29
**Status**: Ready for planning. Authoring defaults recorded in `DECISIONS.md`; the operator asked for autonomous fixes on 2026-11-29 and was not available for clarification.
**Input**: Operator goal (2026-11-29): make Autop deliver without a person wherever a person is not physically required. Evidence from the same day: epic finalize announced bug sub-issues ten times, filed none, and stopped at its findings cap. Survey: fix · P1 · `autop-dev/atc` (epic findings filing, finalize dispatch) · not backwards-incompatible · no human task.

## Context

### What happens today (atc `301ebe2`)

- An `epic_finalize` job that finds defects on the integration branch
  reports them instead of opening the release PR. The plane accepts the
  report in `atc/flows/epic_findings.py` `settle`: it refunds the finalize
  attempt, bumps the epic's findings-round counter, writes each finding into
  the epic's findings record with `"issue": None`, plans one
  `file_epic_finding` action per finding, and plans a comment on the epic
  that says "Autop files each as a `bug` sub-issue that blocks this epic and
  runs finalize again once they are closed".
- The action is executed by `atc/epic_finding_task.py` `file`. Its first
  step, `_scope`, resolves the epic's repository with a query that joins
  `project_repos` only. A project's control repository is held in
  `projects.control_repo_id` and need not have a `project_repos` row; every
  other reader (`actions._Context`, `human_followup_results.covered`,
  `epic.release_repo`) accepts "a project repository or the control
  repository". For an epic that lives in the control repository `_scope`
  raises `_Skip("the epic repository is not in the project")`.
- `atc/actions.py` `execute` records a `_Skip` of this kind as `skipped` with
  no hand-off. The hand-off the action has for a failed filing
  (`epic_finding_task.hand_off`) uses the same `project_repos`-only join and
  returns nothing for a control-repository epic. Nothing is posted.
- Nothing ties the next finalize to the filing. The sweep's finalize rule
  (`atc/flows/boardrules.py`) defers finalize on open sub-issues and open
  blockers read from GitHub. A finding that was never filed is neither, so
  the next sweep dispatches `epic_finalize` for the same repository at the
  same integration head (`atc/flows/epic_release.py`, the `READY` loop).
  The run finds the same defect, usually under a new model-chosen key and
  therefore a new fingerprint, and `settle` counts another round.
- The findings record is read by one consumer, the findings gate of an open
  release PR (`atc/flows/findings_gate.py` `refs_for`): an entry without an
  issue counts as "being filed" and holds the PR. An entry whose filing was
  skipped stays that way for good.
- When the round counter passes `limits.epic_finding_rounds` (10) the epic
  is labelled `needs-human` with a text that says the rounds "were already
  filed as bugs under this epic".

### Evidence (2026-11-29)

Epic `autop-dev/control#39` (integration branch `epic/088-open-source-release`,
seven integration repositories). Between 19:16Z and 19:44Z the plane posted
ten "Finalize of `<repo>` stopped on 1 defect(s) … (findings round N of 10)"
comments: four for `autop-dev/atc` (one migration-checksum defect, reworded),
four for `autop-dev/runner` (one version-guard defect), three for
`autop-dev/skills` (one missing-file link). At 19:44Z it posted the cap text
and labelled the epic `needs-human`. No issue of any kind was created in any
`autop-dev` repository between 19:00Z and 20:17Z, and the epic's sub-issue
list held only its fifteen original stories, all closed. Finalize re-ran
every two to eight minutes on unchanged branches. A person filed the three
defects by hand.

The production action rows were not readable from the authoring session.
The `skipped` outcome is derived from the code path above and from the fact
that neither a bug, nor a retry escalation, nor any other comment appeared.

### Glossary

- **Findings record**: the evidence stored under `epicfindings:<epic ref>`
  (`epic_findings.record_key`): fingerprint → repo, title, round, issue.
- **Unfiled finding**: a record entry whose `issue` is `None`.
- **Filing failure**: a `file_epic_finding` action that ends `skipped`, or
  `failed` after its last attempt.

## Clarifications

### Authoring defaults (recorded in DECISIONS.md)

- An epic in the project's control repository is a valid epic for filing:
  the bug is created in the finding's repository and linked under the epic.
- A filing failure labels the epic `needs-human` once, with the reason and
  the finding's repository and title. It never leaves a silent `skipped` row.
- Finalize is not dispatched for a repository while the epic's findings
  record holds an unfiled finding for that repository.
- A person removing `needs-human` from the epic drops the unfiled findings
  from the record together with the existing counter reset, so the fresh
  finalize sequence reports them again and files them.
- The comment and the cap text say what happened, never that a bug was filed
  before the filing completed.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Every finalize finding ends as a linked bug or as one stop (Priority: P1)

When finalize reports a defect, the operator sees either an open `bug`
sub-issue of the epic on the board, or one `needs-human` stop that names
the finding that could not be filed. Finalize does not run again on the same
defect in between, and the findings budget is not spent on repeats.

**Why this priority**: it is the whole feature. Without it an epic whose
issue lives in the control repository cannot be finalized by Autop at all
once finalize finds one defect.

**Independent Test**: run `epic_finding_task.file` against the scripted
GitHub seam with the epic in the project's control repository, and run the
sweep's release planning with an unfiled entry in the findings record.

**Acceptance Scenarios**:

1. **Given** a project whose control repository has no `project_repos` row
   and a `file_epic_finding` action for an epic in that repository, **When**
   the action runs, **Then** the bug is created in the finding's repository
   with labels `autop`, `bug` and the epic's priority, is linked as a native
   sub-issue and blocker of the epic, and the findings record holds its
   issue number.
2. **Given** an action whose epic repository belongs to another workspace or
   another organisation, **When** it runs, **Then** it is refused as today
   and no GitHub write is made.
3. **Given** a `file_epic_finding` action that is refused with a skip
   reason, **When** `execute` records the outcome, **Then** the row is
   `failed` with that reason and, in the same transaction, one `escalate`
   action for the epic is planned whose text names the finding's repository
   and title and says it was not filed.
4. **Given** a `file_epic_finding` action that fails on its last attempt for
   an epic in the control repository, **When** the outcome is recorded,
   **Then** the same single escalation is planned (the hand-off resolves the
   control repository).
5. **Given** a findings record with an unfiled finding for repository R of
   an epic, **When** the sweep plans the epic's release, **Then** no
   `epic_finalize` job is built for R, a sweep note names the epic, R and
   the count, and finalize for a repository without unfiled findings is
   built as today.
6. **Given** a single-repository epic with an unfiled finding, **When** the
   sweep reaches its `epic_finalize` effect, **Then** no job is built and
   the same note is recorded.
7. **Given** a findings report whose fingerprints are all already unfiled in
   the record, **When** `settle` runs, **Then** the round counter is not
   bumped, no second comment is planned, and the filing actions are
   re-armed as today.
8. **Given** an accepted findings report, **When** the epic comment is
   built, **Then** it says the findings are being filed and does not say
   they are filed; **and given** the cap is passed, **Then** the cap text
   lists the record's filed bugs by reference and its unfiled findings by
   repository and title, and does not say that every round was filed.
9. **Given** an epic with unfiled findings and `needs-human`, **When** a
   person with write access removes `needs-human`, **Then** the unfiled
   entries are removed from the record in the same transaction as the
   counter reset, filed entries are kept, and the next sweep builds finalize
   again.
10. **Given** a finding whose filing completed, **When** the sweep plans the
    release, **Then** behaviour is unchanged: the open bug defers finalize
    through the existing sub-issue and blocker rules.

### Edge Cases

- An unreadable or malformed findings record does not build a finalize job
  and records a note (fail closed), as the findings gate does.
- The escalation is deduplicated per epic and fingerprint, so a re-armed
  action that is refused again posts nothing new while the epic is already
  `needs-human`.
- A finding text passes through the existing redaction before it reaches
  the escalation text; no evidence or problem body is copied into it.
- A project that is paused still skips new work; that skip now also stops
  the epic once, which is the intended visible state.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: `epic_finding_task._scope` and `epic_finding_task.hand_off`
  MUST resolve the epic's repository as "a project repository or the
  project's control repository", scoped to the action's workspace, project
  and organisation account.
- **FR-002**: A `file_epic_finding` action refused with a skip reason MUST
  be recorded `failed` with its hand-off planned in the same transaction,
  under the action's claim, as `human_followup_task` already is.
- **FR-003**: The hand-off text MUST distinguish "not filed" (no issue
  number on the action) from "filed but not sweepable", and MUST name the
  finding's repository and redacted title.
- **FR-004**: The sweep MUST NOT build an `epic_finalize` job for a
  repository while the epic's findings record holds an unfiled finding for
  that repository, on both dispatch paths (coordinated release and
  single-repository finalize), and MUST record a sweep note instead.
- **FR-005**: `settle` MUST NOT bump the findings-round counter or plan a
  comment when every reported fingerprint is already an unfiled entry of
  the record.
- **FR-006**: The epic comment and the cap text MUST NOT state that a bug
  was filed unless the record holds its issue number.
- **FR-007**: Removing `needs-human` from an epic MUST drop the record's
  unfiled entries in the transaction that resets the finalize counters.
- **FR-008**: Lease fencing, the per-finding dedup key, the action's retry
  bound, the packet and the outcome contract MUST NOT change. Every new
  query MUST take the workspace and project.

## Success Criteria *(mandatory)*

- **SC-001**: In a replay of `autop-dev/control#39` (epic in the control
  repository, one finding for each of three repositories), three bugs are
  created and linked, and no second finalize job is built for those
  repositories while the bugs are open.
- **SC-002**: With the filing refused, the epic is escalated once after the
  first report and the findings-round counter reads 1.
- **SC-003**: Every existing test of `tests/test_epic_findings.py`,
  `tests/test_epic_finding_task.py` and `tests/test_findings_gate.py` passes
  unchanged except assertions on the two reworded texts.
- **SC-004**: No test performs live I/O; cases use the scripted GitHub seam
  and a disposable PostgreSQL.

## Assumptions

- The production project keeps its control repository only in
  `projects.control_repo_id`. This matches the code's other readers but was
  not read from the production database. If the row exists there, FR-001 is
  a no-op and FR-002 to FR-007 still close the silent path.
- `sweep.cards` and the release planning have the epic reference at the
  point where the finalize job is built (`epic_release.release` builds
  `ref`; the single-repository effect carries repo and number).
- The hand-off's `escalate` action already refuses to post on an epic that
  carries `needs-human` (the sweep's once-per-sweep escalation rule).
- A finding filed by a person outside the record (as on 2026-11-29) is an
  ordinary open sub-issue and defers finalize through the existing rules.
