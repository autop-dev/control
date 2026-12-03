# Implementation Plan: A review blocked only on another PR waits for it instead of spending rounds

**Branch**: `082-review-dependency-wait` | **Date**: 2026-11-19 | **Spec**: [spec.md](spec.md)
**Delivery**: an epic in `autop-dev/atc` with six stories. Integration branch `epic/082-review-dependency-wait` in `autop-dev/atc` (US1–US4) and `autop-dev/runner` (US5–US6); both are integration repositories (two or more stories each). Release order: atc → runner (the plane understands the markers before the runner produces them; either side alone is harmless).

## Summary

The plane learns one new state, a **dependency wait**: a PR waiting for another open PR in the same repository to merge. It is entered from a verdict whose every BLOCKING finding carries `[WAITS-ON #N]` (US1), from a `Waits-on: #N` PR-body line (US1), or from a base change that stacks the PR on another PR's head branch (US3). While waiting, automatic reviews are not queued and the wait review is not counted (same mechanism as `SUPERSEDED_REVIEW_MARKER`). When the dependency merges, the plane retargets stacked waiters to their expected base and queues a review (US2). The terminal cap record also re-arms on a base or merge-base change (US4). The runner tells the coder to declare instead of stack and guards base edits, tells the reviewer how to tag a wait (US5), and fixes the reviewer's sandbox/wrapper conflict (US6). Text markers only: no wire change, no protocol bump, no migration.

## Technical Context

- **atc** at `8e99882`: Python 3.13, FastAPI, psycopg 3, pytest with disposable PostgreSQL (`tests/world.py`, `requires_db`).
  - Verdict posting: `atc/verdicts.py` (continuity marker :483, superseded marker :503, `pulls.post_review` after).
  - Count: `atc/flows/review_context.py` `reviewer_review_count` :620 (skips `SUPERSEDED_REVIEW_MARKER` :47); continuity marker `REVIEW_CONTINUITY_RE` :106.
  - Findings: `atc/flows/rubric.py` `Finding`, `parse_findings`, `has_blocking` (:76-100).
  - Review dispatch: `atc/flows/intake_review.py` `terminal_review_decision` :48, `dispatch_pr_review`, `dispatch_pr_rereview`, `_review_head` :202, `_review_refused` :231; build: `atc/flows/review.py` `build_pr_review_job` :221 (cap :263).
  - Events: `atc/flows/intake_pr.py` `pull_request_event` (:693-756; `edited` falls through to "pull_request ignored"; `closed` → `close_merged_subissues` :843).
  - Routing: `atc/flows/epic_routing.py` `integration_branch` :16, `_default_branch` :50, `_parents` :238, `direct_story` :274, `check_pr` :290 (callers `unchanged_pr` :343, `targetmerge.py:169`).
  - State: `atc/store/counters.py` `evidence`, `set_evidence`, `reset` (:88-110), used through `intake_review.state/set_state/clear`.
  - Actions: `atc/actions.py` `HANDLERS` :1136 (`status`, `comment_once`, `escalate`, `unlabel`, …); no base-change action yet; `atc/github/pulls.py` has no base update helper.
  - Post-verdict follow-ups: `atc/flows/outcomes_pr.py:471-487`.
- **runner** at `05884b7`: Python 3.13, pytest.
  - Reviewer: `autop_runner/executor/review.py` (temp dir :26-28, :175-188; prompt prefix `TOOL_OUTPUT_INSTRUCTION` :54, :168; rubric text :92-94); `executor/external.py` (Codex `--sandbox read-only` :292, Gemini plan mode :331); `executor/runtime_prep.py` `TOOL_OUTPUT_INSTRUCTION` :41-60.
  - Wrapper: `autop_runner/tools/tool_output.py` (evidence `mkdir`/`write_bytes` :96-106, no fallback).
  - Coder: `autop_runner/executor/review_task.py` `build_task` :73 (core text :100-110); gh shim `autop_runner/credentials/gh_wrapper.py` `main` :147 (refusals for `AUTOP_DEFER_PR` and authoring mode); job kind reaches the shim through the broker answer (`gh_mode`).

## Constitution Check

Pre-design and post-design: PASS.

