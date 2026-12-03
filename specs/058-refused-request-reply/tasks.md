# Tasks: A refused coder mention or human feedback answers on the PR

**Input**: spec.md, plan.md, research.md, constitution. No declared extra inputs (no inputs.json).
**Delivery**: one story (US1), one PR in `autop-dev/atc` against `main`. Paths are relative to the atc repository root. Tests are written with the implementation and run once the story and its self-review fixes are complete, before the PR.

## Story size budgets

Count added + deleted nonblank production lines; exclude comments, docstrings, docs and tests. Ranges are reviewed estimates against atc main `1bcb0963f71560d223acdacc18d4caa1b2b88401`, not measurements. A replaced line counts twice.

| Story | Repo/file | Estimate | Evidence / assumptions |
|---|---|---|---|
| US1 | atc/atc/flows/intake.py | 4–7 | `Work.job` signature gains `on_refusal`; one call in the `except Rejected` branch; `Callable` is already imported. |
| US1 | atc/atc/flows/intake_pr.py | 40–65 | `REQUEST_REFUSED`, `SILENT_REFUSALS`, `REASON_MAX` (~8–12); `_trigger` (~8–10); `_refuse_request` with the silent check, redaction, token, `planned("comment_once", …)` and two notes (~18–26); wiring of three `w.job` calls with `on_refusal` closures (~8–14); `redact_text` import (+1). |

US1 combined: 44–72 production lines; **upper bound <= 80** (<= 300). Nine tasks (<= 12).
Excluded test work (still required): `tests/test_request_refusals.py` (new) or additions to `tests/test_review_mentions.py` and `tests/test_intake.py`; fixture reuse from `tests/test_followup_spec.py`.

## Phase 1: US1 — A refused explicit request is answered once (P1, atc)

**Goal**: every refused human request on a PR outside the silent set gets exactly one Autop reply; bots, holds, closed PRs, vanished triggers and the plane's own comments get none; redelivery never duplicates.
**Independent test**: `.venv/bin/pytest -v tests/test_request_refusals.py tests/test_review_mentions.py tests/test_intake.py` against a disposable database, after the full gates.

- [ ] T001 [US1] In atc/atc/flows/intake.py extend `Work.job` with `on_refusal: Callable[[str], None] | None = None` and call it with the `Rejected` text after the existing note; keep the `bool` return and every existing caller unchanged (FR-001, FR-002, FR-008).
- [ ] T002 [US1] In atc/atc/flows/intake_pr.py add `REQUEST_REFUSED`, `SILENT_REFUSALS = ("automation hold (", "is not open", "does not exist", "is not on PR")`, `REASON_MAX = 500` and `_trigger(comment_id, comment_kind, review_id)` returning the trigger id (`comment-<id>` / `inline-<id>` / `review-<id>`), the word for the reply and the GitHub URL fragment (FR-003, FR-006).
- [ ] T003 [US1] In the same file add `_refuse_request(w, d, pr, login, trigger, what, fragment, reason)`: a silent-set match notes "refused silently" and returns; otherwise plan one `comment_once` under `intake:<delivery>` with dedup `request-refused:{repo_id}#{pr}:{trigger}`, token `<!-- autop-request-refused trigger={trigger} -->`, body `MARKER`, token and `REQUEST_REFUSED` filled with the login (no `@`), the PR link with the fragment, `redact_text(reason, max_len=REASON_MAX)` and the coder handle; note "replied" (FR-003, FR-004, FR-006, FR-007, FR-008).
- [ ] T004 [US1] Wire the callback: in `coder_mention_job` pass `on_refusal` built from the surface (`pull_request_review` → review, `review` → inline, else comment); in `dispatch_review` pass it on the formal-review `w.job` only when `login != reviewer` and on the comment `w.job` (FR-001, FR-002, FR-005).
- [ ] T005 [US1] Tests in atc/tests/test_request_refusals.py (new; fixtures composed from `tests/test_followup_spec.py`'s pinned world and `tests/test_review_mentions.py`'s payload helpers): `a_refused_command_replies_once_on_the_pr` (S1: one ATC comment with marker, token `trigger=comment-<id>`, login, link, the spec error text, the handle; no job; outcome notes refusal and reply) and `refused_human_feedback_replies_with_its_trigger` for a conversation comment, an inline comment and a formal review (S2).
- [ ] T006 [US1] Tests `redelivery_posts_no_second_reply` (S3: same payload with a new delivery id → one `plane_actions` row for the dedup key, one comment after `run_actions`) and `the_reply_never_triggers_a_job` (S7: deliver the posted reply as an `issue_comment` by the ATC bot → note "bot author" or marker, no job, no new action).
- [ ] T007 [US1] Tests `bot_rounds_and_suggestions_get_no_reply` (S4: a Reviewer App review with no BLOCKING finding; a bot suggestion comment) and `held_closed_or_vanished_triggers_stay_silent` (S5: `needs-human` on the live PR but not in the payload; a closed PR for human feedback; a comment id GitHub answers 404) asserting no `request-refused` comment and the "refused silently" note.
- [ ] T008 [US1] Tests `the_reason_is_redacted_and_clipped` (S6: monkeypatch `atc.flows.followups.build` to raise `Rejected` carrying a `ghs_` token, a `?access_token=` URL and 2,000 characters → the posted reason has neither and is at most 500 characters) and `fork_reviewer_and_route_refusals_reply` (S8: a fork head for human feedback; the Reviewer App absent from the repository's installation; a project config whose `address_review` route is refused → each one reply naming its reason).
- [ ] T009 [US1] Self-review the diff: the callback fires only after every intake gate and only for a human actor; the reply carries `MARKER` and the token; dedup and token derive from repository id, PR and trigger only; `redact_text` applied; no `@` before the login; `GitHubError`/`GitHubUnavailable` paths unchanged; no issue-side wiring. Then run the atc gates once, each in the foreground with visible output (`.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `.venv/bin/pytest -v` with a disposable PostgreSQL, `docker compose -f deploy/compose.yml --env-file deploy/.env --profile prod config -q`), and open one PR against `main` whose body names control `specs/058-refused-request-reply/DECISIONS.md`, lists the silent set, states the issue-side follow-up and that the main merge deploys under D90.

## Required gates and runtime

| Repo | Gate | Command | Observed runtime |
|---|---|---|---|
| atc | Lint/format | `.venv/bin/ruff format --check .`; `.venv/bin/ruff check .` | seconds |
| atc | Tests | `.venv/bin/pytest -v` (disposable PostgreSQL; includes the secret-canary suite) | CPU-bound, ~0.5 s CPU per test; ~1.5 min on four local xdist workers per AGENTS.md; PR CI sharded (spec 043); exact wall clock on the runner unknown |
| atc | Other | `docker compose -f deploy/compose.yml --env-file deploy/.env --profile prod config -q` | seconds |

Headroom: a small intake change; the suite's runtime is unchanged within noise; implementation, review and publication fit the implement route's default deadline. No gate is skipped or timeout raised.

## Dependencies and delivery

One plain issue in `autop-dev/atc`, P1, fix; PR targets `main`. No blockers, no epic, no human task, no runner or web change. Independent of spec 057 (which removes the refusal seen on #392; this story makes any refusal visible). Follow-up (not filed here): wire `on_refusal` for issue-side mentions and `address_issue_comment` in `atc/flows/intake.py` / `issue_mention.py`.
