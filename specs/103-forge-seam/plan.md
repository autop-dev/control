# Implementation Plan: Forge seam

**Branch**: `103-forge-seam` | **Date**: 2026-12-21 | **Spec**: [spec.md](spec.md)

**Input**: `specs/103-forge-seam/spec.md`; inventory of atc `5889eec` and
runner `3ab3101`.

## Summary

Make the existing GitHub packages the complete boundary. In atc, the 56 raw
client calls outside `atc/github/` become package functions, the 24 token
mint sites go through one package function, and a guard test with a per-file
allowance keeps it so. In the runner, a new `autop_runner/forge/` package
issues the 20 `gh` invocations of job-execution code and owns the github.com
conventions, with the same kind of guard. Nothing behaves differently.

## Technical Context

**Language/Version**: Python 3.13 (both repositories)

**Primary Dependencies**: atc: FastAPI, httpx, psycopg 3. runner: httpx,
subprocess `gh`/`git`. No new dependency.

**Storage**: none touched (no migration, no store change)

**Testing**: pytest; atc's `tests/fakegithub.py` transport fake; runner's
fake `gh` executables, bare-repo remotes and `sh` fakes

**Project Type**: two services (control plane, executor)

**Constraints**: byte-identical requests and `gh` argument lists; no wire,
protocol, settings, prompt or shim-rule change; at most 300 changed
production-code lines per story

**Scale/Scope**: atc 56 call sites in 23 files and 24 mint sites in 18
files; runner 20 `gh` sites in 9 files and 10 convention sites in 7 files

## Constitution Check

- **I. Tenancy**: no store or API path changes; token scoping to the
  project's repositories is passed through unchanged (US8). PASS.
- **II. Credentials**: no token is stored, logged or placed in a packet; the
  App identity of every mint is unchanged and asserted by the fake GitHub.
  PASS.
- **III. Fenced mutations**: the merge, auto-merge, sub-issue and blocked-by
  writes keep their callers' epoch checks and transactions; only the request
  construction moves. PASS.
- **IV. Trusted intake**: webhook and OAuth code is not touched. PASS.
- **V. Versioned contracts**: no wire message changes; protocol ranges stay
  `16..36`. Core semantics are preserved by construction. PASS.
- **VI. Self-development**: atc `main` deploys on merge of the epic release
  PR; every story is independently releasable. The runner's declared
  version is not bumped, so nothing publishes. PASS.

## Rules that apply to every story

1. **Move the request, not the logic.** A moved call becomes a package (or
   forge-module) function that builds and issues exactly the request the
   site issued. Everything the site did with the answer stays at the site:
   parsing, shaping, `try`/`except`, retries, backoff, logging, decisions.
2. **Same request** means the same method, path string (a query written in
   the path stays in the path; one passed as `params` stays in `params`),
   headers, JSON body, GraphQL document and variables, `bearer`, `ok` set,
   paging mode (`request` vs `paginate_list` vs `paginate`), byte cap and
   `what` label. Where two sites issue the same request with different
   `what` labels or `ok` sets, the shared function takes that as a
   parameter and each site passes its own value.
3. **Reuse before adding.** Use an existing package function only when it
   issues the same request and returns what the site needs; otherwise add
   one. Never change an existing function's request to fit a new caller.
4. **Shape.** New atc functions follow the package's dominant shape:
   `fn(client, token, repo, …)`; node-id operations take
   `fn(client, token, node_id)`. They return what the raw call returned to
   the site (`response.json()`-style body, the list, or the GraphQL data)
   and let the client's exceptions propagate.
5. **Names.** Function names below are the plan's proposal. A different
   name needs no decision; a different module placement or shape is stated
   in the PR.
6. **Tests.** Existing tests keep their assertions. Allowed edits: imports,
   patch targets for a moved call, and the guard's allowance. Each story
   adds direct tests for its new functions against the existing fakes.
7. **Guard allowance.** A story lowers the allowance of exactly the files it
   migrates. A count that differs from this plan at the job's base commit
   is recorded as found, stated in the PR, and migrated by the owning
   story.
8. **No other change.** No renaming, reformatting beyond the touched lines,
   constant deduplication, or behaviour fix. A defect found on the way is
   reported in the PR, not fixed.

## atc

### Guard (US1, extended by US8)

