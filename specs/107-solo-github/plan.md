# Implementation Plan: Solo on GitHub as the user

**Spec**: [spec.md](spec.md) · **Decisions**: [DECISIONS.md](DECISIONS.md)
**Pinned code**: atc `735b4d4`, runner `0d9a59f` (origin/main, 2027-01-02).

## Summary

The local forge stays the authority. Under the solo profile the plane
gains a **mirror**: a record per published change, one fixed-form
`git push` of an approved head, GitHub calls made with the existing
`atc/github/` functions through a real client and the person's token, and
a loop that polls each open mirror. A `publish` subcommand of the setup
command is the person's confirmation. Feedback from GitHub is written
into the local forge as ordinary comments and one `workflow_run` event, so
the existing intake starts `address_review` and `ci_fix`. The runner gives
the agent a read-only, repository-pinned `gh` under the person's own login
and gains a solo `ci_fix`. Protocol 40.

## Technical Context

- atc: `atc/solo/` (local forge, `setup.py`, `events.py`, `heads.py`,
  `gitread.py`), `atc/github/` (its functions run against GitHub when the
  client is a real `GitHubClient`; `dispatch.local` routes only the local
  forge client), `atc/flows/intake.py` (`workflow_run_event`),
  `atc/flows/pr_jobs.py` (`build_ci_fix_job`), `atc/app.py` (solo loops),
  `db/migrations/`.
- runner: `credentials/gh_wrapper.py` (authoring allowlist),
  `credentials/env.py` (`job_env`, shim installation),
  `credentials/broker.py` (`_solo_push`), `executor/fixes.py` (`ci_fix`),
  `executor/runtime.py` and `executor/external.py` (tool rules).
- Tests: atc pytest with PostgreSQL, `httpx.MockTransport` as GitHub,
  bare repositories as remotes, a fake `gh` executable on a temporary
  PATH; runner pytest with `FakePlane`, scripted agents, a recording
  `gh`.

## Constitution Check

- **Protocol is versioned**: pass. One bump to 40 in both repositories.
- **Credential boundaries**: narrowed for solo by DECISIONS G3. The plane
  reads the person's token from `gh` per use and keeps it in memory for
  one call chain. It is never stored and never crosses the protocol. The
  cloud boundary checks are unchanged, and `GH_TOKEN` in the plane's
  environment is still refused.
- **The plane never clones a repository**: narrowed for solo by G2. The
  plane runs one push from the registered directory; it still clones and
  checks out nothing.
- **Every GitHub mutation confirms the epoch**: not applicable to mirror
  actions, which belong to no lease. They are guarded by the mirror's
  lock and by re-reading the approval in the same pass (G13).
- **Intake is the GitHub Apps**: already narrowed to cloud by spec 105
  L3/L4; mirrored facts enter through the same local event table.
- **Deterministic on the plane, LLM on the runner**: pass.
- **Preserve the core's semantics**: `address_review` and `ci_fix` are
  started by the existing intake from the same event shapes.

## Rules for every story

1. **Cloud first.** With the cloud profile nothing changes: no loop, no
   new field, no new import at module load of cloud paths that can fail.
   Each story's tests include the unchanged-cloud case it could affect.
2. **One switch per side.** atc reads `settings.profile`; the runner
   reads its profile setting. A recorded GitHub repository enables the
   mirror for that repository only under solo.
3. **The token is a value in one call chain.** It is passed as an
   argument, placed in a child's environment for the push, and sent as a
   bearer. It is never an argv element, never in an exception message, a
   log line, a row, an event, a packet or a prompt. Tests assert this
   with a canary value.
4. **GitHub calls reuse `atc/github/`.** A real `GitHubClient` plus the
   person's token runs the cloud implementation of each function. Add a
   function to that package only when none exists; do not write raw
   requests in `atc/solo/`.
