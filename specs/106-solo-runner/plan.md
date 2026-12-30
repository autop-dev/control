# Implementation Plan: Solo runner profile

**Spec**: [spec.md](spec.md) · **Decisions**: [DECISIONS.md](DECISIONS.md)
**Pinned code**: atc `3c30009`, runner `cd8f9f7` (origin/main, 2026-12-30).

## Summary

The plane (solo profile only) announces its profile, names each
repository's git directory, and serves one lease-bound route for forge
reads and two writes. The runner gains an explicit profile setting. Under
it: runner git may use the local file transport only; the clone comes from
the directory the plane names; the functions of `forge/calls.py` answer
from git or the plane instead of `gh`; the agent gets prompts without
`gh`, a refusing `gh`, and a push pin on the local repository; the runner
publishes what the agent leaves in files. A setup command makes a real run
possible. Protocol 39.

## Technical Context

- atc: Python 3.13, FastAPI, psycopg 3, PostgreSQL 17; `atc/solo/` from
  spec 105; runner API in `atc/api/runner_v1.py`; protocol in
  `atc/protocol.py`.
- runner: Python 3.13, httpx; `autop_runner/forge/` from spec 103;
  per-job broker and shims in `autop_runner/credentials/`; git hardening in
  `autop_runner/gitenv.py`.
- Tests: atc pytest (PostgreSQL-backed tests CI-authoritative); runner
  pytest with `FakePlane`, fake agents and bare repositories; atc
  `tests/test_seam.py` pattern for the real-runner test.

## Constitution Check

- **Protocol is versioned**: pass. One bump to 39 in both repositories in
  this epic; cloud wire messages are unchanged (rule 2).
- **Credential boundaries**: pass. No new credential. The placeholder
  token route is unchanged. The forge route uses the runner credential and
  the lease.
- **Every mutation confirms the epoch**: pass (US3).
- **Deterministic on the plane, LLM on the runner**: pass.
- **Preserve the core's semantics**: narrowed for the solo setting by
  DECISIONS R1 (agent contract), R5 (local transport), R8 (no question
  channel). Cloud semantics are untouched.
- **Intake is the GitHub Apps / organisation-bound**: already narrowed to
  the cloud profile by spec 105 L3.

## Rules for every story

1. **Cloud first.** With no solo setting on either side, every request,
   reply, prompt, argv and git environment is what it was. Each story's
   tests include the unchanged-cloud case it could affect. Prompt stories
   assert byte identity against the pre-change text.
2. **Solo-only wire additions.** The plane adds fields and the route only
   under the solo profile; a cloud reply gains nothing.
3. **One switch per side.** atc reads `settings.profile`; the runner reads
   `RuntimeSettings.profile` (or the equivalent single field). No other
   signal (a `local/` prefix, a path-looking URL, a missing token) selects
   solo behaviour.
4. **Signatures stay.** `forge/calls.py` functions keep names, parameters
   and the `CompletedProcess`-like result (`returncode`, `stdout`,
   `stderr`) their callers parse. Callers are not edited to branch on the
   profile, except where a story says so (prompts, publication of files).
5. **Names here are proposals.** Module, function and field names in this
   plan may change when the code suggests better ones, provided the spec's
   scenarios, the wire names in §Wire and the guard hold. Wire names are
   fixed: both repositories implement them from this document.
6. **Untrusted text.** Text from the plane enters prompts inside the
   existing untrusted-evidence framing; text sent to the plane is bounded
   by the plane, not trusted by it.
7. **Size.** A story whose diff approaches 300 changed production lines
   reports a split in its PR instead of compressing code.

## Wire (protocol 39; fixed names)

- **Register reply** (solo only): `"profile": "solo"`. Absent means cloud.
- **Claim envelope** (solo only): `repo.git_dir` (absolute path string).
  For `prepare_repo` too.
- **Offer rule** (solo only): every job is offered only to a claim
  negotiated at 39 or higher. Constant `SOLO_RUNNER = 39` in both protocol
  modules, with the comment block both files keep per version.