- I Tenancy: every new state key is under the project's workspace via `counters` (workspace + project scoped); dependency lookups are same-repository reads with the job's installation token.
- II Credentials: no token or secret enters a marker, comment, status or note.
- III Durable state and fencing: wait and terminal records live in PostgreSQL in the delivery's transaction; the retarget is an outbox action like every other intake mutation; no in-memory queue.
- IV Trusted intake and bounded execution: markers are honoured only on reviews authored by the Reviewer App (as the continuity and superseded markers); the `Waits-on:` line is honoured only when the dependency is an open same-repo PR; the cap still bounds real loops (US4 re-arms once per distinct base/merge-base). Nothing merges.
- V Versioned contracts and core semantics: no wire change (verdict findings are already free text); divergence from the core's round count is recorded in `DECISIONS.md`.
- VI Self-development: fakes and a disposable database; the atc release is inert until a marker or `Waits-on:` appears.

## Design

### US1 — Dependency wait (atc)

1. `rubric.py`: `waits_on(findings) -> int | None` returns N when there is at least one BLOCKING finding and every BLOCKING finding's text starts with `[WAITS-ON #N]` for the same N; else `None`.
2. `review_context.py`: `REVIEW_WAIT_MARKER_RE` / `review_wait_marker(n)` (`<!-- autop-review-wait on=N -->`); `waits_on_line(body) -> int | None` for exactly one `^Waits-on: #N$` PR-body line; `reviewer_review_count` also skips reviews carrying the wait marker.
3. `verdicts.py`: for REQUEST_CHANGES, when `rubric.waits_on` yields N, read PR N (same repo); when open and N ≠ this PR, append "This review waits for #N to merge; it does not count as a review round." and the marker (beside the superseded logic); otherwise add a job note "ignored WAITS-ON #N (<reason>)".
4. New module `atc/flows/review_wait.py` (one responsibility): `park(w_or_conn, repo, pr, dep, head_sha)` writes `prreview-wait:<repo>#<pr>` = `{"on": dep}` and appends pr to `prreview-waiters:<repo>#<dep>` = `{"prs": [...]}`, plans `status` pending "waiting for #dep to merge" on the head and `comment_once` keyed `review-wait:<repo>#<pr>:<dep>`; `waiting_on(...)` reads the record; `clear(...)` removes both sides.
5. `outcomes_pr.py`: after a posted wait verdict, call `review_wait.park` instead of the failure status path.
6. `intake_review._review_head`: before the terminal gate, when the PR is waiting (record, or a valid `Waits-on:` line whose PR is open), park if not yet parked and return with note "pr_review waiting for #N"; `forced_review` is unchanged.
7. `intake_pr.py` review-submitted path (Reviewer App login, :307): a review carrying the wait marker queues no `address_review` (note "review waits for #N").

### US2 — Resume on merge (atc; blocked by US1)

1. `epic_routing.expected_base(ctx, repo, pr) -> str`: extracted from `check_pr` (integration branch, or default for direct stories, or default when no epic parent); `check_pr` calls it (behaviour unchanged).
2. `pulls.set_base(client, token, repo, number, base)`: `PATCH /repos/{repo}/pulls/{n}` with `{"base": base}`.
3. `actions.py`: `"retarget"` handler calling `pulls.set_base`; skips when the PR is closed or already on that base.
4. `intake_pr.pull_request_event` `closed`: after `close_merged_subissues`, `review_wait.resume(w, d, pull)`: for each open waiter, if merged: plan `retarget` when the waiter's base equals the merged PR's head ref, clear the wait, `w.job({"kind": "pr_review", ...})` with the terminal record cleared; if closed unmerged: plan `escalate` (policy `pr-review-dependency-closed`) and clear.

### US3 — Base guard before review (atc; blocked by US2)

1. `intake_pr.pull_request_event`: `edited` with `changes.base` → `review_wait.base_changed(w, d, pull)`: only for open, `autop`-labelled PRs whose `epic_routing._parents` yields a parent (epic children) and that are not the epic's release PR; if base ≠ `expected_base`: plan `retarget`; if the new base is the head of an open same-repo PR (`pulls.open_by_head`), `park` on it, else `comment_once` naming the rule.
2. `review.build_pr_review_job` (non-forced): when the PR is an epic child and its base ≠ `expected_base`, raise `Rejected("epic-base: …")`.
3. `intake_review._review_refused`: `epic-base` prefix → failure status with the reason and a planned `retarget`; no `needs-human`, no terminal record.

### US4 — Terminal re-arm on effective-diff change (atc)

1. `_review_refused` (rounds exhausted): store `{"head", "base_ref", "merge_base"}`; `base_ref` from the pull, `merge_base` from `pulls.compare(base_sha, head)` `merge_base_commit.sha` (empty on error).
2. `terminal_review_decision(evidence, head_sha, base_ref="", merge_base="")`: `held` only when head equals and, for each of `base_ref`/`merge_base` present in the record, it equals the current value; else `rearm`. The caller reads the current pull and compare once when a record exists.

