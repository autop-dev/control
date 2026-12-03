# Feature: An issue's scope change reaches its open pull request

**Feature branch:** `072-issue-scope-handoff` · **Created:** 2026-11-12 · **Status:** implemented interactively (operator request)
**Repositories:** `autop-dev/atc` (plane), `autop-dev/runner` (prompt only)

## Problem

A maintainer comment on an Autop-managed issue that does not mention
`@autop-coder` runs `address_issue_comment`, which only replies and records
(D37). When the agent adopts the comment into the issue body, nothing carries
the change to the issue's open pull request:

- the card is already in Ready for Review, so the sweep's implement pass
  skips it;
- the coder's note on the PR is a bot comment, which intake ignores;
- the reply promised "the implementation loop will add it", which was false.

The PR can then merge without the scope the issue now requires. Observed on
example-co/admin-web#267 → PR #270 (2026-11-12); work started only
after a second, explicit `@autop-coder` mention on the PR.

## User Story 1 — A scope change updates the open PR (P1)

As a maintainer, when I ask for a scope change on an issue and Autop records
it in the issue body, the issue's open PR is updated without a second
command.

**Acceptance scenarios**

1. Given an `address_issue_comment` job, its packet carries the issue body's
   SHA-256 at build (plane-only; the runner never reads it) and the comment id.
2. Given a successful run after which the issue body differs, and an open
   `autop`-labelled PR from `feat/issue-N` with no hold label, the plane
   queues one `address_review` on that PR: `source` `human`, the issue
   comment as `trigger_comment_id`, one BLOCKING finding naming the issue,
   the `gh issue view` command and the quoted request, key
   `address_review:<repo>#<pr>:scope:<comment>`.
3. Nothing is queued when: the body is unchanged; the run failed; the issue
   is closed; no open `feat/issue-N` PR exists (the next implement reads the
   body); the PR lacks `autop` or carries a hold label; a live `implement` or
   `issue_mention` holds the branch (it reads the body itself); the packet
   predates the digest field.
4. The `address_issue_comment` prompt no longer says "implementation stays
   with the loop"; it states what happens after a body change and forbids
   promising other follow-up work.

## Out of scope

- A person editing the issue body directly, with no comment (no job runs).
- Holding merge between the hand-off's enqueue and its claim: the claim's
  `Autop / address_review` pending covers the run, the same window every
  `address_review` trigger has.
- Epic issues: no `feat/issue-N` PR, so nothing is queued.
