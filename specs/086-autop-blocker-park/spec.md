# Feature: A job blocked by Autop itself files a bug and waits instead of retrying

**Feature branch:** `086-autop-blocker-park` · **Created:** 2026-11-25 · **Status:** ready to file
**Repositories:** `autop-dev/runner`, `autop-dev/atc`

## Problem

When a mutating job's repository gate fails because one of Autop's own guards
refused a command, Autop treats it like a code failure: the attempt is
charged, the job is retried with the same guard, and after the cap the work
sits at `needs-human` with a retry-cap comment. Nobody is told that the cause
is an Autop defect, and nothing resumes the work once the defect is fixed.

Epic 079's finalize (`autop-dev/atc#392`) is the example: the Codex `git`
guard refused the runner suite's local fixture pushes (spec 085), two
attempts failed with 25 failures and 366 errors, the third stopped at the
cap (jobs `95a1c1c5`, `3542e8db`, `b1489b08`, 2026-11-24). runner#186's
conflict fixes ended the same way. The evidence existed only in agent prose.

Guards that refuse today, all printing `autop: …`: the Codex/Gemini PATH
shims (`git`, `gh`; exit 126), the credential `git` wrapper (exit 1) and the
credential `gh` wrapper (exit 2 or 4). None records the refusal anywhere the
runner reads.

<a id="user-story-1"></a>
## User Story 1 — The runner reports guard refusals made during a gate (P1)

As the plane, I receive, with every run outcome, a bounded list of the guard
refusals that happened while a repository gate command was running, so I
can tell an Autop blocker from a code failure without reading agent prose.

**Acceptance scenarios**

1. **S1.1** Given a run in which a test inside a gate command triggers a
   guard refusal (any of the four guards), When the run ends, Then its
   outcome carries `autop_blockers` with one entry per distinct refusal:
   guard, refused operation, the `autop:` message, count, and the gate
   command. [FR-001, FR-002]
2. **S1.2** Given the agent itself runs a refused command outside any gate
   command (for example `git push origin main` at its prompt), When the run
   ends, Then `autop_blockers` is empty. [FR-002]
3. **S1.3** Given more than 10 distinct refusals, When the outcome is sent,
   Then 10 are listed with a total count, each message is redacted and at
   most 300 characters. [FR-003]
4. **S1.4** Given the agent deletes or rewrites the refusal log, When the
   run ends, Then the outcome carries what the runner can still read and the
   run is otherwise settled as today. [FR-004]
5. **S1.5** Given a plane whose protocol is below 34, When the runner
   connects, Then it omits the field and behaves as today. [FR-005]

<a id="user-story-2"></a>
## User Story 2 — The plane parks the work without spending an attempt (P1)

As an operator, when a mutating job fails with an Autop blocker, the attempt
is refunded, the work is parked as waiting on a blocker, and no retry-cap
escalation happens.

**Acceptance scenarios**

1. **S2.1** Given a failed, unpublished run of any mutating kind
   (`implement`, `ci_fix`, `conflict_fix`, `address_review`,
   `address_issue_comment`, `apply_suggestion`, `epic_finalize`) whose
   outcome has a non-empty `autop_blockers`, When it settles, Then its
   charge is refunded, no failure is recorded on its attempt counter, and
   the job ends `failed` with note `parked: waiting on Autop blocker`. [FR-006, FR-007]
2. **S2.2** Given the same run with `ok: true` or a published PR, When it
   settles, Then the blocker list is ignored and the kind's settler runs as
   today. [FR-006]
3. **S2.3** Given a parked target, When the sweep or a webhook would start
   the same kind for it, Then no job is created while the park record
   exists. [FR-008]
4. **S2.4** Given a run failure that carries no `autop_blockers`, When it
   settles, Then counters, caps and escalation are unchanged. [FR-006]

<a id="user-story-3"></a>
## User Story 3 — The plane files one blocker issue per defect (P1)

As an operator, I see one bug issue per distinct Autop blocker in the job's
own repository, with the evidence, linked from the work it blocks.

**Acceptance scenarios**

1. **S3.1** Given a parked job, When its plan executes, Then an issue is
   created in the job's repository with labels `bug` and `autop-blocker`
   (never `autop`, so the sweep never picks it), titled `Autop blocker:
   <guard> refused <operation>`, whose body lists the redacted messages, the
   gate command, the job link and the blocked target. [FR-009, FR-010]