### US5 — Coder declares, reviewer tags, shim guards (runner)

1. `review_task.build_task`: append the rule text of spec S5.1.
2. `review.py` reviewer rubric text: the `[WAITS-ON #N]` definition of S5.3.
3. `gh_wrapper.main`: when the broker answer's job kind is `address_review`, refuse `pr edit … --base` and `api` with method PATCH on `repos/<o>/<r>/pulls/<n>` carrying a `base` field; message "Autop: changing a PR's base is not allowed; add 'Waits-on: #N' to the PR body instead"; exit 2.

### US6 — Reviewer environment (runner)

1. `review.py`: drop the `TOOL_OUTPUT_INSTRUCTION` prefix for pr_review prompts; add the environment paragraph of S6.1.
2. `tool_output.py`: wrap evidence directory creation and writes; on `OSError` print the bounded view plus "[autop evidence not saved: <errno name>]" and keep the exit status.

## Contracts and consumers

- **Verdict finding tag** `[WAITS-ON #N]` inside a `[BLOCKING]` line. Writer: runner reviewer prompt (US5). Reader: `rubric.waits_on` (US1).
- **PR-body line** `Waits-on: #N`. Writer: coder (US5) or a person. Reader: `review_context.waits_on_line` (US1).
- **Review marker** `<!-- autop-review-wait on=N -->`. Writer: `verdicts.py`. Readers: `reviewer_review_count`, `review_wait`.
- **State keys** `prreview-wait:<repo>#<pr>`, `prreview-waiters:<repo>#<dep>` (counters evidence); `prreview-terminal` gains `base_ref`, `merge_base` (old records still read).
- **Outbox action** `retarget` (payload `base`). Writers: US2, US3. Handler: `actions.py`.
- **Status** `Autop / review` pending "waiting for #N to merge".
- **Escalation policy id** `pr-review-dependency-closed`.
- **gh shim refusal** for base edits in address_review.
- No protocol, schema, route, label, board field or console change.

## Size budget

Counting rule: added + deleted non-blank production lines; a replaced line counts both sides; comments, docstrings and tests excluded. Per-file estimates are in tasks.md.

| Story | Repo | Estimate (lines) |
|---|---|---|
| US1 | atc | 143–212 |
| US2 | atc | 88–142 |
| US3 | atc | 80–130 |
| US4 | atc | 30–60 |
| US5 | runner | 35–70 |
| US6 | runner | 20–45 |

Each limit 300. Gates: atc `ruff format --check`, `ruff check`, `pytest -v` with disposable PostgreSQL (≈1.5 min on four local xdist workers per spec 068's record; CI three shards of 5–6 min), compose `config -q`; runner ruff, `bash -n`/shellcheck on changed scripts (none expected), `pytest -v` (≈8 min Linux CI, 26–30 min on a Mac). No gate skipped, no timeout raised.

## Project Structure

| Story | Repo | Files |
|---|---|---|
| US1 | atc | `atc/flows/rubric.py`, `atc/flows/review_context.py`, `atc/verdicts.py`, `atc/flows/review_wait.py` (new), `atc/flows/outcomes_pr.py`, `atc/flows/intake_review.py`, `atc/flows/intake_pr.py`; tests `tests/test_review_wait.py` (new), `tests/test_verdicts.py` |
| US2 | atc | `atc/flows/epic_routing.py`, `atc/github/pulls.py`, `atc/actions.py`, `atc/flows/review_wait.py`, `atc/flows/intake_pr.py`; tests `tests/test_review_wait.py`, `tests/test_epic_routing.py` |
| US3 | atc | `atc/flows/review_wait.py`, `atc/flows/intake_pr.py`, `atc/flows/review.py`, `atc/flows/intake_review.py`; tests `tests/test_review_wait.py`, `tests/test_review_jobs.py` |
| US4 | atc | `atc/flows/intake_review.py`; tests `tests/test_review_terminal.py` |
| US5 | runner | `autop_runner/executor/review_task.py`, `autop_runner/executor/review.py`, `autop_runner/credentials/gh_wrapper.py`; tests `tests/test_review.py`, `tests/test_credentials.py` |
| US6 | runner | `autop_runner/executor/review.py`, `autop_runner/tools/tool_output.py`; tests `tests/test_review.py`, `tests/test_tool_progress.py` |

Test file names are the nearest existing files where they exist; an implementer may use the existing file that already covers the function.

## Complexity Tracking

None. One new atc module (`review_wait.py`) keeps the wait state out of the already large `intake_pr.py`/`intake_review.py`.
