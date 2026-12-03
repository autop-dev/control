# Research: runners prove their provider logins

Authoring evidence for plan.md, read from `autop-dev/atc`, `autop-dev/runner`
and `autop-dev/web` at their `main` of 2026-10-09 and from the production
plane's job records (`atc-diag job`, decision D104). Not a staged job input.

## The incident, from the records

| Job | Kind | Claimed by | Run | Result |
|---|---|---|---|---|
| `e7cfe4db` 09:29:35Z | pre_review atc#80 | `macmini-1` (796d503a) | `error_during_execution`, 0 turns, rc 1, 14 s | failed "pre-review outcome does not approve this job" |
| `c8decb2f` 09:30:30Z | pre_review atc#80 | `local` (93edc49b), lease lost 09:33:29Z (Mac in Deep Idle, `pmset -g log` DarkWake 13:34:56 +0400); attempt 2 `macmini-1` | `error_during_execution`, 0 turns, rc 1, 14 s | failed, same note |
| `7df5e109` 09:40:04Z | pre_review atc#80 | gate, never claimed | — | `needs_human` "pre-review attempts exhausted on unchanged head" |

Both runs' `errors` are Codex's `Reconnecting... n/5 (unexpected status 401
Unauthorized: Missing bearer or basic authentication in header, url:
wss://api.openai.com/v1/responses …)` and the stderr tail is
`codex_api::endpoint::responses_websocket: failed to connect to websocket: HTTP
error: 401 Unauthorized`. `pre_review.reason` carried the text; `posted.note`
did not. The same runner's Claude login answered `API Error: 400 status code
(no body)` on the implement job for atc#75 the same morning.

## Runner: where the pieces are

- `runner/autop_runner/setup/agentauth.py` — `PROBES` (per provider argv),
  `CHECK_TIMEOUT = 180`, `_claude_error(stdout)` (Claude's `is_error` result
  line), `check(spot, provider, run=)` (runs `container.agent_argv`, returns
  `Check(provider, ok, detail)` with the cause redacted by `SECRETISH` and cut
  to 300), `_status` (the `autop agent status` loop), `runtimes(spot)` (the
  offered runtimes from the non-secret config). Host-side only: it runs
  `docker compose run --rm --no-deps -T --entrypoint <cli> runner …`.
- `runner/autop_runner/cli.py` — `report(cfg)` (`name`, `os`, `arch`,
  `labels`, `max_concurrent_jobs`, `repos_ready`, `runtimes_ready` straight
  from `cfg.runtimes`); `cmd_run` builds `Worker(client, report(cfg),
  executors=…)` after `execution_mode()` (`AUTOP_EXECUTION`, `container` or
  `direct-host`, FR-026).
- `runner/autop_runner/worker.py` (440 lines) — `Worker.__init__(client,
  report, executors, sleep)`, `register()` (retrying `client.register(self.report)`),
  `run()` (register, then `slots` claim threads), `_loop`, `execute(job)`
  (dispatch to the executor, `session.finish(outcome)`), `LeaseSession`
  (per-job heartbeat thread). There is **no runner-level heartbeat**: liveness
  is the claim long-poll (`last_seen_at` is touched on an empty claim).
- `runner/autop_runner/client.py` — `register(report)` posts
  `{protocol_min, protocol_max, build_tag, **report}`; `claim()` posts only the
  protocol range, wait and request id.
- `runner/autop_runner/protocol.py` — `PROTOCOL_MIN = 1`, `PROTOCOL_MAX = 15`,
  history comments; `DEFAULT_HEARTBEAT_SECONDS = 15`.
- `runner/autop_runner/executor/settings.py` — `RuntimeSettings.from_env`
  with `_int(env, NAME, default, minimum=)`; `provider_bins` for
  `AUTOP_CODEX_BIN` etc.; `claude_bin`.
- `runner/autop_runner/executor/runtime.py` — `run_agent` (Claude path;
  `RunOutcome(ok, result, subtype, …, errors=final["errors"], stderr_tail,
  elapsed_seconds)`); `EXTERNAL_PROVIDERS` → `executor/external.py`
  `run_external_agent` (Codex/Gemini: `subtype="success" if ok else
  "error_during_execution"`, `errors=state["errors"]`, `stderr_tail`).
- `runner/autop_runner/executor/outcome.py` — `RunOutcome` (fields incl.
  `subtype`, `errors`, `stderr_tail`, `terminal_reason`, `elapsed_seconds`,
  `provider_retry_at`), `to_wire(cap=)`, `runtime_error_excerpt(outcome)`
  (runtime-owned evidence only: terminal reason, errors, stderr).
- `runner/autop_runner/executor/routing.py` — `_PROVIDER_EXHAUSTION_PATTERNS`,
  `_NOT_PROVIDER_EXHAUSTION` (explicitly excludes `unauthori[sz]ed`,
  `invalid`, `expired`, `credential`, `api key`), `provider_exhaustion_reason(outcome)`,
  `run_flow_agent` (tiers, fallbacks, `provider_exhausted` telemetry).
- `runner/autop_runner/executor/review_runtime.py` — `is_startup_failure`
  (10 s), `retry_startup`, `reported_run`.
- `runner/autop_runner/executor/pre_review.py` — `fail_open(reason, *,
  retryable_no_output, run)` builds the `pre_review` block (`result:
  "fail_open"`, `reviewer_healthy: False`, `reason`, `run`); the review loop
  at 440–520.
- `runner/autop_runner/executor/review.py` — `report(result, …)`: a failed
  review is `Outcome("failed", {"note", "head_moved", "reviewer_healthy",
  "run": rt.reported_run(...)})`, effect-free.
- `runner/autop_runner/executor/credential_check.py` — `CREDENTIAL_SUBTYPES`
  (git credential faults, core 0471f06): the shape to mirror for provider logins.
- Tests: `tests/fakeplane.py` (`FakePlane._register` echoes
  `runtimes_ready`), `tests/test_worker.py` (`worker(plane, **kw)` helper),
  `tests/test_setup_agentauth.py` (fake `run` for the probe), `tests/test_cli.py`
  (`report`, `cmd_run`), `tests/test_routing.py`, `tests/test_external.py`,
  `tests/test_pre_review.py`, `tests/test_review.py`.

## Plane: where the pieces are

- `atc/atc/protocol.py` — `PROTOCOL_MAX = 15`, feature constants
  (`CI_CLASSIFICATION = 15`); spec 027 names 16, spec 028 names 17.
- `atc/atc/api/runner_v1.py` — `RegisterBody` (130–140: `repos_ready`,
  `runtimes_ready`), `register` (143–240: negotiate, `RunnerStore.register`,
  `runner_scope_expansion` audit, reply `capabilities`), `claim` (287–345:
  `caps.get("runtimes")` into `claim_next`), `_packet`.
- `atc/atc/store/runners.py` — `Capability`, `_Reported`, `_inventory`
  (`repo_ids`, `repos`, `runtimes`, `max_concurrent_jobs`, `reported{…}`),
  `_last_report`, `RunnerStore.register(runner_id, *, os, arch, protocol,
  build_tag, labels, max_concurrent_jobs, repos_ready, runtimes_ready)`
  (one transaction: `UPDATE runners`, upsert `runner_capabilities.inventory`),
  `_capability` (policy ∩ reported), `update` (recomputes on a policy edit).
- `atc/atc/store/leases.py` `claim_next` — `j.runtime IS NULL OR j.runtime =
  ANY(runtimes)` plus the reviewer-runtime clause: the existing gate that keeps
  a job off a runner whose inventory lacks the runtime.
- `atc/atc/store/incidents.py` — the credential-incident pattern on the
  `escalations` table: `INSERT … ON CONFLICT (workspace_id, scope, reason) DO
  UPDATE` with a `count`, `_audit`, `clear`. `escalations` columns:
  `workspace_id, scope, reason, status, evidence, resolved_at, project_id
  (nullable), created_at` (migrations 0001, 0004).
- `atc/atc/api/v1_runners.py` — `_runner(scope, runner)` (the console's
  runner row: `capabilities{repos, runtimes, max_concurrent_jobs}`),
  `list_escalations` (473–500: `target=scope, policy_id=reason, status,
  reason=evidence.reason, project_id, created_at`).
- `atc/atc/flows/outcomes.py` — `_CLAIM_CHARGES` (pre_review, ci_fix,
  conflict_fix, epic_finalize, address_issue_comment, issue_mention),
  `charged_key`, `on_claim` (charges; `record_pre_review_head`),
  `settle(conn, job, attempt_id, outcome, detail, job_state, *, charged)`
  (380–432: cancelled → abandoned → `credentials.cause` → `SETTLERS[kind]` →
  `_unhandled`), `settle_hook` (reads `charged` from the claim event).
- `atc/atc/flows/outcomes_pr.py` — `pre_review` (140–196), `_pre_review_retry`,
  `pr_review` (275–…), `address_review` (42–…; `review_retry.record_failure`).
- `atc/atc/flows/outcomes_implement.py` — `CLASSIFIED_SUBTYPES`,
  `UNCLASSIFIED_MAX_FAILURES = 3`, `settle` → `suppression.on_terminal` →
  `_unclassified`.
- `atc/atc/flows/gates.py` — `_pre_review` per-head cap, `record_pre_review_head`.
- `atc/atc/flows/reconcile.py` — `REFUND_EFFECT_FREE`, `_refund_lost_charge`
  (`counters.refund(conn, ws, pid, key, charged)` with the "nobody charged
  since" guard), the model for FR-015.
- `atc/atc/flows/review_runtime.py` — `startup_fault`, `settle` (health
  window), `UNHEALTHY_NOTE`; unchanged by this feature.
- `atc/atc/verdicts.py` — `process(...)` `wants_post` (excludes `cancelled`,
  `credential_invalid`, `fix_retryable` pre-review results), `_Poster.pre_review`.
- `atc/atc/flows/followups.py` — `create_in` (replace-terminal keys, gates),
  `_REPLACE_TERMINAL`.
- `atc/atc/store/counters.py` — `get`, `bump`, `refund`, `evidence`,
  `set_evidence`, `reset`.
- Tests: `tests/runnerworld.py` (`_runner`, `_enrolled`), `tests/test_runner_protocol.py`
  (`test_protocol_range_is_1_to_15`, `test_reported_capability_only_narrows_policy…`,
  `test_claim_matches_repo_and_runtime`), `tests/test_store_runners.py`,
  `tests/test_credential_incidents.py`, `tests/test_gates.py`,
  `tests/test_review_runtime.py`, `tests/test_implement_unclassified.py`.

## Console: where the pieces are

- `web/src/api/types.ts` — `Runner` (82–98: `capabilities{repos, runtimes,
  max_concurrent_jobs}`), `Escalation` (201–208: `target, policy_id, status,
  reason, project_id, created_at`).
- `web/src/pages/Runners.tsx` (195 lines) — `RunnerRow` (the `attention`
  edge, the `Runtimes` fact at line 57), `RunnersPage`.
- `web/src/pages/Overview.tsx` — "Open escalations" (136–170: `GitHubLink
  href={targetUrl(e.target)}`, `e.policy_id`, `<Time>`); `web/src/lib/format.ts`
  `targetUrl(target)` (78).
- `web/tests/support/mockApi.ts` — `mock.runners`, `addRunnerStates`;
  `web/tests/runners-jobs.spec.ts` ("fleet shows status and capabilities…"),
  `web/tests/human-attention.spec.ts` (S1.4 open-escalation links),
  `web/tests/screenshots.spec.ts` (`runners`, `runners-states` captures).

## Decisions taken while researching (see DECISIONS.md)

- The worker probes **in its own process environment**, not through
  `docker compose run`: in container mode the worker already is the container
  (same image, env file, mounts), and in direct-host mode it is the host CLI.
  `agentauth.check` keeps using `compose run` for the operator command, and
  both share `PROBES`, the Claude error parsing and the redaction.
- The state travels on **registration**, repeated on change. No new route,
  no claim-body change; the plane's `runtimes_ready` narrowing already keeps a
  failed runtime out of claims.
- A probe or run failure is auth-shaped only on **runtime-owned evidence**
  (error events, terminal reason, stderr), never on agent prose, as the
  exhaustion detector already does; an exhaustion match wins.
- The requeue reuses `followups.create_in` under the same logical key with
  `packet.auth_faults` (count and `[{runner, runtime, line}]`), so the fault
  bound travels with the work and survives a plane restart.