- **Route** (solo only; cloud answers 404):
  `POST /api/runner/v1/jobs/{job_id}/forge`, body
  `{"attempt_id", "epoch", "op", "args": {...}}`, reply
  `{"result": ...}`. Lease binding is `_lease_identity`, as for
  `/token`. The repository is always the job's repository; no operation
  takes a repository argument.

  | `op` | `args` | `result` | kinds |
  |---|---|---|---|
  | `issue` | `number` | the `issues.issue` payload | all |
  | `issue_comments` | `number` | list of `{id, body, user:{login}, created_at}` in order | all |
  | `pull` | `number` | the `pulls.pull` payload | all |
  | `pulls_by_head` | `branch`, `state` (`open`\|`all`) | list of `{number, state, draft, head:{ref, sha}}` | all |
  | `open_pull` | `title`, `body`, `base`, `labels` (list, optional) | `{"number": n}`; 409 with `{"number": n}` when an open one exists for the branch | `implement` |
  | `comment` | `number`, `body` | `{"id": n}` | `implement`, `pre_review`, `address_review` |

  Errors: unknown `op` or bad `args` 422; unknown number 404; scope or
  kind refusal 403; local-forge unavailability 503. No error body carries
  a path outside the repository name or any credential.

  Write scope: `open_pull` uses the job packet's `branch` as head (the
  argument does not exist) and always creates a draft; `comment` accepts
  the job's issue number (`packet.issue.number`), the job's change request
  (`packet.pr` or `packet.pr.number`), or an open change request whose
  head branch is the job's branch. Writes run under the coder identity
  (`repo_auth.installation_token(svc, "coder", …)` → the local actor) and
  only after `LeaseStore` confirms the attempt's epoch is current, in the
  same way the `/token` route's `publishing_scope` does.

## atc

### US1 — profile, git directory, offer floor, identity

- `atc/protocol.py`: `PROTOCOL_MAX = 39`, `SOLO_RUNNER = 39`, version
  comment.
- `atc/api/runner_v1.py` `register`: add `profile` under solo.
  `_packet`: add `repo.git_dir` under solo (one read of
  `forge_repos.git_dir` by `repo_id`; a missing row fails the claim as the
  existing "repository unavailable" path does, never an empty string).
- Offer floor: under solo, `_min_protocol` (or the claim query's
  parameter) treats every job as needing `SOLO_RUNNER`. Do it where
  per-kind floors live (`atc/store/leases.py`), keyed on the profile
  passed by the caller, not on packet content.
- Identity: under solo, `commit_identity.resolve` falling back to the bot
  is a refusal. Implement in the envelope builder: when the project has no
  configured `git_identity`, the job is not offered (released with the
  recorded reason `solo: commit identity is not configured`), using the
  existing mechanism for a job that cannot be packed (see how
  `AppNotConfigured` and pack failures are handled at claim).

### US2 — forge route, reads

- New module `atc/api/runner_forge.py` (router mounted in `atc/app.py`
  under solo only, beside `v1_solo`), or a section of `runner_v1.py` if
  the lease helpers are not importable without a cycle.
- `atc/solo/runner_ops.py`: a table `READS = {"issue": …, "issue_comments":
  …, "pull": …, "pulls_by_head": …}`; each entry validates `args` and
  calls the existing `atc.github` function through the local forge with
  the coder token (`issues.issue`, `pulls.issue_comments`, `pulls.pull`;
  `pulls_by_head` needs one new query in `atc/solo/pulls.py` filtered by
  `repo_id`, `head_ref` and state). `GitHubError` 404 → 404;
  `ForgeUnsupported` and unavailability → 503.
- `pull.head.sha` is the stored record value; the runner reads the live
  branch head from git itself (US9).

### US3 — forge route, writes

- `atc/solo/runner_ops.py`: `WRITES = {"open_pull", "comment"}` with the
  scope rules of §Wire. `open_pull` calls `pulls.create_pull(…,
  head=packet["branch"], draft=True)`, then `pulls.add_labels` for
  `labels`; an existing open change request for the branch → 409 with its
  number (look up with `pulls.open_by_head` first, inside the same
  transaction as the create where the local op allows; otherwise rely on
  a unique open-per-branch check in `create_pull` and map its refusal).
