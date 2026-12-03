# Feature: Operator-declared read-only sibling repositories for Autop jobs

**Feature branch:** `079-read-only-sibling-repos` · **Created:** 2026-11-19 · **Status:** ready to file
**Repositories:** `autop-dev/atc`, `autop-dev/runner`, `autop-dev/web`

## Problem

On 2026-11-18, `example-co/envoy#354` (PR #369) had to refresh proto copies
from `example-co/api`: envoy's `bin/copy_protos.sh` copies
`../example-co-api/grpc/internalapi/*.proto`. The implement and address jobs
could not do it:

- `git fetch`, `git ls-remote` and `gh api repos/example-co/api/...` answered
  "Repository not found". The job token is a Coder installation token with
  `repository_ids=[job repo]` (atc `api/runner_v1.py` `publishing_token`,
  scope from `store/leases.py` `publishing_scope`), and the runner's git
  credential helper serves that one token for every github.com URL
  (`credential.https://github.com.useHttpPath=false`, runner
  `credentials/env.py`).
- The sibling clone the script read was stale (clones are only fetched by
  `prepare_repo`) and had been left mid-`git merge` by an earlier job.
  Nothing resets base clones or sibling directories between jobs.
- The coder answered NO_CHANGE, pre-review failed twice on the same head, the
  PR went `needs-human`, and a human ran the copy by hand.

Runner R031 and control C24 rejected widening job tokens to sibling
repositories and left it to the operator. This feature gives the operator
that choice in a narrow, declared, read-only form (DECISIONS.md D1).

## Glossary

- **Job repository**: the repository a job's packet names; the only one it
  may push to.
- **Read repository**: a repository of the same project that the project
  config declares readable for jobs of a given job repository.
- **Read set**: the `read_repos` list frozen into a job's packet when the
  plane builds it.

<a id="user-story-1"></a>
## User Story 1 — The operator declares read repositories and the plane freezes them into job packets (P1)

As a project operator, I declare in project config which repositories of the
same project a job for each repository may read, and every agent job for that
repository carries the resolved list, so a runner knows exactly what to check
out and the plane knows what it may later mint.

**Acceptance scenarios**

1. **S1.1** Given a project with repositories `org/envoy` and `org/api`, When
   the operator saves `"read_repos": {"org/envoy": ["org/api"]}`, Then the
   config is accepted and `read_repos_for("org/envoy")` returns `["org/api"]`.
   [FR-001]
2. **S1.2** Given the same project, When the operator saves a map whose key or
   target is not a project repository nor its control repository (including a
   repository of another organisation), or a repository listed as its own
   target, or more than 5 targets for one key, or a non-list value, Then the
   save is refused with 422 and a message naming the offending repository or
   rule, and the stored config is unchanged. [FR-001, FR-002]
3. **S1.3** Given that config, When the plane builds an implement,
   issue_mention, ci_fix, conflict_fix, address_review, pr_review, pre_review
   or epic_finalize job for `org/envoy` whose base is `epic/004-x` and
   `org/api` has a branch `epic/004-x`, Then the packet carries
   `read_repos: [{"repo": "org/api", "id": <github id>, "ref": "epic/004-x"}]`.
   [FR-003, FR-004]
4. **S1.4** Given the same job but `org/api` has no `epic/004-x` branch, or the
   job's base is not an `epic/` branch, Then the entry's `ref` is `org/api`'s
   default branch. [FR-004]
5. **S1.5** Given a packet with a non-empty `read_repos`, Then its
   `min_protocol` is at least `READ_REPOS` (32), combined with other gates by
   maximum; a runner that negotiated 31 is not offered it, one at 32 is. A
   packet for a repository without read repositories has no `read_repos` key
   and today's `min_protocol`. [FR-005, FR-006]
6. **S1.6** Given a target that was removed from the project after the config
   was saved, When a packet is built, Then that target is left out of
   `read_repos`; a project_audit, review_arbitration or authoring_turn packet
   never carries the key. [FR-003]

<a id="user-story-2"></a>
## User Story 2 — The token endpoint mints a read-only token for a frozen read repository (P1)

As the plane, I mint a read-only, single-repository Coder token for a read
repository only when the job's stored packet lists it, so a runner can never
widen its own access.

**Acceptance scenarios**

1. **S2.1** Given a job whose stored packet has `read_repos` naming `org/api`,
   When its current lease asks `POST /api/runner/v1/jobs/{id}/token` with
   `read_repo: "org/api"`, Then the Coder App mints with
   `repository_ids=[api id]`, every permission `read`, `fresh=True`; the
   response names `org/api`; one `audit_log` row records action
   `publishing_token` with the job, `repo: "org/api"`, `read_repo: true` and
   the permissions, never the token. [FR-007, FR-008]
2. **S2.2** Given the same job, When the request names a repository not in the
   stored packet's `read_repos` (a project repository, a non-project
   repository, a cross-organisation one), Then the answer is 422 and nothing
   is minted, even if the request body also carries other fields. [FR-007]
