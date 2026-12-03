# Quickstart: runner maintenance from the console

Hand checks per story, after the automated gates. Authoring evidence, not a staged job input (C39).

## Prerequisites

- atc: a disposable PostgreSQL (`docker run … postgres:17`, `ATC_TEST_DATABASE_URL`), the venv from `AGENTS.md`.
- runner: the venv from `AGENTS.md`; for a seam run, a container install under `~/autop` on a machine with Docker and the `autop` command installed with `uv` or `pipx`.
- web: `npm ci`, `npx playwright install chromium`; `VITE_API_URL` pointing at a local plane for a live look.

## US1 — control contract

```sh
cd atc && .venv/bin/pytest -v tests/test_runner_control.py tests/test_runner_protocol.py
cd runner && .venv/bin/pytest -v tests/test_cli.py tests/test_setup_client.py
```

Expected: a protocol-20 claim against a `requested` upgrade returns `{"job": null, "drain_requested": false, "control_requested": {"action": "upgrade", "mode": "safe", "version": "0.2.3"}}`; a claim with `build_tag autop-runner/0.2.3` returns a job and `control_requested: null`; `GET /api/runner/v1/control` answers `actionable: true` for a force request and for a safe `waiting` one, and does not move `last_seen_at`. `GET /healthz` reports `protocol.max == 20`.

## US2 — worker

```sh
cd runner && .venv/bin/pytest -v tests/test_worker.py tests/test_cli.py
```

Expected: the marker is written only after both running jobs reported; `waiting` is re-posted every claim interval with no claim in between; exit 0 with the marker removed once the record is terminal; exit 0 with the marker kept on SIGTERM.

## US3 — version source

```sh
cd atc && .venv/bin/pytest -v tests/test_runner_releases.py
```

Live: run the plane with `ATC_RUNNER_INDEX_URL` pointing at a local file server answering `{"info": {"version": "9.9.9"}}`; every runner's JSON shows `update_available: true`.

## US4 — console control API

```sh
cd atc && .venv/bin/pytest -v tests/test_runner_control_console.py
```

Expected: `POST /runners/{id}/control {"action": "restart", "mode": "force"}` → 200 with `status: "restarting"` and `control.state: "requested"`; each refusal → 422 with its sentence; `DELETE` → `cancelled` / cleared / 422 while `running`; drain while pending → 422; the timeout test advances the clock and sees `failed` with each reason, then a successful claim.

## US5 — self-updating `--upgrade`

```sh
cd runner && .venv/bin/pytest -v tests/test_setup_selfupdate.py tests/test_setup_wizard.py tests/test_cli.py
```

Hand check on a uv install: `autop runner setup --upgrade` prints `Upgrade the autop command with uv…`, runs `uv tool install --force --refresh …`, re-executes, and the rest of the run reports the new version's image digest; `--to-version <current>` says the version is already installed and continues; `--no-self-update` skips the step.

## US6 — helper service and restarts

```sh
cd runner && .venv/bin/pytest -v tests/test_helper.py tests/test_setup_service.py tests/test_setup_wizard.py tests/test_cli.py
plutil -lint ~/Library/LaunchAgents/dev.autop.helper.plist   # macOS, after a container install
```

Hand check on macOS: after `autop runner setup`, `launchctl print gui/$(id -u)/dev.autop.helper` shows the agent running, `~/autop/runner/helper.json` names the installer, `tail -f ~/Library/Logs/autop-helper.log` shows the marker check and the plane poll. Write a restart marker by hand: `printf '{"action":"restart","mode":"safe","version":null,"runner_id":"x","written_at":"now"}' > ~/autop/runner/control-request.json` — with no plane record the helper's `started` answers `{"state": null}`, so it removes the marker and does nothing (the plane is the authority).

## US7 — helper upgrade and rollback

```sh
cd runner && .venv/bin/pytest -v tests/test_helper.py
```

Hand check: with a request recorded on the plane (US4) for a version whose image does not exist, the helper reports `started`, the wizard fails at the pull, the helper reinstalls the previous version, restores the compose file, restarts the runner and reports `failed` with the pull error and "the previous version … is running again"; `helper.json` gains `previous` only after a success.

## US8 — load samples

```sh
cd atc && .venv/bin/pytest -v tests/test_runner_load.py tests/test_runner_protocol.py
cd runner && .venv/bin/pytest -v tests/test_load.py tests/test_worker.py tests/test_cli.py
```

Expected: `POST /api/runner/v1/load` → 204; `GET /runners/{id}` carries `load.runner` and `active_jobs`; `GET /runners/{id}/load?hours=1` answers the window oldest first; `GET /healthz` reports `protocol.max == 21`. Live: `docker compose -f ~/autop/runner/compose.yml logs -f` shows no sample noise (samples are silent unless they fail).

## US9 — host samples

```sh
cd runner && .venv/bin/pytest -v tests/test_load.py tests/test_helper.py
```

Hand check: the helper log shows one `docker system df` every 10 minutes; the runner JSON's `load.host.disk.engine` matches `docker compose exec runner df -Pk /`.

## US10 — Docker disk hygiene

```sh
cd runner && .venv/bin/pytest -v tests/test_hygiene.py tests/test_helper.py tests/test_cli.py tests/test_dockerfile.py
autop runner clean --dry-run
```

Expected: the dry run lists `keep ghcr.io/autop-dev/runner:0.2.2 (pinned)`, `keep …:0.2.1 (previous)` and `remove …:0.2.0 <id> 2.1GB`; `docker image ls` afterwards (without `--dry-run`) shows only the two kept runner images; `docker volume ls` is unchanged.

## US11 — Runners page actions

```sh
cd web && npm run lint && npm run typecheck && npm test
SCREENSHOTS=1 npx playwright test tests/screenshots.spec.ts && open screenshots/runners-states-1280x900.png screenshots/runners-states-390x844.png
```

Expected: `macmini-1` shows `update available: 0.5.0`, `Restart`, `Update to 0.5.0` and an `Emergency` disclosure with `Force restart` and `Force update`; the confirm posts `/runners/r-mini/control` with the right body and the card turns `upgrading`/`restarting` with the matching text; `laptop` (direct-host) shows `Update on the machine: autop runner setup --upgrade`; the states screen shows waiting, running, force-requested and failed cards with Cancel/Dismiss; no horizontal scroll at 390 px.

## US12 — Runners page load view

```sh
cd web && npm run lint && npm run typecheck && npm test
SCREENSHOTS=1 npx playwright test tests/screenshots.spec.ts
```

Expected: `macmini-1` shows `CPU 45 %`, `RAM 12.3 / 16 GB`, `Host disk 184.0 GB free of 494.4`, `Engine disk 0.3 GB free of 62.7` with the warning edge and the low-disk line naming Autop's cleanup, `Jobs 2`, two labelled sparklines; `laptop` shows `no load data yet`.

## End to end (after the epic merges and releases atc → runner → web)

Install a runner at version N with the helper, publish N+1, wait an hour (or restart the plane), press Update in the console, watch the card go requested → waiting → running → succeeded and the Build row read N+1; press Restart and watch requested → waiting → running → succeeded; stop the runner container by hand and press Force restart — it is back within two minutes; watch the Load row update every 30 s and the engine disk hold at two runner images after the upgrade.
