# Research: Spec pin resolves against the project's control repo by id

Inspected read-only on 2026-10-22: `autop-dev/atc` main `1bcb0963f71560d223acdacc18d4caa1b2b88401`, `autop-dev/runner` main (CLI only).

## How the control repository is stored

- `projects.control_repo_id BIGINT REFERENCES github_repos(id)` (`db/migrations/0001_control_plane.sql`); `github_repos.id` is GitHub's numeric repository id (the intake upsert writes the webhook's `repository.id`).
- `atc/flows/intake.py` `repository_event`: on `renamed` / `transferred` it updates `github_repos.full_name` and `account_id` by id. So the plane's name of the control repository follows a transfer; issue bodies do not.
- Every caller derives the name with `implement._repo_name(svc, project.control_repo_id)` (one `SELECT full_name FROM github_repos WHERE id = %s`), then passes the *name* to `resolve_spec`. The id is one attribute away in every caller (`project.control_repo_id`, `reads.project.control_repo_id`).

## Every spec-line parser and caller on the plane

| Site | Role | Change |
|---|---|---|
| `atc/flows/implement.py` `SPEC_LINE_RE` | the one regex (`human_followup_context` reuses it; `runner/autop_runner/issues.py` mirrors it for the CLI) | optional `owner/repo` group |
| `implement.resolve_spec` | parse, guard, fetch `spec.md`/`plan.md`/`tasks.md`/constitution/inputs | id compare, fetch from the control repo's name, canonical `ref_line` |
| `implement.followup_spec` | the follow-up jobs' spec from the worked issue's current pin | pass `control_repo_id` through |
| `implement.build_job` | implement packet (`spec`, `spec_error`) | pass `project.control_repo_id` |
| `atc/flows/review.py` `Reads.pr_spec`, `Reads.spec_block` | follow-up jobs' spec (refuses) and the reviewer's best-effort anchor | pass `self.project.control_repo_id` |
| `atc/flows/pr_jobs.py` `build_issue_comment_job` | `address_issue_comment` spec via `followup_spec` | pass `reads.project.control_repo_id` |
| `atc/flows/human_followup_context.py` `_spec` ← `_build` ← `build_context` ← `human_followup_jobs` | an epic's pin for the post-release analysis (anchor optional, `spec_only=True`) | thread `control_repo_id` from the caller, which already selects the control row by `project.control_repo_id` |
| `atc/flows/sweep.py`, `boardrules.py` | no spec parsing (verified by grep) | none |
| `atc/flows/authoring_filing.py`, `authoring_validate.pin_errors`, `store/authoring.py` `spec_pin` | the console chat's proposal pin (`repo@sha:path`), validated by name against the control repo at proposal time and written with the current name | none (out of scope; a proposal is never an old name) |

## GitHub repository read

- `atc/github/client.py` builds its httpx client with `follow_redirects=False`; `request(..., ok=(200, 201, 204))` raises `GitHubError(status)` for any other status (5xx → `GitHubUnavailable`).
- `atc/github/contents.py` `live_repo` already does `GET /repos/{repo}` (visibility and default branch for the audit report) with a Coder token; the fake serves it in `tests/fake_contents.py` `_repo_meta` (`full_name`, `private`, `default_branch`; no `id` yet).
- GitHub REST answers a renamed or transferred repository's old name with `301 Moved Permanently`, `Location: https://api.github.com/repositories/<id>`, body `{"message": "Moved Permanently", "url": "https://api.github.com/repositories/<id>"}`. With `follow_redirects=False` the 301 is the response; passing `ok=(200, 301)` lets the caller read the id from the redirect target without following it. A 404 means the token's installation cannot see such a repository.
- Decision: a new `atc/github/queries.repository_id(apps, client, installation_id, repo) -> int | None` using the ATC installation token (every other spec read uses it): 200 → `int(body["id"])`; 301 → the id parsed from `Location` or body `url` (`/repositories/(\d+)`); 404 → `None`; a 200/301 without a parsable id → `GitHubError(status, what)`; anything else raises as the client does. Rejected: extending `contents.live_repo` (Coder token, write path, raises on 404) and following redirects in the client (a global behaviour change for one read).

## Test fixtures

- `tests/fakegithub.py` dispatch: `_contents(...)` handles `GET /repos/{o}/{r}` first (`len(parts) == 4`), so the alias and the `id` belong in `tests/fake_contents.py` `_repo_meta`: add `"id"` from the installed repository, and a `repo_moved: dict[str, int]` (old full name → id) answering `301` with `Location` before the authorisation check (GitHub redirects before the resource's own permissions apply; a test also covers the 404).
- `tests/test_implement_jobs.py` (`SPEC_LINE`, `_pinned`, `_packet`, `alice` with `CONTROL = {"id": 8402, "full_name": "acme/control"}`) and `tests/test_followup_spec.py` (the six follow-up kinds parametrised, `_create`) are the suites to extend; `tests/test_human_followup_context.py` has the `invalid-pin` case.