- Epoch: reuse the lease check `/token` uses (`publishing_scope` or its
  inner epoch assertion); a stale epoch answers as that route does.
- Audit: one audit event per write, like `publishing_token`.

### US4 — setup command

- `atc/solo/setup.py` with `python -m atc.solo.setup init`:
  `--project NAME`, `--control GIT_DIR`, `--repo NAME=GIT_DIR`
  (repeatable), `--git-name`, `--git-email`, `--runner NAME` (optional),
  `--pre-review RUNTIME[:MODEL]`, `--review RUNTIME[:MODEL]` (optional;
  written to `agents.flows`).
- Loads settings from the environment as the app does; refuses unless
  `settings.profile == "solo"`; runs migrations and `bootstrap.ensure`.
- Control repository: move the three inserts `tests/solo_world.py` does
  by hand into `atc/solo/repos.py` as `register_control(svc, name,
  git_dir, default_branch)` (same validation as `register`), then
  `WorkspaceStore.create_project(…, control_repo_id=…)` with
  `board_number=1`, `board_node_id="local-board"` as the fixture does, and
  `config.git_identity`. Then `repos.register` for each product
  repository. Idempotent by project slug and repository name: an existing
  project is updated in identity and flows only.
- Runner: create through the same store call the console route uses and
  print the enrolment token on stdout, alone on its line. Nothing else
  secret is printed; the token is one-time and is not logged.
- Default branch per repository: `git symbolic-ref HEAD` through
  `gitread.run` if the allow-list permits (`rev-parse --abbrev-ref HEAD`
  is allowed); else `--repo NAME=GIT_DIR@BRANCH`.

### US5 — task and state subcommands

- `python -m atc.solo.setup task --project SLUG --repo NAME --title T
  --body-file PATH` → `issues.create_issue_in` exactly as
  `v1_solo.create_task` (share one function; move the route's body into
  `atc/solo/tasks.py:create`), prints the number.
- `… state --project SLUG --repo NAME --number N` → `tasks.state` as
  JSON.

### US13 — real-runner test

- `tests/test_solo_seam.py`, modelled on `tests/test_seam.py`: the solo
  app over a real HTTP transport, `setup init` for the project, the real
  runner's `PlaneClient`, `Worker`, executors and broker from
  `RUNNER_CHECKOUT`, scripted agents (a coder that commits, pushes and
  writes `.autop/pr.md`; a reviewer that prints a verdict; a reviser that
  pushes), temporary bare repositories. Skip when the checkout lacks the
  solo setting (`hasattr` on the settings field).
- Asserts spec US13 S1–S5, including `LocalForge.refused == []` and a
  recording `gh` on `PATH` that was never run.
- Budget covers defects found in US1–US5 code. A runner defect is
  reported for a runner follow-up, not patched from atc.

## runner

### US6 — profile setting, protocol, transport

- `autop_runner/executor/settings.py` (`RuntimeSettings.from_env`):
  `profile` from `AUTOP_PROFILE`, values `cloud` (default) and `solo`,
  other values a start error. If worker and CLI read settings elsewhere,
  one field, one parse.
- `autop_runner/protocol.py`: `PROTOCOL_MAX = 39`, `SOLO_RUNNER = 39`.
- Registration (`client.py` / `cli.py`): compare the reply's `profile`
  (absent = cloud) with the setting; on mismatch stop like an
  incompatible protocol, with a message naming both; nothing is claimed.
- `autop_runner/gitenv.py` `runner_git_env`: under solo,
  `GIT_ALLOW_PROTOCOL=file` and the hardening entry
  `protocol.file.allow=always` in place of `never`; nothing else in the
  hardening list changes. The profile reaches `gitenv` as an explicit
  argument or a module-level value set once at start; not from the
  environment of the job.
- `credentials/env.py` `job_env`: under solo, export
  `AUTOP_FORGE_GIT_DIR=<envelope repo.git_dir>` for runner code only (it
  is scrubbed from the agent environment like the runner credential keys).

