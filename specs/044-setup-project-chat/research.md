# Research: 044 project setup in the console chat

Read on 2026-10-11 from `origin/main` (atc `e774980`, runner `252bc98`, web
`c5c073c`, skills `c5f54f6`) and control `main` `dce22f2` (spec 042). Every
decision below names what was chosen, why, and what was rejected; the dated
record is `DECISIONS.md` (F044-1 … F044-12).

## 1. What spec 042 provides that this feature reuses (unreleased; see F044-12)

- **Store**: `atc/atc/store/authoring.py` `AuthoringStore(db, workspace_id)` with
  `create(project_id, account_id)`, `list(project_id)`, `get`, `add_message`,
  `transition(conn, sid, from_states, to_state, **fields)`, `record_turn`,
  `record_result`, `record_filing`, `set_pin`, `by_job`; tables
  `authoring_sessions` (with the `proposal` and `filing` jsonb slots) and
  `authoring_messages` (migration `0010`). This feature adds `kind` (migration
  `0011`) and reads the `proposal` slot as a write plan for `kind = setup`.
- **Turn pipeline**: `atc/atc/flows/authoring.py` `build_turn_job`, the pin
  rule (`runner_id` only while online, serving the control repository, not
  draining), `queue_turn` (one transaction: job + `record_turn` + transition),
  `settle_turn` (`ask` / `propose` / failure), `live_turn`; `followups.build`
  branch `authoring_turn`; `outcomes.SETTLERS` entry; `reap.py` busy branches.
  This feature wraps the builder (`flows/setup.py`) and extends the settler's
  kind dispatch (`plan` for setup sessions).
- **Protocol**: `AUTHORING` gate and `ClaimBody.kinds` (allowed
  `{"authoring_turn"}`), the cap exemption in `LeaseStore.claim_next`; runner
  `worker.py` extra loop with `kinds=("authoring_turn",)`. This feature adds
  `setup_turn` to the allowed set and the loop's tuple at its own version.
- **API**: `atc/atc/api/v1_authoring.py` routes (list, create, get, messages,
  retry, cancel, close, confirm, discard) and serializer. This feature adds
  `kind` on create and list, `plan` in the serializer, and a kind dispatch in
  confirm/discard.
- **Runner**: `executor/authoring_turn.py` `split(text)` (reply, last fenced
  json block) and the redaction check; `executor/authoring.py` (worktree,
  `TokenBroker`, `run_agent` with `extra_args`, correction loop,
  `Outcome(..., string_cap=65_536)`); `redact(max_string=)`,
  `RunOutcome.session_id`, `result_text`. This feature reuses `split` and the
  correction loop and writes a credential-free executor.
- **Console**: `pages/ProjectAuthoring.tsx`, `pages/AuthoringSession.tsx`,
  `components/ProposalCard.tsx`, `styles/authoring.css`, `types.ts`
  `AuthoringSession*`, `endpoints.ts` `authoring*`, `mockApi.ts` `authoring`
  store with `settleTurn`/`liveTurn`/`fileItems` helpers, `tests/authoring.spec.ts`.
  This feature adds a kind to the types, a checklist and a card component, two
  entry points, and mock routes for the facts and the plan.

## 2. Facts: sources and the GitHub call bound

| Fact | Source | Calls |
|---|---|---|
| installations per App | `WorkspaceStore._installations` / `Org.installations` (status, selection, id) | 0 |
| repository coverage, private, archived | `WorkspaceStore._repos` (`Repo.coverage`, `covered`) | 0 |
| board fields and health | `boardadmin.fields(gh, token, org, number)` + `boardadmin.health(f)` (`api/v1_board.py` `_project_board` pattern, incl. the `project_id == board_node_id` check) | 1 |
| control repository files and profiles | `GET /repos/{r}/git/trees/{default_branch}?recursive=1` (new `queries.repo_tree`; `truncated` → treat unknown paths as absent and set `error: "truncated"`) | 1 |
| product repository `AGENTS.md`, `CLAUDE.md` | `GET /repos/{r}/git/trees/{default_branch}` (non-recursive) | 1 per repo |
| product repository labels | `GET /repos/{r}/labels?per_page=100` (`client.paginate_list`) compared with `SETUP_LABELS` names | 1 per repo |
| runners | `RunnerStore.runners_in(conn)`; status by the online window (`runner_claim_wait_seconds * 2 + 15`, today in `api/v1_runners._status`: moved to `store/runners.status(runner, window)` so flows can use it); `capabilities.runtimes`, `runtime_auth[rt].state`; `serves_project` = `set(repo_ids_of(project)) <= set(caps.repo_ids)` (as `audit.ready_runner`) | 0 |
| routes | `routing.flow_route(cfg, flow)` for `DISPATCHED_FLOWS` + `issue_authoring` (042 US2 adds the branch) | 0 |
| scaffold | plane constants `SETUP_SCAFFOLD_REF`, `SETUP_SCAFFOLD_VERSION` | 0 |

Total `2 + 2 × repos`; repositories past the fortieth are `unchecked`
(F044-10). Default branch per repository comes from `github_repos.default_branch`
(`intake.upsert_repo` stores it; `audit._repo_rows` and `prepare.plan` read it
with the `or "main"` fallback for rows inserted before GitHub reported it), so
the tree reads name the branch directly and cost no extra call.

## 3. Writing files and opening pull requests as Autop Coder

