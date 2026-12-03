# Quickstart: verifying the feature

Authoring aid; the stories' tests are in tasks.md.

## 1. Plane: a failed login is stored, kept out of claims and escalated (US1)

```bash
cd atc && .venv/bin/pytest -v tests/test_runner_protocol.py tests/test_store_runners.py tests/test_runner_auth.py
```

Expect: registration at protocol 18 with `runtime_auth` stores the map and
offers only `runtimes_ready`; a queued Codex job is not claimed by the runner
whose `codex` failed; exactly one `runner-provider-auth` escalation per
runner and runtime; a passing report resolves it; protocol-15 registration
unchanged; `PROTOCOL_MAX == 18`.

## 2. Runner: probes at start and on the timer, advertises what passes (US2)

```bash
cd runner && .venv/bin/pytest -v tests/test_agentprobe.py tests/test_worker.py tests/test_cli.py tests/test_setup_agentauth.py
```

Expect: with a fake CLI answering 401 for `codex`, the first registration has
`runtimes_ready: ["claude"]` and both states; a later passing probe
re-registers with both ready; a network error leaves readiness and marks
`inconclusive`; a hung probe fails after the timeout; no probe output beyond
one redacted line reaches logs or the report; `PROTOCOL_MAX == 18`.

Manual seam (direct-host): `AUTOP_AGENT_PROBE_INTERVAL_SECONDS=60
AUTOP_EXECUTION=direct-host autop runner run --config ./runner.local.json`
against a local plane, with `codex` logged out; the plane's Runners API shows
`codex: failed` within a minute of start; `codex login`, wait up to the failed
interval; `codex: ok`.

## 3. Runner: a job refused for want of a login is a `provider_auth_fault` (US3)

```bash
cd runner && .venv/bin/pytest -v tests/test_provider_auth.py tests/test_routing.py tests/test_external.py tests/test_pre_review.py tests/test_review.py tests/test_worker.py
```

Expect: 401 / "Missing bearer" / `API Error: 400 status code (no body)` /
"not logged in" → `provider_auth_fault` with `provider` and one line; 429, 5xx,
max-turns, timeout keep their subtypes; `pre_review` reports
`result: provider_auth_fault`, `reviewer_healthy: false`; after the fault the
worker probes that runtime before claiming again.

## 4. Plane: the fault costs nothing and the work waits (US4)

```bash
cd atc && .venv/bin/pytest -v tests/test_provider_auth_settle.py tests/test_gates.py tests/test_implement_unclassified.py tests/test_review_runtime.py
```

Expect: the per-head counter is back to its pre-claim value; review-retry,
review-runtime health, unclassified count and suppression untouched; job
`skipped` with the named note; `pending` status for review kinds; a new job
queued with `auth_faults.count` incremented; the third fault → `needs_human`,
one comment naming each runner, runtime and line, label applied; replaying the
incident's two reports leaves the cap at zero.

## 5. Console (US5)

```bash
cd web && npm run lint && npm run typecheck && npm test
```

Expect: Runners page shows per-runtime state, time, line and remedy; attention
edge on a failed login; "login state not reported" below protocol 18;
Overview lists "runner macmini-1 · codex login failed · <time>" linking to
`/runners`; captures `runners-auth-failed` at 1280×900 and 390×844 in the CI
artifact `screenshots-<head sha>`.
