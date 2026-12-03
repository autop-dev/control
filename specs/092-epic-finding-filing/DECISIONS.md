# Decisions — 092 epic finding filing

## 2026-11-29 — A filing that cannot happen stops the epic at once (authoring default)

A `file_epic_finding` action refused with a skip reason is recorded
`failed` with its epic hand-off, in one transaction, as
`human_followup_task` already is. Evidence: on 2026-11-29 the ten findings
of `autop-dev/control#39` were announced and none was filed; the only signal
was the findings cap half an hour and ten finalize runs later.

Rejected: keeping `skipped` and relying on the findings cap. The cap exists
for an epic that keeps producing new defects; here it was the only detector
of a filing that never ran, it spent ten agent runs, and its text said the
bugs existed.

## 2026-11-29 — The control repository is a valid home for an epic's findings (authoring default)

`_scope` and the hand-off resolve the epic through "project repository or
control repository", the predicate `actions._Context`,
`human_followup_results.covered` and `epic.release_repo` already use. Specs
and epics of a multi-repository project live in the control repository; the
project-repositories-only join made filing impossible exactly there.

Rejected: requiring operators to add the control repository to the
project's repository list. It changes what the scheduler may dispatch into
the control repository as a side effect of a filing rule.

## 2026-11-29 — Finalize waits for unfiled findings (authoring default)

The sweep builds no finalize job for a repository while the epic's findings
record has an unfiled entry for it. The record is the plane's own state
(PostgreSQL), so the rule needs no GitHub read and holds from the
transaction that accepted the report.

Rejected: deduplicating reports by comparing finding text across rounds.
The model rewords the same defect and chooses a new key each run; a text
comparison would be a heuristic on model output. Not running the job is
deterministic.
Rejected: recording the integration head with each finding and skipping
finalize only at an unchanged head. A fix can land while the filing is
still pending; the bug must exist and be closed either way before the
release, so the head adds nothing to the decision.

## 2026-11-29 — Removing needs-human clears unfiled findings (authoring default)

The person who removes `needs-human` asks for a fresh finalize sequence;
the counter reset already says so. Unfiled entries are dropped in the same
transaction, otherwise the new dispatch rule and the release PR's findings
gate would both wait for a filing that already failed for good. A defect
that still exists is reported again by the next finalize and filed then.
Filed entries are kept: their issues are real and are read from GitHub.

Rejected: re-arming the failed filing actions on the label removal. The
finding may be stale (fixed by hand, as on 2026-11-29), and a bug filed
from an old report would block the epic on a defect that is gone.
