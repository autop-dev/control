# Implementation Plan: Review finding scope

**Branch**: `053-review-finding-scope` | **Date**: 2026-10-20 | **Spec**: [spec.md](spec.md)
**Integration branches**: `epic/053-review-finding-scope` in `autop-dev/runner` (US1, US2) and `autop-dev/atc` (US3). Epic home: `autop-dev/atc`. Release order: runner → atc (no wire change; the order only keeps the runner's rubric ahead of the plane's new escalation).

## Summary

Three bounded stories. US1 changes reviewer prompt text on the runner. US2 adds a deterministic size guard and a decline instruction to the runner's two repair paths. US3 stores and quotes pre-review BLOCKING lines on the plane and escalates the last allowed PR-review round instead of repairing it. No protocol, schema or API change; one new field in an existing evidence map (US3).

## Technical Context

- Runner: Python 3.13, pytest; prompts in `autop_runner/executor/rubric.py` (`rubric_for`, `RUBRIC`), `review.py` (`review_instructions`, `PRE_REVIEW_INSTRUCTIONS`), repairs in `implement_pre_review.py` (`repair`, `gate`, `finish`) and `address_review.py` (`_run`); decline protocol `rubric.pre_review_decline_reason` / `completion_declines_all`; git helpers in `executor/gitops.py` (`sh`).
- Plane: Python 3.13, FastAPI, psycopg; `atc/flows/pre_review_cap.py` (`blocker_quote`, `handoff_body`, `NO_FINDINGS_LINE`), `gates.py` (`pre_review_gate`, `record_pre_review_*`, `counters.evidence`), `review_context.py` (`MAX_REVIEW_ATTEMPTS`, `reviewer_review_count`, `latest_reviewer_verdict`, `PRIOR_CONTEXT_MAX_BYTES`), `intake_pr.py` (`dispatch_review`), `intake_review.py` (`_review_refused`, the round-policy text), `outcomes.py` (`MAX_REVIEW_ATTEMPTS`).
- Size budget source: the issue body in the job packet; the section shape atc `authoring_validate.py` parses (`^## Size budget` to the next heading; "upper bound <=N").
- Source evidence: runner main `7639b2ec40d7298ec50289f0967ed658857cbf7d` and atc main `354a4e602d46fb75dd2c6619ca0f526b0ec010b7` at authoring time; the runner#116 timeline is on the PR. Inspected clones, not live claims.

## Constitution Check

Pre-design and post-design: PASS. No store, API or wire change beyond one key in an existing JSON evidence map (US3; no migration, no protocol bump). No credential crosses a boundary: the size guard reads the packet's issue body and runs `git diff --numstat` in the job's worktree. Review verdicts remain computed on the runner and posted by the plane (IV, V). Every GitHub mutation US3 adds is an existing planned action kind (`escalate`, `status`, `comment`) under the delivery's dedup. Decisions live in control.

## Design and sequence

### US1 — Rubric scope rule (runner)