`tests/test_forge_boundary.py` (new) parses every `*.py` under `atc/`
outside `atc/github/` with `ast` and counts `Call` nodes whose function is
an attribute named `request`, `graphql`, `graphql_aliases`, `paginate`,
`paginate_list` or `get_capped` and whose receiver's source text either
contains `github` or is the bare name `client` or `gh`. `ALLOWANCE` maps a
relative path to a count; two entries carry `PERMANENT` reasons. The test
fails with one line per offending file: path, line numbers, operation, and
"above allowance", "no allowance" or "below allowance: lower it". A helper
that takes a source string makes the rule itself testable (S2, S3) without
touching the tree. A non-GitHub receiver that matches the heuristic gets an
allowance entry with its reason instead of a weaker rule.

Initial allowance (inventory): `flows/targetmerge.py` 9,
`flows/epic_release.py` 6, `flows/boardsnap.py` 5, `flows/epic_routing.py`
4, `flows/sweep.py` 4, `flows/epic.py` 3, `flows/main_ci.py` 3,
`orphans.py` 3, `actions.py` 2, `flows/implementation_hold.py` 2,
`flows/read_repos.py` 2, `flows/setup_actions.py` 2, and 1 each for
`authoring_actions.py`, `autop_blocker_task.py`, `epic_finding_task.py`,
`human_followup_task.py`, `incident_task.py`, `flows/audit_actions.py`,
`flows/declared_gates.py`, `flows/intake.py`, `flows/issue_mention.py`,
`flows/reap.py`, `flows/reconcile.py`; permanent: `auth/oauth.py` 4,
`webhook_recovery.py` 2.

US8 adds a second rule to the same file: no `Call` whose function is an
attribute named `installation_token` outside `atc/github/`, no allowance.

### Call-site map