2. **S3.2** Given an open blocker issue with the same fingerprint (repo,
   guard, operation) already exists, When another job parks on it, Then no
   new issue is created and one comment names the new job and target.
   [FR-009]
3. **S3.3** Given the target is an issue (story, standalone, epic), When the
   job parks, Then the target gets a native blocked-by link to the blocker
   issue and one `<!-- autop -->` comment naming it. Given the target is a
   PR, Then only the comment is posted. [FR-011]
4. **S3.4** Given GitHub is unavailable while filing, When the action
   fails, Then it is retried as other plane actions are and the park record
   stays. [FR-010]

<a id="user-story-4"></a>
## User Story 4 — Closing the blocker issue resumes the parked work (P2)

As an operator, when the blocker issue is closed, every job parked on it is
started again once, with fresh attempts.

**Acceptance scenarios**

1. **S4.1** Given a blocker issue with parked targets, When it is closed,
   Then each target's park record is removed and one job of the parked kind
   is enqueued for it through the normal pre-dispatch gates. [FR-012]
2. **S4.2** Given the `issues.closed` delivery was missed, When the next
   sweep runs, Then parked targets whose blocker is closed are resumed the
   same way. [FR-013]
3. **S4.3** Given a target closed, merged or held by `needs-human` meanwhile,
   When its blocker closes, Then its park record is removed and no job is
   created. [FR-012]
4. **S4.4** Given a resumed job parks again on a reopened or new blocker,
   When it settles, Then a new park record is written (no loop limit beyond
   one job per blocker closure). [FR-012]

## Requirements

- **FR-001** Every guard (Codex/Gemini PATH shims, credential `git` and `gh`
  wrappers) MUST append one JSON line per refusal to a per-run log whose
  path the runner fixes when the run starts.
- **FR-002** The runner MUST report a refusal only when it was recorded
  under a command run through the runner's `autop-tool-output` gate
  wrapper, which marks its child process tree.
- **FR-003** `autop_blockers` MUST hold at most 10 distinct entries plus a
  total count; messages redacted with the runner's `redact_text` and capped
  at 300 characters; no environment values, tokens or URLs with
  credentials.
- **FR-004** A missing or unreadable log MUST yield an empty list; it never
  fails the run.
- **FR-005** The field is protocol 34; both repositories raise
  `PROTOCOL_MAX` to 34 in the same release set; neither raises
  `PROTOCOL_MIN`.
- **FR-006** The plane MUST classify an Autop blocker only for a mutating
  kind whose run failed without publishing and whose outcome has a
  non-empty `autop_blockers`, before the kind's settler, after the existing
  credential-invalid branch.
- **FR-007** Classification MUST refund the claim charge, record no last
  failure, end the job `failed` with a `parked:` note naming the
  blocker, and plan the blocker-issue and park-record
  actions in the settle transaction.
- **FR-008** A park record (workspace-scoped, keyed by target and kind,
  naming the blocker fingerprint) MUST stop the sweep, intake and follow-ups
  from creating the same kind for that target.
- **FR-009** Blocker issues MUST be deduplicated per repository by a
  fingerprint marker of guard and operation among open issues.
- **FR-010** Blocker issue bodies MUST be built from redacted outcome fields
  only, escape `<!--` and `@`, and stay under 4,096 bytes.
- **FR-011** An issue target MUST get a native blocked-by link; a PR target
  MUST get only the comment.
- **FR-012** Closing a blocker issue MUST remove its park records and enqueue
  one job per still-open, unheld target through `followups`.
- **FR-013** The sweep MUST resume park records whose blocker issue is
  closed.

## Success criteria

- **SC-001** Replaying epic 079's failure (a gate refusal under a Codex
  finalize) produces one blocker issue, one job noted `parked`, no retry-cap
  comment and no `needs-human`.
- **SC-002** Closing that issue starts exactly one new finalize job.
- **SC-003** No code-failure path changes: the existing settle, gate and
  sweep suites pass unchanged.

## Out of scope

- "command not found" inside a gate: it is not a guard refusal; agents keep
  reporting it under "Gates not run locally".
- Claude's `--disallowedTools` refusals: they reach only the agent's own
  commands, never a gate's subprocesses. The credential wrappers, which
  Claude runs also use, are covered by FR-001.
- Filing into Autop's own repositories from customer projects (tenancy;
  chosen 2026-11-25, DECISIONS.md D1).
- Fixing the Codex guard itself: spec 085.

## Visual verification

None; headless. The console shows the job as `failed` with its `parked:`
note; no console change.
