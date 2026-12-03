# Tasks: Project setup in the console chat: `autop-setup-project` as a "Set up" conversation

**Input**: spec.md, plan.md, data-model.md, contracts/{setup-facts,write-plan,protocol-setup-turn,control-scaffold}.md and the constitution (research.md and quickstart.md are authoring evidence, not staged job inputs; no `inputs.json`, C39: every file a task binds to is one of the four documents or under `contracts/`).
**Prerequisites**: zero unresolved clarifications; repositories `autop-dev/atc` (epic home), `autop-dev/runner`, `autop-dev/web`, `autop-dev/skills`; epic `epic/044-setup-project-chat` with the integration branch of that name in all four (created at filing from `main`, refreshed from `main` by US11 after spec 042's release); one PR per story against it; the epic's release PRs target `main` in the order `atc → runner → web → skills` after spec 042's (plan.md §Rollout).

Phases are in dependency order. Spec 042's modules named below exist on the integration branches only after US11; US1 and US9 import none of them.

## Story size budgets

Added + deleted production code; comments, blank lines, docs and tests excluded; SQL, prompt text in Python, TSX and CSS count; the vendored `.specify/**` payload of US9 is third-party content copied verbatim under a sha256 manifest and excluded (plan.md §Size Budget, research.md §6).

| Story | Repo/file | Low–high | Evidence / assumptions |
|---|---|---|---|
| US1 | atc/atc/github/queries.py | 18–26 | `repo_tree` on the `repo_file` pattern (request, `truncated`, 404/403 → None) |
| US1 | atc/atc/flows/setup_facts.py | 120–165 | `SETUP_LABELS` 10 tuples; 7 collectors of 10–25 lines; assembly; error words |
| US1 | atc/atc/api/v1_setup.py; atc/atc/app.py | 20–30 | one router, one route, two include lines |
| US1 | atc/atc/store/runners.py; atc/atc/api/v1_runners.py | 1–15 | `status()` moved out of `_status` (+8–12 / −7–+3) |
| **US1** | **combined** | **159–236** | **≤ 300; 8 tasks** |
| US2 | atc/db/migrations/0011_authoring_session_kind.sql | 6–10 | one `ALTER TABLE` with CHECK |
| US2 | atc/atc/store/authoring.py | 14–22 | `kind` on records, `create(kind=)`, `list(kind=)` |
| US2 | atc/atc/flows/setup.py | 55–85 | wrapper over 042's builder; packet sections; template read |
| US2 | atc/atc/flows/authoring.py; flows/followups.py; api/v1_authoring.py | 16–26 | builder dispatch by kind; `setup_turn` branch; `kind` on create/list/read |
| US2 | atc/atc/protocol.py; api/runner_v1.py; store/leases.py | 9–18 | constant + comment; allowed kind; both kinds in the cap exemption |
| US2 | runner/autop_runner/protocol.py; worker.py | 7–11 | constant, FLOWS entry, comment; loop tuple by version |
| **US2** | **combined** | **107–172** | **≤ 300; 10 tasks; one issue in atc naming the runner PR (atomic wire change)** |
| US3 | runner/autop_runner/executor/setup_prompt.py | 80–120 | prompt sections of S3.1 as string constants + `render()` + `CORRECTION` |
| US3 | runner/autop_runner/executor/setup_turn.py | 90–130 | allow-list, caps, 27 error names, placeholder scan, redaction check |
| **US3** | **combined** | **170–250** | **≤ 300; 6 tasks** |
| US4 | runner/autop_runner/executor/gitops.py | 10–15 | `remove_worktree` |
| US4 | runner/autop_runner/executor/setup.py | 110–155 | executor on the 042/retro patterns + verification loop + cleanup |
| US4 | runner/autop_runner/executor/registry.py | 3 | one `makers` line |
| **US4** | **combined** | **123–173** | **≤ 300; 8 tasks** |
| US5 | atc/atc/flows/setup_plan.py | 140–200 | 27 named rules, settle, confirm planner, discard |
| US5 | atc/atc/flows/authoring.py; atc/atc/api/v1_authoring.py | 18–30 | settle kind dispatch; `plan` serializer; confirm/discard dispatch |
| **US5** | **combined** | **158–230** | **≤ 300; 7 tasks** |
| US6 | atc/atc/github/pulls.py | 24–36 | `create_pull`, `open_by_head` on `GitHubClient.request` |
| US6 | atc/atc/flows/setup_actions.py | 120–170 | labels handler; PR handler (token, branch, scaffold copy, files, PR); result recording |
| US6 | atc/atc/actions.py | 8–12 | two `HANDLERS`, `NEW_WORK`, `RETRYABLE` entries |
| **US6** | **combined** | **152–218** | **≤ 300; 8 tasks** |
| US7 | web/src/api/types.ts; api/endpoints.ts; components/ui.tsx | 40–63 | `SetupFacts`, `kind`; two wrappers; labels |
| US7 | web/src/components/SetupChecklist.tsx | 70–100 | rows from facts with links |
| US7 | web/src/pages/AuthoringSession.tsx; ProjectDetail.tsx; ProjectAuthoring.tsx; Orgs.tsx | 56–99 | mount + labels; two buttons; kind badge; "Set up" per org |
| US7 | web/src/styles/authoring.css | 20–30 | checklist and picker |
| **US7** | **combined** | **186–292** | **≤ 300; 11 tasks; re-check task included** |
| US8 | web/src/api/types.ts | 15–25 | plan, write, verification, filing types |
| US8 | web/src/components/WritePlanCard.tsx; pages/AuthoringSession.tsx | 118–172 | card with groups, previews, verification, confirm/discard, progress; mount |
| US8 | web/src/styles/authoring.css | 20–35 | card tree and progress |
| **US8** | **combined** | **153–232** | **≤ 300; 8 tasks** |
| US9 | skills/.github/check.py | 20–35 | manifest load, sha256 per file, completeness, placeholder scan |
| US9 | skills/templates/control-repo/** | 0 (payload) | `.specify/**` vendored verbatim (≈ 2,180 nonblank lines, third-party, excluded); `manifest.json` data; two `.tmpl` and `specs/README.md` Markdown |
| **US9** | **combined** | **20–35** | **≤ 300; 7 tasks** |
| US10 | skills/skills/autop-setup-project/SKILL.md; skills/README.md | 0 | Markdown |
| **US10** | **combined** | **0** | **4 tasks** |
| **US11** | **human task** | **0** | **3 tasks; no code** |

Excluded test work (required, not counted): atc `tests/test_setup_facts.py`, `tests/test_canaries.py` additions, `tests/test_setup_turn.py`, `tests/test_claim_kinds.py` additions, `tests/test_setup_plan.py`, `tests/test_authoring_api.py` additions, `tests/test_setup_actions.py`, fake GitHub extensions (`tests/fakegithub.py` / `tests/fake_plane.py`: `git/trees`, labels list, `pulls` POST and list-by-head, the scaffold at the ref); runner `tests/test_setup_turn.py`, `tests/test_setup_executor.py`, `tests/test_worker_slots.py` additions, `tests/fakeplane.py` range; web `tests/support/mockApi.ts` facts and plan routes, `tests/authoring.spec.ts` cases, `tests/screenshots.spec.ts` and `tests/console-design.spec.ts` entries; skills `.github/test_check.py` cases and `python .github/check.py`.

Gates and observed runtime (plan.md §Verification): atc ruff + pytest with the disposable database about 4–6 min; runner ruff + pytest about 2–3 min; web lint + typecheck + Playwright about 6–9 min plus the screenshot pass; skills check under 1 min. Every story leaves headroom within the job deadline; no gate skipped, no timeout raised. US4's 15-minute verification budget is job time on the customer's runner.

## Phase 1: User Story 1 — The plane assembles a project's setup facts and serves them (P1)

**Goal**: the facts function and its route, the only plane-side source the agent and the console read.
**Independent test**: S1.1–S1.5 with the API harness, the fake GitHub and a disposable database.
**Repository**: `autop-dev/atc`. **Depends on**: none (no 042 module).

- [ ] T001 [US1] Add `repo_tree(apps, client, atc_installation_id, repo, ref, *, recursive=False) -> tuple[set[str], bool] | None` to atc/atc/github/queries.py (`GET /repos/{repo}/git/trees/{ref}` with `?recursive=1` when asked; blob paths and the `truncated` flag; `None` on 404/403 as `repo_file`; `GitHubUnavailable` propagates) (S1.2, S1.3).
- [ ] T002 [P] [US1] Move the status derivation of atc/atc/api/v1_runners.py `_status` into atc/atc/store/runners.py as `status(runner, online_window) -> str` and import it back (no behaviour change) (S1.1).
- [ ] T003 [US1] Create atc/atc/flows/setup_facts.py with `SETUP_LABELS` (the ten `(name, color, description)` tuples of runner `autop_runner/issues.py` `LABELS`, verbatim), `REPO_CAP = 40`, `CONTROL_FILES`, and `collect(svc, store, project) -> dict` per contracts/setup-facts.md: organisation and installations from `store.org`, repositories with coverage from `store.org_repos` filtered to the project plus `default_branch` from `github_repos` (`or "main"`), board via `boardadmin.fields`/`health` with the node-id check and `error` words, control tree (recursive) → `files` and `profiles`, per repository one tree + one labels page up to the cap (`unchecked` beyond), runners via `RunnerStore.runners_in` + `runners.status` + `runtimes` + `login` state words + `serves_project`, routes over `DISPATCHED_FLOWS + ("issue_authoring",)` with `flow_route`/`Rejected`, `scaffold` constants, `read_at` (S1.1, S1.2, S1.3).
- [ ] T004 [US1] Create atc/atc/api/v1_setup.py with `router` (prefix `/api/v1`, `authenticated`) and `GET /workspaces/{workspace_id}/projects/{project_id}/setup-facts` → `setup_facts.collect(scope.ctx.svc, scope.store, scope.store.project(project_id))`; include it in atc/atc/app.py beside `v1_board` (S1.5).
- [ ] T005 [US1] Test: atc/tests/test_setup_facts.py — S1.1 (full shape against contracts/setup-facts.md for the fixture project), S1.2 (call count `2 + 2 × repos`; 41 repositories → the last `unchecked` with no call), S1.3 (a 404 repository, a 403 board, an outage → `error` words, rest returned), S1.4 (no token, `runtime_auth.detail`, config value or authenticated URL in the JSON), S1.5 (200 for a member, 404 foreign workspace and unknown project, 401 signed out); extend atc/tests/fakegithub.py with `git/trees/{ref}` and `GET /repos/{repo}/labels`.
- [ ] T006 [US1] Test: add `GET …/setup-facts` to the hand-listed sequence in atc/tests/test_canaries.py `test_no_secret_or_token_escapes` (S1.4).
- [ ] T007 [US1] Self-review (every statement through the workspace store; the ATC token never in a dict; the call bound holds on the error paths too), finish fixes.
- [ ] T008 [US1] Run atc gates with visible output (`ruff format --check .`, `ruff check .`, `pytest -v` with `ATC_TEST_DATABASE_URL`, compose config), open the PR against `epic/044-setup-project-chat` in `autop-dev/atc`.

## Phase 2: User Story 9 — The control-repository scaffold lives in the public skills repository with a hash manifest (P1)

**Goal**: the versioned scaffold and its CI check.
**Independent test**: S9.1–S9.3 with `python .github/check.py` and `.github/test_check.py`.
**Repository**: `autop-dev/skills`. **Depends on**: none.

- [ ] T009 [US9] Copy control `main`'s `.specify/**` byte-identical into skills/templates/control-repo/.specify/ (scripts, templates, memory `.constitution-template.json`, `.gitignore`, `init-options.json`, `integration.json`, `integrations/*.json`), omitting control's filled `constitution.md` and `port-manifest.json`; record the control commit (S9.1).
- [ ] T010 [P] [US9] Write skills/templates/control-repo/AGENTS.md.tmpl and skills/templates/control-repo/.specify/memory/constitution.md.tmpl with the placeholders of contracts/control-scaffold.md only (`{{org}}`, `{{board_url}}`, `{{control_repo}}`, `{{repos}}`, `{{source_of_truth}}`, `{{invariants}}`, `{{review_focus}}`, `{{date}}`), modelled on control's `AGENTS.md` sections (links, invariants, working rules, review focus, gates) and constitution principles without any Autop-project text (S9.1).
- [ ] T011 [P] [US9] Write the generic skills/templates/control-repo/specs/README.md (feature numbering, what a ready feature contains, the `Spec:` pin rule; no project names) (S9.1).
- [ ] T012 [US9] Write skills/templates/control-repo/manifest.json (`version: 1`, `source: {repo: "autop-dev/control", commit}`, `files` with sha256 and `mode` for every file under the directory except itself) (S9.1).
- [ ] T013 [US9] Extend skills/.github/check.py: load the manifest, recompute sha256 per listed file and fail naming the path on mismatch, fail on a file under `templates/control-repo/` missing from the manifest or a listed file absent, scan `template` files for `{{…}}` outside the documented set; add the "Control repository scaffold" paragraph and Layout line to skills/README.md (S9.2, S9.3).
- [ ] T014 [US9] Test: skills/.github/test_check.py cases — a mutated copy file fails naming it, an unlisted file fails, an unknown placeholder fails, the shipped tree passes (S9.2).
- [ ] T015 [US9] Read every template in full; run `pip install PyYAML && python .github/check.py` and `python .github/test_check.py -v` with visible output; open the PR against `epic/044-setup-project-chat` in `autop-dev/skills` (S9.2).

## Phase 3: User Story 11 — The integration branches are refreshed from `main` after spec 042's release (P1, human-task)

**Goal**: 042's modules present on `epic/044-setup-project-chat` in the four repositories.
**Independent test**: S11.1.
**Repository**: `atc`, `runner`, `web`, `skills` (operator). **Depends on**: spec 042's epic `autop-dev/atc#154` closed.

- [ ] T016 [US11] After `autop-dev/atc#154` is closed, in each of `atc`, `runner`, `web`, `skills`: `git fetch origin && git checkout epic/044-setup-project-chat && git merge --no-ff origin/main && git push origin epic/044-setup-project-chat` (never reset, rebase or force-push); resolve conflicts in favour of `main` for files this epic has not touched (S11.1).
- [ ] T017 [US11] Verify on each integration branch: atc `atc/store/authoring.py`, runner `autop_runner/executor/authoring.py`, web `src/pages/AuthoringSession.tsx`, skills README console-chat paragraph; `git log origin/epic/044-setup-project-chat..origin/main` empty (S11.1).
- [ ] T018 [US11] Close the human-task issue (the blocked stories become eligible) and note the merge commits in a comment.

## Phase 4: User Story 2 — A conversation has a kind; a `setup_turn` job carries the facts under a new protocol gate (P1)

**Goal**: the kind, the job builder and queue, the protocol widening on both sides.
**Independent test**: S2.1–S2.7 with the fake runner at the new range.
**Repository**: `autop-dev/atc` (issue home) and `autop-dev/runner` (one PR each against the integration branch). **Depends on**: US1, US11; 042 US1 (`atc#155`), US3 (`atc#159`), US12 (`atc#157`).

- [ ] T019 [US2] Write atc/db/migrations/0011_authoring_session_kind.sql: rationale header naming spec 044; `ALTER TABLE authoring_sessions ADD COLUMN kind text NOT NULL DEFAULT 'authoring' CHECK (kind IN ('authoring','setup'))`; additive only (S2.1).
- [ ] T020 [US2] In atc/atc/store/authoring.py add `kind` to `Session`, `SessionSummary` and `_session(row)`, `create(project_id, account_id, *, kind="authoring")` (refuse other values with `Rejected`), `list(project_id, *, kind=None)` filtering when given (S2.2).
- [ ] T021 [US2] Create atc/atc/flows/setup.py with `KIND = "setup_turn"`, `build_turn_job(svc, session, project, *, person_seq)` wrapping `authoring.build_turn_job` and replacing `kind`, `target`, `idempotency_key` (`setup:<sid>:<seq>`), `packet["kind"]`, `packet["prompt_append"] = ""`, dropping `authoring_branch`, adding `facts = setup_facts.collect(...)`, `scaffold = {ref, version, templates}` (templates via `queries.repo_file` from `autop-dev/skills` at `SETUP_SCAFFOLD_REF`, cached per process by ref), `discarded_plan`, `min_protocol = protocol.SETUP_TURN`; make atc/atc/flows/authoring.py `queue_turn` pick the builder by `session.kind` (S2.3, S2.4, S2.7).
- [ ] T022 [US2] In atc/atc/flows/followups.py `build()` add the `setup_turn` branch delegating to `setup.build_turn_job`; in atc/atc/api/v1_authoring.py add `kind` to the create body (`Literal["authoring","setup"]`, default `authoring`, 422 otherwise), `?kind=` on the list, `kind` in `_session` (S2.2, S2.3).
- [ ] T023 [US2] In atc/atc/protocol.py raise `PROTOCOL_MAX` by one above 042's `AUTHORING`, add `SETUP_TURN` with the changelog comment of contracts/protocol-setup-turn.md (renumber note if the next free number differs); in atc/atc/api/runner_v1.py allow `setup_turn` in `ClaimBody.kinds`; in atc/atc/store/leases.py `claim_next` count both interactive kinds in the cap exemption and the `j.kind = ANY(%s)` predicate (S2.5, S2.6).
- [ ] T024 [P] [US2] In runner/autop_runner/protocol.py raise `PROTOCOL_MAX` to the same number, add `SETUP_TURN`, append `"setup_turn"` to `FLOWS`, add the changelog comment; in runner/autop_runner/worker.py send `kinds=("authoring_turn","setup_turn")` from the extra loop when the negotiated version ≥ `SETUP_TURN`, `("authoring_turn",)` below (S2.6).
- [ ] T025 [US2] Test (atc): atc/tests/test_setup_turn.py — S2.1 (migration on `0010`, existing rows `authoring`, checksum re-run), S2.2 (create/list by kind, 422 on `kind: foo`), S2.3 (one job, key, priority, repo, runtime, `min_protocol`, packet fields incl. `facts`, `scaffold.templates`, empty `prompt_append`, no `authoring_branch`), S2.4 (route reason → 422), S2.7 (no token or authenticated URL in the packet); atc/tests/test_claim_kinds.py additions — S2.5 (both kinds offered through the slot; one interactive job per runner across kinds; a `16–20` runner never receives `setup_turn`; `kinds: ["setup_turn","implement"]` → 422).
- [ ] T026 [US2] Test (runner): runner/tests/test_worker_slots.py additions — S2.6 (`FakePlane(plane_range=(16, 21))` → the extra loop's body carries both kinds; `(16, 20)` → `authoring_turn` only); widen runner/tests/fakeplane.py's range.
- [ ] T027 [US2] Self-review both diffs (ranges overlap; the cap exemption admits at most one interactive job of either kind; the packet carries no secret; `kind` filters are workspace-scoped), finish fixes.
- [ ] T028 [US2] Run atc and runner gates with visible output, open one PR per repository against `epic/044-setup-project-chat`; the issue body names both PRs.

## Phase 5: User Story 3 — The runner's setup prompt and write-plan contract (P1)

**Goal**: the prompt renderer and the plan parser/validator as pure functions.
**Independent test**: S3.1–S3.5 with unit tests.
**Repository**: `autop-dev/runner`. **Depends on**: US11; 042 US5 (`runner#77`, `authoring_turn.split`).

- [ ] T029 [US3] Create runner/autop_runner/executor/setup_prompt.py with `render(packet, *, clones) -> str` producing the sections of S3.1 in order (role and hard rules; the needs table and order restated from skills/autop-setup-project/SKILL.md; the facts as a done/missing checklist; the hand-over links rule; the drafting rules for `AGENTS.md`, `CLAUDE.md`, the control playbook and constitution from `packet.scaffold.templates`; clone paths with "not prepared" marks and the read-only/no-push rule; the transcript with roles; the output contract of contracts/write-plan.md) and `CORRECTION`; the "ask what should change" instruction when `discarded_plan` (S3.1, S3.5).
- [ ] T030 [US3] Create runner/autop_runner/executor/setup_turn.py with `ALLOWED_PATHS`, `CLAUDE_IMPORT`, the caps, and `parse(text, *, repos, control, facts) -> tuple[dict | None, str | None, list[str]]` using `authoring_turn.split`, enforcing every field and structural rule of contracts/write-plan.md with its error names (including `commands_missing` for a product `AGENTS.md`, `replaces_mismatch` and `bootstrap_not_needed` against `facts`, `bootstrap_files` on a leftover `{{`, `redaction_would_alter`), dropping unknown keys into `warnings` (S3.2, S3.3).
- [ ] T031 [US3] Test: runner/tests/test_setup_turn.py — S3.1 (each section present in order for a packet with missing Apps, a board option, no `.specify/`, no `AGENTS.md`, missing labels; discarded instruction only when flagged), S3.2 (valid `ask`, valid `plan`, prose around the block, unknown keys dropped with warnings), S3.3 (one case per error name), S3.4 (`CORRECTION` names the rule), S3.5.
- [ ] T032 [US3] Read the rendered prompt against skills/skills/autop-setup-project/SKILL.md: same needs table, order and guardrails (SC-006); fix divergences.
- [ ] T033 [US3] Self-review (pure functions: no file I/O, no network, no secret in the prompt; every cap matches the contract), finish fixes.
- [ ] T034 [US3] Run runner gates with visible output (`ruff format --check .`, `ruff check .`, `pytest -v`), open the PR against `epic/044-setup-project-chat` in `autop-dev/runner`.

## Phase 6: User Story 4 — The runner executes a setup turn without credentials and verifies the proposed commands (P1)

**Goal**: the `setup_turn` executor, the throwaway worktrees, the verification loop.
**Independent test**: S4.1–S4.6 with the fake CLI and `FakePlane`.
**Repository**: `autop-dev/runner`. **Depends on**: US3, US11; 042 US6 (`runner#78`, `string_cap`, `result_text`, `session_id`).

- [ ] T035 [US4] Add `remove_worktree(repo_dir, wt, branch, env) -> None` to runner/autop_runner/executor/gitops.py (`git worktree remove --force`, `git branch -D`; failures logged, never raised) (S4.1).
- [ ] T036 [US4] Create runner/autop_runner/executor/setup.py with `make_setup_executor(config, settings, base_env=None)`: `flowkit.clone_for` on the control repository (effect-free abandon "control repository not prepared on this runner"); `clones` for `packet.repos` via `config.clone_of` with "not prepared" for missing ones; `env = retro.analyst_env(base_env)`; per prepared product repository, only when `origin/<default_branch>` exists locally (`git rev-parse --verify`; otherwise "not prepared"), `gitops.prepare_worktree(repo_dir, f"setup/{sid}", create=True, base=default_branch, env=env)` under `flowkit.busy_is_abandon`, with no freshen; `AgentConfig.from_wire(route["full"])`; `resume_session_args` for claude with `provider_session`, one retry without on refusal; `run_agent(scratch, setup_prompt.render(packet, clones=…), publish_guard=False, pre_pr_review_guard=False, cancel=session.abort, …)`; no `TokenBroker` (S4.1, S4.2, S4.3).
- [ ] T037 [US4] In runner/autop_runner/executor/setup.py collect the result: `setup_turn.parse` on the full text, one `CORRECTION` turn on failure; `_verify(plan, worktrees, env, abort)` running each `commands` entry with `subprocess.run(["bash","-lc", cmd], cwd=wt, env=env, timeout=300, start_new_session=True, stdout=DEVNULL, stderr=DEVNULL)`, killing the process group on `TimeoutExpired` (`exit_status: None, note: "timeout"`), a 900 s budget (`note: "budget"`), `note: "not_prepared"` for a repository without a worktree, one `detail` event per command; `finally` remove every worktree; `Outcome("succeeded", {"run": …, "turn": result}, string_cap=65_536)` or `Outcome("failed", {..., "note": error}, retryable=True)` (S4.4, S4.5).
- [ ] T038 [US4] Register `"setup_turn": make_setup_executor` in runner/autop_runner/executor/registry.py `makers` with `# Protocol <N> (spec 044)` (S4.6).
- [ ] T039 [US4] Test: runner/tests/test_setup_executor.py with a fake CLI scripted by `SCENARIO` — S4.1 (control clone found; product worktrees `<clone>--setup-<sid>` from the default branch, removed afterwards; missing control clone → abandon; missing product clone → "not prepared" in the prompt), S4.2 (argv: model, budget, stream-json, no publish hooks; env has no `AUTOP_TOKEN_SOCKET`, `GH_TOKEN`, `AUTOP_*`, `GIT_CONFIG_*`; no broker thread), S4.3 (`--resume` on claude with a session id, absent first turn and on codex; refused resume retried once), S4.4 (plan with a passing, a failing and a timing-out fake command → `verification` statuses and notes; correction turn on an invalid first result; failure after the second; outcome holds the plan and no worktree path content), S4.5 (cancel ends the group, worktrees removed), S4.6 (claim range includes the new version).
- [ ] T040 [US4] Test: runner/tests/test_setup_executor.py — no fetch, commit or push ran in any clone (git log and refs unchanged; `wt_status_entries` clean after removal) (S4.1).
- [ ] T041 [US4] Self-review (no credential path; worktrees removed on every exit; command output never in events or the outcome; budget arithmetic), finish fixes.
- [ ] T042 [US4] Run runner gates with visible output (ruff, `pytest -v`, `bash -n`/`shellcheck` unchanged), open the PR against `epic/044-setup-project-chat`; the PR states that the later `main` release publishes `autop-runner` (C40).

## Phase 7: User Story 5 — The plane validates a write plan, settles it, and a confirmation or a discard decides what happens to it (P1)

**Goal**: the plan validator, the kind-aware settler, confirm and discard.
**Independent test**: S5.1–S5.5 with the API harness, the fake GitHub and the store.
**Repository**: `autop-dev/atc`. **Depends on**: US2, US11; 042 US4 (`atc#158`), US11 (`atc#160`).

- [ ] T043 [US5] Create atc/atc/flows/setup_plan.py with `SETUP_PATHS`, `CLAUDE_IMPORT`, the caps, and `validate(plan, *, project_repos, control, facts) -> list[str]` implementing every rule of contracts/write-plan.md by `writes[i]: rule` (S5.2).
- [ ] T044 [US5] Add `settle_plan(conn, plan_ctx, session, result, facts) -> None` to atc/atc/flows/setup_plan.py (valid → `record_result(proposal={"plan": 1, "writes": …, "discarded": False, "validation": []})`, `transition(→ proposed)`; invalid → `plane` message with the reasons, `transition(→ open)`), and make atc/atc/flows/authoring.py `settle_turn` dispatch on `(session.kind, result["kind"])`: (`authoring`, `propose`) unchanged, (`setup`, `plan`) → `settle_plan` with `job.packet["facts"]`, any other pair → the failure path with `unknown_kind`; `ask` and failures shared (S5.1, S5.2).
- [ ] T045 [US5] Add `confirm(svc, ws, session, project, account) -> Session` (`proposed | filing → filing`, else `Conflict`; `outbox.Planned` `setup_labels` per repository with a `labels` write then `setup_pr` per repository with file/bootstrap writes, only for repositories without a result in `filing.repos`, dedup `setup:<sid>:<rid>:<step>`, group `setup:<sid>`, payloads of data-model.md; `confirmed_by`) and `discard(svc, ws, session, account)` (`proposed → open`, `discarded`, `plane` message "plan discarded", nothing planned) to atc/atc/flows/setup_plan.py; in atc/atc/api/v1_authoring.py dispatch confirm/discard by `session.kind` and emit `plan` and `filing.repos` for setup sessions in `_session` (S5.3, S5.4, S5.5).
- [ ] T046 [US5] Test: atc/tests/test_setup_plan.py — S5.1 (`ask` and failure settle as 042), S5.2 (valid plan → `proposed` with the plan stored; one failing plan per rule → `plane` message naming `writes[i]: rule` and `open`; `propose` on a setup session and `plan` on an authoring session → `unknown_kind`), S5.3 (confirm plans kinds, order, dedup keys and payloads; `filing`; second confirm plans only repositories without a result; `confirmed_by`), S5.4 (discard state, message, nothing planned).
- [ ] T047 [US5] Test: atc/tests/test_authoring_api.py additions — S5.5 (serializer `kind`, `plan`, `filing.repos`; confirm/discard 409 from wrong states; 401/403/404 refusals unchanged).
- [ ] T048 [US5] Self-review (no GitHub write in this module; payloads carry content but no token; `facts` from the packet, never re-read; every planned repository is in the project), finish fixes.
- [ ] T049 [US5] Run atc gates with visible output, open the PR against `epic/044-setup-project-chat`.

## Phase 8: User Story 6 — The write actions: labels as Autop ATC, pull requests as Autop Coder (P1)

**Goal**: the two outbox handlers and the pull-request helpers.
**Independent test**: S6.1–S6.5 with the extended fake GitHub.
**Repository**: `autop-dev/atc`. **Depends on**: US5, US9, US11; 042 US13 (`atc#161`, `branch_sha`/`create_ref`).

- [ ] T050 [US6] Add `create_pull(client, token, repo, *, title, body, head, base) -> dict` (`POST /repos/{repo}/pulls`, 201) and `open_by_head(client, token, repo, head) -> dict | None` (`GET /repos/{repo}/pulls?state=open&head=<owner>:<branch>`) to atc/atc/github/pulls.py (S6.2).
- [ ] T051 [US6] Create atc/atc/flows/setup_actions.py with `SETUP_SCAFFOLD_REF` (the commit of US9's merge into `epic/044-setup-project-chat` of `autop-dev/skills`), `SETUP_SCAFFOLD_VERSION = 1`, `ensure_labels(ctx, a)` (every `setup_facts.SETUP_LABELS` entry via `issues.ensure_label(..., before_write=fence)` with `ctx.token`; `_record(ctx, a, labels="done")`) and `_record(ctx, a, **result)` writing `filing.repos[rid]` through `AuthoringStore.record_filing` and transitioning to `filed` when every planned repository has its results (S6.1, S6.4).
- [ ] T052 [US6] Add `write_pr(ctx, a)` to atc/atc/flows/setup_actions.py: Coder token via `intake.live_installation`/`covering_installation` and `installation_token(covering, repository_ids=[rid], permissions={"contents": "write", "pull_requests": "write"}, fresh=True)` (`_Skip` with the named reason otherwise, recorded as the repository's error); `contents.live_repo`; `branch_sha(default)` → `create_ref("refs/heads/autop/setup-<sid>")` (existing kept); when `bootstrap`: read `templates/control-repo/manifest.json` at `SETUP_SCAFFOLD_REF` with `queries.repo_file`, for each `copy` file `queries.repo_bytes(..., cap=262_144)` and sha256 check before `put_file` (`GitHubError("scaffold_hash")` stops the action); `put_file` per plan file (`chore(autop): <path>`); `open_by_head` → reuse, else `create_pull(title, body + verification table + "Autop-setup: <sid>/<rid>")`, no label, no `Closes`; `_record(pr={ref, url})` (S6.2, S6.3).
- [ ] T053 [US6] Register `"setup_labels"` and `"setup_pr"` in atc/atc/actions.py `HANDLERS` (lazy import of `flows.setup_actions`), `NEW_WORK` and `RETRYABLE` (S6.5).
- [ ] T054 [US6] Extend atc/tests/fakegithub.py (or fake_plane.py) with `POST /repos/{repo}/pulls`, `GET /repos/{repo}/pulls?head=`, the public `autop-dev/skills` tree at the pinned ref (manifest + files, with a switch to corrupt one), and token narrowing capture for the Coder App.
- [ ] T055 [US6] Test: atc/tests/test_setup_actions.py — S6.1 (labels ensured with the ATC token under the fence; result recorded), S6.2 (narrowed Coder token; live branch read; branch created then kept; files written in order, unchanged skipped; PR created with marker and verification table, no label; reused on rerun; lost Coder coverage → recorded skip), S6.3 (scaffold copied after hash checks; corrupted file → `scaffold_hash`, nothing further written), S6.4 (`filed` only when every repository succeeded; retry plans only the failed one), S6.5 (every write audited, fenced, no Reviewer/runner token; no token in results, events or logs).
- [ ] T056 [US6] Self-review (reconcile before write on every step; the Coder token lives in one local variable; the ATC token never touches contents or pulls), finish fixes.
- [ ] T057 [US6] Run atc gates with visible output, open the PR against `epic/044-setup-project-chat`.

## Phase 9: User Story 7 — The console offers "Set up" and shows the state checklist (P2)

**Goal**: the two entry points, the kind in lists, the checklist panel.
**Independent test**: S7.1–S7.5 with Playwright and the mock API.
**Repository**: `autop-dev/web`. **Depends on**: US11; 042 US7 (`web#100`), US8 (`web#101`).

- [ ] T058 [US7] Add `SetupFacts` (per contracts/setup-facts.md), `AuthoringKind` and `kind` on `AuthoringSessionSummary`/`AuthoringSession` to web/src/api/types.ts; add `setupFacts(w, projectId)` and a `{ kind }` body on `createAuthoringSession` in web/src/api/endpoints.ts (S7.1, S7.3).
- [ ] T059 [P] [US7] Add `stateLabel(state, kind)` in web/src/components/ui.tsx mapping setup states to `open`, `waiting for a runner`, `queued`, `thinking`, `plan ready`, `writing`, `done`, `failed`, `closed` (S7.4).
- [ ] T060 [US7] Create web/src/components/SetupChecklist.tsx rendering the rows of S7.3 in the skill's order from `SetupFacts` (sign-in, each App with install/settings link via `installationSettingsUrl`, board fields with `orgBoardUrl` and the settings link, control files with `repoUrl`, labels and `AGENTS.md` per repository, project and routes with the settings link, runners with `/runners`, profile per repository with the onboarding skill name, smoke test linking to the authoring list), done/missing marks, `unchecked`/`error` rows muted; `Loading`/`ErrorPanel` (S7.3).
- [ ] T061 [US7] In web/src/pages/AuthoringSession.tsx, for `kind === "setup"`, `useResource(() => endpoints.setupFacts(w, id), [w, id, session.state])` and mount `SetupChecklist` above the transcript; use `stateLabel(state, kind)` (S7.3, S7.4).
- [ ] T062 [US7] Add the "Set up" button to the Plan work panel in web/src/pages/ProjectDetail.tsx and beside "New conversation" in web/src/pages/ProjectAuthoring.tsx (`createAuthoringSession(w, id, {kind: "setup"})` → navigate), both replaced by the route reason when present; show a kind badge per row in the list (S7.1, S7.4).
- [ ] T063 [US7] In web/src/pages/Orgs.tsx load `endpoints.projects(w)` in `OrgsPage`, pass each organisation's projects to `OrgCard`, and render "Set up" (one project: create + navigate; several: `<select>` + button; none: the sentence and `<Link to="/projects/new">`) (S7.2).
- [ ] T064 [P] [US7] Extend web/src/styles/authoring.css with the checklist rows and the picker at both sizes (S7.5).
- [ ] T065 [US7] Test support: web/tests/support/mockApi.ts `GET …/setup-facts` (seeded facts with one missing App, a board option, a control file, labels, an offline runner, a route reason) and `kind` on sessions and create; web/tests/authoring.spec.ts cases for S7.1 (button, navigate, reason), S7.2 (one / several / none), S7.3 (rows, marks, links; refetch on state change not on poll), S7.4 (kind badge, labels), S7.5; screenshots `setup-session`, `orgs-setup` in web/tests/screenshots.spec.ts; route lists in web/tests/console-design.spec.ts.
- [ ] T066 [US7] Update web/AGENTS.md layout; self-review (safe links only; no browser storage; facts fetch keyed on state), finish fixes.
- [ ] T067 [US7] Run web gates with visible output (`npm run lint`, `npm run typecheck`, `npm test`, `SCREENSHOTS=1` pass inspected at both sizes), open the PR against `epic/044-setup-project-chat` in `autop-dev/web`.
- [ ] T068 [US7] Verify the size budget after implementation (≤ 292 production lines across the story's files; move the Organisations picker CSS or the kind badge to US8 if exceeded and record it in the PR).

## Phase 10: User Story 8 — The write-plan card: review, confirm, discard, see the pull requests (P2)

**Goal**: the read-only write-plan card with confirm, discard and progress.
**Independent test**: S8.1–S8.5 with Playwright and the mock API.
**Repository**: `autop-dev/web`. **Depends on**: US7; 042 US9 (`web#102`).

- [ ] T069 [US8] Add `WritePlan`, `PlanWrite`, `Verification`, `SetupFiling` to web/src/api/types.ts per contracts/write-plan.md and data-model.md (S8.1).
- [ ] T070 [US8] Create web/src/components/WritePlanCard.tsx: summary counts; per-repository groups with the PR title, files (path, new/replaces mark, collapsible `<pre>` preview), verification rows (exit status marks, "not run" for `null`), labels row, scaffold version for the control repository; validation reasons list; read-only (S8.1, S8.5).
- [ ] T071 [US8] Add to web/src/components/WritePlanCard.tsx the `ConfirmButton` "Write N files" (confirmation names the repositories and the Autop Coder pull requests → `confirmAuthoring`), the per-repository progress list (pending / done with PR link / failed with error + "Retry" → `confirmAuthoring`), and the `ConfirmButton` "Discard plan" → `discardAuthoring` (S8.2, S8.3, S8.4).
- [ ] T072 [US8] Mount `WritePlanCard` in web/src/pages/AuthoringSession.tsx for setup sessions in `proposed`, `filing`, `filed` in place of `ProposalCard`; collapse into the muted `plane` message after a discard (S8.4).
- [ ] T073 [P] [US8] Extend web/src/styles/authoring.css for the card groups, previews and progress at both sizes (S8.1).
- [ ] T074 [US8] Test support: `plan` on mocked setup sessions and `mock.writeRepos(sid, outcomes)` in web/tests/support/mockApi.ts; web/tests/authoring.spec.ts cases for S8.1 (counts, groups, preview, verification marks), S8.2 (confirmation text, `writing` progress, `done` links, composer replaced), S8.3 (error + retry only the failed repository), S8.4 (discard → plane message, hint), S8.5 (validation reasons); screenshot `setup-plan`.
- [ ] T075 [US8] Update web/AGENTS.md layout; self-review (no raw HTML; previews as text), finish fixes.
- [ ] T076 [US8] Run web gates with visible output including the screenshot pass, open the PR against `epic/044-setup-project-chat`.

## Phase 11: User Story 10 — The public setup skill names the console chat and the two stay aligned (P3)

**Goal**: the skill and README name the chat and the alignment rule.
**Independent test**: S10.1–S10.3; `python .github/check.py`.
**Repository**: `autop-dev/skills`. **Depends on**: US3 (the module it names), US11; 042 US10 (`skills#20`, shared README edits).

- [ ] T077 [US10] In skills/skills/autop-setup-project/SKILL.md add the introduction paragraph on the console's "Set up" conversation (project page and Organisations page at `https://app.autop.dev`; same facts, order and files through the plane as pull requests; prefer it without a CLI or coding agent or with several people; prefer the skill with a checkout at hand, a direct push wanted or a board to create with `gh`), the tenth label `retro-proposal` in the needs table, and the Step 2 sentence on the public scaffold `templates/control-repo/` replacing `uv tool install` (S10.1).
- [ ] T078 [US10] In skills/skills/autop-setup-project/SKILL.md Guardrails add "Keep aligned": a change to the needs table, the order, the drafting rules or the guardrails here changes `runner/autop_runner/executor/setup_prompt.py` in the same release, and the reverse (S10.1).
- [ ] T079 [P] [US10] In skills/README.md mention the console's "Set up" conversation in the `autop-setup-project` row (S10.2).
- [ ] T080 [US10] Read both files in full, run `pip install PyYAML && python .github/check.py` with visible output, open the PR against `epic/044-setup-project-chat` in `autop-dev/skills` (S10.3).

## Dependencies and delivery

- Epic issue in `autop-dev/atc` with `Integration branch: epic/044-setup-project-chat`, `Integration repositories: atc, runner, web, skills` and `Release order: atc → runner → web → skills`; the branch is created from the default branch in the four repositories at filing; eleven sub-issues: US1, US2, US5, US6 in `atc` (US2 names its `runner` PR), US3, US4 in `runner`, US7, US8 in `web`, US9, US10 in `skills`, US11 (`human-task`) in `atc`; every body carries the integration-branch line verbatim.
- Blockers (native blocked-by + `Blocked-by:` lines): US11 ← `atc#154`; US2 ← US1, US11, `atc#155`, `atc#157`, `atc#159`; US3 ← US11, `runner#77`; US4 ← US3, US11, `runner#78`; US5 ← US2, US11, `atc#158`, `atc#160`; US6 ← US5, US9, US11, `atc#161`; US7 ← US11, `web#100`, `web#101`; US8 ← US7, `web#102`; US10 ← US3, US11, `skills#20`. Unblocked at filing: US1, US9.
- Contract consumers: facts (US1 → US2, US7); `kind` and the packet (US2 → US3, US5, US7); the write plan (US3/US4 → US5, US8); the outbox kinds (US5 → US6); the scaffold (US9 → US6); the protocol (US2 → US4).
- Release order of the epic's release PRs: `atc → runner → web → skills`, after spec 042's; the runner release publishes `autop-runner` through C40 (stated in its PR).
- Human-task work: US11 only (operator merges `main` into the four integration branches after `atc#154` closes). No DNS, secret, infrastructure or App change.
- Polish is owned: `AGENTS.md` layout updates in T066/T075; decisions F044-1 … F044-12 recorded at authoring time; a story that must deviate records it in `DECISIONS.md` in its PR.