5. **Repository pin.** Every GitHub call and the push name the recorded
   `owner/name` read from the database in that pass, never a value taken
   from GitHub's replies or from text.
6. **Untrusted text.** Text from GitHub is bounded, redacted with
   `redact_text`, and stored as an ordinary local comment. Numbers and
   logins from GitHub are validated as integers and login-shaped strings
   before use.
7. **Idempotent steps.** Each outward step checks GitHub or the mirror
   record first and can be repeated after a crash.
8. **Names here are proposals**, except the wire names in §Wire, the
   subcommand and option names, and the `state` document's members.
9. **Size.** A story whose diff approaches 300 changed production lines
   reports a split in its PR instead of compressing code.

## Wire (protocol 40)

| Where | Name | Value | When |
|---|---|---|---|
| `atc/protocol.py`, `autop_runner/protocol.py` | `SOLO_GITHUB = 40`, maximum 40 | | always |
| claim envelope | `repo.github_repo` | `"owner/name"` | solo, repository has a record |
| job packet of `address_review`, `ci_fix` | `github_pr` | integer | solo, the change has an open mirror |
| job record | minimum protocol `SOLO_GITHUB` | | solo `ci_fix` |

A cloud reply gains nothing. A runner at 39 ignores the two fields.

## Data (migration `0033_forge_mirror.sql`)

```
forge_repos.github_repo   text NULL            -- "owner/name"
forge_items.merged        boolean NOT NULL DEFAULT false
forge_mirrors (
  repo_id, number,                             -- the local change; primary key
  github_number integer NULL, url text NULL,
  requested_sha text NOT NULL,                 -- head the person confirmed
  pushed_sha text NULL,
  state text NOT NULL,                         -- requested|open|merged|closed|diverged
  problem text NULL,                           -- last failure, no secret
  ci_sha text NULL, ci_state text NULL, ci_evidence text NULL,
  created_at, updated_at)
forge_mirror_items (
  repo_id, number, kind, ref bigint,           -- primary key, all four
  kind in comment|review|local_comment)
```

`comment` and `review` are GitHub ids already seen, including Solo's own.
`local_comment` is a local comment id already sent.

## Story design: atc

### US1 — record

- Migration above. `pulls._payload` reads `merged` from the row.
- `setup.py init`: `--github NAME=owner/name`, repeatable. Validate
  `owner/name` with the package's repository-name rule; reject a host or
  URL. Store on `forge_repos`. A different value is a `Conflict` while a
  mirror of that repository is `requested` or `open`.
- `tasks.state`: member `github`: `null` when the repository has no
  record; else `{"repo", "pr", "url", "state", "pushed_sha", "problem",
  "checks"}` with nulls before publication.

### US2 — access

- `atc/solo/github_user.py`:
  - `token()` runs `gh auth token --hostname github.com` found on PATH,
    with a minimal environment (PATH, HOME), a timeout, and returns the
    stripped output; raises one `GitHubUnavailable`-family error with a
    fixed message otherwise.
  - `client(settings)` returns a real `GitHubClient` for `github.com`.
    Tests replace this factory; `Services.build` keeps refusing injected
    transports under solo.
- `atc/solo/gitpush.py`: `push(git_dir, repo, branch, sha, token,
  default_branch)`:
  - validates `branch` and `sha` with `gitread.validate`, refuses the
    default branch;
  - runs `git --git-dir <dir> -c core.hooksPath=/dev/null push
    --porcelain <url> <sha>:refs/heads/<branch>` where `<url>` is
    `https://github.com/<repo>.git`; tests pass another base URL through
    a keyword only the test sets;
  - environment: `GIT_CONFIG_NOSYSTEM=1`, `GIT_CONFIG_GLOBAL=/dev/null`,
    `GIT_TERMINAL_PROMPT=0`, `GIT_ALLOW_PROTOCOL=https` (tests: `file`),
    and a credential helper given through `GIT_CONFIG_*` that echoes the
    token from an environment variable of the child;
  - maps the porcelain result to `pushed`, `up to date`, `rejected`
    (non-fast-forward) or an unavailable error; stderr is never returned
    raw.

