# Implementation Plan: Spec pin resolves against the project's control repo by id

**Branch**: `057-spec-pin-control-repo-id` | **Date**: 2026-10-22 | **Spec**: [spec.md](spec.md)
**Delivery**: one story, one PR in `autop-dev/atc` against `main`. No epic, no integration branch. Repository inference: every changed line is in `atc/flows` and `atc/github` (the plane resolves the pin; the runner only stages what the packet carries).

## Summary

Make the pin's repository part optional and, when present, an assertion compared by GitHub's numeric repository id against `projects.control_repo_id`, with files always read from the configured control repository. One new bounded GitHub read (`queries.repository_id`), used only for a full form whose name differs from the control repository's current name. Every spec validation and message is otherwise unchanged; every caller passes the id.

## Technical Context

- Python 3.13, FastAPI, psycopg 3, PostgreSQL 17, pytest with the fake GitHub transport (`tests/fakegithub.py` and mixins) and a disposable database (`ATC_TEST_DATABASE_URL`).
- Inspected revision: `autop-dev/atc` main `1bcb0963f71560d223acdacc18d4caa1b2b88401`. Files: `atc/flows/implement.py` (488 lines), `atc/github/queries.py` (336), `atc/flows/review.py` (509), `atc/flows/pr_jobs.py` (563), `atc/flows/human_followup_context.py` (249), `atc/flows/human_followup_jobs.py`; tests `tests/test_implement_jobs.py`, `tests/test_followup_spec.py`, `tests/test_human_followup_context.py`, `tests/fake_contents.py`.
- Storage: no schema change. Wire: no packet shape change (`spec`, `spec_error`, `ref_line` keep their keys and types); no protocol bump.
- Research: [research.md](research.md) (storage, caller inventory, GitHub redirect shape, fixtures). No data-model.md or quickstart.md: the only entity is the existing pin, and the quickstart is the test suite named below.

## Constitution Check

PASS before and after design.
- I (tenancy, organisation boundaries): the comparison binds the pin to the project's own `control_repo_id`; the repository read uses the ATC installation on the project's organisation, as every spec read does; a repository that installation cannot see is 404 and refused.
- II (credentials): nothing new crosses the protocol; the packet carries the same spec object.
- IV (trusted intake, bounded execution): the issue body still cannot make the plane fetch from an arbitrary repository (FR-003); unknown is refused, never passed (FR-005).
- V (core semantics): the core's guard "spec only from the control repo" is kept; what changes is how the control repo is recognised (short form; name or id). Recorded in DECISIONS.md with the rejected alternatives, as the invariant requires.

## Design

### `atc/flows/implement.py`

