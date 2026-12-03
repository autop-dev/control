# Tasks: Spec pin resolves against the project's control repo by id

**Input**: spec.md, plan.md, research.md, constitution. No declared extra inputs (no inputs.json).
**Delivery**: one story (US1), one PR in `autop-dev/atc` against `main`. Paths are relative to the atc repository root. Tests are written with the implementation and run once the story and its self-review fixes are complete, before the PR.

## Story size budgets

Count added + deleted nonblank production lines; exclude comments, docstrings, docs and tests. Ranges are reviewed estimates against atc main `1bcb0963f71560d223acdacc18d4caa1b2b88401`, not measurements. A replaced line counts twice.

| Story | Repo/file | Estimate | Evidence / assumptions |
|---|---|---|---|
| US1 | atc/atc/flows/implement.py | 30–50 | `SPEC_LINE_RE` rewritten (2 lines → ~4 counted); `resolve_spec`: new kwarg, named/match block with the id lookup and its two error texts (~15–25), `ref_line` from `control_repo`, four fetch calls switched from `owner_repo` to `control_repo` (~8 counted); `followup_spec` kwarg and pass-through (~3); `build_job` call (+1). |
| US1 | atc/atc/github/queries.py | 20–30 | `repository_id`: one request with `ok=(200, 301)`, id from body or redirect target, 404 → None, `re` import if absent. |
| US1 | atc/atc/flows/review.py | 2–4 | `Reads.pr_spec` and `Reads.spec_block` pass `control_repo_id=self.project.control_repo_id`. |
| US1 | atc/atc/flows/pr_jobs.py | 1–2 | `build_issue_comment_job` passes the id. |
| US1 | atc/atc/flows/human_followup_context.py | 4–8 | `build_context`, `_build`, `_spec` gain and pass `control_repo_id`. |
| US1 | atc/atc/flows/human_followup_jobs.py | 1–2 | passes `project.control_repo_id` to `build_context`. |

US1 combined: 58–96 production lines; **upper bound <= 100** (<= 300). Nine tasks (<= 12).
Excluded test work (still required): `tests/fake_contents.py` (`id` in `_repo_meta`, `repo_moved`, `repo_meta_errors`), `tests/fakegithub.py` (two new state maps), `tests/test_implement_jobs.py`, `tests/test_followup_spec.py`, `tests/test_human_followup_context.py`.

## Phase 1: US1 — Pin repository by id or omission (P1, atc)

**Goal**: a short pin or a pin under the control repository's old name resolves; a foreign repository still refuses; nothing is fetched from a body-supplied name.
**Independent test**: `.venv/bin/pytest -v tests/test_implement_jobs.py tests/test_followup_spec.py tests/test_human_followup_context.py` against a disposable database, after the full gates.

