# Implementation Plan: Local forge and solo profile

**Branch**: `105-local-forge` | **Date**: 2026-12-27 | **Spec**: [spec.md](spec.md)

**Input**: `specs/105-local-forge/spec.md`; inventory of atc `a86b129`.

## Summary

Add a solo profile to atc. Under it, `svc.github` is a local forge object
instead of the HTTP client, the three Apps are local identities, and about
40 package functions marked with one decorator answer from PostgreSQL
records and a local git directory. Record changes write events that a small
loop delivers to the existing `intake.handle`, so the same flow code drives
the loop from a local task to an approval bound to a head SHA. The cloud
profile runs none of this.

## Technical Context

**Language/Version**: Python 3.13

**Primary Dependencies**: FastAPI, psycopg 3; `git` as a subprocess under
the solo profile only. No new dependency.

**Storage**: PostgreSQL; new tables `forge_*` (migrations `0027`…`0031`,
numbered from the first free number at each job's base)

**Testing**: pytest; the PostgreSQL-backed suite (`ATC_TEST_DATABASE_URL`);
temporary git repositories created by the tests; `tests/world.py` and
`tests/runnerworld.py` to act as the runner

**Project Type**: control plane service

**Constraints**: no behaviour change under the cloud profile; no wire
change; at most 300 changed production-code lines per story

**Scale/Scope**: about 40 local operations, 5 migrations, one new package
`atc/solo/`, one decorator module in `atc/github/`

## Constitution Check

- **I. Tenancy and organisation boundaries**: every local record hangs off
  a `github_repos` row of the seeded local organisation; the new API routes
  use the existing workspace scope. The principle "no personal-account
  repositories" is not relaxed in the cloud; the solo profile uses a
  synthetic local organisation (DECISIONS L3). PASS with a recorded
  decision.
- **II. Credential and execution separation**: the solo plane holds no App
  key and no GitHub credential; placeholder credentials are not secrets and
  are never accepted by the cloud client. The plane still runs no model.
  It reads a local git directory under the solo profile only (DECISIONS
  L5), which narrows "atc never clones a repository" to the cloud profile.
  PASS with a recorded decision.
- **III. Durable state and fenced mutations**: local writes run inside the
  callers' existing epoch checks; events are written in the transaction of
  the change; delivery uses the existing delivery deduplication. PASS.
- **IV. Trusted intake**: webhook routes do not exist under the solo
  profile; local events never cross a network boundary and enter intake
  only from the plane's own table. Cloud intake is untouched. PASS.
- **V. Versioned contracts and core semantics**: no wire message changes.
  Flow semantics are preserved because the flows are the same code. PASS.
- **VI. Self-development**: the release adds empty tables to production
  and code that only runs when `ATC_PROFILE=solo`; the production
  environment never sets it and startup refuses a mixed configuration.
  PASS.

## Rules that apply to every story

1. **Cloud first.** A change to an existing module is either a decorator
   line, a branch on `settings.profile`, or a hook that is a no-op under
   the cloud profile. No existing request, query, order or error changes.
   Existing tests keep their assertions.
2. **One switch.** Solo behaviour is selected only by `settings.profile`
   or by the forge client being the local forge. No environment lookup
   elsewhere, no `try`/`except` fallback from cloud to local or back.
3. **GitHub's shape.** A local function returns what its cloud twin
   returns to the caller, limited to the fields the plane reads: read the
   callers before writing the counterpart, and name the fields in the
   counterpart's test. Unknown things raise `GitHubError(404, what)`;
   an unreadable git directory raises `GitHubUnavailable(0, what)`.
4. **Only leaves.** Mark the functions that call the client. Composite and
   pure functions are left alone and work through the leaves.
5. **Names are proposals.** Module, function, table and column names below
   may change without a decision; the profile setting name, the
   "function-level dispatch" mechanism and the event entry point may not.
6. **Stores.** SQL lives in `atc/solo/` modules, each function takes a
   connection or the database from `svc`, and every statement filters by
   `repo_id`. Rows are reached only through a repository that belongs to
   the caller's project.
7. **Text.** Bodies and titles pass `atc.redact` before they are stored.
8. **Size.** If a story's diff approaches 300 lines, stop and report the
   split in the PR instead of compressing code.

## Profile (US1)

- `atc/settings.py`: `profile: str = "cloud"` from `ATC_PROFILE`
  (`cloud` | `solo`, anything else is a `SettingError`). Under `solo`,
  `from_env` raises `BoundaryViolation` naming every present setting of the
  three App prefixes, the OAuth client and the session-independent webhook
  secrets. `ATC_SOLO_USER` (default `local`) is the operator login.
- `atc/solo/client.py`: `LocalForge(db)`: attributes `local_forge = self`
  (what the decorator looks for), `api_url`/`web_url` empty strings,
  `close()`. `request`, `graphql`, `graphql_aliases`, `paginate`,
  `paginate_list`, `get_capped` raise `ForgeUnsupported(what)`, a
  `GitHubError` subclass with status 0 whose message is
  `"<what> is not available in Solo"`.
- `atc/solo/apps.py`: `LocalApps`: a mapping with `atc`, `coder`,
  `reviewer`; each has `name`, `slug` (the default slugs), `app_id`,
  `webhook_secret = ""` and `installation_token(installation_id, **kw)`
  returning an `InstallationToken` whose token is a per-App constant
  (`solo-local-atc`, `solo-local-coder`, `solo-local-reviewer`); the local
  counterparts use it to name the acting identity. Anything else `GitHubApps` exposes and a loop caller
  reads is mirrored; find the callers with `grep -n "\.apps\b"`.
- `atc/services.py`: under `solo`, `github = LocalForge(db)` and
  `apps = LocalApps(settings)`; `github_transport` and `private_keys` are
  rejected with `ValueError` (tests must not inject GitHub into Solo).
- `atc/solo/bootstrap.py`: `ensure(svc)`, called from the lifespan after
  the database opens: upserts one tenant and workspace, the
  `github_accounts` row `local` (type Organization), three active
  `app_installations` covering all repositories, and
  `workspace_orgs(role='admin')`. Fixed ids from constants; every
  statement is an upsert.

## Dispatch (US2)

`atc/github/dispatch.py`:

```python
def local(fn):
    """Answer from the local forge when the client is one."""
    name = f"{fn.__module__.rsplit('.', 1)[-1]}.{fn.__name__}"
    index = list(inspect.signature(fn).parameters).index("client")

    @functools.wraps(fn)
    def call(*args, **kwargs):
        client = kwargs["client"] if "client" in kwargs else args[index]
        forge = getattr(client, "local_forge", None)
        if forge is None:
            return fn(*args, **kwargs)
        return forge.call(name, *args, **kwargs)

    call.local_name = name
    return call
```

- `LocalForge.call(name, *args, **kwargs)` looks `name` up in
  `atc/solo/ops.py:OPS` (a dict filled by the `atc/solo/*` modules with an
  `@op("pulls.pull")` decorator) and calls it with the forge first, then
  the same arguments. A missing name raises `ForgeUnsupported(name)`.
- `atc/github/` never imports `atc/solo/`.
- Guard `tests/test_local_forge_ops.py`: the set of `local_name` over all
  functions of `atc/github/*.py` equals `set(OPS)`; a decorated function
  has a `client` parameter; under the cloud client a decorated function's
  request is unchanged (one sample per module through `fakegithub`).
- Migration `0027_local_forge.sql`: `forge_repos(repo_id PK REFERENCES
  github_repos, git_dir TEXT NOT NULL, next_number INT NOT NULL DEFAULT
  1)`; `forge_items(repo_id, number, kind CHECK IN ('issue','pull'), title,
  body, state, author, node_id UNIQUE, draft, head_ref, head_sha, base_ref,
  created_at, updated_at, closed_at, PRIMARY KEY (repo_id, number))`;
  `forge_labels(repo_id, number, name, PRIMARY KEY (…))`.
- `atc/solo/repos.py`: `register(svc, workspace, project_id, name,
  git_dir, default_branch)`: inserts `github_repos` (`local/<name>`, the
  local account), `installation_repos` as the existing coverage queries
  need, `project_repos`, `forge_repos`. Called by tests and, later, by the
  shell's API.

## Local operations

Each row: package function → what the counterpart does. Fields are the
ones callers read at `a86b129`; confirm against the callers.

### Issues (US3) — `atc/solo/issues.py`, migration `0028` (`forge_comments`)

| Function | Local behaviour |
|---|---|
| `issues.issue`, `queries.issue` | item by number: `number`, `title`, `body`, `state`, `labels[{name}]`, `user{login}`, `node_id`, `html_url ""`, `pull_request {}` when the item is a change request |
| `queries.repository_id` | the `github_repos` id |
| `issues.create_issue` | allocate the next number (row lock on `forge_repos`), insert, return the item |
| `issues.add_labels`, `pulls.add_labels` | insert missing labels; return the label list |
| `issues.remove_label` | delete; absent is success |
| `issues.ensure_label` | no record of label definitions: return without effect |
| `issues.comment`, `pulls.post_comment` | insert a comment; return `id`, `body`, `user{login}`, `created_at` |
| the comment listing leaf used by `find_comment` and `pulls.issue_comments` | comments of the item in id order |
| `pulls.issue_comment` | one comment by id |
| `issues.edit_body`, `issues.close_issue` | update; return the item |
| `issues.blocked_by`, `issues.hold_issue`, `issues.hold_dependencies` | the issue with its labels; an empty dependency page |

The comment author is passed by the caller's token identity: the
counterpart maps the placeholder token's App (see `LocalApps`, which hands
each App a distinct constant: `solo-local-atc`, `-coder`, `-reviewer`) to
`<slug>[bot]`; the API layer (US10) writes the operator login.