- `SPEC_LINE_RE`: `^Spec:\s*(?:(?P<owner>[A-Za-z0-9_.-]+)/(?P<repo>[A-Za-z0-9_.-]+))?@(?P<sha>[0-9a-fA-F]{40}):(?P<path>[^\s#]+\.md)#user-story-(?P<story>\d+)\s*$`. `human_followup_context._spec` keeps appending `#user-story-0` to anchor-less epic pins before matching, so its tolerance is unchanged.
- `resolve_spec(svc, installation_id, control_repo, body, *, control_repo_id: int | None = None, with_inputs=False, spec_only=False)`:
  1. no match → `(None, "")` as today;
  2. `named = f"{owner}/{repo}"` when the group matched, else `None`;
  3. `named is None` or `named.lower() == control_repo.lower()` → match, no read;
  4. otherwise, `control_repo_id is None` → refuse with the existing "not this project's control repo" text (a caller that cannot name the id gets today's rule); else `found = queries.repository_id(svc.apps, svc.github, installation_id, named)`: `found == control_repo_id` → match; `found is None` or another id → the existing text; `GitHubError` (not `GitHubUnavailable`) → `(None, f"the Spec: line's repository could not be verified (GitHub answered {status})")`; `GitHubUnavailable` propagates (an outage is not a bad spec, the pattern the inputs read already follows);
  5. `ref_line = f"Spec: {control_repo}@{sha.lower()}:{path}#user-story-{story}"` (canonical, FR-004); the path check and every `queries.repo_file` / `repo_bytes` call use `control_repo`, never `named` (FR-003).
- `followup_spec(..., control_repo_id: int | None = None, body=None)` passes it through. `build_job` passes `project.control_repo_id`.

### `atc/github/queries.py`

- `repository_id(apps, client, atc_installation_id, repo) -> int | None`: `client.request("GET", f"/repos/{repo}", what="GET /repos/{repo}", bearer=token, ok=(200, 301))`; 200 → `body["id"]` as `int` (missing or non-int → `GitHubError(200, what + " (no id)")`); 301 → `re.search(r"/repositories/(\d+)", location or body url)` (none → `GitHubError(301, what + " (no target id)")`); `GitHubError` with status 404 → `None`; everything else re-raised. Bounded: one request, JSON parsed through the existing `_json` helper.

### Callers

- `atc/flows/review.py` `Reads.pr_spec` and `Reads.spec_block`: pass `control_repo_id=self.project.control_repo_id`.
- `atc/flows/pr_jobs.py` `build_issue_comment_job`: pass `control_repo_id=reads.project.control_repo_id`.
- `atc/flows/human_followup_context.py`: `build_context(..., control_repo_id: int | None = None, ...)` → `_build` → `_spec`; `atc/flows/human_followup_jobs.py` passes `project.control_repo_id` where it already selects the control row.

### Tests (`tests/`)

- `fake_contents.py` `_repo_meta`: include `"id"`; new `repo_moved: dict[str, int]` on `FakeGitHub.__init__` answering `301` with `Location: {API}/repositories/{id}` for a moved name before the authorisation check; `repo_meta_errors: dict[str, int]` to answer a status (the 403 case).
- `test_implement_jobs.py`: S1 (short form builds, `ref_line` canonical, `spec.files` equal to the full form's), S2 (no `/repos/acme/control` bare read for the current name), S3 (old name → one bare read, no content read of it, files from `acme/control`), S4 (another id or 404 → existing message, no content read; extends `test_a_spec_line_naming_another_repo_is_never_fetched`), S5 (403 → "could not verify" with the status), S6 (short form with a dot-segment path, a 39-char sha, an unreachable `spec.md`, a bad `inputs.json` → the existing messages).
- `test_followup_spec.py`: S3 and S4 for the six follow-up kinds (parametrised like `test_a_spec_error_refuses_the_followup_with_implements_text`); the reviewer anchor (`spec_block`) for a short-form pin.
- `test_human_followup_context.py`: the `invalid-pin` case still refuses; a short-form epic pin resolves.

## Contracts and consumers

- `Spec:` line grammar (an input contract, read by the plane and written by the `autop` CLI and the console chat): the short form is added; the full form is unchanged and remains what the CLI and the chat write. The public skills (`autop-add-issue`) describe the line as optional full form; a docs follow-up may mention the short form once this ships (not part of this story).
- Packet `spec.ref_line`: same key and shape; its repository part is now always the control repository's current name. The runner displays it and copies the issue's own line into PR bodies; no runner change.
- No API, SQL, label, board or protocol change.

## Verification and runtime

atc gates, run once after implementation and self-review, each in the foreground: `.venv/bin/ruff format --check .`; `.venv/bin/ruff check .`; `.venv/bin/pytest -v` with a disposable PostgreSQL (`ATC_TEST_DATABASE_URL`); `docker compose -f deploy/compose.yml --env-file deploy/.env --profile prod config -q`; the secret-canary suite (part of pytest). Observed runtime: the full suite is CPU-bound at about 0.5 s CPU per test, roughly 1.5 min on four xdist workers locally per `AGENTS.md`, and sharded in CI (spec 043); the exact wall clock on the implementing runner is unknown. Twelve to fifteen new tests add well under a minute. No UI, no screenshots, no deploy step beyond the D90 main deploy, which the PR body states.

## Rollout

Additive. Existing full-form pins with the current name behave identically; pins with an old name start resolving; new issues may use either form. Deploys with the next atc main release (D90).