| Story | Site (file:line at `5889eec`) | Request | Package function |
|---|---|---|---|
| US1 | flows/targetmerge.py:87 | GraphQL `PullDetail` | `pulls.detail_graph(client, token, repo, number)`; the `_DETAIL` document moves to `pulls.py` unchanged |
| US1 | flows/targetmerge.py:127 | `GET /repos/{repo}/issues/{n}/timeline` (paginated) | `issues.timeline(client, token, repo, number)` |
| US2 | flows/targetmerge.py:240, 263, 286, 693 | GraphQL `disablePullRequestAutoMerge` | `pulls.disable_auto_merge(client, token, node_id)`; document moves |
| US2 | flows/targetmerge.py:721 | GraphQL `enablePullRequestAutoMerge` | `pulls.enable_auto_merge(client, token, node_id)`; document moves |
| US2 | flows/targetmerge.py:305, 706 | `PUT /repos/{repo}/pulls/{n}/merge` | `pulls.merge_squash(client, token, repo, number, sha)` |
| US3 | flows/boardsnap.py:73 | GraphQL issue details (built per chunk) | `boardreads.issue_details(client, token, chunk)`; `_details_query` moves |
| US3 | flows/boardsnap.py:114 | GraphQL open pull requests (cursor) | `boardreads.open_pulls_page(client, token, owner, name, cursor)`; `_OPEN_PRS` moves |
| US3 | flows/boardsnap.py:257 | GraphQL aliases "blocker states" | `boardreads.blocker_states(client, token, parts)` returning `(data, failed)` |
| US3 | flows/boardsnap.py:180, flows/intake.py:647 | `GET …/issues/{n}/dependencies/blocked_by` (paginated) | `issues.blocked_by_items(client, token, repo, number)` unless existing `issues.blocked_by` is the same request (rule 3) |
| US3 | flows/boardsnap.py:211, flows/declared_gates.py:24 | issue timeline | `issues.timeline` (US1) |
| US4 | flows/epic_release.py:328 | `GET /repos/{repo}/pulls/{n}` | `pulls.pull` if same request, with `what` passed (rule 2) |
| US4 | flows/epic_release.py:355, flows/read_repos.py:28 | `GET /repos/{repo}` | `reads.repository(client, token, repo)` |
| US4 | flows/epic_release.py:372 | `GET /repos/{repo}/pulls` (one page, params) | `pulls.pulls_page(client, token, repo, params)` |
| US4 | flows/epic_release.py:387, 446, flows/read_repos.py:39 | `GET /repos/{repo}/branches/{branch}` | `refs.branch(client, token, repo, branch)` |
| US4 | flows/epic_release.py:467 | `GET /repos/{repo}/commits/{sha}/check-runs` | `pulls.check_runs(client, token, repo, sha)` |
| US4 | flows/main_ci.py:93 | `GET /repos/{repo}/issues?state=open&labels=autop` (paginated) | `issues.list_path(client, token, repo, query, what)` (see below) |
| US4 | flows/main_ci.py:126 | `GET /repos/{repo}/actions/runs/{id}` | `pulls.workflow_run` if same request |
| US4 | flows/main_ci.py:148 | `GET /repos/{repo}/actions/workflows/{id}/runs` | `pulls.workflow_runs_of(client, token, repo, workflow_id, params)` |
| US5 | flows/epic_routing.py:59 | `GET /repos/{repo}` | `reads.repository` (US4) |
| US5 | flows/epic_routing.py:109 | `GET /repos/{repo}/issues/{n}/parent` | `reads.issue_parent(client, token, repo, number)` |
| US5 | flows/epic_routing.py:249, 263, flows/epic.py:116, 311 | branch | `refs.branch` (US4) |
| US5 | flows/epic.py:320 | `GET /repos/{repo}/pulls` (one page) | `pulls.pulls_page` (US4) |
| US5 | flows/setup_actions.py:125, 156 | capped anonymous contents read | `queries.public_bytes(client, repo, path, …)` wrapping `get_capped` and `_contents_url` |
| US6 | flows/sweep.py:189 | `GET /rate_limit` | `reads.rate_limit(client, token)` |
| US6 | flows/sweep.py:498 | issue parent | `reads.issue_parent` (US5) |
| US6 | flows/sweep.py:516 | `DELETE …/issues/{n}/sub_issue` | `refs.remove_sub_issue(client, token, repo, number, …)` |
| US6 | flows/sweep.py:524 | `POST …/issues/{n}/sub_issues` | `refs.add_sub_issue` if same request, else `refs.add_sub_issue_raw` |
| US6 | orphans.py:82 | open `human-task` issues (paginated) | `issues.list_path` |
| US6 | orphans.py:145 | blocked_by listing | `issues.blocked_by_items` (US3) |
| US6 | orphans.py:152 | `POST …/dependencies/blocked_by` | `issues.add_blocked_by` if same request, else a new function |
| US6 | flows/implementation_hold.py:94, 102 | `GET /{path}` built by the caller | `issues.hold_issue(client, token, path)`, `issues.hold_dependencies(client, token, path)`; path building stays at the site |
| US7 | incident_task.py:63, authoring_actions.py:166, autop_blocker_task.py:69, epic_finding_task.py:213, human_followup_task.py:135, actions.py:1000, 1175 | issue listings (paginated; some with `params`) | `issues.list_path` / `issues.list_params` |
| US7 | flows/audit_actions.py:355 | `GET /repos/{repo}/issues` (one page) | `issues.issues_page(client, token, repo, params)` |
| US7 | flows/reap.py:167 | `GET /repos/{repo}/pulls` (one page) | `pulls.pulls_page` (US4) |
| US7 | flows/reconcile.py:157, flows/issue_mention.py:565 | `GET …/issues/{n}/comments` (paginated) | `pulls.issue_comments` if same request, else `issues.comments` |

`issues.list_path(client, token, repo, query, what)` issues
`paginate_list(f"/repos/{repo}/issues?{query}", …)` for sites that write the
query in the path; `issues.list_params(client, token, repo, params, what)`
issues `paginate_list(f"/repos/{repo}/issues", params=params, …)` for sites
that pass `params`. Two functions because rule 2 forbids changing how a
site's query is encoded.

`boardreads.py` is a new module of `atc/github/` (the snapshot's three
GraphQL reads; `board.py` is at 447 lines and holds the board mutations).

Order of shared functions: `issues.timeline` lands in US1; `reads.repository`,
`refs.branch`, `pulls.pulls_page`, `issues.list_path` in US4;
`reads.issue_parent` in US5; `issues.blocked_by_items` in US3. Stories run
in number order (each atc story is blocked by the previous one), so a later
story finds them present.

### Token seam (US8)

`atc/github/repo_auth.py` gains

```
installation_token(svc, app, installation_id, *, repository_ids=None,
                   permissions=None, fresh=False) -> InstallationToken
```

