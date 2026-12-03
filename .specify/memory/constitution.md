# AUTOP Constitution

Reviewer-facing projection of `AGENTS.md` and the product repos' code-review
focus. Applies to `autop-dev/atc`, `runner`, `web`, `landing`, and `control`.
`AGENTS.md` is canonical; amend this projection alongside invariant changes.

## Core principles

### I. Tenancy and organisation boundaries
Tenant data is workspace-scoped in schema, stores and APIs; foreign identifiers
return 404. GitHub intake facts alone are platform scope. Projects bind to one
organisation the tenant owns; their board, repositories and control repository
belong to it and have all three App installations. Ownership is revalidated.

### II. Credential and execution separation
ATC holds App keys/webhook secrets, OAuth/session secrets and the database URL.
The runner holds its runner credential; provider CLIs manage their own login
state, which the runner never reads, copies or proxies. Publication uses
short-lived Coder App tokens fetched under the current lease epoch, never
persisted or placed in packets, prompts, events or logs. ATC never clones repos
or invokes models. Startup checks reject credentials from the wrong side.

### III. Durable state and fenced mutations
PostgreSQL is the sole runtime authority. Lease epochs fence every GitHub
mutation; lock/lease changes and their audit events share a transaction.
Expired mutating work reconciles before retry; ambiguity escalates to a human.
No in-memory queue or JSON state file becomes a competing authority.

### IV. Trusted intake and bounded execution
Webhook signatures are verified before parsing, deliveries are deduplicated,
and mutating console routes retain session, CSRF and Origin checks. Runner
reports cannot widen plane policy. Preserve attempt caps, human-task/needs-human
holds, publication verification, event-loop guards and complete review coverage.
No raw transcripts or arbitrary worktree contents leave the runner.

### V. Versioned contracts and core semantics
Protocol changes bump negotiated ranges in both atc and runner in the same
change set; disjoint ranges drain with HTTP 426. Expand, migrate, then contract
across live consumers. Preserve flow names, prompts, guards, labels, implement
eligibility and merge semantics unless a dated decision explains the change
and rejected alternative. Runtime and public authoring instructions stay aligned.

### VI. Self-development and release boundaries
Tests use disposable databases, fake GitHub/CLI calls and non-production ports.
Jobs never restart their runner, mutate installed code, or edit the live plane.
The old Autopilot workspace and machine state remain untouched. Production
changes follow operator restrictions; existing atc/web/landing main CI deploys
and the runner's release of an untagged declared version from main (C40) are
the D84/D90 exception, never a reason to bypass tests or review.

## Quality and workflow

Use the pinned spec, plan, tasks and constitution for the assigned story;
otherwise use the issue's acceptance criteria. Every story has testable
scenarios and test tasks. Complete code, test coverage and self-review fixes
before running tests. Run all gates in the affected repo's `AGENTS.md` once
the work is ready and before PR creation or repair publication. No baseline
test runs or tests between implementation steps. After a failed gate, finish
the fix batch before rerunning affected gates. Use progress-emitting reporters
and `autop-tool-output` in runner jobs, without output pipelines or redirects.
UI changes include desktop/mobile visual verification. Runtime tests assert
failure, concurrency, tenancy and fencing behavior using the established fakes.

ATC owns board status and scheduling. One PR per affected repo; epic sub-PRs
branch from and target the recorded integration branch. Review findings are
BLOCKING / SHOULD / NIT; approval means no blockers remain. Agents do not
merge or change routing policy. Main stays releasable throughout the feature.

Specs are committed here before issues pin their full SHA. A changed spec is a
new commit and requires re-pinning. Authoring follows the `autop-add-issue`
workflow and spec 062's model guidance (the most capable model available at
high reasoning, strongly recommended; no model named or excluded); one issue
per story, not per low-level task.

## Governance

Record non-trivial decisions with date, rationale and rejected alternative in
the feature's `DECISIONS.md`; bootstrap decisions live at the repo root.
Historical documents in `docs/platform-baseline/` explain prior decisions but
are not the active backlog or a live-configuration assertion. Amend this
constitution with its motivating playbook change, and verify it in review.

**Version**: 1.1.3 | **Ratified**: 2026-09-30 | **Last Amended**: 2026-11-09