### US7 — clone, discovery, origin check, review checkout

- `executor/prepare.py`: under solo the URL is `job.repo.git_dir`
  (required; absent → the job fails "plane named no git directory"); after
  the clone, `git config autop.repo <full_name>` in the clone.
- `config.py`: under solo `_origin_name` returns the clone's `autop.repo`
  value when the origin is an absolute path; `ready_repos`, `_discover`
  and `clone_of` work through it unchanged.
- `executor/flowkit.py` `clone_for`: under solo, compare
  `git remote get-url origin` (normalised absolute path) with
  `job.repo.git_dir`; mismatch fails the job before any agent, with the
  repository name.
- `forge/host.py`: `pull_head_ref` stays. `executor/review_checkout.py`:
  under solo fetch `refs/heads/<packet.pr.branch>` instead of
  `refs/pull/N/head` and verify the fetched commit is the packet's head
  SHA (the existing moved-head handling applies when it is not). The ref
  choice is one function in `forge/` that both branches go through, so the
  boundary guard still holds.

### US8 — dispatch, guard, git answers, broker channel

- `forge/dispatch.py`: decorator `local` for `calls.py` functions. Under
  cloud it calls the function. Under solo it calls
  `forge/solo.py:OPS[name](*args, **kwargs)`; a name in
  `forge/solo.py:UNAVAILABLE` returns a failed result
  (`returncode=1`, `stderr="<name> is not available in Solo"`).
- Result type: `subprocess.CompletedProcess(args=[name], returncode,
  stdout, stderr)`.
- Git answers (run with `runner_git_env`, `git --git-dir
  $AUTOP_FORGE_GIT_DIR`, read-only subcommands): `compare_diff` (`git diff
  <start>...<end>`), `branch_ref` (`rev-parse --verify
  refs/heads/<branch>^{commit}`; a missing ref fails with gh's 404 text so
  `remote_proof` classifies it as today), `pr_review_comments` (stdout
  `[[]]`), `issue_comments_page100` (unavailable).
- Broker channel: `credentials/broker.py` gains a `forge` request
  `{op, args}` served only to the runner's own process (the peer check the
  broker already has, without the agent-tree allowance), forwarding to
  `PlaneClient.forge(job_id, op, args)` (`client.py`, the route of §Wire).
  `forge/solo.py:plane(env, op, **args)` is the only caller; it maps HTTP
  404 to a failed result whose `stderr` contains `HTTP 404`, and transport
  errors and 5xx to a failed result with `HTTP 503`.
- Guard `tests/test_forge_solo_ops.py`: the public functions of
  `calls.py` equal `OPS ∪ UNAVAILABLE`; every one is decorated.

### US9 — record reads

`forge/solo.py` operations, each returning stdout in the shape its caller
parses (check every call site listed in the inventory; tests run the real
callers):

| Function | Source | stdout |
|---|---|---|
| `pr_head_oid` | `pull` → `head.ref`, then git `rev-parse` | SHA |
| `pr_title_body` | `pull` | `title + "\n\n" + body` |
| `pr_diff` | `pull` → refs, then `git diff <base>...<head>` | diff |
| `pr_base_ref` | `pull` | base branch |
| `pr_head_and_comments` | `pull`, live head, `issue_comments` | `{"headRefOid", "comments":[{"id","body","author":{"login"}}]}` |
| `issue_labels` | `issue` | label names, one per line |
| `issue` | `issue` | JSON |
| `issue_comments` | `issue_comments` | `[[…]]` (slurped pages) |
| `issue_title` | `issue` | title |
| `api_get` | path router: `repos/<r>/issues/<n>` → `issue`; `…/dependencies/blocked_by` → `[]` (or `[[]]` when paginated); other paths fail "not available in Solo" | JSON |
| `pr_heads_for_branch` | `pulls_by_head`, open ones with the live head | SHAs, one per line |
| `open_pr_number_for_head` | `pulls_by_head` open | number or empty |
| `pull`, `pull_get` | `pull`, with `head.sha` replaced by the live head and `head.repo.full_name` = the repository | JSON |

