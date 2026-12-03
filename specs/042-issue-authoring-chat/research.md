# Research: 042 issue-authoring chat

Findings from the checkouts (`origin/main` of each repository on 2026-10-11:
atc, runner `252bc98` "release 0.2.2", web `3673e9c`) that settle the plan's
unknowns. Each item: decision, rationale, alternatives.

## 1. Transport: one job per person message

- **Decision**: `authoring_turn` is a plane-queued job per person message
  (F042-1), built by `atc/atc/flows/authoring.py` on the `retro` template
  (`flows/retro.py` `build_retro_job`: route via `routing.flow_route`, packet,
  `runtime` = provider, `min_protocol` gate) and settled by the outcome
  dispatch in `flows/outcomes.py`.
- **Rationale**: the runner has no concept of a multi-turn session
  (`worker.py` `LeaseSession`: heartbeat, events, `finish`; stdin closed after
  the prompt in `executor/transport.py`); `claude -p` and `codex exec` are
  one-shot; a per-turn job reuses claim, lease, epoch, cancel and outcome
  unchanged.
- **Alternatives**: a long-lived job with an inbound channel (new endpoint,
  lease spanning a human conversation); rejected in F042-1.

## 2. Interactive slot: a `kinds` claim filter with a cap exemption

- **Decision**: `POST /api/runner/v1/claim` accepts `kinds` (protocol 19,
  `contracts/protocol-19.md`); `store/leases.py` `claim_next` skips the
  `active >= max_concurrent_jobs` refusal for a claim filtered to
  `authoring_turn` while no `authoring_turn` attempt is active on the runner;
  the runner's `Worker.run` starts `slots + 1` loops, the extra one claiming
  with the filter (`worker.py` 401-441 `_loop`, 556-570 `_claim`; `client.py`
  `claim()` gains `kinds`).
- **Rationale**: `max_concurrent_jobs` defaults to 1 (`config.py` 90), so a
  chat turn would wait behind an implement job of 30+ minutes (clarify Q1).
- **Alternatives**: waiting with an honest status; P0 turns. Rejected in F042-9.

## 3. The runner returns the turn result as the job outcome, with a raised string cap

- **Decision**: the executor parses the agent's last fenced `json` block
  itself (not via `RunOutcome.result`, which `to_wire` cuts to its last 2,000
  characters) and returns `Outcome("succeeded", {"run": …, "turn": result})`.
  `redact()` gains a keyword `max_string` (default `MAX_STRING = 8_192`), and
  `Outcome` gains `string_cap: int | None` that `LeaseSession.finish` passes
  through, so a 60 KiB body survives (`redact.py` 66 lines: `redact_text(value,
  extra, *, max_len)`, `redact(value, extra, depth)`; `worker.py` `finish`
  calls `redact(outcome.detail, (client.token,))`).
- **Rationale**: the default per-string cap would truncate issue bodies and
  replies; lists are capped at 200 items, which fits 101 proposal items.
- **Alternatives**: chunking the result over events (new wire shape, ordering
  on the plane); shipping bodies as files (nothing leaves the runner but the
  result). Rejected.
- **Plane side**: the `/complete` route must accept a 512 KiB body for this
  kind; verified in plan §US3 against the request-size limit of
  `api/runner_v1.py` (recorded there).

## 4. Provider session: `claude --resume`, codex ephemeral

- **Decision**: Claude's `session_id` is captured by telemetry
  (`telemetry.py` 376-380, today emitted only as a `detail` event) and must be
  surfaced on `RunOutcome` (`session_id: str | None`, included in `to_wire`);
  the executor records it in the turn result's `provider_session`; the next
  pinned turn passes `resume_session_args(cfg.extra_args, session_id)`
  (`runtime.py` 102-114) through `extra_args`. Codex always runs
  `exec --ephemeral` (`external.py` 259-281): no resume, transcript replay.
- **Alternatives**: `codex app-server` threads (`retro_codex.py`) kept alive
  between turns: a resident process per session on the runner; rejected.

## 5. Worktree per session on the control clone

- **Decision**: `gitops.prepare_worktree(repo_dir, "authoring/<sid>", create=True,
  base=control default, env=genv)` (`gitops.py` 312-466) under
  `RunnerConfig.clone_of(control full_name)` (`config.py` 165) through
  `flowkit.clone_for` (76-99); the path is `<clone>--authoring-<sid>`
  (`worktree_path`, 308). `prepare_worktree` cuts from `origin/<branch>` when
  the branch exists remotely, so a runner that takes over a session fetches
  the pushed spec automatically.
- **Reap**: `executor/reap.py` removes a stalled sibling worktree after 7 idle
  days unless listed in `packet.reap.busy_branches`; an `authoring/*` branch
  whose spec is pushed is safe to lose (re-created from `origin/<branch>`);
  the plane's reap planner lists `authoring/*` branches of sessions in
  `open`/`proposed` as busy (small addition in the reap flow, plan §US3).

## 6. Guards: `gh` and `git` shims

