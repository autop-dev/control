# Implementation Plan: Classify non-code CI failures and rerun them with backoff

**Branch**: `020-ci-failure-rerun` | **Date**: 2026-10-08 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `specs/020-ci-failure-rerun/spec.md`, the wire contract in `contracts/protocol.md` and the plane's rerun contract in `contracts/rerun.md`.

## Summary

The runner's `ci_fix` agent classifies the failure before touching code; a non-code verdict is written to `.autop/ci_verdict.json`, validated and bounded by the runner, and reported as an optional `ci_failure` object on the terminal report (protocol widened in both repositories). The plane validates it again, refunds the code-fix charge, and either escalates (billing, missing permission, seventh rerun) or advances a per-head rerun sequence kept in `retry_state` and plans a delayed `rerun_failed_ci` row in the existing plane-actions outbox (the durable timer). When due, the action re-reads the PR and the head's workflow runs, confirms its fences, and requests "re-run failed jobs" for every completed run with conclusion failure as Autop ATC, which needs *Actions: write* (a human task). A green head removes the sequence; a new head restarts it; a pending rerun skips a new `ci_fix` for the same head. Four stories under one epic.

## Technical Context

**Language/Version**: Python 3.13 in both repositories.
**Primary Dependencies**: Existing FastAPI/psycopg stack and GitHub client on atc; httpx and the fake-CLI harness on the runner; no new dependency.
**Storage**: Existing tables only: `retry_state` (sequence record under key `cirerun:{repo}#{pr}`) and `plane_actions` (the delayed rerun row). No migration.
**Testing**: atc: pytest with `World`/`pr_world`/`ci` fixtures, fake GitHub transport (`tests/fakegithub.py`, extended with two Actions routes), disposable PostgreSQL. runner: pytest with the fake CLI scenario script and fake plane in `tests/test_pr_flows.py`.
**Target Platform**: ATC service and the `autop` runner.
**Project Type**: Control plane plus executor; one optional wire field.
**Performance Goals**: One extra GraphQL rollup read per green workflow-run delivery on a PR that has a live sequence; one runs listing and at most one POST per failed run per rerun; everything else is existing per-settle work.
**Constraints**: One PR per story against `epic/020-ci-failure-rerun`; US1 ≤ 135, US2 ≤ 166, US3 ≤ 118 changed production lines; ≤ 12 tasks each; every GitHub mutation behind `claim_current` and live re-reads; no token, log excerpt or transcript crosses the protocol; the protocol number is the next unused above spec 018's.
**Scale/Scope**: One new plane module, one new action kind, two GitHub helpers, three call-site edits on the plane; one new runner module and one executor edit.

## Constitution Check

PASS before and after design.

