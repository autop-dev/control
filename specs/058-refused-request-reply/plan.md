# Implementation Plan: A refused coder mention or human feedback answers on the PR

**Branch**: `058-refused-request-reply` | **Date**: 2026-10-22 | **Spec**: [spec.md](spec.md)
**Delivery**: one story, one PR in `autop-dev/atc` against `main`. No epic, no integration branch. Repository inference: the refusal and the existing refusal comments both live in `atc/flows/intake*.py`; no runner, web or protocol change.

## Summary

Give `Work.job` an optional refusal callback, and have the PR intake use it for the two explicit human request paths (coder mention or `/autop`; write-standing feedback) to plan one `comment_once` reply per (PR, trigger), with the same outbox mechanics as the existing mention refusals, a small silent set, and a redacted, clipped reason. No schema, API or wire change.

## Technical Context

- Python 3.13, FastAPI, psycopg 3, PostgreSQL 17; pytest with the fake GitHub transport and a disposable database; the plane-actions loop is driven in tests by `world.run_actions()`.
- Inspected revision: `autop-dev/atc` main `1bcb0963f71560d223acdacc18d4caa1b2b88401`. Files: `atc/flows/intake.py` (956 lines; `Work.job` 127–144), `atc/flows/intake_pr.py` (594; `dispatch_review` 174–330, `coder_mention_job` 348–390, `_refuse_mention` 393–410), `atc/flows/pr_jobs.py` (refusal texts, read-only here), `atc/redact.py` (`redact_text`), `atc/store/actions.py` (`plan` dedup), `atc/actions.py` (`_comment_once`); tests `tests/test_intake.py`, `tests/test_review_mentions.py`, `tests/test_followup_spec.py`.
- Research: [research.md](research.md) (refusal inventory with the reply/silent decision per text, outbox mechanics, redaction, link shapes). No data-model.md or quickstart.md: the only entity is an outbox action of an existing kind, and the quickstart is the test suite below.

## Constitution Check

PASS before and after design.
- III (durable state, fenced mutations): the reply is a plane action planned in the delivery's transaction; idempotency is the outbox dedup key plus the `comment_once` token on GitHub; no in-memory state. Plane actions are not leased runner work; the pattern is the existing `_refuse_mention`.
- IV (trusted intake, bounded execution): the reply is planned only after every intake gate has passed and only for a human actor; bots and the plane's own marker are filtered before any reply; the reply itself carries the marker and is authored by the ATC bot, so it cannot re-enter.
- II (credentials, secrets): the reason text is the plane's own `Rejected` string, passed through `redact_text` and clipped; the links are public URL shapes. No payload, token or authenticated URL.
- V (core semantics): the core posted refusal comments for intake-time mention refusals only; builder refusals were notes. Extending the reply to builder refusals is a divergence recorded in DECISIONS.md with the rejected alternatives.

## Design

### `atc/flows/intake.py`

- `Work.job(self, spec, *, after=None, on_refusal: Callable[[str], None] | None = None) -> bool`: in the `except Rejected` branch, after `self.note(...)`, call `on_refusal(str(exc))` when given. Nothing else changes; every existing caller is unaffected.

### `atc/flows/intake_pr.py`

- Constants: `REQUEST_REFUSED = "Autop: the {what} by {login} ({url}) was not started: {reason} Fix the cause, then ask again with `@{handle}` or `/autop`."` (final wording may vary; the tests assert the login, the link, the reason and the handle); `SILENT_REFUSALS = ("automation hold (", "is not open", "does not exist", "is not on PR")`; `REASON_MAX = 500`.
- `_trigger(comment_id, comment_kind, review_id) -> tuple[str, str, str]`: `("comment-<id>", "comment", "#issuecomment-<id>")`, `("inline-<id>", "review comment", "#discussion_r<id>")` or `("review-<id>", "review", "#pullrequestreview-<id>")`.
- `_refuse_request(w, d, pr, login, trigger, what, fragment, reason) -> None`: if `reason` starts with (or contains) a `SILENT_REFUSALS` entry → `w.note(f"request {trigger} on PR #{pr} refused silently")` and return; else `text = redact_text(reason, max_len=REASON_MAX)`, `token = f"<!-- autop-request-refused trigger={trigger} -->"`, `w.act(f"intake:{d.delivery}", [planned("comment_once", f"request-refused:{w.repo_id}#{pr}:{trigger}", w.repo_id, pr, body=f"{MARKER}\n{token}\n{REQUEST_REFUSED.format(...)}", token=token)])`, `w.note(f"request {trigger} on PR #{pr} refused — replied")`.
- Wiring: in `coder_mention_job`, the final `w.job(...)` gets `on_refusal=lambda reason: _refuse_request(w, d, pr, login, *_trigger(...), reason)`; in `dispatch_review`, the two `w.job(...)` calls (formal review, comment) get the same when `login != reviewer` (the reviewer-bot round keeps its note-only behaviour; the earlier gates already excluded every other bot). The `url` is `https://github.com/{w.repo}/pull/{pr}{fragment}`.

### Tests (`tests/`)

- A fixture (in `tests/test_review_mentions.py` or a new `tests/test_request_refusals.py`) composing the pinned world of `test_followup_spec.py` (issue 7 with a foreign `Spec:` pin; PR 12 closing it, reactive, open) with the mention payloads of `test_review_mentions.py`.
- S1 `a_refused_command_replies_once_on_the_pr`, S2 `refused_human_feedback_replies_with_its_trigger` (comment, inline and review variants), S3 `redelivery_posts_no_second_reply` (same payload, new delivery id; assert one outbox row for the dedup key and one comment), S4 `bot_rounds_and_suggestions_get_no_reply`, S5 `held_closed_or_vanished_triggers_stay_silent` (live PR with `needs-human` not in the payload; a closed PR for feedback; a 404 comment), S6 `the_reason_is_redacted_and_clipped` (monkeypatch `followups.build` to raise `Rejected` with a `ghs_…` token, a `?access_token=` URL and 2,000 characters), S7 `the_reply_never_triggers_a_job` (deliver the posted reply as an `issue_comment` by the ATC bot), S8 `fork_reviewer_and_route_refusals_reply` (fork head for feedback; Reviewer App not installed on the repo; a project config whose `address_review` route is refused).

## Contracts and consumers

- GitHub comment contract: a new one-time comment shape on PRs with token `<!-- autop-request-refused trigger=… -->`; consumers are humans and the plane's own marker filter. Nothing parses it.
- Delivery outcome text: gains "replied" / "refused silently" wording after the existing refusal note; the console shows delivery notes as free text.
- No API, SQL, label, board, protocol or runner change. Issue-side paths are untouched (stated follow-up).

## Verification and runtime

atc gates, run once after implementation and self-review, each in the foreground: `.venv/bin/ruff format --check .`; `.venv/bin/ruff check .`; `.venv/bin/pytest -v` with a disposable PostgreSQL (`ATC_TEST_DATABASE_URL`; includes the secret-canary suite); `docker compose -f deploy/compose.yml --env-file deploy/.env --profile prod config -q`. Observed runtime: the suite is CPU-bound at about 0.5 s CPU per test, about 1.5 min on four local xdist workers per `AGENTS.md`, sharded in PR CI (spec 043); the wall clock on the implementing runner is unknown. About ten new tests add under a minute. No UI, no screenshots; the main merge deploys under D90, which the PR body states.

## Rollout

Additive. Existing intake behaviour is unchanged except that refused human requests now also plan one reply. Deploys with the next atc main release.