- Token: `svc.apps["coder"].installation_token(covering, repository_ids=[repo_id], permissions={"contents": "write", "pull_requests": "write"}, fresh=True)`
  (the `commit_report` pattern; `covering = intake.covering_installation(conn, "coder", repo_id)`; the Coder App registration holds Contents RW and Pull requests RW, `docs/platform-baseline/github-apps.md`).
- Default branch: `contents.live_repo(gh, token, repo)` (private flag and branch, live).
- Branch: `branch_sha` + `create_ref` from 042 US13 (`atc/github/issues.py` or `github/refs.py`); 422 "Reference already exists" → kept.
- Files: `contents.put_file(gh, token, repo, path, content, message, branch)` (unchanged content not rewritten).
- Pull request: new `pulls.create_pull(client, token, repo, *, title, body, head, base) -> dict` (`POST /repos/{repo}/pulls`, 201) and `pulls.open_by_head(client, token, repo, head) -> dict | None` (`GET /repos/{repo}/pulls?state=open&head=<owner>:<branch>`), both on `GitHubClient.request`.
- Scaffold copy: `queries.repo_bytes(apps, gh, atc_installation_id, "autop-dev/skills", path, SETUP_SCAFFOLD_REF, cap=262_144)` per `copy` file after reading `templates/control-repo/manifest.json` with `repo_file`; sha256 compared before `put_file`.

**Rejected**: one commit through the Git Data API (trees/commits/refs) for all
files (fewer calls, but a new client surface and no unchanged-content
reconciliation; `put_file` already reconciles a retried write).

## 4. Running a turn without credentials

`executor/retro.py` `analyst_env(base_env)` strips every `AUTOP_*`,
`AUTOPILOT_*`, `GIT_CONFIG_*` and token variable and `scrub_git_env` removes the
credential helper. The setup executor uses the same scrub but keeps the agent's
tools (no `--tools ""`): it needs to read files and run commands. No
`TokenBroker` is started, so no `AUTOP_TOKEN_SOCKET` exists and the `gh`/`git`
shims cannot obtain a token. `run_agent(..., publish_guard=False,
pre_pr_review_guard=False)`; `routing.run_flow_agent` is not used (its
publishing defaults are for flows that push).

Throwaway worktrees: `gitops.prepare_worktree(repo_dir, f"setup/{sid}", create=True, base=default_branch, env=env)`
cuts from the clone's existing `origin/<default>` reference (the executor verifies it with `git rev-parse --verify` first, because `prepare_worktree` fetches when the ref is absent and a fetch without a credential fails on a private repository; such a clone is "not prepared"); `freshen` is never called; removal at turn
end with `git worktree remove --force <path>` and `git branch -D setup/<sid>`
(new `gitops.remove_worktree(repo_dir, wt, branch, env)`, 10–15 lines; `reap`
already removes worktrees by path and is the precedent). `WorktreeBusyError`
(another job holds the branch) → effect-free abandon via `flowkit.busy_is_abandon`.

Command verification: `subprocess.run(["bash","-lc", command], cwd=wt, env=scrubbed, timeout=300, start_new_session=True)`;
on `TimeoutExpired` kill the process group; `exit_status: None, note: "timeout"`;
a per-turn budget of 900 s stops the loop with `note: "budget"` for the rest;
output is discarded (never an event; the status is the evidence). Cancel:
`session.abort` checked between commands; a running command's group is killed.

**Rejected**: trusting the model's reported statuses (F044-8); running the
commands in the clone itself (a build writes artifacts into the clone the next
implement job reuses).

## 5. Protocol numbering

`atc/atc/protocol.py` `PROTOCOL_MAX = 19` (`PROJECT_AUDIT = 19`); runner `18`.
042 names 19 → lands as 20 (`AUTHORING = 20`). This feature: `SETUP_TURN = 21`
expected; the implementer takes the next free number and records it, as the
file's comments do. Both repositories in one story (US2), ranges overlapping.

## 6. Scaffold payload and the sizing gate

The `.specify/**` port is about 2,180 nonblank lines (`common.sh` 860,
`create-new-feature.sh` 377, `check-prerequisites.sh` 217, templates and JSON
the rest). It is vendored verbatim into the skills repository with a sha256
manifest and excluded from US9's authored-code count as third-party payload
(the story authors `check.py` lines, the manifest, two templates and a README
paragraph). Stated in tasks.md §Story size budgets and the issue body.

**Rejected**: splitting the vendoring across stories (artificial); shipping
only the templates and letting the customer install spec-kit (the chat's whole
point is a working control repository without a CLI).

## 7. Console entry points

- Project page: 042's `PlanWorkPanel` gains a second `useAction` button "Set
  up" → `createAuthoringSession(w, id, {kind: "setup"})` → navigate to the
  session page. The route reason replaces both buttons.
- Organisations page: `OrgsPage` loads `endpoints.projects(w)` once; `OrgCard`
  receives the organisation's projects; one → the same create+navigate;
  several → a `<select>` with a "Set up" button; none → one sentence and
  `<Link to="/projects/new">`.
- Session page: when `session.kind === "setup"`, `SetupChecklist` (facts via
  `endpoints.setupFacts`, refetched on `session.state` change) is mounted above
  the transcript and `WritePlanCard` replaces `ProposalCard` for
  `proposed`/`filing`/`filed`; labels through a kind-aware `stateLabel`.

## 8. Verification runtime (observed on CI, 042 plan)

atc ruff + pytest with the disposable database 4–6 min; runner 2–3 min; web
lint + typecheck + Playwright 6–9 min plus the screenshot pass; skills check
under 1 min. US4's verification budget (15 min) is job time on the customer's
runner, not test time.