3. **S2.3** Given a listed read repository, When the lease is expired or
   superseded, the epoch is stale, the project is paused, ownership is
   unverified, the repository left the project, Coder no longer covers it,
   it moved to another organisation, or the attempt negotiated below 32, Then
   the request is refused as the job-repository path refuses today and
   nothing is minted. [FR-007]
4. **S2.4** Given any job, When the request has no `read_repo`, Then the token
   and audit row are exactly as today (the existing single-repo assertions
   still pass); `audit_repo` and `read_repo` together are 422. [FR-009]

<a id="user-story-3"></a>
## User Story 3 — The runner's credentials select a token by repository path (P1)

As a runner job, git and gh get the job token for the job repository, a
read-only token for a frozen read repository, and nothing for any other
repository, while pushes stay limited to the job repository.

**Acceptance scenarios**

1. **S3.1** Given a job env, Then git is configured with
   `credential.https://github.com.useHttpPath=true`, and the helper, asked
   `get` for path `org/envoy.git` (the job repository), returns the job token
   as today. [FR-010, FR-011]
2. **S3.2** Given a packet whose `read_repos` names `org/api`, When the helper
   is asked for path `org/api` or `org/api.git`, Then it asks the broker
   `token org/api`, the broker calls the plane with `read_repo: "org/api"`,
   and the helper returns that token; no token is cached. [FR-011, FR-012]
3. **S3.3** Given any other path (an undeclared project repository, another
   organisation), Then the helper prints nothing and the broker makes no plane
   call; git reports "Repository not found" as today. [FR-011, FR-012]
4. **S3.4** Given a job, When git pushes to `org/api`, Then the existing push
   guard refuses it (push repository and refs unchanged). [FR-013]
5. **S3.5** Given the gh wrapper, When the command has `-R org/api`,
   `--repo org/api`, `--repo=org/api` or is `gh api repos/org/api/...`, Then
   it runs with the read-only token for `org/api`; every other command
   (including an undeclared `-R`) uses the job token as today. [FR-014]
6. **S3.6** Then the runner's `PROTOCOL_MAX` is 32 and the plane client sends
   `read_repo` only when asked to. [FR-006, FR-012]

<a id="user-story-4"></a>
## User Story 4 — Coding jobs get fresh read-only checkouts of their read repositories (P1)

As the coding agent, I find a clean detached checkout of each declared read
repository at the frozen ref, named in my environment and prompt, so a script
like `copy_protos.sh` reads current inputs and nothing I do can damage a base
clone.

**Acceptance scenarios**

1. **S4.1** Given an implement, issue_mention, ci_fix, conflict_fix or
   address_review packet whose `read_repos` names `org/api` at ref `R`, When
   the executor prepares the job, Then before the agent starts it fetches `R`
   into `org/api`'s base clone with the read-only token and adds a detached
   worktree at the fetched sha under a job-owned read directory; the base
   clone's working tree, index, `HEAD` and any `MERGE_HEAD` are unchanged.
   [FR-015, FR-016]