### Git reads (US4) — `atc/solo/gitread.py`, `atc/solo/gitops.py`

`gitread.run(git_dir, *args, cap=None)` runs
`git --git-dir <dir> <args>` with `shell=False`, an empty environment plus
`GIT_CONFIG_NOSYSTEM=1`, `GIT_CONFIG_GLOBAL=/dev/null`,
`GIT_TERMINAL_PROMPT=0`, a 20 s timeout, and returns bytes. It refuses any
ref, SHA or path that is empty, starts with `-`, contains NUL, a newline,
`..` as a path segment, or `:`. Only the subcommands `rev-parse`,
`cat-file`, `merge-base`, `rev-list`, `diff`, `show`, `for-each-ref` are
allowed. A missing directory or a git failure other than "unknown object"
raises `GitHubUnavailable(0, what)`.

| Function | Local behaviour |
|---|---|
| `queries.repo_file`, `queries.repo_bytes` | `cat-file blob <ref>:<path>`; same text decoding, cap and "absent" results as the cloud functions |
| `refs.branch_sha`, `refs.branch_status`, `reads.branch_head` | `rev-parse refs/heads/<branch>`; absent as the cloud functions report it |
| `pulls.compare` | `merge-base`, `rev-list --left-right --count`, `diff --numstat --name-status`: `merge_base_commit{sha}`, `ahead_by`, `behind_by`, `status`, `files[]`, `commits[]{sha}` |
| `pulls.commit` | `show -s`: `sha`, `parents[]{sha}`, `commit{message, author{date}, committer{date}}` |

