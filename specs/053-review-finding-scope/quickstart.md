# Validation guide

Implement each story in its repository worktree from `epic/053-review-finding-scope`, never in the authoring checkout. Read the repository's AGENTS.md and the pinned spec/plan/tasks. Complete code, acceptance coverage and self-review before running gates.

US1: render `rubric_for("blocking")`, `rubric_for("should")`, `review_instructions()` and `PRE_REVIEW_INSTRUCTIONS`; assert the three scope sentences and the cited-decline sentence; parse a verdict whose mechanism demand is an `OUT-OF-SCOPE:` line.

US2: with a disposable local repository, grow a fake repair past and under a packet-stated bound; assert no push argv and the outcome fields when over, the ordinary push when under, and 300 when the issue body has no `## Size budget`.

US3: with the API harness and fake GitHub, cap a draft after six rounds whose last verdict recorded two BLOCKING lines and read the hand-off comment; deliver a Reviewer App review that brings the non-approving count to two and assert the escalation and the absence of an `address_review` job; mention `@autop-reviewer` as a write-access member and assert the forced review.

Run each gate separately in the foreground:

```sh
# runner
.venv/bin/ruff format --check .
.venv/bin/ruff check .
.venv/bin/pytest -v
# atc
.venv/bin/ruff format --check .
.venv/bin/ruff check .
.venv/bin/pytest -v
docker compose -f deploy/compose.yml --env-file deploy/.env --profile prod config -q
```

No UI, no screenshots, no live GitHub.