2. **S4.2** Given that checkout, Then the agent env has
   `AUTOP_READ_REPOS` (JSON list of `repo`, `ref`, `sha`, `path`) and
   `AUTOP_READ_REPO_API=<path>`, and the prompt has a "Read-only
   repositories" section listing repo, ref, sha and path with the rule "read
   them, never modify, commit or push to them; record the sha you used in the
   PR body". [FR-017, FR-018]
3. **S4.3** Given the job finishes with success, failure or an exception, Then
   its read worktrees are removed and pruned from the base clones. Given a
   read worktree whose owning job is no longer alive (crash), Then the next
   read checkout on that clone and the `reap_worktrees` job remove it, and a
   live job's read worktree is never removed. [FR-019]
4. **S4.4** Given a read repository with no verified clone on this runner, or
   a fetch refused by the plane or GitHub, Then the job fails setup before the
   agent starts, with a reason naming the repository, and leaves no read
   worktree. [FR-020]
5. **S4.5** Given a packet without `read_repos`, Then the executor, env and
   prompt are exactly as today. [FR-021]
6. **S4.6** Then `implement_contract` and `HUMAN_INTERVENTION_POLICY` say the
   token covers this repository plus the listed read repositories, that a 404
   on a listed read repository is a real failure to report, and that a 404 on
   any other repository means it is not available to this job and should be
   declared in `read_repos`; they still forbid requesting an App
   installation, repository access or a wider token. [FR-022]

<a id="user-story-5"></a>
## User Story 5 — Review and finalize jobs get the same read checkouts (P2)

As a reviewer or epic finalizer, I can compare the job repository with the
same read inputs the coder used.

**Acceptance scenarios**

1. **S5.1** Given a pr_review, pre_review or epic_finalize packet with
   `read_repos`, Then the read checkouts, env and prompt section are provided
   and cleaned up exactly as in S4.1–S4.4. [FR-015–FR-020]
2. **S5.2** Given the epic finalize prompt, Then `TOKEN_SCOPE` and
   `ENVIRONMENT_LIMIT_GATE` distinguish a listed read repository (readable;
   a 404 is a real failure) from any other sibling (unchanged wording and
   classification). [FR-022]
3. **S5.3** Given those packets without `read_repos`, Then prompts and
   behaviour are exactly as today. [FR-021]

<a id="user-story-6"></a>
## User Story 6 — The console lists the new key (P3)

As an operator editing project config in the console, I see `read_repos` in
the list of known keys.

**Acceptance scenarios**

1. **S6.1** Given the project settings page, Then the config help lists
   `read_repos` and the already-missing `limits` key alongside the other
   keys; the JSON editor and its save path are unchanged. [FR-023]

## Requirements

- **FR-001** Project config MUST accept `read_repos`, an object mapping a
  repository full name to a list of repository full names, built with the
  existing repo-keyed parser, with a `read_repos_for(repo)` accessor
  returning `[]` when absent.
- **FR-002** Saving MUST refuse (422, message naming the repository or rule)
  a key or target outside the project's organisation, not a repository of the
  project nor its control repository, a target equal to its key, duplicate
  targets, a non-list value, or more than 5 targets per key.
- **FR-003** The packet builders for implement, issue_mention, ci_fix,
  conflict_fix, address_review, pr_review, pre_review and epic_finalize MUST
  add `read_repos` (list of `{repo, id, ref}`) when the job repository has
  read repositories still in the project; other kinds MUST NOT.
- **FR-004** `ref` MUST be the job's base branch when it starts with `epic/`
  and the read repository has that branch, else the read repository's
  default branch. A GitHub error other than 404 while checking MUST fail the
  build closed (as `epic.branch_repos` does).
- **FR-005** A packet with a non-empty `read_repos` MUST have `min_protocol`
  at least `READ_REPOS`, taking the maximum with other gates.
- **FR-006** Both repositories MUST raise `PROTOCOL_MAX` to 32 with a history
  line; the plane adds `READ_REPOS = 32`. If another change takes 32 first,
  use the next free version in both and record it.