### Change requests (US5) — `atc/solo/pulls.py`, migration `0029` (`forge_links`, `forge_statuses`)

| Function | Local behaviour |
|---|---|
| `pulls.create_pull` | head SHA from git (absent branch → 422 `GitHubError`); next number; `draft` per argument; return the pull |
| `pulls.pull` | `number`, `state`, `draft`, `title`, `body`, `labels`, `user{login}`, `node_id`, `merged false`, `head{ref, sha, repo{full_name}}`, `base{ref, repo{full_name}}` |
| `pulls.open_by_head`, `reads.pr_for_branch` | the open change request of a branch |
| `pulls.changed_files` | `diff --numstat --name-status <merge-base> <head>`: `filename`, `status`, `additions`, `deletions`, `previous_filename` |
| `pulls.set_base` | update the base branch |
| `pulls.native_links`, `pulls.add_native_link` | rows of `forge_links(repo_id, issue, pull)`; node ids resolve to items |
| `pulls.mark_ready` | `draft = false` by node id |
| `issues.set_status`, `issues.status_state` | `forge_statuses(repo_id, sha, context, state, description, updated_at)` |

### Reviews and conversation (US6) — `atc/solo/reviews.py`, migration `0030` (`forge_reviews`)

| Function | Local behaviour |
|---|---|
| `pulls.post_review` | insert: `id`, `state` (`APPROVED`, `CHANGES_REQUESTED`, `COMMENTED` from the event), `body`, `commit_id`, `user{login}`, `submitted_at` |
| `pulls.reviews`, `pulls.review` | list in id order; one by id |
| `pulls.review_comments`, `pulls.review_comment` | no inline comments locally: an empty list; a 404 |
| `threads.review_thread_details` | the empty thread set in the cloud function's return shape |
| `reads.has_write_access` | true for `settings.solo_user`, false otherwise |
| `reads.checks_state`, `pulls.failing_checks` | "no checks"; an empty list |
| `reads.pushed_only_by` | answered from `pushed_branch_heads` (filled by US8) in the cloud function's return shape |

