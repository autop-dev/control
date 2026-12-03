# Plan: Operator-declared read-only sibling repositories for Autop jobs

ATC `8e99882`, runner `05884b7`, web `fe6765a` (origin/main, 2026-11-19).
Epic in `autop-dev/atc` with six stories: US1, US2 in atc; US3, US4, US5 in
runner; US6 in web.

Integration branch: `epic/079-read-only-sibling-repos`, created in atc and
runner (integration repositories). `autop-dev/web` is a **direct** repository:
its one story (US6) blocks nothing and targets `main`.

Blockers: US2 ← US1; US4 ← US3; US5 ← US4. US1 and US3 can run in parallel;
runner stories test against a fake plane and need no atc story merged.

## Wire contract (plane ↔ runner)

- Packet key `read_repos: [{"repo": "<owner>/<name>", "id": <int>, "ref": "<branch>"}]`
  on implement, issue_mention, ci_fix, conflict_fix, address_review,
  pr_review, pre_review and epic_finalize packets; absent when empty. Order
  follows the config list.
- `min_protocol >= READ_REPOS (32)` on packets that carry it (D2), so a runner
  below 32 is never offered one (`LeaseStore.claim_next`).
- `POST /api/runner/v1/jobs/{id}/token` body: optional `read_repo` (3–200
  chars), mutually exclusive with `audit_repo`. Response shape unchanged
  (`repo` names the read repository, `permissions` all `read`).
- `PROTOCOL_MAX` 31 → 32 in both repositories (`READ_REPOS = 32` in the
  plane). If another spec takes 32 first, take the next free version in both
  and record it.
- Runner-internal: broker request line `token <owner>/<name>\n` (no repo means
  the job token, as today); `recv` limit raised from 64 to 256 bytes.

Release: either side first. New plane + old runners: packets with
`read_repos` wait for an upgraded runner; nobody has `read_repos` until the
operator sets it after both release. New runner + old plane: negotiates 31,
no packet carries the key.

## Design — US1 (atc: config, packet, protocol)

1. `atc/projectconfig/__init__.py`: add `read_repos` to `PROJECT_KEYS`; a
   `read_repos: dict[str, tuple[str, ...]]` field on `ProjectConfig` with
   `read_repos_for(repo) -> list[str]`; parse with the local `keyed()` /
   `schema.repo_keyed` (owner must equal the org), value checks: list of
   `owner/name` strings in the org, no self, no duplicates, at most 5
   (`MAX_READ_REPOS = 5`).
2. Project membership: `validate(raw, *, org_login, repos=None)` gains an
   optional set of the project's repository full names (repos + control
   repo); when given, every `read_repos` key and target must be in it, else
   "read_repos: <name> is not a repository of this project". `atc/api/v1.py`
   `create_project` (:468) passes the names of `body.repo_ids` +
   `body.control_repo_id`, `patch_project` (:508) the names of the patched
   or current repo set; resolve names with the existing store lookup of
   `github_repos` by id (check `store` for the helper that `_project` uses).
   The tolerant `for_project` parse does not check membership; packet
   building filters instead (step 3).
3. New `atc/flows/read_repos.py`: `for_packet(svc, project, cfg, repo, base,
   token) -> list[dict]`: for each `cfg.read_repos_for(repo)` still in the
   project (repo or control repo, same org), look up its id and default
   branch (`github_repos`, as `epic_routing._default_branch` does); if
   `base` starts with `epic/`, `GET /repos/{name}/branches/{base}` (404 →
   default branch; other errors raise, as `epic.branch_repos`). And
   `apply(packet, entries)`: sets `packet["read_repos"]` and
   `min_protocol = max(existing, protocol.READ_REPOS)` when non-empty.
4. Call it in each builder, after its own `min_protocol` gates, where `repo`,
   `base` and a token are in scope: `flows/implement.py` `build_job` (:368),
   `flows/issue_mention.py` `_build_job` (:268), `flows/pr_jobs.py` `_job`
   (:94: ci_fix, conflict_fix, address_review), `flows/review.py`
   `build_pr_review_job` (:221) and `build_pre_review_job` (:394),
   `flows/epic.py` `build_epic_finalize_job` (:232). For PR jobs `base` is the
   PR's base branch.
5. `atc/protocol.py`: history line "32 — agent packets may carry read_repos
   and need it (control spec 079)", `PROTOCOL_MAX = 32`, `READ_REPOS = 32`.