- I (tenancy): the sequence record and the rerun row carry the job's workspace and project; the pending-rerun query and the permission read run inside workspace-scoped transactions; the action's `_Context` resolves the repository through the project as every action does.
- II (credentials): the rerun request uses the ATC installation token minted by `_Context.token`; the runner reads logs with its existing per-job Coder token; the verdict carries the agent's bounded summary only, redacted on the runner (`redact_text`) and on arrival (`atc.redact`); no new secret, prompt leak or transcript crosses.
- III (fenced mutations): the rerun row is written in the settle transaction that decided it; the action confirms `claim_current`, re-reads the PR and the runs, and checks the durable sequence before any POST; every later attempt reconciles by re-reading run status; `counters.refund` keeps the existing "only if nobody charged since" rule.
- IV (bounded execution): the sequence is capped at six per head and the seventh classification hands off; a runner report cannot widen policy (the plane validates the vocabulary and the unmoved head and ignores anything else, settling as today); needs-human holds are honoured by the action; `human-task` and board semantics are untouched.
- V (versioned contracts, core semantics): the optional `ci_failure` field widens the range in both repositories within the epic; today's `ci_fix` semantics (charge at claim, two attempts, "fix submitted; CI unverified", never green) are preserved for every report without a valid verdict; the divergence (a classified report refunds and reruns) is a dated decision in `DECISIONS.md`.
- VI (self-development): tests use the fakes and a disposable database; the human task is the only operator step and is filed as `human-task`; main stays releasable (US1 ships inert; US2 escalates `ci-rerun-unavailable` until the permission exists; an older runner keeps today's behaviour).

## Verified Source and Integration Points

Read on 2026-10-08 from `autop-dev/atc` `origin/main` f3dd8c8 and `autop-dev/runner` `origin/main` 93180be (line numbers from those commits).

atc:
- `atc/flows/intake.py` `workflow_run_event` (588–645): a completed run; `number` from `pull_requests[0]` or `reads.pr_for_branch`; OK conclusions call `intake_pr.target_automerge` and `intake_review.ci_ready_pr_review(w, d, number, head_sha)`; FAILURE on a reactive PR queues `{"kind": "ci_fix", "number": number, "priority": "P1"}`. `Work.ops` (102) are callables run in the delivery's transaction (`_resume_pre_review` in `intake_pr.py` uses it to reset a counter).
- `atc/flows/gates.py` `check` (60–85): the `ci_fix` branch stops at `MAX_FIX_ATTEMPTS` with `ci-fix-retry-cap`; `Stop(state, note)` creates the job terminal with the plan flushed.
- `atc/flows/outcomes.py`: `MAX_FIX_ATTEMPTS = 2` (44); `Plan.add/status/escalate/flush` (120–200); `fix_head` (512–533); `_ci_fix` (536–560); `on_claim` charges `cifix:{repo}#{pr}` and returns `{"charged": n}` (373–405); `settle` passes `charged` to the handler (430–480); `_unhandled` (`_crashed` requires `set(detail) - {"posted"} == {"error"}`).
- `atc/flows/pr_jobs.py` `build_ci_fix_job` (109–132): packet `{"pr", "branch", "head_sha", "failing_checks"}`, idempotency `ci_fix:{repo_id}#{number}`; `followups.create_in` returns the live job for a repeated key and runs `gates.check` for a new one.
- `atc/store/actions.py`: `plan(conn, ws, pid, group_key, actions, *, job_id, delay_seconds)` sets `not_before` (65–120); `claim_due` (122–180) hands out due rows with `reconcile=attempts > 0`; `finish` (183–250) with `retry_in`; `claim_current` (252–265); `link_pending` (268–285) is the pending-row query pattern; `MAX_ATTEMPTS = 6`, `RUNNING_LEASE_SECONDS = 300`.
- `atc/actions.py`: `_Context` reads `app_installations.permissions` of the live ATC installation (`self.permissions`, 97–160); `NEW_WORK` (84) skips new work on a paused project; `_status` skips without `statuses: write` (222–224, the permission-skip precedent); `_comment_once` (603–614, payload `token`, `body`); `_escalate` (279–334, payload `entity`, `policy_id`, `reason`, `designated_reviewer`); `HANDLERS` (786–812); `execute` (815–876): `GitHubUnavailable` → retry `30 × attempts`, other `GitHubError` → failed unless `BEST_EFFORT`; `run_due` (878) is the 10 s loop in `app.py`.
- `atc/store/counters.py`: `get`, `bump`, `refund(charged)` (only if nobody charged since), `reset`, `evidence`, `set_evidence` (keeps `attempts` on conflict).
- `atc/store/intake.py` `live_installation(conn, "atc", account_id)` (used by `Work.__init__` 108 and `_Context` 126).
- `atc/github/reads.py` `checks_state(client, token, repo, pr, head_sha)` (43–121): `"success"` only when the complete rollup of that head is green ignoring the plane's own statuses.
- `atc/github/pulls.py` `pull` (28), `labels_of`, `failing_checks` (299–329, the check-runs read as Autop ATC); `atc/github/client.py` `request(method, url, *, what, bearer, json, params, ok)` (82) and `paginate_list` (178; bare arrays only — the runs listing is an envelope, so it is one `request` with `params`).
- `atc/flows/main_ci.py` (C24): `recovered` reads `GET /repos/{repo}/actions/runs/{id}` and the workflow's runs with the ATC token (Actions: read already granted); its recovery wording ("rerun at the same commit", "an unavailable status page is unknown") is reused in the agent's instructions.
- `atc/protocol.py`: `PROTOCOL_MAX = 13` on main (`REPAIR_SPEC`, C39); `epic/018-review-approval-gate` also carries 13 (`APPROVAL_GATE`), so 018's release is expected to take 14 and this feature 15 (`CI_CLASSIFICATION`).
- `atc/tests/fakegithub.py` `FakeGitHub._handle` (178) and `writes` recorder: gains `GET /repos/{repo}/actions/runs` (query `head_sha`) and `POST …/actions/runs/{id}/rerun-failed-jobs` (test code).
- `atc/tests/test_outcomes.py` `ci` fixture (56–60), `_fix` report builder (85–102), `World.report/counter/statuses/state`; `atc/tests/test_gates.py` (`pr_world.create("ci_fix", pr=12)`); `atc/tests/test_intake.py` `send`, `jobs`, `test_a_red_run_on_a_reactive_pr_is_a_ci_fix` (430–439); `atc/tests/test_main_ci.py` (action-loop tests against the fake); `atc/tests/test_runner_protocol.py`.

runner:
- `autop_runner/executor/fixes.py` `make_ci_fix_executor` (94–178): worktree, `sha` before freshen, `before = pr_head_sha`, the task text and `task_packet(... completion=...)`, `run_flow_agent`, `final_sha`, `after`, `_fix_head`, `report_run(... status=_ci_fix_status(...))`, `Outcome("succeeded" if head else "failed")`; `_STOPPED` (49).
- `autop_runner/executor/flowkit.py` `report_run(outcome, *, cap, **facts)` puts every keyword fact beside `run` in the detail.
- `autop_runner/executor/gitops.py` `RUNNER_GENERATED_ROOT_DIRS` (46: `.autop/` is runner scratch, never a human's work); `review_worktree.py` 61 and `reap_inspect.py` 114 treat it so; C39 already stages `.autop/spec/` in repair worktrees.
- `autop_runner/redact.py` `redact_text` (36) and `redact` (52).
- `autop_runner/executor/prompts.py` `task_packet` (259) and `with_contract` (197).
- `autop_runner/protocol.py`: `PROTOCOL_MAX = 12` on main; the open spec 018 runner PR sets 13 (to move with 018's release).
- `tests/test_pr_flows.py`: the fake CLI script (lines 40–100, scenarios `push`, `fail`, …), `world` fixture (160), `world.run(kind, scenario, **packet)` (211), the `ci_fix` tests (257–448); `tests/test_cli.py` prints the protocol range.

## Design

### Plane module `atc/flows/ci_rerun.py` (new)

Constants: `ACTION = "rerun_failed_ci"`, `MAX_CI_RERUNS = 6`, `BASE_DELAY_SECONDS = 300`, `JITTER_FRACTION = 0.1`, `CAUSES` (the cause → categories mapping of `contracts/protocol.md`), `EVIDENCE_LIMIT = 600`, `CHECKS_LIMIT = 20`, `CHECK_NAME_LIMIT = 120`, policies `BILLING_POLICY = "ci-billing-hold"`, `CAP_POLICY = "ci-rerun-cap"`, `UNAVAILABLE_POLICY = "ci-rerun-unavailable"`, `PENDING_NOTE = "CI rerun pending"`.

Owned by US1: `key(repo, pr)` → `cirerun:{repo}#{pr}`; `group(repo_id, pr)` → `cirerun:{repo_id}#{pr}`; `sequence_matches(conn, ws, pid, repo, pr, head, attempt)` (counter value equals `attempt` and evidence head equals `head`); `unavailable_reason(category)` (the escalation text naming *Actions: write*).

Owned by US2: `validate(value) -> dict | None` (vocabulary, consistency, bounds, `atc.redact` on evidence and names); `backoff_seconds(n, rand=random.random)` → `base + int(rand() * JITTER_FRACTION * base)` with `base = BASE_DELAY_SECONDS * 2 ** (n - 1)`; `pending(conn, ws, pid, repo_id, pr, head)` (a `plane_actions` row of kind `ACTION`, same repo and number, `payload->>'head'` equal, state pending or running); `actions_write(conn, ws, pid)` (`projects.account_id` → `intake.live_installation(conn, "atc", …)` → `app_installations.permissions->>'actions' == 'write'`); `comment_body(verdict, n, delay_seconds, head)`; `settle(conn, plan, job, verdict, charged) -> (state, note)` per `contracts/rerun.md`.

### Plane call sites (US2)

- `outcomes._ci_fix`: after `fix_head` says no fix, when `detail` has `ci_failure`, `ci_rerun.validate` accepts it, `run.ok is True`, `run.subtype not in _STOPPED`, and `remote_head_before`/`remote_head_after` are both full SHAs and equal → `return ci_rerun.settle(...)`; an invalid or inconsistent verdict falls through to today's branches with `; classification ignored` appended to the note.
- `gates.check` `ci_fix` branch, before the cap: `ci_rerun.pending(conn, ws, pid, record.repo_id, job.number, packet.head_sha)` → `Stop("skipped", PENDING_NOTE)`.
- `intake.workflow_run_event` OK branch with a PR number: when the PR's `cirerun` counter is above zero (short transaction) and `reads.checks_state(..., number, head_sha) == "success"`, append `counters.reset` of the key to `w.ops`.
- `protocol.py`: `PROTOCOL_MAX` and `CI_CLASSIFICATION` set to the next unused version (expected 15) with the history line.

### Plane action `rerun_failed_ci` (US1)

Handler `_rerun_failed_ci(ctx, a)` in `atc/actions.py`, registered in `HANDLERS` and `NEW_WORK`, per `contracts/rerun.md` §Action. GitHub helpers in `atc/github/pulls.py`: `workflow_runs(client, token, repo, head_sha) -> list[dict]` (`GET /repos/{repo}/actions/runs`, `params={"head_sha": …, "per_page": 100}`, the `workflow_runs` array) and `rerun_failed_jobs(client, token, repo, run_id) -> None` (`POST /repos/{repo}/actions/runs/{id}/rerun-failed-jobs`, `ok=(201,)`).

### Runner (US3)

Module `autop_runner/executor/ci_verdict.py` (new): `FILE = ".autop/ci_verdict.json"`, the same vocabulary and limits, `path(wt)`, `clear(wt)`, `read(wt) -> tuple[dict | None, str]` (parse, validate, redact with `redact_text`, bound, always remove the file; the string names why a present file was ignored, else `""`), `instructions()` (the prompt paragraph of `contracts/protocol.md` §Agent contract). In `fixes.make_ci_fix_executor`: `ci_verdict.clear(wt)` right after `prepare_worktree`; the task text gains `instructions()` before today's fix sentence and the completion names the verdict file; after the run `verdict, ignored = ci_verdict.read(wt)`; `classified = verdict` only when `not head`, `outcome.ok is True`, `outcome.subtype not in _STOPPED`, `before` and `after` are full SHAs and equal; `report_run(..., ci_failure=classified, ci_failure_ignored=ignored or "fix submitted" when a verdict met a push)` (facts added only when non-empty), status for a classified run `{"context": "ci_fix", "sha": before, "state": "failure", "description": f"not a code failure: {category}"}`, `Outcome("succeeded" if head or classified else "failed", …)`. `protocol.py`: `PROTOCOL_MAX` to the same new version with the history line.

### Human task (US4)

Autop ATC App → Permissions → Repository → *Actions: read & write*; accept on the `autop-dev` installation; `control/docs/platform-baseline/github-apps.md` row 1 *Actions: read & write (workflow runs; re-run failed jobs, spec 020)*; `atc/scripts/setup_github_apps.py` prints the live permission set and needs no change.

## Contract Changes

- Wire: optional `ci_failure` (and `ci_failure_ignored`) on the `ci_fix` terminal report; protocol range widened in both repositories to the next unused version (expected 15; `CI_CLASSIFICATION` on the plane). Consumers: `outcomes._ci_fix` (reads), `fixes.make_ci_fix_executor` (writes). No `min_protocol`.
- Plane actions: new kind `rerun_failed_ci` with payload `{head, attempt, category}`, group `cirerun:{repo_id}#{pr}`, dedup `cirerun:{repo_id}#{pr}:{head}:{attempt}`, planned with `delay_seconds`. Consumers: `actions.execute` loop, the console's job actions listing (generic; no change).
- Durable state: `retry_state` key `cirerun:{repo}#{pr}` with `attempts` 0–6 and evidence `{head, category, attempt, reruns: [iso due times]}`; no schema change.
- Escalation policy ids: `ci-billing-hold`, `ci-rerun-cap`, `ci-rerun-unavailable` (rows in `escalations` as today; the console lists them generically).
- Commit statuses: `Autop / ci-fix` descriptions for a classified run (subject to the existing `statuses: write` skip).
- Job notes: `CI failure: {category}; rerun {n}/6 in {m} min`, `CI failure: {category}; rerun already scheduled`, `CI failure: {category} — needs a human`, `CI failure: {category} — rerun cap reached`, `CI rerun pending`, and today's notes with `; classification ignored`.
- GitHub App permission: Autop ATC *Actions: read* → *read & write* (human task); the plane reads the live value.
- Agent contract: the `.autop/ci_verdict.json` file (runner-local, never committed, removed by the runner).
- No schema, configuration key, label, board field or console change.

## Verification and Runtime

- atc gates: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `.venv/bin/pytest -v` (disposable PostgreSQL; canaries included), `docker compose -f deploy/compose.yml --env-file deploy/.env --profile prod config -q`, deploy shellcheck. Observed runtime: unknown in this authoring session; the suite is the existing one plus about twenty tests.
- runner gates: ruff format/check, `bash -n` + `shellcheck -S warning` on hooks/scripts, `.venv/bin/pytest -v`, skills manifest/frontmatter checks. Observed runtime: unknown.
- Human task: manual checks in `quickstart.md`.
- Headroom: each story is small (≤ 166 lines); implementation, gates, self-review and publication fit the configured job deadline; no timeout change, no gate skipped.

## Project Structure

### Documentation (this feature)

```text
specs/020-ci-failure-rerun/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── protocol.md      # ci_failure on the ci_fix report; the verdict file; protocol number
│   └── rerun.md         # the plane's sequence, schedule, settle and action contract
├── checklists/
│   ├── requirements.md
│   └── autop-readiness.md
├── tasks.md
└── DECISIONS.md
```

### Source Code (per repository)

```text
atc/
├── atc/flows/ci_rerun.py          # new: constants, keys, validate, backoff, pending, settle
├── atc/flows/outcomes.py          # _ci_fix: the classified branch
├── atc/flows/gates.py             # ci_fix: pending-rerun stop
├── atc/flows/intake.py            # workflow_run_event: green rollup resets the sequence
├── atc/actions.py                 # _rerun_failed_ci handler, HANDLERS, NEW_WORK
├── atc/github/pulls.py            # workflow_runs, rerun_failed_jobs
├── atc/protocol.py                # PROTOCOL_MAX, CI_CLASSIFICATION
└── tests/                         # test_ci_rerun.py (new), test_outcomes.py, test_gates.py,
                                   # test_intake.py, test_runner_protocol.py, fakegithub.py

runner/
├── autop_runner/executor/ci_verdict.py   # new: verdict file read/clear/validate, instructions
├── autop_runner/executor/fixes.py        # make_ci_fix_executor: clear, prompt, read, report
├── autop_runner/protocol.py              # PROTOCOL_MAX
└── tests/                                # test_pr_flows.py (verdict scenarios), test_cli.py
```

**Structure Decision**: Plane logic that US1 and US2 share lives in one new module `atc/flows/ci_rerun.py` (≤ ~170 lines) so `outcomes.py`, `gates.py` and `actions.py` gain only call sites; the runner mirrors the plane's vocabulary in `ci_verdict.py` as `rubric.py` mirrors the reviewer rubric.

## Complexity Tracking

No constitution violations to justify.