returning `svc.apps[app].installation_token(installation_id, …)` with only
the keyword arguments the caller gave (so the token cache key is unchanged).
The module's two existing helpers call it. The 24 outside sites change from
`svc.apps["x"].installation_token(…)` to
`repo_auth.installation_token(svc, "x", …)`, keeping `.token`, `.expires_at`
or the object exactly as each site uses it: `actions.py` 3,
`verdicts.py` 2, `api/runner_v1.py` 1, `api/v1_board.py` 2,
`api/v1_console.py` 1, `flows/audit_actions.py` 1, `flows/audit.py` 1,
`flows/authoring_filing.py` 1, `flows/ci_rerun.py` 1, `flows/implement.py`
2, `flows/implementation_hold.py` 1, `flows/intake.py` 1,
`flows/reconcile.py` 1, `flows/review.py` 1, `flows/setup_actions.py` 1,
`flows/setup_facts.py` 2, `flows/sweep.py` 1, `flows/targetmerge.py` 1.
Reads of `svc.apps[x].slug`, `.jwt()` and bot logins are not mints and stay.

## runner

### Forge package (US9, US12)

```
autop_runner/forge/__init__.py   empty
autop_runner/forge/calls.py      every runner-code gh invocation (US9–US11)
autop_runner/forge/host.py       github.com conventions (US12); imports nothing from the runner
```

Every function in `calls.py` has the shape `fn(…, env=None, sh=None)`,
builds the argument list the site built, and returns
`(sh or gitops.sh)(argv, env=env)` — the `subprocess.CompletedProcess`. A
caller that imported `sh` by name (`publication.py`, `remote_proof.py`)
passes `sh=sh`, so a test that replaces that module's `sh` still intercepts
the call; a caller that used `gitops.sh` passes nothing and `calls.py`
resolves `gitops.sh` at call time through the module attribute, so a test
that replaces `gitops.sh` still intercepts it. Extra `subprocess` arguments
a site passed (`timeout`, `cwd`, `input`) are parameters of the function.

| Story | Site (file:line at `3ab3101`) | `gh` invocation | `calls` function |
|---|---|---|---|
| US9 | executor/review_diff.py:49 | `pr view N --repo R --json headRefOid --jq .headRefOid` | `pr_head_oid(repo, pr)` |
| US9 | executor/review_diff.py:544 | `pr view … --json title,body -q …` | `pr_title_body(repo, pr)` |
| US9 | executor/review_diff.py:559 | `pr diff N --repo R` | `pr_diff(repo, pr)` |
| US9 | executor/review_diff.py:563 | `api -H Accept: …v3.diff repos/R/compare/A...B` | `compare_diff(repo, start, end)` |
| US9 | executor/review_worktree.py:459 | `pr view … --json baseRefName` | `pr_base_ref(repo, pr)` |
| US9 | executor/review_worktree.py:581 | `pr view … --json headRefOid,comments` | `pr_head_and_comments(repo, pr)` |
| US9 | executor/review_completion.py:141 | `api repos/R/pulls/N/comments?per_page=100 --paginate --slurp` | `pr_review_comments(repo, pr)` |
| US10 | executor/implement_publish.py:50 | `issue view N --json labels` | `issue_labels(repo, issue)` |
| US10 | executor/implement_publish.py:76 | `api repos/R/issues/N` | `issue(repo, issue)` |
| US10 | executor/implement_publish.py:80 | `api repos/R/issues/N/comments --paginate --slurp` | `issue_comments(repo, issue)` |
| US10 | executor/implementation_hold.py:122 | `api {path} [--paginate --slurp]` | `api_get(path, paginate=False)`; path building stays at the site |
| US10 | executor/issue_mention.py:128 | `api repos/R/issues/N/comments?per_page=100 --paginate --slurp` | `issue_comments_page100(repo, issue)` |
| US10 | executor/implement_recovery.py:93 | `pr list --head B --state S --json headRefOid` | `pr_heads_for_branch(repo, branch, state)` |
| US11 | executor/publication.py:377 | `api repos/R/pulls --method GET -f state=open -F per_page=1 -f head=… --jq …` | `open_pr_number_for_head(repo, owner, branch)` |
| US11 | executor/publication.py:444 | `api repos/R/pulls/N` | `pull(repo, pr)` |
| US11 | executor/publication.py:571 | `pr create --draft …` | `create_draft_pr(repo, head, base, title, body, labels)` |
| US11 | executor/publication.py:637 | `issue view N --json title` | `issue_title(repo, issue)` |
| US11 | executor/publication.py:666 | `pr comment N --body …` | `comment_pr(repo, pr, body)` |
| US11 | executor/remote_proof.py:196 | `api repos/R/git/ref/heads/B --method GET` | `branch_ref(repo, branch)` |
| US11 | executor/remote_proof.py:301 | `api repos/R/pulls/N --method GET` | `pull_get(repo, pr)` |