6. `atc/projectconfig/starter.json` stays unchanged; add `read_repos` to
   `tests/fixtures/control-example-config.json` only if its test requires the
   control example to be in sync (control's example is updated after release).

## Design — US2 (atc: token endpoint)

1. `atc/api/runner_v1.py` `TokenBody` (:829): `read_repo: str | None`
   (3–200). `publishing_token` (:834) passes it to `publishing_scope` and,
   when set, mints with `READ_ONLY_PERMISSIONS` regardless of kind; the audit
   detail adds `read_repo: true` and the permissions.
2. `atc/store/leases.py` `publishing_scope` (:597): a `read_repo` branch
   mirroring the audit path (:621-635): both selectors → "choose one
   repository selector"; attempt protocol < `READ_REPOS` → refusal; the name
   must match an entry of `job["packet"].get("read_repos")` (case-insensitive
   full name), whose `id` replaces `job["repo_id"]`; then the unchanged
   project/ownership/membership/installation/org/binding checks run for that
   id, in the same `FOR UPDATE` transaction. The request body never adds a
   repository.

## Design — US3 (runner: credentials)

1. `credentials/env.py` (:146-150): `useHttpPath=true`. Export the job's read
   set to the helper and wrapper via an env var that holds names only
   (`AUTOP_READ_REPO_NAMES`, comma-separated), never tokens.
2. `credentials/git_helper.py`: parse `path` from the request; normalise
   (strip `.git`, leading `/`, lower-case compare). Job repository (from the
   broker's `push` answer or an env var already exported for the job) → the
   job token as today; a read name → `request_token(socket, repo=name)`;
   otherwise print nothing. A request without `path` (older git) → job token.
3. `credentials/broker.py`: `TokenBroker(..., read_repos=frozenset())`;
   request `token <repo>` → if in `read_repos`, `client.publishing_token(job,
   read_repo=repo)`, else `{error: "not a read repository"}` without a plane
   call; `recv(256)`; same outage ride-out and refusal classification; no
   cache. `push` unchanged.
4. `client.py` `publishing_token` (:261): optional `read_repo` in the body.
5. `credentials/gh_wrapper.py`: after the existing guards, find the target:
   `-R/--repo X`, `--repo=X` (reuse `_subcommand`'s parse at :100-105) or,
   for `gh api`, the first non-flag argument matching `repos/<o>/<n>(/...)?`;
   if it is a read repository, request its token; otherwise as today.
6. `autop_runner/protocol.py`: history line, `PROTOCOL_MAX = 32`.

## Design — US4 (runner: read checkouts in coding jobs)

1. New `executor/read_repos.py` with a context manager
   `checkouts(config, packet, env, job_id) -> list[ReadCheckout]`, factored
   from `executor/audit.py` `_checkouts`/`_remove` (:440-525, :659-690) so
   audit keeps using the shared fetch/verify/`worktree add --detach` and
   remove code: for each entry, `config.clone_of(repo)` (None → setup
   failure "read repository <repo> has no clone on this runner"), under
   `gitops.repo_lock`: `git fetch origin +refs/heads/<ref>:refs/remotes/origin/<ref>`
   with the job env (the helper now picks the read token), `rev-parse` the
   sha, `git worktree add --detach <dir>/<name> <sha>`. Directory:
   `<clone>/../.autop-read/<job_id>/<name>`, owned by a held `flock` on
   `<job_id>/.lock`.
2. Cleanup: on exit `worktree remove --force`, remove the job dir, `worktree
   prune`. `sweep_orphans(clone)`: for each registered worktree under
   `.autop-read/<id>/` whose lock is not held, remove it; called before each
   read checkout and from `executor/reap.py` (`make_reap_worktrees_executor`,
   :414) for the reaped repository.
3. Env: `AUTOP_READ_REPOS` JSON and `AUTOP_READ_REPO_<NAME>` added to the
   agent env; names to the credential env (US3).
4. Wire into `executor/implement.py` (`make_implement_executor` :195; wrap the
   `with TokenBroker` block at :257 in try/finally; this also covers the
   implement-local pre-review), `executor/issue_mention.py` (:197),
   `executor/fixes.py` (ci :237, conflict :398) and
   `executor/address_review.py` (:247). Each passes `read_repos` to its
   `TokenBroker`.
5. Prompts (`executor/prompts.py`): a `read_repos_section(checkouts)` used by
   `build_task_packet` (:365) and by the fixes/address/issue-mention prompt
   builders; rewrite the token sentence in `implement_contract` (:250-258)
   and :33 of `HUMAN_INTERVENTION_POLICY` per FR-022.

## Design — US5 (runner: review and finalize)

Use `read_repos.checkouts` in `executor/review.py` `make_pr_review_executor`
(:572), `executor/pre_review.py` `make_pre_review_executor` (:669) and
`executor/epic.py` `make_epic_finalize_executor` (:368), with the env and
prompt section; adjust `TOKEN_SCOPE` (:217-225) and `ENVIRONMENT_LIMIT_GATE`
(:243-262) to name listed read repositories as readable.

## Design — US6 (web)

`web/src/pages/ProjectSettings.tsx` `CONFIG_KEYS` (:34-49): add `limits` and
`read_repos` in atc's `PROJECT_KEYS` order.

## Constitution check

- Credentials: tokens stay per job, minted under the current epoch, never
  stored or put in packets, env, prompts or logs; only repository names
  cross into the packet and env. Read tokens are read-only and single-repo.
- Tenancy: membership is checked at save, filtered at packet build and
  re-checked at mint inside the workspace-scoped job transaction; the request
  body cannot add repositories (the frozen packet is the authority).
- Fencing: no new GitHub mutation; read tokens follow the same lease/epoch
  refusals. Pushes stay limited by the unchanged push guard.
- Protocol: bumped on both sides; claim-gated (D2).
- Core semantics: R031/C24's rejected token widening is revisited narrowly
  (D1); everything without `read_repos` is unchanged.

## Gates and runtime

- atc: `ruff format --check .`, `ruff check .` (seconds); `pytest -v` needs
  PostgreSQL 17, about 10 min on a Mac with xdist; `test_vm_ssh_script.py`
  fails on macOS without GNU `timeout`, independent of this change.
- runner: ruff, `bash -n` + shellcheck on hooks; `pytest -v` about 8 min on
  Linux CI, 26-30 min on a Mac.
- web: `npm run lint`, `npm run typecheck`, build (a minute).
