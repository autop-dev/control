# Decisions — 083 review head checkout

## 2026-11-20 — A checkout, not a prompt ban (operator)

The reviewer of stargaze-front#850 spent its eight turns fetching type
definitions over `gh api` and never wrote a verdict. The operator chose to
give the review a read-only checkout of the PR head with a stated turn budget
and a raised default cap, so that a definition costs one local read.
Rejected: a prompt-only rule "review from the inline diff, never fetch". It
is the smallest change, but on a cross-module diff it trades a failed review
for a shallow one; the reviewer wanted those definitions for a reason.

## 2026-11-20 — Priority P1 (operator)

A review that hits the cap posts a failure status and nothing else; the PR
waits for a human whose re-request fails the same way. Rejected: P2 as the
default feature priority.

## 2026-11-21 — Default pr_review cap 24; pre_review stays 8 (authoring default)

With the checkout a lookup costs one turn. The #850 run needed about eight
lookups; 24 gives three times that plus the verdict, and projects that set
`agents.flows.pr_review.max_turns` keep their value. pre_review already runs
in a worktree and has not been observed exhausting its cap, so its default is
unchanged. Rejected: 16 (one bad lookup chain from failing again) and 48
(doubles the worst-case cost of a review that ignores the budget).

## 2026-11-21 — No clone means today's behaviour, not a failure (authoring default)

A pr_review job is served by a runner of the project; every enrolled runner
clones its repositories, but the job has never required a clone and the plane
does not route reviews by clone inventory. When `clone_of` is None the review
runs as today with the spec 082 wording and one log line. Rejected: failing
setup with a retryable `clone_missing` as the audit does; that would make a
review that works today fail on a runner without the clone.

## 2026-11-21 — Reuse the detached-checkout mechanics, do not wait for spec 079 (authoring default)

Spec 079 US4 (runner#180, open) factors `audit.py`'s fetch-and-detach code
into a shared `read_repos` helper for sibling repositories. This story needs
the same mechanics for the job repository at the PR head. It reuses the audit
checkout code (or the helper, whichever is on `main` when the story runs) and
is not blocked on runner#180; the second of the two to land adopts the first's
helper. Rejected: a native blocker on runner#180, which ties a P1 review fix
to the release of epic 079.

## 2026-11-21 — Prompt guidance, no new deny rule for `gh api` reads (authoring default)

The reviewer is told that repository content is already local and must not be
fetched over the network. Rejected: a `Bash(gh api repos/*/contents*)` deny in
review runs. The token is read-only and the reads are harmless; a deny rule
would also block the no-clone fallback, where `gh api` is the only way to read
a file.

## 2026-11-21 — Supersedes part of spec 082 FR-016 (authoring default)

Spec 082 US6 makes the prompt say "There is no repository checkout". With a
checkout present that sentence is false; this story replaces it with the
checkout paragraph and keeps it for the no-clone fallback. Spec 082's other
sentences (inline diff as evidence, same-repository GitHub reads) are kept in
both branches of the prompt.