Two functions that differ only by a flag (`pull` / `pull_get`,
`issue_comments` / `issue_comments_page100`) stay two functions: the
argument lists differ today and must not change.

### Guard (US9, extended by US12)

`tests/test_forge_boundary.py` (new) parses every `*.py` under
`autop_runner/executor/` and counts `ast.List` nodes whose first element is
the string constant `gh`. `GH_ALLOWANCE` starts as `implement_publish.py`
3, `implement_recovery.py` 1, `implementation_hold.py` 1,
`issue_mention.py` 1, `publication.py` 5, `remote_proof.py` 2,
`review_completion.py` 1, `review_diff.py` 4, `review_worktree.py` 2, with
the same above/below/missing rule as atc, and ends empty after US11.

US12 adds `LITERAL_EXCEPTIONS`: string constants matching
`github\\?\.com` or `refs/pull/` in `autop_runner/executor/`,
`autop_runner/credentials/` (except `gh_wrapper.py`) and
`autop_runner/config.py`, counted per file, are allowed only in listed files
with a count and a reason. Docstrings (a string expression that is the first
statement of a module, class or function) are not counted; f-string parts
are. Expected after US12: `executor/authoring_prompt.py` 1 (agent prompt
wording, out of scope). The implementer records what it finds with a reason
per file; a literal that is code moves to `forge/host.py`.

### Conventions (US12)

`forge/host.py` defines, with today's values:

| Name | Value | Used by (file:line at `3ab3101`) |
|---|---|---|
| `WEB_BASE` | `https://github.com/` | executor/prepare.py:44 (`GITHUB` stays as a name bound to it so tests and callers that import it keep working) |
| `ORIGIN_RE` | the three-form origin pattern, unchanged | config.py:36–39 (`_ORIGIN_RE` stays as a name bound to it) |
| `CREDENTIAL_HOST`, `CREDENTIAL_URL`, `REPO_PREFIXES` | `github.com`, `https://github.com`, `("https://github.com/", "github.com/")` | credentials/env.py:160–161, credentials/git_helper.py:38, :56 |
| `push_url(repo)` | `https://github.com/{repo}` | credentials/push_refs.py:226 |
| `pull_head_ref(number)` | `refs/pull/{number}/head` | executor/review_checkout.py:151, :161, executor/reap_inspect.py:186 |

`credentials/gh_wrapper.py`, `autop_runner/issues.py`, `skills.py`,
`mobile/` and `setup/` are not scanned and not changed.

## Contract changes

None. No schema, API, wire field, config key, label, board field, prompt or
tool-policy string changes. `atc/github/` gains public functions and one
module (`boardreads.py`); `autop_runner/forge/` is new. Consumers: only the
call sites named above.

## Rollout

- Both repositories are integration repositories with branch
  `epic/103-forge-seam`. Stories merge there; one release PR per repository
  targets `main`. No release order: the two repositories do not depend on
  each other.
- atc: PRs into `epic/*` run no CI (C56), so each story runs the local
  gates; the release PR runs the full CI including the PostgreSQL-backed
  suite and coverage gate, then `main` deploys. The release PR body states
  that the change is behaviour-preserving and that production deploys on
  merge.
- runner: no version bump, so the release publishes nothing; the change
  ships with the next versioned release.
- Rollback: revert the release merge commit; no data or wire state to undo.

## Verification

- atc: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`,
  `.venv/bin/pytest -v` (database cases need `ATC_TEST_DATABASE_URL`; about
  1.5 minutes on four workers).
- runner: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`,
  `.venv/bin/pytest -v` (runtime unknown), via `autop-tool-output` in jobs.
- No visual or interactive verification exists for this feature.
