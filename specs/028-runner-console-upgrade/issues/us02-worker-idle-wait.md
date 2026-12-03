<!-- Prepared 2026-10-11 for `autop issue add --repo autop-dev/runner --priority P1 --title 'Worker drains into an idle wait on a control request' --body-file <this file> --parent <epic> --spec autop-dev/control@<SHA>:specs/028-runner-console-upgrade/spec.md#user-story-2`. The Spec: line is appended by the CLI. -->
## Problem
Today a drained worker (`autop_runner/worker.py` `_loop`, `drain_requested`) exits 0 and Docker's `restart: unless-stopped` brings it straight back; a runner asked to upgrade or restart that way would re-register, re-claim and loop until stopped. With US1's `control_requested` claim reply the worker must instead claim nothing new, let in-flight jobs finish and report under their leases, write `control-request.json` (0600) next to its credential, report `waiting`, and idle by re-posting `waiting` every claim interval (never a claim) until the record is terminal or absent (marker removed, exit 0) or SIGTERM arrives from the helper's `compose stop` (marker kept, exit 0). This is what makes a **safe** action never kill a job.

## Type / Priority
feature/infra · P1

## Affected repo(s)
autop-dev/runner

## Size budget
- Changed production code: 51–80 lines; upper bound <=300.
- runner/autop_runner/worker.py 45–70 (init fields `state_dir`, `control`, `signalled`; `_loop` branch; `run` hand-off; `_await_control`); runner/autop_runner/cli.py 6–10 (`state_dir=args.credential_file.parent`, `signalled.set()` in the handler).
- Excluded test work (still required): runner/tests/test_worker.py (six new tests), runner/tests/test_cli.py.
- Verification: runner: `.venv/bin/pytest -v`, `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `bash -n` + `shellcheck -S warning` on `*.sh`, `plutil -lint deploy/dev.autop.runner.plist` (macOS); observed local suite 6 min 50 s (1436 tests), CI ≈ 3 min per OS. The default 60 min job deadline leaves headroom for implementation, gates, review and publication; no gate is skipped and no timeout raised.
- Count added + deleted code; exclude comments, blank lines, docs and tests.

## Spec
User Story 2 — Worker drains into an idle wait on a control request (control `specs/028-runner-console-upgrade/spec.md#user-story-2`; plan.md §US2; tasks.md Phase 2). Acceptance scenarios, verbatim:

1. **Given** a worker running two jobs when a claim reply carries `control_requested` (either action, either mode), **When** the reply arrives, **Then** no slot claims again, both jobs finish and report their outcomes under their leases as today, and only then the worker writes `control-request.json` next to its credential file (0600) containing the action, mode, target version, its runner id and the time, reports `waiting`, and logs that it is waiting for the host helper, naming the action and the version only. [FR-010, FR-011, FR-012]
2. **Given** the worker is waiting, **When** it re-posts `waiting` every claim interval and the reply is still `requested`, `waiting` or `running`, **Then** it stays idle and never calls `claim`; **when** the reply is terminal or `{"state": null}`, **Then** the worker removes the marker and exits 0 so the container restarts and claims normally; **when** SIGTERM arrives (the helper's `compose stop`), **Then** it exits 0 and leaves the marker for the helper. [FR-011, FR-012]
3. **Given** the plane is unreachable while the worker waits, **When** its reports fail, **Then** it keeps retrying with the worker's capped backoff and stays idle (no claim, no exit) until a reply or SIGTERM. [FR-011]
4. **Given** a claim reply without the key (a plane below 20), **When** it arrives, **Then** the worker behaves exactly as today. [FR-012]

## Tasks
- [ ] T012 [US2] In runner/autop_runner/worker.py add `state_dir: pathlib.Path | None = None` to `Worker.__init__` with `self.control: dict[str, Any] | None = None` and `self.signalled = threading.Event()`; in `_loop` handle `reply.get("control_requested")` before the job (record it, log `Autop asked this runner to %s%s; finishing current jobs and claiming nothing new` with the action and ` to <version>` for an upgrade, `self.stop.set()`, `budget.give_back()`, return); in `run` after the joins return `self._await_control()` when `self.control is not None and not self.signalled.is_set()` (S2.1, S2.4; plan §US2.1).
- [ ] T013 [US2] In runner/autop_runner/worker.py implement `_await_control()`: write `state_dir / MARKER_FILE` 0600 (`os.open(..., O_WRONLY|O_CREAT|O_TRUNC, 0o600)`) with `{"action", "mode", "version", "runner_id" (from `self.registration`), "written_at"}`, log `waiting for the host helper to %s`, then loop: `reply = retrying(lambda: self.client.control_report("waiting"), self.signalled, self.sleep)`; `None` (signalled) → `return EXIT_OK` (marker kept); `reply.get("state") not in CONTROL_NON_TERMINAL` → unlink the marker, log, `return EXIT_OK`; `self.signalled.wait(wait)` true → `return EXIT_OK` (`wait` = the registration's `claim_wait_seconds`) (S2.1–S2.3; plan §US2.1).
- [ ] T014 [US2] In runner/autop_runner/cli.py build `Worker(..., state_dir=args.credential_file.parent)` in `cmd_run` and make the signal handler also call `worker.signalled.set()` (S2.2; plan §US2.2).
- [ ] T015 [US2] In runner/tests/test_worker.py add `test_a_control_request_finishes_running_jobs_before_the_marker` (S2.1: two slots busy, both terminal reports precede the marker write, marker JSON with action/mode/version and 0600 mode, first `waiting` report), `test_the_waiting_runner_reposts_waiting_and_never_claims` (S2.2: claim count stays, report count grows), `test_a_withdrawn_request_removes_the_marker_and_exits_zero` (S2.2), `test_sigterm_while_waiting_keeps_the_marker` (S2.2), `test_an_unreachable_plane_keeps_the_runner_waiting` (S2.3: `down_for`, retries, no claim, no exit), `test_a_reply_without_the_key_changes_nothing` (S2.4); in runner/tests/test_cli.py add `test_run_passes_the_state_dir_and_the_handler_sets_signalled` (S2.2).
- [ ] T016 [US2] Self-review the diff (no claim after the request, the marker carries no token, exit codes), remeasure against the 80 upper bound, run the runner gates as in T011 with progress output, and open the runner PR against `epic/028-runner-console-upgrade`.

## Backwards compatibility
Backwards compatible: no wire change (consumes US1's protocol-20 reply key); a reply without the key changes nothing.

## Depends on
- US1 (autop-dev/atc, the control contract: `control_requested`, `client.control_report`, `CONTROL_NON_TERMINAL`, `MARKER_FILE`)

<!-- Blocked-by lines for sibling stories are added by `autop issue add --blocked-by` once their numbers exist: US1 -->

Integration branch: epic/028-runner-console-upgrade

## Links
- Spec: control `specs/028-runner-console-upgrade/` (spec.md, plan.md, tasks.md, research.md, DECISIONS.md F028-1…F028-30)
- Epic: autop-dev/atc#<epic> (spec 028)
- Constitution: control `.specify/memory/constitution.md` v1.1.2

## Out of scope / notes
- The helper that consumes the marker (US6/US7); the force semantics on the host (the worker behaves identically for both modes — the helper decides timing).
- The marker carries action, mode, version, runner id and time only — never the credential or an environment value; the log line names only the action and version.
- Preserve the existing SIGTERM drain semantics for a worker that has no pending request.
