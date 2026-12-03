<!-- Prepared 2026-10-11 for `autop issue add --repo autop-dev/runner --priority P1 --title 'Helper performs console-requested upgrades with rollback, safe or forced' --body-file <this file> --parent <epic> --spec autop-dev/control@<SHA>:specs/028-runner-console-upgrade/spec.md#user-story-7`. The Spec: line is appended by the CLI. -->
## Problem
With US6 the helper can restart a runner; the operator's first request was a console **Update** that "gracefully drains … if something failed, then restarts old version". This story adds the upgrade pass to `autop_runner/setup/helper.py`: back up `compose.yml`, record the installed version and pinned image, remove the marker, for `mode: force` first `docker compose stop -t 10`, then run US5's `autop runner setup --upgrade --yes --to-version <target> --home <home>` under a 30 min cap. On success report `succeeded`, write `previous: {version, image}` into `helper.json` (kept for a later rollback and read by hygiene, US10), remove the backup and re-execute itself so it runs the new package. On a non-zero exit, timeout or a command that cannot start, reinstall the previous version through the recorded installer, restore the compose file, `up -d`, wait for `registered:`, and report `failed` with the wizard's last `setup:` line plus whether the previous version is running again. On start, finish an interrupted upgrade (backup without marker + unregistered runner → rollback).

## Type / Priority
feature/infra · P1

## Affected repo(s)
autop-dev/runner

## Size budget
- Changed production code: 110–160 lines; upper bound <=300.
- runner/autop_runner/setup/helper.py 110–160 (`_upgrade` incl. force stop ≈40, `_rollback` ≈30, `recover` ≈15, `previous` record ≈8, `_reexec`/`_last_setup_line`/`_pinned_image`/glue ≈20).
- Excluded test work (still required): runner/tests/test_helper.py (seven new tests). Docs: deploy/INSTALL.md §2.
- Verification: runner: `.venv/bin/pytest -v`, `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `bash -n` + `shellcheck -S warning` on `*.sh`, `plutil -lint deploy/dev.autop.runner.plist` (macOS); observed local suite 6 min 50 s (1436 tests), CI ≈ 3 min per OS. The default 60 min job deadline leaves headroom for implementation, gates, review and publication; no gate is skipped and no timeout raised. The epic's later release to `main` publishes a runner version under C40 — the PR body says so.
- Count added + deleted code; exclude comments, blank lines, docs and tests.

## Spec
User Story 7 — Helper performs console-requested upgrades with rollback, safe or forced (control `specs/028-runner-console-upgrade/spec.md#user-story-7`; plan.md §US7; tasks.md Phase 7). Acceptance scenarios, verbatim:

1. **Given** an upgrade in `running`, **When** the helper acts, **Then** it copies `compose.yml` to `compose.yml.previous`, records the installed version and the pinned image reference, removes the marker, runs `autop runner setup --upgrade --yes --to-version <target> --home <home>` with output captured and a 30 minute cap; for `mode: force` it first runs `docker compose -f <compose> stop -t 10`. [FR-030]
2. **Given** the upgrade command exits 0 (the wizard drained, re-pinned, checked the logins, started the runner and saw `registered:`), **When** it finishes, **Then** the helper reports `succeeded` with `to_version`, writes `previous: {"version", "image"}` into `helper.json`, removes `compose.yml.previous`, and re-executes itself so it runs the new package. [FR-031]
3. **Given** the upgrade command exits non-zero, times out, or cannot be started (the new package is broken), **When** it finishes, **Then** the helper reinstalls the recorded previous version through the recorded installer, restores `compose.yml.previous` over `compose.yml`, runs `docker compose -f <compose> up -d`, waits up to 90 s for the `registered:` line, and reports `failed` whose reason is the wizard's last `setup:` line (or "timed out after 30 minutes", or the start error) followed by "the previous version <v> is running again" or "rollback failed: <cause>; the runner is stopped" — never a token, a credential path or an environment value. [FR-032]
4. **Given** the helper starts (or restarts after a crash) and finds `compose.yml.previous` with no marker and a runner that is not registered, **When** it starts, **Then** it performs the rollback of scenario 3 and reports `failed` with "the helper was interrupted"; with a registered runner it removes the stale backup. [FR-033]
5. **Given** a `started` reply that is terminal or absent (cancelled meanwhile), **When** the helper reads it, **Then** it removes the marker and the backup and runs nothing. [FR-030]

