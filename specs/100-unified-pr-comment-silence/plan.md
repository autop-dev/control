# Implementation Plan: Unified `@autop` comments on pull requests go silent

**Spec**: [spec.md](spec.md) · **Decisions**: [DECISIONS.md](DECISIONS.md)
**Read against**: atc `16e2d22`. Line numbers are hints at that commit, not contracts.

**Delivery**: one standalone issue in `autop-dev/atc`, one PR into `main`
(US1 only). No epic, no integration branch, no protocol change, no migration.
A merge to `main` deploys the plane through the existing CI exception (D84/D90);
the PR states that.

## Summary

Three small changes in the unified-comment path, plus tests that model the
GitHub behaviour the current suite misses:

1. The policy guard skips the native-parent hold for pull-request targets.
2. A 404 is "superseded" only when it comes from the source read.
3. Recovery stops an unavailable validation 30 minutes after the request was
   created and posts the existing `policy_unavailable` refusal once.

## Constitution Check

- **Tenancy**: no new store path; the refusal uses the existing workspace-scoped
  `CommentRequestStore` and outbox. ✅
- **Credentials**: one credential use is removed (the issues-only relationship
  token is no longer minted for pull-request targets); nothing new is minted. ✅
- **Deterministic plane**: no model call; validation stays deterministic. ✅
- **Fencing / outbox**: the refusal reply is planned in the transaction that
  records the refused state (existing `_stop` path). ✅
- **Protocol**: no wire change. ✅
- **Fail closed**: unknown policy still starts no work; the change only bounds
  the silence and answers in thread. ✅
- **Core semantics**: spec 096 issue-target behaviour is preserved; the
  pull-request skip and the 30-minute bound are recorded in DECISIONS.md. ✅

## 1. Guard: no native-parent read for a pull request (FR-001, FR-002)

`atc/flows/comment_guard.py` `validate` (:240-385). The call
`if _parent_hold(reads, source.number)` (:291) runs for every target. Run it
only when the target is an issue: `is_pr` is already computed (:262) from the
live issue read. Leave `_parent_hold` (:148-169) and `root_epic` unchanged, so
issue targets keep the relationship credential, the cross-repository walk and
`HiddenParent`.

Why skipping is correct, not a workaround: GitHub pull requests cannot be
native sub-issues, so a pull request has no native parent to hold it; before
#15 the same read with the repository credential returned 404 ("no parent")
for every pull request.

## 2. Guard: 404 is "superseded" only from the source read (FR-005)

`validate`'s `except GitHubError` (:377-382) maps every 404 to
`source_unavailable` + superseded. Narrow it: wrap the source read
(`_source(reads, source)`, :258) so its 404 returns `source_unavailable`,
superseded (unchanged S6); the outer handler maps every other `GitHubError`,
404 included, to `policy_unavailable`. Exception, to preserve spec 096
(FR-002): `github_reads.HiddenParent` (a `GitHubError(404)` raised by
`root_epic`) keeps today's result, `source_unavailable` with superseded, which
`test_hidden_parent_refuses_the_comment_request_as_unverified`
(tests/test_comment_guard.py:132) asserts. Catch it explicitly before the
generic `GitHubError` handler. That test must pass unmodified.

## 3. Recovery: bound the unavailable retries (FR-003, FR-004, FR-006)

`atc/flows/comment_recovery.py` `advance` (:469-). Today:
`if validation.reason in UNKNOWN: raise GitHubUnavailable(503, …)` (:539),
which `atc/actions.py` (:1484) turns into a 30-second deferral of the
`comment_advance` action, without a bound.

Change: before raising, compare the database clock with the request's
`created_at`. When `now - created_at >= 30 minutes`, call
`_stop(store, request_id, "policy_unavailable", False)` and return
`{"state": "refused"}`. `_stop` already records the refused state, increments
the revision, writes the `comment_request.invalidated` audit row and plans the
canonical refusal reply (`comment_replies.refusal`, text for
`policy_unavailable` exists at `comment_replies.py:89`) in one transaction.
`policy_unavailable` is not in `_SILENT_REFUSALS`, so the reply is posted.
`_stop` returns early for a terminal state, so a second pass cannot post a
second reply.

Use the database clock (`CURRENT_TIMESTAMP` read in the same transaction as the
request row, or `clock_timestamp()`) rather than the process clock, so a
restart neither resets nor extends the window. Name the bound
`UNAVAILABLE_REFUSAL_AFTER = timedelta(minutes=30)` beside `UNKNOWN`.

The other `UNKNOWN` site, `authorize` at :273 (authority re-check between
stages of an already-running request), is unchanged: it guards work that has
started and already has an in-thread trail.

## 4. Tests

- `tests/fakegithub.py`: model GitHub's permission split. When a minted token's
  recorded permissions (`token_permissions`, :251/:700) grant `issues` but not
  `pull_requests`, a `GET /repos/{r}/issues/{n}` or `GET /repos/{r}/issues/{n}/parent`
  for a number that is a pull request in `self.pulls` answers 403 with
  `{"message": "Resource not accessible by integration"}`. Tokens minted without
  a `permissions` body keep today's behaviour.
- `tests/test_comment_guard.py`: S1 (PR target validates, no `/parent` request
  recorded for the PR), S2 (existing parent-hold tests unchanged and passing),
  S7 (a non-source 404 refuses as `policy_unavailable`, not superseded), S6
  (source 404 still superseded).
- `tests/test_comment_recovery.py`: S3 (unavailable under 30 minutes: deferred,
  no reply planned), S4 (at/after 30 minutes: refused, exactly one
  `comment_once`/refusal action planned, request terminal; a second advance
  plans nothing), S5 (success on a retry inside the window proceeds). Age the
  request by updating `created_at` in the disposable database.
- `tests/test_unified_comments_seam.py`: end to end, an `issue_comment`
  webhook with `@autop review` on an eligible PR under the new fake permission
  split ends with a queued `pr_review` job for the PR head (SC-001 proxy).

## Gates

atc: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`,
`.venv/bin/pytest -v` (database tests need `ATC_TEST_DATABASE_URL`; otherwise
they skip locally and run in CI shards). Compose/Caddyfile config, shellcheck
and image builds are CI-only; no `deploy/` change, so no rehearsal.