## Events (US7) — `atc/solo/events.py`, migration `0031` (`forge_events`)

- Table: `forge_events(id BIGSERIAL PK, repo_id, event, action, payload
  JSONB, delivery TEXT UNIQUE, delivered_at TIMESTAMPTZ, attempts INT
  DEFAULT 0, created_at)`.
- `events.record(conn, repo_id, event, action, payload)` is called by the
  counterparts inside their transaction. The emitting changes and their
  payloads (only the keys the handlers read; confirm in
  `flows/intake.py`, `intake_pr.py`, `intake_review.py`, `intake_push.py`):

| Change | Event / action | Payload keys |
|---|---|---|
| `create_issue` | `issues` / `opened` | `issue`, `repository{id, full_name}`, `sender{login}` |
| label added or removed | `issues` or `pull_request` / `labeled`, `unlabeled` | the item, `label{name}`, `repository`, `sender` |
| `create_pull` | `pull_request` / `opened` | `pull_request`, `number`, `repository`, `sender` |
| `mark_ready` | `pull_request` / `ready_for_review` | same |
| `post_review` | `pull_request_review` / `submitted` | `review`, `pull_request`, `repository`, `sender` |
| comment posted | `issue_comment` / `created` | `issue`, `comment`, `repository`, `sender` |
| head moved (US8) | `push`, then `pull_request` / `synchronize` | `ref`, `before`, `after`, `repository`, `sender`; the pull with `before`/`after` |

- `events.drain(svc, limit=20)`: per repository, take the oldest
  undelivered event with `FOR UPDATE SKIP LOCKED`, call
  `intake.handle(svc, delivery, event, action, payload)` outside the
  locking transaction, then set `delivered_at`. On an exception increment
  `attempts`, leave the row, and stop that repository for this pass. The
  delivery id is `solo-<id>`, so intake's `record_delivery` deduplicates a
  retry.
- `atc/app.py`: under `solo`, a lifespan task calls `drain` every 2 s.
  Tests call `drain` directly.
- The sender of an event is the actor of the change (the App's bot login,
  or the operator login from US10).

## Head observation (US8) — `atc/solo/heads.py`

`heads.observe(svc, repo_id)`: for each open change request of the
repository, read the branch head from git; where it differs from the
record, update `head_sha` and `updated_at`, upsert `pushed_branch_heads`
as `intake_push` does for a coder push, and record the `push` and
`synchronize` events with the coder bot as sender, all in one transaction.

