# Quickstart: Configurable PR feedback sources

**Both stories (atc)**: `python3.13 -m venv .venv && .venv/bin/pip install -q -r requirements.txt -r requirements-dev.txt`; a disposable PostgreSQL 17 on a free local port (`docker run -d --rm -e POSTGRES_USER=atc -e POSTGRES_PASSWORD=atc -e POSTGRES_DB=atc -p 127.0.0.1:5439:5432 postgres:17`), `ATC_TEST_DATABASE_URL=postgresql://atc:atc@127.0.0.1:5439/atc`. Story PRs branch from and target `epic/070-pr-feedback-sources`.

## US1 — the object and the human gate

Implement in the order of plan.md §Design US1: validator and constants (`policy.limits` is the model), `ProjectConfig` field and accessors, starter, the `humans` gate in `dispatch_review`, the payload field.

1. **Compatibility (S1.1)**: run `pytest -v tests/test_review_mentions.py tests/test_review_terminal.py tests/test_issue_mention.py tests/test_projectconfig.py` before touching any test; everything passes with the defaults.
2. **Validator (S1.3)**: `pytest -v tests/test_projectconfig.py -k feedback` — the problem table (object, unknown key, enum, map shape, foreign repo, bad login, wildcard login, range, bool), lower-casing and de-duplication, `feedback_bots_for` union of `*` and the repo.
3. **Round trip and payload (S1.2, S1.3)**: `pytest -v tests/test_api_v1.py -k feedback` — PATCH stores the object unchanged, the payload reads the effective values, each invalid variant answers 422 naming the key.
4. **Human gate (S1.4–S1.6)**: `pytest -v tests/test_review_mentions.py tests/test_review_feedback.py -k "humans or standing"` — CONTRIBUTOR feedback builds a job under `any` and is refused under `write`; MEMBER feedback is refused under `none` with the new note while `@autop-coder` and `@autop-reviewer` still work and the terminal tuple still clears; mentions without write standing stay refused under `any`.
5. **Starter (S1.7)**: `pytest -v tests/test_project_starter.py`.

## US2 — external reviewer bots

Implement in the order of plan.md §Design US2: `pulls.review_comments`, `mention_context.inline_digest`, the builder branch, the intake flag and gates, `_external_review` and `_external_cap`, then the fake's route.

1. **Digest (S2.1)**: `pytest -v tests/test_mention_context.py -k inline_digest` — header, anchors (range, outdated), fenced hunks, bodies, listing order, replies excluded; bounding drops hunks last-first then comments from the end and keeps the first anchor and body.
2. **Builder (S2.1, S2.4, S2.8)**: `pytest -v tests/test_review_jobs.py -k external` — the packet fields and key; `approved`/no-comment refusal; `changes_requested` body-only; 404 wording; non-bot login refusal.
3. **Intake (S2.1–S2.7)**: `pytest -v tests/test_review_external.py` — the Copilot-shaped review builds one job; inline-comment and conversation deliveries note and build nothing; an unlisted bot or another repo's list stays "bot author"; hold labels, missing `autop` label and a consumed id apply first; the third qualifying review on one head escalates `external-review-round-cap` and a moved head restarts; a successful run consumes the review id.
4. **Full gates** once everything is ready: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `.venv/bin/pytest -v`, `docker compose -f deploy/compose.yml --env-file deploy/.env --profile prod config -q`.

## Production check after release

In the console, Project Settings → configuration: add `"feedback": {"bots": {"*": ["copilot-pull-request-reviewer[bot]"]}}` inside `review` and save; the project payload shows `feedback` with `humans` `write`, the list, and `max_rounds_per_head` 2. On the next Autop PR that Copilot reviews with inline comments, the delivery log shows `queued address_review <repo>#<n>` for the `pull_request_review` delivery and "external reviewer inline comment — carried by its review" for each inline comment, and the Coder's run addresses the comments. Saving `"humans": "all"` is refused with the key named. No runner upgrade is involved.
