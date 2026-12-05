# Decisions — 096 cross-repository parent read

## 2026-12-05 — A read-only credential for the project's repositories reads the parent link (authoring default)

The parent-link request of the two parent walks uses an Autop ATC
installation token limited to the project's repositories (control
repository included) with `permissions: {"issues": "read"}`. Every other
request keeps the single-repository token introduced by atc `9ca03cc`.

Why the project and not a pair of repositories: the parent's repository is
what the read is meant to find, so it cannot be named when the token is
minted. The project is the smallest set known in advance, and it is the
same bound `epic_routing.project_repos` already applies to every parent.

Rejected: the installation-wide token used before `9ca03cc`. It carries
every permission of the App on every repository of the organisation; the
hardening removed it on purpose.

Rejected: a token for the project's repositories with the App's full
permissions (as `token_for_repos` mints for relationship writes). A read
needs no write permission on several repositories.

Rejected: reading the parent's repository and number from the child's
`parent_issue_url` and then fetching the parent with its own
single-repository token. It needs no new token, but it rests entirely on
GitHub exposing that field when the token cannot read the parent's
repository, which was not verified (spec.md A2). If the field were
withheld the fix would fail silently into today's behaviour.

## 2026-12-05 — A 404 is "no parent" only when the issue names none (authoring default)

`root_parent` and strict `root_epic` confirm a 404 on the parent link
against `parent_issue_url` in the payload of the issue they asked about. A
named parent that cannot be read is refused: with the existing
`epic-base: parent repository outside project` when the reference names a
repository outside the project, otherwise with
`epic-base: native parent exists but cannot be read`; the implement hold
gate says `parent not readable`.

Why: with the credential above, a parent outside the project is still
hidden, and before `9ca03cc` such a parent was refused, not ignored. The
module's rule is that an unreadable parent is never permission to ship a
child to the default branch.

The confirmation rests on assumption A2. If GitHub withholds the field,
the child of an out-of-project parent that declares no epic is read as
standalone, as it is today; the fix for in-project parents does not depend
on it.

Rejected: refusing every 404. A standalone issue also answers 404; it
would stop all work without an epic.

Rejected: a GraphQL `parent` read as the confirming signal. It returns
null for an unreadable parent in the same way and adds a second query
shape to maintain.

## 2026-12-05 — Fail-open callers are left alone (authoring default)

Non-strict `root_epic` (webhook intake, epic finalize trigger, the sweep's
re-parenting) keeps its behaviour and its token. Those paths did not
change in `9ca03cc`, and the sweep re-applies their rules from its board
snapshot.

Not examined and left out: whether a single-repository token also hides
cross-repository entries of a sub-issue list or a native blocked-by list
(`epic_routing.resolve`, `implementation_hold.check`). A finding there is
a separate issue.