Hook: `atc/api/runner_v1.py`, at the end of the complete/fail/abandon
handlers, after the settle transaction commits:
`svc.github.after_settle(svc, job)` when the client has that attribute
(the cloud client does not). `LocalForge.after_settle` calls `observe` for
a job whose kind is mutating.

## Loops, routes and outbox (US9)

- `atc/app.py`: under `solo`, do not start `_run_webhook_recovery`; do not
  include the webhook and OAuth routers (requests answer 404).
- `atc/scheduler.py`: under `solo`, `Timers.tick` skips `sweep_due`,
  retros and the runner-release poll; it keeps `reconcile.resolve`,
  `comment_recovery.recover_due`, retention and runner control.
- `atc/actions.py`: `SOLO_NO_EFFECT = {"board_add", "board_item", "card",
  "reviewers", "reaction", "unreact"}` (confirm the kind names in
  `atc/store/actions.py`). Under `solo`, an action of these kinds is
  settled as done with the note `no local effect` before its executor
  runs. Every other kind runs unchanged against the local forge.

## Task API (US10) — `atc/api/v1_solo.py`, `atc/solo/tasks.py`

Mounted only under `solo`, inside the existing `/api/v1` router and its
`workspace_scope`, session, CSRF and Origin dependencies:

- `POST /api/v1/workspaces/{ws}/projects/{pid}/solo/tasks` with
  `{repo_id, title, body}` → 201 `{repo, number}`. Creates the issue with
  labels `autop`, `P0` as `settings.solo_user`. `repo_id` must be a
  repository of the project (else 404). Title ≤ 256 characters, body ≤
  65,536 bytes (else 422).
- `GET /api/v1/workspaces/{ws}/projects/{pid}/solo/tasks/{repo_id}/{number}`
  → `{task{number, title, body, state, labels}, change{number, branch,
  base, head_sha, draft, state} | null, reviews[{id, author, state,
  commit_id, submitted_at}], approved_sha}`.
- `tasks.approved_sha(conn, repo_id, pull)`: the head SHA when the newest
  review authored by the reviewer bot has state `APPROVED` and
  `commit_id == head_sha`; else `None`. The change request of a task is
  found through `forge_links`.

## End-to-end proof (US11)

`tests/test_solo_loop.py` builds a solo app with a disposable database and
a temporary bare repository, registers a runner through
`tests/runnerworld.py`, and for each step claims the job over
`/api/runner/v1`, performs the runner's side with plain git and the local
counterparts (push a branch, `create_pull`), posts the report shape the
runner sends for that job kind (copy the shapes from the existing flow
tests: `detail.pr`, `detail.pre_review`, `detail.verdict`), calls
`actions.run_due` and `events.drain`, and asserts the next claimable job.
`LocalForge` counts refused raw requests; the test asserts zero.

Production code changed by this story is limited to defects the test
exposes in US1–US10 code.

## Contract changes

- Settings: `ATC_PROFILE`, `ATC_SOLO_USER` (new, optional).
- Database: tables `forge_repos`, `forge_items`, `forge_labels`,
  `forge_comments`, `forge_links`, `forge_statuses`, `forge_reviews`,
  `forge_events` (new; additive).
- API: two routes under `/api/v1/…/solo/tasks`, present only under the
  solo profile.
- Runner protocol: none.

## Rollout

`autop-dev/atc` is an integration repository on `epic/105-local-forge`.
The epic's release PR into `main` runs the full CI and, on merge, deploys
production: the migrations add empty tables, and no solo code runs because
production does not set `ATC_PROFILE` and a mixed configuration refuses to
start. No release order, no runner change.

## Verification

Per story: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`,
`.venv/bin/pytest -v` with `ATC_TEST_DATABASE_URL` when a database is
available (the local-forge tests need it; a job without one lists them
under `Gates not run locally`). PRs into `epic/*` run no CI; the release
PR runs the PostgreSQL suite and the coverage gate.
