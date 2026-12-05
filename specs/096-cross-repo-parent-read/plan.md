# Implementation Plan: Read a cross-repository native parent under least-privilege tokens

**Spec**: [spec.md](spec.md) · **Decisions**: [DECISIONS.md](DECISIONS.md)

## Summary

One change in atc, three parts. (1) A relationship credential: an ATC
installation token for the project's repositories with read access to
issues only. (2) The two parent walks send the parent-link request with
it when their caller uses per-repository tokens. (3) Both walks accept a
404 as "no parent" only when the asked issue's own payload names no
parent; otherwise they refuse. The test fake learns to hide a parent the
token cannot read. No migration, no packet or protocol change, no
configuration key.

## Technical Context

- atc: Python 3.13; seams read at `36a02f2`.
- `atc/github/apps.py` `installation_token` (:92): takes `repository_ids`
  and `permissions`; cache key is `(installation, repos, permissions)`.
- `atc/github/repo_auth.py` `token_for_repo` (:6): one-repository token for
  nested plane reads.
- `atc/flows/epic_routing.py`:
  - `project_repos` (:39): casefolded names of the project's repositories.
  - `root_parent(client, token, repo, number, allowed)` (:89): the walk; a
    404 returns `found`.
  - `resolve(client, token, repo, number, allowed, *, body, base, epic)`
    (:137): calls `root_parent`, then reads sub-issues, blocked-by lists
    and branches with per-repository tokens.
  - `_parents(ctx, repo, pr)` (:247): loads the project through
    `WorkspaceStore`, calls `root_parent` with
    `getattr(ctx, "token_for_repo", None) or ctx.token`, caches per PR
    evaluation. Consumers: `direct_story`, `expected_base`, `check_pr`,
    `unchanged_pr`.
- `atc/github/reads.py` `root_epic(client, token, repo, issue, *, strict,
  within)` (:152): a 404 breaks the loop in both modes.
- `atc/flows/implement.py`: `_refuse_held` (:360) calls
  `root_epic(strict=True, within=allowed)` and maps `GitHubError` to
  `_unverified(number, "parent lookup failed")`; `build_job` (:398) reads
  the issue, builds the `token_for_repo` closure (:465) and calls
  `_refuse_held` (:475) and `epic_routing.resolve` (:476).
  `_atc_installation` (:68) returns the live installation id of an account.
- `atc/flows/comment_guard.py` `_parent_hold` (:148): strict `root_epic`
  with `reads.token_for_repo`; `reads.project` is at hand.
- `atc/github/client.py`: `GitHubError(status, what)`, `GitHubUnavailable`,
  `GitHubRefused`.
- Tests: `tests/fakegithub.py` (`_mint` records `minted`,
  `token_repositories`, `token_permissions`; `_authorised(bearer, repo)`
  honours `enforce_repository_scope`; the issue read is the
  `len(parts) == 6 and parts[4] == "issues"` branch),
  `tests/fake_plane.py` `_plane_route` (the `/parent` branch reads
  `self.parents`), `tests/test_action_repo_scope.py` (`scoped` fixture, no
  database), `tests/test_epic_routing.py` (database cases),
  `tests/test_human_task_epic.py`, `tests/test_comment_guard.py`.

## Design

Names below are hints; the behaviour is required.

### 1.1 Relationship credential (FR-001, FR-006)

`atc/github/repo_auth.py`: `relationship_token(svc, installation_id,
repo_ids) -> str` returns
`svc.apps["atc"].installation_token(installation_id,
repository_ids=sorted(set(repo_ids)), permissions={"issues": "read"}).token`.
An empty id list raises `GitHubRefused`. No `fresh=True`: the existing
cache serves repeated walks. The function adds no query; callers pass
`[*project.repo_ids, project.control_repo_id]` from a project they loaded
through `WorkspaceStore` or were handed by a workspace-scoped caller.

### 1.2 The "no parent" confirmation (FR-004, FR-005)

`atc/github/reads.py`:

- `class HiddenParent(GitHubError)` with the status 404 and the text
  `an issue parent that cannot be read`.
- `parent_reference(payload) -> str | None`: the `parent_issue_url` of an
  issue payload; `None` when the key is absent or null; any other value is
  returned as a string (a non-string is returned as `""`, which counts as
  a named parent).
- `named_parent(client, token, repo, number, payload=None)`: returns
  `parent_reference` of `payload`, or of
  `GET /repos/{repo}/issues/{number}` read with `token` when no payload is
  given. A payload that is not a JSON object raises `GitHubError`.

### 1.3 `root_epic` (FR-002, FR-004, FR-005, FR-007)

