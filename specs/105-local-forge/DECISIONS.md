# Decisions — 105 local forge

## 2026-12-27 — L1: the local forge attaches at the function level (operator)

About 40 I/O functions of `atc/github/` get a decorator that sends the call
to a local counterpart when the client is the local forge. Call sites and
their tests do not change; an unmarked function fails under the solo
profile with one named error.

Rejected: a local HTTP service or in-process transport that answers
GitHub's REST and GraphQL requests. It needs no change in atc (the API URL
is already a setting), but it is an emulation of an external API, including
GraphQL documents, which is the "fake GitHub" the operator ruled out for
the runner on 2026-12-21. Rejected: local counterparts for all 137
functions; the loop needs about 40.

## 2026-12-27 — L2: Solo keeps GitHub's vocabulary inside (operator)

A local task has an issue number; a local change request has a pull
request number from the same per-repository sequence; labels, reviews and
comments are records with GitHub's field names. Job keys, counters,
`review_posts` and the runner packets are keyed by repository name and
number and stay as they are.

Rejected: a separate local data model with its own identifiers, which
would require a second set of builders, keys and packets.

## 2026-12-27 — L3: the solo profile seeds a local organisation and installations

`app_installations`, `workspace_orgs` and `svc.apps` are checked at 69
sites in 29 files. The solo profile inserts one synthetic organisation
`local`, three installations and admin ownership, and provides local App
identities, so every existing check passes unchanged. The cloud invariant
"projects are organisation-bound, no personal-account repositories" is not
relaxed: the cloud profile cannot create these rows and startup refuses a
configuration that mixes the profiles.

Rejected: branching each check on the profile (69 places where a Solo
relaxation could leak into the cloud).

## 2026-12-27 — L4: the local forge emits events into the existing intake (operator)

GitHub is the loop's event bus: `pr_review`, `address_review` and the
re-review are created by webhooks that follow the plane's own mutations.
Local changes write a row to `forge_events` in their transaction; a loop
delivers rows, in order per repository, to `intake.handle` with a unique
delivery id.

Rejected: calling intake synchronously from the mutation (it runs inside
`verdicts` and outbox transactions and would nest flow code in them);
solo-only settle code that creates the next job directly (a second copy of
the loop's rules).

## 2026-12-27 — L5: under the solo profile the plane reads a local git directory

The implement builder needs pinned spec files and the review builders need
compare, commit and changed-file facts. Locally they come from the
registered git directory through a read-only, allow-listed `git`
subprocess. The invariant "atc never clones a repository" now reads "in
the cloud profile"; the plane still never writes a repository, never runs
a model and computes no verdict.

Rejected: having the runner upload these facts (a protocol change and a
trust change for data the plane can read itself on the same machine).

## 2026-12-27 — L6: forge tables exist in every database (operator)

The `forge_*` migrations run everywhere and stay empty in the cloud.

Rejected: profile-conditional migrations (two schema histories, a
checksum chain that differs by profile).

## 2026-12-27 — L7: a moved head is observed when a mutating job settles

There is no push webhook locally. After the settle transaction of a
mutating job, the local forge compares the heads of the repository's open
change requests with git and records `push` and `synchronize` events.

Rejected: a file-system watcher or polling loop in the plane (work with no
job in flight); a runner-sent notification (a protocol change that belongs
to the runner's solo profile).

## 2026-12-27 — L8: scope and priority

This feature is the plane half only and is proven by tests acting as the
runner. The runner's solo profile, publishing to GitHub as the operator,
the shell and the console follow. Priority P1, as the base of every later
Solo feature. Local actor names are the default App slugs; they are labels
on local records and never reach a commit.