- **Decision**: `credentials/gh_wrapper.py` gains `AUTOP_GH_MODE=authoring`
  alongside the `AUTOP_DEFER_PR` block (96-114): refuse `issue create`, every
  `pr` mutation, and `api` mutations except the `blocked_by` POST
  (`_deferred_api_allowed`, 30-91, reused). `credentials/git_wrapper.py`
  (push branch of `main()`, 760-807; `_sources`, 524-543) gains
  `AUTOP_PUSH_REFS`: a push whose destination ref is not listed is refused.
- **Rationale**: F042-2 (the plane files); the Coder token for the control
  repository must not be able to publish anything but the authoring branch.

## 7. Filing on the plane: outbox actions as Autop ATC

- **Decision**: new action kinds in `atc/atc/actions.py` (`authoring_issue`,
  `authoring_branch`, `authoring_link`, `authoring_merge`,
  `authoring_branch_delete`; `data-model.md` §Outbox) modelled on
  `_file_issue` (902-931: `issues.create_issue`, `board.meta`,
  `board.add_issue`, `board.set_status`, `board.set_single_select`) and
  `_retro_file`; sub-issue and blocked-by writes copy the REST calls of
  `flows/sweep.py` 459-475 and `orphans.py` 141-152; branch creation uses
  `POST /repos/{repo}/git/refs` (new helper in `github/issues.py` or a new
  `github/refs.py`), merge uses `POST /repos/{repo}/merges` and
  `DELETE /repos/{repo}/git/refs/heads/<branch>` (Autop ATC holds Contents
  read & write).
- **Idempotency**: key `authoring:<sid>:<index>:<step>`; before creating an
  issue the action lists open `autop` issues of the repository and matches the
  body marker `Autop-authoring: <sid>/<index>` (as `_file_issue` matches by
  title), so a crash after creation is reconciled, never duplicated.
- **Alternatives**: the agent files with its Coder token (`autop issue add`
  needs a `gh` login with `project` scope; the token covers one repository and
  no board); rejected in F042-2.

## 8. Route default for `issue_authoring`

- **Decision**: `projectconfig/resolve.py` `purpose_config` fills the D100
  strong model and reasoning when the flow is not configured
  (`purpose_configured` false): claude → `fable` + `think-hard`, codex →
  `sol` + `high`; `schema.py` `DEFAULTS["issue_authoring"] = {"max_turns": 160}`;
  `DISPATCHED_FLOWS` keeps excluding the flow (no sweep builds it), but the
  routing endpoint lists it (F042-4). `purpose_error` is unchanged.
- **Alternatives**: opt-in (today); rejected in F042-4.

## 9. Spec-kit on the runner

- **Decision**: the agent runs the control repository's own
  `.specify/scripts/bash/*.sh` and repository-local `.claude/skills/speckit-*`
  from the worktree (present on `autop-dev/control` main; a customer control
  repository created by `autop-setup-project` gets them from `specify init`).
  The prompt tells the agent to run `create-new-feature.sh --number N` with
  the next free number after `git fetch origin` and the `specs/` listing, and
  to treat a `.specify`-less control repository as the no-spec fallback.
- **Alternatives**: the runner installing spec-kit (runner change, network at
  job time); the plane shipping templates (prompt text on the plane, against
  F035-6). Rejected.

## 10. Console

- **Decision**: two pages (`src/pages/ProjectAuthoring.tsx` for the list,
  `src/pages/AuthoringSession.tsx` for the chat), a `PlanWorkPanel` on the
  project page placed after the Pull requests panel (the `project-pulls.spec`
  asserts Pulls directly follows Queue), routes added to `ROUTES` in
  `App.tsx` (the router matches two `:params`), endpoints in
  `api/endpoints.ts`, types in `api/types.ts`, styles in
  `src/styles/authoring.css`, polling via `useResource(…, live ? 3000 : undefined)`
  (the `JobDetail` pattern), Markdown via `OutcomeText`, `Badge` tones
  extended for the session states, `ConfirmButton` for confirm/discard/cancel.
- **Tests**: `tests/support/mockApi.ts` gains an `authoring` store and the
  routes under the project regex (before the `notFound` at 1257); new spec
  files `tests/authoring.spec.ts` and entries in `screenshots.spec.ts`,
  `console-design.spec.ts` route lists (NAV stays at five links).
- **Alternatives**: SSE for the conversation (the job stream exists, but a
  session spans many jobs; polling at 3 s meets SC-003 with one route);
  rejected for this feature.

## 11. Open items settled during research

- The web checkout's `useResource` sets `loading` on every poll; the chat page
  must not flash a spinner on polls (keep the transcript mounted; show a
  status line instead).
- `redact()` lists cap at 200 items: a proposal of ≤ 101 items fits; the
  transcript in the packet is bounded by bytes, not items, on the plane.
- The epic's release order is `atc → runner → web → skills`: the plane
  accepts protocol 19 before any runner sends it; the console calls routes the
  plane already serves.