Extend `rubric_for` with three sentences after the BLOCKING definition: the citation rule (an FR, SC, scenario, or a constitution principle with its sentence quoted), the out-of-scope rule (a requirement or mechanism the story does not name is an `OUT-OF-SCOPE:` line, never a finding), and the added-mechanism rule (judged against the diff's own claim or a cited sentence, never required to become stronger). Extend `review_instructions` scoped re-review wording with the cited-decline rule (FR-003). `PRE_REVIEW_INSTRUCTIONS` reuses `rubric.RUBRIC`, so it inherits the first two. The plane's `atc/flows/rubric.py` parser is untouched: `OUT-OF-SCOPE:` lines already parse as no finding. Byte-for-byte core parity (`rubric_for("blocking")` "is the core's text byte for byte") ends here; record it (DECISIONS.md).

### US2 — Repair decline rule and size guard (runner)

New `autop_runner/executor/size_budget.py`: `upper_bound(issue_body) -> int` (the `## Size budget` section, the first `upper bound <=N` or `<= N`; 300 when absent or unparsable), `production_lines(wt, base, env) -> int` (`git diff --numstat base...HEAD` restricted to production paths: exclude `tests/`, `docs/`, `*.md`, `*.txt`, `*.json`, `*.yml`, `*.yaml`, `*.toml`, `*.lock`, `*.svg`, `*.png`; count added plus deleted lines; subtract comment-only lines by reading the diff hunks for `#`, `//`, `/*` and `*` prefixes), and `over_budget(wt, base, issue_body, env) -> tuple[int, int] | None`.

`implement_pre_review.py`: the repair prompt gains the decline and budget sentences (FR-004). After a repair completes its gates and before the next review, `gate` measures the diff against the branch base (the merge-base with `origin/<base>` the implement flow already knows); over budget ends the sequence as `Approval(reason="repair over size budget: N > M")` with the measured values and no PR creation, and the local response records a decline for the findings of that round. `address_review.py`: the repair prompt gains the same sentences; after gates and before `git push`, the guard measures against the PR base; over budget skips the push, keeps the worktree, and reports `{"note": "repair over size budget", "lines": N, "bound": M, "findings": [...]}` plus the decline declaration the plane already parses from the coder's reply (`pre_review_decline_reason` / completion decline), so spec 045's arbitration or the human takes over.

### US3 — Hand-off quotes and last-round escalation (plane)

`gates.py`: when a pre-review verdict with blockers is recorded (the runner's `pre_review_outcome` report carries the BLOCKING lines), write `blocking` (redacted with `redact_text`, clipped to `PRIOR_CONTEXT_MAX_BYTES`) into the round counter's evidence beside `head`. `pre_review_cap.blocker_quote` reads that evidence first and falls back to PR reviews only when absent. `intake_pr.dispatch_review`: when the author is the reviewer bot and `reviewer_review_count` (counting this review) is at least `MAX_REVIEW_ATTEMPTS`, plan the round-policy escalation (`_review_refused`'s rounds-exhausted branch, extracted so both paths share it) for the current head instead of an `address_review` job. `intake_review._review_refused`: the policy text gains the mention and approval sentence (FR-009).

## Contracts and consumers

No wire message, API response or SQL schema changes. The evidence map is plane-internal JSON. Runner outcome dictionaries gain keys only inside the free-form `outcome` the plane already stores. No console change.

## Project Structure

Control: spec.md, plan.md, tasks.md, DECISIONS.md, research.md, data-model.md, quickstart.md, analysis.md, checklists. No extra task-bound inputs, so no inputs.json.

Runner existing files: `autop_runner/executor/rubric.py`, `review.py`, `implement_pre_review.py`, `address_review.py`; new: `autop_runner/executor/size_budget.py`; tests: `tests/test_rubric.py` (extend), `tests/test_review_instructions.py` (new or extend the existing review prompt test), `tests/test_size_budget.py` (new), `tests/test_implement_pre_review.py` and `tests/test_address_review.py` (extend).

Plane existing files: `atc/flows/gates.py`, `pre_review_cap.py`, `intake_pr.py`, `intake_review.py`; tests: `tests/test_pre_review_cap.py`, `tests/test_intake_pr_review.py` (or the existing intake review suite), `tests/test_gates.py` (extend).

## Verification and runtime

Runner gates: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `.venv/bin/pytest -v` (observed 19 min on a Mac, 8 min on Linux CI; runner-suite-wall-clock), `bash -n` and `shellcheck -S warning` on shell files (unchanged). Plane gates: ruff as above, `.venv/bin/pytest -v` with a disposable PostgreSQL, the compose config check, the secret-canary suite. Each story runs its repository's full gates once implementation and self-review are complete. No UI, so no screenshots.

## Rollout and complexity

runner US1 and US2 merge to `epic/053-review-finding-scope` in runner; atc US3 to the same-named branch in atc. Release runner first: its rubric text and guard are self-contained. atc's release changes only plane behaviour on already-recorded reviews. A runner version bump publishes under C40; say so in the release PR. No human task.