- **FR-007** The token endpoint MUST accept an optional `read_repo` and mint
  only when it is in the job's stored packet `read_repos`, the attempt
  negotiated at least 32, and every existing refusal passes for that
  repository (lease, epoch, project active, ownership, repository in project,
  Coder coverage, same organisation, id binding unchanged).
- **FR-008** A `read_repo` token MUST use `repository_ids=[that repo]`,
  `READ_ONLY_PERMISSIONS`, `fresh=True`, and write an `audit_log` row naming
  job, repository, read flag and permissions, never the token.
- **FR-009** Without `read_repo` the endpoint MUST behave exactly as today;
  `read_repo` with `audit_repo` MUST be refused.
- **FR-010** The runner's job git config MUST set `useHttpPath=true` for
  `https://github.com`.
- **FR-011** The git credential helper MUST select by path: job repository →
  job token; a repository in the packet's `read_repos` → read token; anything
  else → no answer.
- **FR-012** The broker MUST accept `token <owner>/<repo>` (request lines up to
  256 bytes), mint through the plane client with `read_repo` only for a
  repository in its read set, refuse others without a plane call, and cache
  nothing; `push` answers stay unchanged.
- **FR-013** The push guard and `push_repo`/`push_refs` MUST be unchanged.
- **FR-014** The gh wrapper MUST use the read token only for `-R/--repo` or a
  `gh api repos/<owner>/<name>/...` path naming a read repository; otherwise
  it behaves as today.
- **FR-015** Executors that receive `read_repos` MUST create one detached
  worktree per entry, from the verified base clone (`config.clone_of`) after
  fetching the ref with the read token, under the base clone's repo lock,
  reusing the audit checkout logic.
- **FR-016** Read checkouts MUST NOT change the base clone's working tree,
  index, `HEAD` or merge state.
- **FR-017** The agent env MUST carry `AUTOP_READ_REPOS` and one
  `AUTOP_READ_REPO_<NAME>` per entry (`NAME` = repository name upper-cased,
  non-alphanumerics → `_`).
- **FR-018** The prompt MUST carry a "Read-only repositories" section with
  repo, ref, sha, path and the read-only rule.
- **FR-019** Read worktrees MUST be removed in the job's finally path; orphans
  of dead jobs MUST be removed by the next read checkout on that clone and by
  `reap_worktrees`, never a live job's.
- **FR-020** A failed read checkout MUST fail setup before the agent with a
  reason naming the repository and leave no read worktree.
- **FR-021** Packets without `read_repos` MUST behave exactly as today.
- **FR-022** Token-scope wording in `implement_contract`,
  `HUMAN_INTERVENTION_POLICY`, `TOKEN_SCOPE` and `ENVIRONMENT_LIMIT_GATE`
  MUST distinguish listed read repositories from other repositories, without
  allowing any request for wider access.
- **FR-023** The console's config key help MUST list `read_repos` and `limits`.

## Success criteria

- **SC-001** With `read_repos: {"example-co/envoy": ["example-co/api"]}`, an
  implement job for an envoy issue based on `epic/004-backend-removal` gets
  `AUTOP_READ_REPO_API` at a clean detached checkout of that branch;
  `git -C $AUTOP_READ_REPO_API fetch origin` and `gh api repos/example-co/api`
  succeed; `git push` to example-co/api fails; any other example-co repository
  still answers "Repository not found"; after the job the checkout is gone and
  the base clone is unchanged.
- **SC-002** All existing single-repository token, credential and prompt tests
  pass, updated only where FR-022 changes wording.

## Out of scope

- Write access to any repository except the job repository.
- Cross-organisation read repositories.
- Changing `example-co/envoy`: the other product's team makes `bin/copy_protos.sh`
  honour `${AUTOP_READ_REPO_API:-$ENVOY_DIR/../example-co-api}` and sets
  `read_repos` in the console after release.
- Resetting stale base clones in general (only read checkouts are fresh).
- A structured console editor for `read_repos` (D3).

## Visual verification

None; the console change is a help-text entry, verified by the existing web
lint, typecheck and build.