### US3 — publish

- `atc/solo/mirror.py`:
  - `request(conn, repo_id, task_number)` finds the open change, requires
    `tasks.approved_sha` to equal its head, requires the repository's
    record, and inserts the mirror as `requested` (or returns the
    existing one).
  - `advance(svc, repo_id, number)` takes the mirror's advisory lock
    (as `events.drain` does for deliveries), and for `requested`:
    checks push permission (`permissions.push` of the repository read),
    pushes, adopts `pulls.open_by_head` or calls `pulls.create_pull`
    (ready, base = the change's base), records number, URL, `pushed_sha`,
    `open`, then posts the approval comment.
- `atc/solo/mirror_text.py`: `outgoing(text)` removes closing-keyword
  references and rewrites `#<digits>` not preceded by a word character or
  `/` to `local task <digits>`; `marker(kind, ref)` returns the hidden
  HTML comment that identifies Solo's own comments.
- Approval comment: `Reviewed locally: approved <sha12> by <reviewer
  runtime and model from the project configuration>.` plus the marker.
- `setup.py publish --project --repo --number`: `request`, then one
  `advance`, prints the URL; a failure prints the recorded problem and
  exits 2. The loop of US4 finishes an interrupted one.

### US4 — loop

- `atc/app.py`: `_run_solo_mirror`, started like `_run_solo_events`,
  every 60 seconds. Not created under cloud.
- `mirror.sweep(svc)`: for each mirror in `requested` or `open`, ordered,
  one `advance` with its own error boundary. One token read per sweep;
  no mirror means no `gh` call.
- `advance` for `open`:
  1. read the pull request (`pulls.pull`): merged → local change
     `state='closed', merged=true`, `pull_request closed` event, close
     the task with the local `close_issue` operation, mirror `merged`;
     closed → local change closed, event, mirror `closed`.
  2. GitHub head differs from `pushed_sha`: if it is not an ancestor of
     the local head (`merge-base` through `gitread`), mirror `diverged`
     with a problem text; stop.
  3. local head differs from `pushed_sha` and `approved_sha` equals the
     local head: push, update `pushed_sha`, clear the check fields, post
     the approval comment.
- Failures set `problem` (fixed vocabulary: `github login unavailable`,
  `github unreachable`, `push rejected`, `no push permission`,
  `base branch missing`, `repository not found`) and leave the state.
- The implementer verifies what the existing intake does with a local
  `pull_request closed` event under solo and keeps it free of
  `ForgeUnsupported`; a test asserts `forge.refused` stays empty.

### US5 — replies out

- In `advance`, after step 3: local comments on the change by
  `autop-coder[bot]`, created after the mirror, with no `local_comment`
  item: post `outgoing(body) + marker`, then record the item and the
  returned GitHub id as `comment`.
- Before posting, a pull request comment that already carries the marker
  of that local id (seen during US6's listing, or by one listing here
  when US6 is absent) counts as posted.

### US6 — feedback in

- In `advance`, after step 1: list `pulls.issue_comments` and
  `pulls.reviews` of the pull request; for each review with inline
  comments, `pulls.review_comments`.
- Skip and record as seen: ids already recorded; bodies carrying Solo's
  marker; users of type `Bot`; users for whom `reads.has_write_access`
  (real client) is false; approving reviews with no body and no inline
  comment.
- Import: one local comment on the change through the local comment
  operation as the solo user, so the ordinary `issue_comment` event is
  recorded. Body: a first line `Feedback from GitHub pull request
  #<n> by @<login>` with the review state when there is one, then the
  body, then each inline comment as `path:line` and its text. Bounded to
  the local body limit.
- The test proves that the imported comment queues `address_review`
  through the real intake; if the intake needs a particular form for
  human feedback on a change, the import uses that form.

### US7 — wire

- `atc/protocol.py`: maximum 40, `SOLO_GITHUB`, comment.
- `runner_v1._packet` (or the solo offer): `repo.github_repo` under solo
  when recorded.
- `pr_jobs`: `github_pr` in `address_review` and `ci_fix` packets under
  solo when the change has an `open` mirror; the solo `ci_fix` job
  carries the minimum protocol through the existing per-job mechanism.

### US8 — checks

- In `advance`, last step, when `pushed_sha` is the GitHub head: read
  `reads.checks_state` (real client). Store `ci_sha`, `ci_state`. On
  `failure` not yet stored for this SHA: store
  `pulls.failing_checks` as `ci_evidence` and record a local
  `workflow_run` `completed` event with conclusion `failure`, the branch,
  the SHA and the local change number in `pull_requests`.
- Local operations `reads.checks_state` and `pulls.failing_checks`
  answer from the mirror when the asked SHA equals `ci_sha`, else what
  they answer today.
- `state` shows `checks`.

### US11 — acceptance test

`tests/test_solo_github_seam.py`: the solo world of `tests/solo_world.py`
(the test plays the runner), a stateful fake GitHub on `MockTransport`, a
bare remote, a fake `gh`. It drives `publish` and `mirror.sweep` directly.

## Story design: runner

### US9 — read-only `gh`

- `autop_runner/protocol.py`: maximum 40, `SOLO_GITHUB`.
- `credentials/env.py`: under solo, when the job's `repo.github_repo` is
  a valid `owner/name`, install the wrapper shim instead of the refusing
  script, keep `AUTOP_REAL_GH`, and leave the token variables stripped.
- `credentials/broker.py`: the token answer for such a job is
  `{"gh_mode": "solo-read", "repo": "<owner/name>"}` with no token.
- `credentials/gh_wrapper.py`: in `solo-read` mode, decided by the
  broker's answer:
  - allowed: the read subcommands of `pr`, `issue`, `run`, `workflow`,
    `release`, `label`, and `repo view`; GET `gh api` whose path starts
    with `repos/<owner>/<name>/` after normalising a leading slash;
  - refused: everything else, any `-R`/`--repo`/`--hostname` naming
    another target, `search`, `status`, `project`, `repo list`, `auth`;
  - runs the real `gh` with `GH_REPO=<owner/name>`,
    `GH_PROMPT_DISABLED=1` and no token variable.
- `executor/runtime.py`, `executor/external.py`: the blanket `gh` denial
  under solo applies only when the job names no GitHub repository.

### US10 — `ci_fix`

- `credentials/broker.py`: `ci_fix` joins the kinds whose push is pinned
  to the local directory under solo.
- `executor/fixes.py`: a solo goal text: the failing checks from the
  packet; "read the checks and logs with `gh pr checks <github_pr>` and
  `gh run view --log-failed` (read-only, repository `<github_repo>`)";
  commit and push to the branch; no instruction to comment or to write
  to GitHub. Without `github_pr` the text names no `gh` command.
- The executor's pushes and head reads go to the local directory through
  the existing solo forge calls; the implementer verifies each call of
  the `ci_fix` path has a solo answer and extends `forge/solo.py` only if
  one is missing.
- Runner version bump.

## Rollout

- Integration branch `epic/107-solo-github` in both repositories.
- Release order: atc → runner. atc's release raises the cloud plane's
  protocol maximum to 40 and adds nothing else to cloud. The runner's
  release bumps its version and publishes.
- Between the two releases a solo plane queues no `ci_fix` for a runner
  at 39; feedback import and publication work with a runner at 39.

## Verification

Per story: the tests named in tasks.md, then the repository's gates. The
manual check, not a story task: `init --github`, a task, `publish`, a
comment on the pull request, and the merge, on a disposable repository of
the person's own.
