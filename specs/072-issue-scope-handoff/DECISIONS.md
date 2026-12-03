# Decisions: An issue's scope change reaches its open pull request

## 2026-11-12 — The plane detects the change by an issue-body digest, not by the agent's report

The builder stores the body's SHA-256 as a plane-only packet field; a
successful settle plans one `enqueue` of `scope_handoff`, whose builder
re-reads the issue and compares. Deterministic on the plane, no wire change,
so no protocol bump (plane-only packet fields are an existing
pattern, e.g. `hand_back`, `reconcile_base`). A person's concurrent body edit
also counts as a change; the PR should match the issue either way. Rejected:
a `scope_changed` flag in the runner's completion (protocol bump on both
sides, and it trusts the model's account of what it did); diffing on the
issue's `updated_at` (a comment moves it too).

## 2026-11-12 — The hand-off is an `address_review` triggered by the human's issue comment

`source` `human` with the issue comment's id: the reaction, the human-round
counter and its cap follow the person who asked, as for a comment on the PR,
and the runner's existing findings prompt applies unchanged (the feedback is
one BLOCKING finding pointing at the issue body). Its own idempotency key
(`…:scope:<comment>`) so a comment id never collides with a PR comment
round. Rejected: moving the card back to In Progress for a new implement
(an implement on an existing PR re-runs the whole issue and moves labels and
the card at each step; the PR only needs the delta); a new job kind
(nothing the runner would do differently).

## 2026-11-12 — Refusals are normal answers, not escalations

Unchanged body, no PR, closed issue, a foreign or held PR, or a live
implement/mention on the branch: the builder answers `Rejected` and nothing
is posted. A held PR is a person's call, as for any feedback (D94 item 2
only lifts holds for an explicit `@autop-coder` mention).

## 2026-11-12 — The reply-only prompt names what follows a body change

"Implementation stays with the loop" led the agent to promise work that
never started. The prompt now says the plane queues the PR's update after a
body change when a PR is open, else the next implement reads the body, and
forbids promising other follow-up work. Prompt-only; a runner without it
still works against the new plane.