## Tasks
- [ ] T049 [US7] In runner/autop_runner/setup/helper.py add `SETUP_TIMEOUT = 1800` and `_upgrade(mode, target) -> str` per plan.md §US7.1: `previous` and the pinned image from `helper.json`/`compose.yml`, `shutil.copy2(compose, backup)`, `compose stop -t 10` first when `mode == "force"`, the hygiene hook point, `run([autop, "runner", "setup", "--upgrade", "--yes", "--to-version", target, "--home", str(home)], capture_output=True, text=True, timeout=SETUP_TIMEOUT, check=False)` in `try/except (TimeoutExpired, OSError)`; success → `_report("succeeded", to_version=target)`, `previous` written into `helper.json`, backup removed, `_reexec()`; failure → `cause`, `_rollback`, `_report("failed", to_version=target, reason=f"{cause}; {rolled}")` (S7.1–S7.3).
- [ ] T050 [US7] In runner/autop_runner/setup/helper.py add `_rollback(installer, previous) -> str` (reinstall through `selfupdate.upgrade_argv`, restore the backup, `container.up`, `wait_registered` → "the previous version <v> is running again" and backup removed; any failure → "rollback failed: <cause>; the runner is stopped", backup kept), `recover()` (a backup without a marker → `wait_registered(timeout=10)`; unregistered → `_rollback` + `failed` "the helper was interrupted …"; registered → remove the backup; called once at the start of `run_forever`), `_reexec()` (`selfupdate.reexec(["runner", "helper", "--home", str(home)], autop=helper.json["autop"], execv=execv)`), `_last_setup_line(text)`, `_pinned_image(compose)` (S7.3, S7.4).
- [ ] T051 [US7] In runner/tests/test_helper.py add `test_a_safe_upgrade_backs_up_reports_started_runs_the_wizard_and_reexecs_on_success` (S7.1, S7.2: exact argv with the flags, marker and backup removed, `helper.json.previous` with version and image, re-exec argv), `test_a_force_upgrade_stops_with_a_ten_second_grace_before_the_wizard` (S7.1), `test_failure_rolls_back_the_command_and_compose_and_reports_the_cause` (S7.3: reinstall argv with the previous version, compose bytes restored, `up -d`, `registered:` awaited, reason text), `test_a_timeout_and_a_command_that_cannot_start_roll_back_too` (S7.3), `test_a_failed_rollback_keeps_the_backup_and_says_the_runner_is_stopped` (S7.3), `test_recover_rolls_back_an_interrupted_upgrade_or_removes_a_stale_backup` (S7.4), `test_a_terminal_started_reply_removes_the_marker_and_backup_and_runs_nothing` (S7.5).
- [ ] T052 [US7] Update runner/deploy/INSTALL.md §2 (what happens on failure; the previous image kept for rollback) (docs, excluded from the budget).
- [ ] T053 [US7] Self-review the complete diff (the backup is removed only after success or a completed rollback; the wizard's `--yes` output is captured, never a credential; `previous` is written only on success), remeasure against the 160 upper bound, run the runner gates as in T011 with progress output, and open the runner PR against `epic/028-runner-console-upgrade`, stating that the epic's later release to `main` publishes a runner version under C40.

## Backwards compatibility
Backwards compatible: extends the helper; no wire change; a terminal or absent `started` reply removes the marker and backup and runs nothing.

## Depends on
- US5 (autop-dev/runner: `selfupdate.detect/upgrade_argv/reexec`, `--to-version`)
- US6 (autop-dev/runner: the helper, `_act`, `_report`)

<!-- Blocked-by lines for sibling stories are added by `autop issue add --blocked-by` once their numbers exist: US5, US6 -->

Integration branch: epic/028-runner-console-upgrade

## Links
- Spec: control `specs/028-runner-console-upgrade/` (spec.md, plan.md, tasks.md, research.md, DECISIONS.md F028-1…F028-30)
- Epic: autop-dev/atc#<epic> (spec 028)
- Constitution: control `.specify/memory/constitution.md` v1.1.2

## Out of scope / notes
- Disk hygiene around the upgrade (US10 fills the hook point before/after the wizard).
- The backup is removed only after success or a completed rollback; a failed rollback keeps it and says the runner is stopped.
- Never a token, credential path or environment value in a reason; the wizard's captured output is scanned for the last `setup:` line only.