New keyword `relations: str | None = None`. The `/parent` bearer is
`relations` when given, else today's choice. In strict mode, on a 404:
take the current payload (the parent returned by the previous hop, or on
the first hop `named_parent(...)` with `token(cur_repo)`); if it names a
parent raise `HiddenParent`; else end the walk as today. Non-strict mode
is byte-for-byte today's behaviour apart from the bearer choice, and no
non-strict caller passes `relations`.

### 1.4 `root_parent` and `resolve` (FR-002, FR-004, FR-005)

`root_parent(..., *, relations=None, issue=None)`: same bearer rule. On a
404, the current payload is `issue` on the first hop (read through
`named_parent` when `None`) and the previous hop's parent afterwards. When
it names a parent: parse
`https://<host>/repos/{owner}/{repo}/issues/{number}`; a repository
outside `allowed` raises the existing
`epic-base: parent repository outside project`; anything else, a
malformed reference included, raises
`epic-base: native parent exists but cannot be read`. A `GitHubError` from
the confirming read raises the existing
`epic-base: parent lookup unavailable`.

`resolve(..., relations=None, issue=None)` passes both through and changes
nothing else: sub-issue, blocked-by and branch reads keep their tokens.

### 1.5 Callers (FR-002, FR-003, FR-006)

- `implement.build_job`: after the issue read, mint the relationship
  credential with `installation_id` and the project's ids. A `GitHubError`
  from the mint raises `_unverified(issue_number, "parent lookup failed")`
  for a fresh build and propagates for a recovery, as the per-repository
  mint above it does. Pass `relations` to `_refuse_held` and to `resolve`;
  pass the issue payload already read to both.
- `implement._refuse_held`: forwards `relations` and the payload to
  `root_epic`; `HiddenParent` maps to
  `_unverified(number, "parent not readable")`, other `GitHubError` as
  today.
- `epic_routing._parents`: when `ctx` has `token_for_repo`, mint the
  relationship credential for the project it already loads (installation
  id through `implement._atc_installation(ctx.svc, project.account_id)`)
  once per cache miss and pass it to each `root_parent` call. Without
  `token_for_repo` pass `None`. A `Rejected` or `GitHubError` from the
  mint reaches `check_pr`'s existing handler, which answers
  `epic-base: lookup unavailable` for `GitHubError`.
- `comment_guard._parent_hold`: mint from `reads.project` and
  `reads.installation_id`, pass `relations`. `HiddenParent` propagates as
  the `GitHubError` it is; the guard's caller already treats a failed
  strict walk as unavailable policy.

### 1.6 Test fake (FR-008)

- `tests/fake_plane.py`, `/parent` branch: when
  `enforce_repository_scope` is set, derive the parent's repository from
  the registered parent's `repository_url` (the child's repository when
  absent) and answer 404 unless `_authorised(bearer, parent_repo)`.
- `tests/fakegithub.py`, issue read: add `parent_issue_url` built from
  `self.parents[(repo, number)]` when one is registered; leave the key out
  otherwise. A test may register a parent in `self.parents` whose
  repository is not in the installation to model a hidden parent.
- Record the bearer with each request (a parallel list or a third tuple
  field that existing assertions on `requests` do not see) so S10 can
  assert where the relationship credential was sent.

## Contracts and consumers

No contract changes: no packet field, outcome, protocol constant, schema,
label, board field or configuration key. Two new refusal texts reach
people through the existing channels (job refusal reason, merge-skip
note): `epic-base: native parent exists but cannot be read` and the
`(parent not readable)` cause of the holds message. `root_parent`,
`resolve` and `root_epic` gain optional keywords; every existing caller
that does not pass them keeps its behaviour except for the confirmation
of a first-hop 404 in `root_parent` and strict `root_epic`.

## Constitution Check

- I. Tenancy: the credential's repository ids come from a project loaded
  through `WorkspaceStore`; no query without a workspace is added; a
  parent outside the project is still refused before anything of it is
  used. Pass.
- II. Credentials: the new token is narrower in permission than any token
  the plane mints for these paths today, is repository-restricted, lives
  only in the existing in-memory cache and is not written to a packet,
  event, log or prompt. Pass.
- III. Fenced mutations: read-only change; no GitHub write, lease or lock
  is touched. Pass.
- IV. Bounded execution: holds are read where they were missed; unknown
  stays a refusal. Pass.
- V. Contracts and core semantics: no wire change; the walk again finds
  the parent the core's walk found, and the refusal for an unreadable
  parent is recorded in DECISIONS.md. Pass.
- VI. Self-development: tests use the HTTP fake and disposable databases;
  merging to `main` deploys the plane through the repository's CI. Pass.

## Verification

New cases named in tasks.md in `tests/test_action_repo_scope.py` (no
database, run in the job) and `tests/test_epic_routing.py`,
`tests/test_human_task_epic.py`, `tests/test_comment_guard.py` (database
cases run in CI), then the atc gates. No browser or signed-in
verification by the job. The check a person makes after release is in
spec.md §Verification by a person after release.