"Live head" is `refs/heads/<head.ref>` in the git directory; when the
branch is gone the stored SHA is returned.

### US10 — writes, refusing `gh`, push pin

- `forge/solo.py`: `create_draft_pr` → `open_pull`; stdout
  `local/<name>/pull/<n>` so the caller's `/pull/(\d+)` parse works; a 409
  → a failed result whose stderr contains `already exists`. `comment_pr`
  → `comment`.
- `credentials/env.py`: under solo the per-job `gh` shim is
  `credentials/gh_refuse.py` (prints `gh is not available in Solo`, exit
  1); `AUTOP_REAL_GH` is not set. The git credential helper is not
  installed (no host to answer for).
- `executor/routing.py` / `settings.py`: under solo the `gh` entries are
  removed from the allowed tools and `Bash(gh:*)` is denied.
- Push pin: the four kinds' brokers set, under solo,
  `push_repo=<git_dir>`; `credentials/push_refs.py:repo_refused` compares
  resolved push URLs with that absolute path when the pin is a path (the
  GitHub comparison is unchanged otherwise). `push_refs` stays
  `refs/heads/<branch>`.

### US11 — implement

- `executor/prompts.py` and `executor/implement.py`: a solo variant of the
  implement contract, selected by the profile. It embeds the task (title,
  body, comments read through forge calls, inside the untrusted-evidence
  framing) and replaces the `gh issue view`, `gh pr create`, `gh pr view`,
  ask-on-issue, human-task, spec-deviation-comment and PR-label passages
  with: commit and push the task branch; write `.autop/pr.md` (first line
  title, blank line, body ending with `Closes #<n>`; deviations and open
  questions go in the body); the runner opens the change request.
- `executor/implement_publish.py` / `publication.py`: under solo
  `create_draft_pr` takes title and body from `.autop/pr.md` when it
  parses (reuse the parser of `implement_pre_review.py`), else the
  standard title and body. The label is passed as today.
- `pre_pr_review_guard` is not armed under solo (there is no `gh pr
  create` to guard); `publish_guard` is unchanged. Resume prompt
  (`implement_recovery.py`) gets the same substitution.
- Byte-identity test for the cloud prompt (golden text captured from the
  pre-change builder with fixed inputs).

### US12 — repair, revision, reviewer prompts

- `executor/review_task.py`, `review_completion.py`,
  `pre_review_outcome.py`, `pre_review.py`, `address_review.py`: solo
  variants that embed the conversation (from `pr_head_and_comments`) and
  replace "post a comment with `gh pr comment`" by "write
  `.autop/reply.md` starting with exactly these lines"; the Waits-on and
  "open that PR" passages are dropped.
- After the agent and before the completion snapshot, under solo: if
  `.autop/reply.md` exists and starts with the required marker lines, the
  runner posts it with `comment_pr` and removes the file; otherwise
  nothing is posted. The existing snapshot then finds the coder's comment
  (author `packet.bots.coder`).
- `executor/review.py`, `review_diff.py`: reviewer prompt wording under
  solo (no `gh`, "change request"); the verdict contract is unchanged.
- Byte-identity tests for the cloud prompts. The last runner story also
  bumps the runner version so the release publishes.

## Rollout

- Integration branch `epic/106-solo-runner` in both repositories.
  Release order `autop-dev/atc` → `autop-dev/runner`.
- atc release: deploys production; the cloud plane accepts 16–39 and
  sends nothing new. runner release: version bump publishes the wheel and
  image; a cloud runner at 39 behaves as at 38.
- Rollback: revert either release; no data or stored wire state.

## Verification

- atc: `ruff format --check .`, `ruff check .`, `pytest -v`.
- runner: ruff, `bash -n` and `shellcheck -S warning` on hooks,
  `pytest -v`.
- US13 runs only where a runner checkout with the solo setting is
  pinned; CI checks out atc alone and skips it, so the implementing job's
  run and the epic's release job are its evidence.
- Manual, after both releases (not a story task): `setup init`, `autop
  runner` with `AUTOP_PROFILE=solo` and a real CLI, `setup task`, `setup
  state` until `approved_sha` is set.