- [ ] T001 [US1] In atc/atc/github/queries.py add `repository_id(apps, client, atc_installation_id, repo) -> int | None`: `GET /repos/{repo}` with the ATC installation token and `ok=(200, 301)`; `id` from the 200 body, or from the `/repositories/(\d+)` target of a 301's `Location` or body `url`; 404 → `None`; a 200/301 without a parsable id raises `GitHubError(status, what)`; other errors propagate (FR-002, FR-005).
- [ ] T002 [US1] In atc/atc/flows/implement.py make `SPEC_LINE_RE`'s `owner/repo` group optional (FR-001) and extend `resolve_spec` with `control_repo_id: int | None = None`: match on omission or a case-insensitive name match without a read; otherwise compare `repository_id(...)` with `control_repo_id` (None id → today's refusal without a read); refuse with the existing text on `None`/another id and with "the Spec: line's repository could not be verified (GitHub answered N)" on a non-404 `GitHubError`; let `GitHubUnavailable` propagate (FR-002, FR-005).
- [ ] T003 [US1] In the same function build `ref_line` from `control_repo` and read `spec.md`, `plan.md`, `tasks.md`, the constitution and the declared inputs from `control_repo`, never from the matched name (FR-003, FR-004); extend `followup_spec` with the `control_repo_id` kwarg and pass it; pass `project.control_repo_id` in `build_job`.
- [ ] T004 [US1] Pass `control_repo_id` from every other caller: atc/atc/flows/review.py `Reads.pr_spec` and `Reads.spec_block` (`self.project.control_repo_id`); atc/atc/flows/pr_jobs.py `build_issue_comment_job` (`reads.project.control_repo_id`); atc/atc/flows/human_followup_context.py `build_context` → `_build` → `_spec`; atc/atc/flows/human_followup_jobs.py at its `build_context` call (FR-006).
- [ ] T005 [US1] Test fixtures in atc/tests/fake_contents.py and atc/tests/fakegithub.py: `_repo_meta` answers the installed repository's `id`; `repo_moved: dict[str, int]` answers a moved name with `301` and `Location: {API}/repositories/{id}` before the authorisation check; `repo_meta_errors: dict[str, int]` answers a status for a name.
- [ ] T006 [US1] Tests in atc/tests/test_implement_jobs.py: `a_short_pin_resolves_against_the_control_repo` (S1: files, story, canonical `ref_line`, `spec_error == ""`, no bare `/repos/acme/control` read), `the_current_name_needs_no_repository_read` (S2), `an_old_control_repo_name_resolves_by_id` (S3: exactly one `GET /repos/old-owner/control`, no `/repos/old-owner/control/contents/` read, files from `acme/control`), `another_repository_id_or_404_is_refused` (S4, extending `test_a_spec_line_naming_another_repo_is_never_fetched`), `a_refused_repository_read_cannot_verify` (S5: 403 → message with the status), `short_pin_validation_messages_are_unchanged` (S6: dot-segment path, 39-hex sha, unreachable `spec.md`, bad `inputs.json`).
- [ ] T007 [US1] Tests in atc/tests/test_followup_spec.py: `an_old_control_repo_name_builds_every_followup` and `a_foreign_repository_refuses_every_followup_with_implements_text` parametrised over the six kinds (S3, S4); `the_reviewer_anchor_accepts_a_short_pin` (the `spec_block` anchor for a short form); in atc/tests/test_human_followup_context.py `a_short_form_epic_pin_resolves` and the existing `invalid-pin` case kept (S3, S6).
- [ ] T008 [US1] Self-review the diff: no fetch uses the body-supplied name (grep `owner_repo` in `resolve_spec`); the repository read is the only new request and runs only on a differing full-form name; `GitHubUnavailable` still propagates; the two refusal texts carry no URL, token or payload; every caller passes the id; the regex still rejects a path with whitespace or `#` and a sha that is not 40 hex characters.
- [ ] T009 [US1] Run the atc gates once, each in the foreground with visible output: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `.venv/bin/pytest -v` with a disposable PostgreSQL, `docker compose -f deploy/compose.yml --env-file deploy/.env --profile prod config -q`; open one PR against `main` whose body names the core-guard decision (control `specs/057-spec-pin-control-repo-id/DECISIONS.md`) and states that the main merge deploys under D90.

## Required gates and runtime

| Repo | Gate | Command | Observed runtime |
|---|---|---|---|
| atc | Lint/format | `.venv/bin/ruff format --check .`; `.venv/bin/ruff check .` | seconds |
| atc | Tests | `.venv/bin/pytest -v` (disposable PostgreSQL; includes the secret-canary suite) | CPU-bound, ~0.5 s CPU per test; ~1.5 min on four local xdist workers per AGENTS.md; CI sharded (spec 043); exact wall clock on the runner unknown |
| atc | Other | `docker compose -f deploy/compose.yml --env-file deploy/.env --profile prod config -q` | seconds |

Headroom: the change is small and the suite's runtime is unchanged within noise; implementation, review and publication fit the implement route's default deadline. No gate is skipped or timeout raised.

## Dependencies and delivery

One plain issue in `autop-dev/atc`, P1, label `fix`-type work; PR targets `main`. No blockers, no epic, no human task, no runner or web change. Spec 058 (a refused request answers on the PR) is independent: it makes refusals visible; this story removes the refusal's cause.
