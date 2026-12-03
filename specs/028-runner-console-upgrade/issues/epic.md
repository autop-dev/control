<!-- Prepared 2026-10-11 for `autop issue add --repo autop-dev/atc --priority P1 --epic --title '<title>' --body-file <this file> --spec autop-dev/control@<SHA>:specs/028-runner-console-upgrade/spec.md#user-story-1`. -->
## Problem
Keeping a fleet of Autop runners current and alive is manual and blind. On 2026-10-10/11 runner upgrades happened about six times in one day (0.1.5 → 0.2.2), each a hand-run installer on each machine (`autop runner setup --upgrade` does not upgrade the package despite INSTALL.md saying so); uv's cached index once reinstalled the old version; a protocol floor bump refused both runners with HTTP 426 until each was upgraded by hand; one upgrade drained for 36 minutes behind a long job. The same day Docker Desktop's VM disk hit 100 % (252 MB free of 59 GB while the host had 184 GB free): `autop runner setup --upgrade` died silently after "Wrote compose.yml" (`ENOSPC … mkdir /tmp/claude-502`), the runner container stayed stopped, and jobs failed in confusing ways; a manual prune freed 52 GB, of which 24.9 GB were other projects' volumes — the reason automatic cleanup must touch Autop-owned resources only. No console view shows a runner's CPU, memory or disks, and there is no restart action at all: the runner container is confined (no Docker socket, all capabilities dropped) and cannot stop, pull, prune or recreate itself.

**Outcome.** From the Runners page an operator can **Update** (drain, update, restart) or **Restart** (drain, restart) a container runner safely, or **Force restart** / **Force update** it immediately in an emergency (in-flight jobs are killed; their leases expire and the existing fencing/reconciliation handles them — nothing is retried without reconciliation); the request's progress and outcome, including a rollback's reason, show on the card; each card shows CPU, RAM, host disk, engine disk and running jobs refreshed every 30 s with a one-hour sparkline and a low-disk warning; and a host-side helper keeps the Docker engine's disk free of Autop's own leftovers (old runner images beyond current + previous, labelled dangling images, exited Autop containers) — never another project's images, containers or volumes.

## Type / Priority
feature/infra · P1

## Affected repo(s)
autop-dev/atc (primary), autop-dev/runner, autop-dev/web

## Shared contract / architecture
- **Control request** (control spec 028, plan.md §Shared contract A): one JSONB record per runner `{action: upgrade|restart, mode: safe|force, state: requested|waiting|running|succeeded|failed|cancelled, target, from_version, to_version, reason, requested_at, updated_at}`, audited transitions in `atc/store/runner_control.py`; the runner learns of it on its next claim (`control_requested`), drains into an idle wait and writes `control-request.json`; the **host helper** (`autop runner helper`, a launchd/systemd user service installed by `autop runner setup`) watches the marker every 15 s and polls `GET /api/runner/v1/control` every 30 s with the runner credential already on the host, acts only when the plane answers `running` to its `started` report, and the plane computes `actionable` (force: at once; safe: after the runner reports `waiting`, or when it holds no lease and is unseen for 5 minutes). Protocol **20**.
- **Load sample** (plan.md §Shared contract B): `POST /api/runner/v1/load {source: runner|host, sample}` from the worker (container view: engine disk `/`, state, repos) and the helper (host view + `docker system df`), validated and kept 24 h in `runner_load_samples`; `load`/`active_jobs` on the runner JSON; `GET …/runners/{id}/load?hours=1..24`. Protocol **21**.
- **Hygiene**: three filters only — `reference=ghcr.io/autop-dev/runner` minus pinned + previous, `label=org.opencontainers.image.source=https://github.com/autop-dev/runner` for dangling, `label=com.docker.compose.project=autop-runner` for exited containers; triggers: start, daily, before/after each upgrade, engine < 10 GiB (hourly); `autop runner clean --dry-run`.
- **Self-update**: `autop runner setup --upgrade` upgrades the package through its installer (`uv tool install --force --refresh` / `pipx install --force` / `pip install --upgrade --no-cache-dir`), re-executes with `--no-self-update`; the helper runs the same command with `--yes --to-version`.
- Credential boundaries unchanged: the helper reuses `runner-credential.json`; no secret, hostname or path in markers, samples, reports or logs; reasons redacted and bounded on the plane.

## Rollout / compatibility
Backwards compatible, additive wire changes behind two protocol bumps (20 in US1, 21 in US8), each landing in both repositories in one story; runners and planes below them are unchanged. **US1's runner PR merges only after runner `main` is at protocol 19** (spec 035's runner stories, `epic/035-project-audit-job`; this epic's US1 is blocked by atc#115). Release order **atc → runner → web**; the runner release publishes a version under C40 (its release PR says so). Three migrations (`runners.execution/helper/control`, `plane_facts`, `runner_load_samples`), one optional env var `ATC_RUNNER_INDEX_URL`, one Dockerfile label.

## Ordering
US1 (foundation, both repos) → US2 (runner), US3 (atc), US5 (runner), US8 (atc + runner) → US4 (atc, after US3) → US6 (runner, after US2) → US7 (runner, after US5, US6) → US9 (runner, after US6, US8) → US10 (runner, after US7, US9) → US11 (web, after US4) → US12 (web, after US8).

## Sub-issues (one per story; repo, deliverable, code budget each ≤ 300)
- [ ] US1 — Runner control contract at protocol 20: register facts, claim hand-off, /control route — `autop-dev/atc` (+ `autop-dev/runner`) — ≤ 238 lines — foundational; runner PR after atc#115
- [ ] US2 — Worker drains into an idle wait on a control request — `autop-dev/runner` — ≤ 80 lines — after US1
- [ ] US3 — Poll PyPI hourly for the latest runner version and serve update_available — `autop-dev/atc` — ≤ 105 lines — after US1
- [ ] US4 — Console control API: request, cancel, dismiss upgrade/restart in safe or force mode; timeouts — `autop-dev/atc` — ≤ 173 lines — after US1, US3
- [ ] US5 — autop runner setup --upgrade upgrades the installed command first — `autop-dev/runner` — ≤ 158 lines — after US1
- [ ] US6 — Host helper service: install by setup, watch the marker, poll the plane, safe and force restarts — `autop-dev/runner` — ≤ 235 lines — after US1, US2
- [ ] US7 — Helper performs console-requested upgrades with rollback, safe or forced — `autop-dev/runner` — ≤ 160 lines — after US5, US6
- [ ] US8 — Load samples at protocol 21: POST /load, 24 h retention, console read, worker sampler — `autop-dev/atc` (+ `autop-dev/runner`) — ≤ 266 lines — after US1
- [ ] US9 — Helper samples the host and the Docker engine — `autop-dev/runner` — ≤ 95 lines — after US6, US8
- [ ] US10 — Autop-owned Docker disk hygiene in the helper and autop runner clean — `autop-dev/runner` — ≤ 164 lines — after US7, US9
- [ ] US11 — Runners page: Update and Restart actions, safe and forced, with progress and outcomes — `autop-dev/web` — ≤ 183 lines — after US4
- [ ] US12 — Runners page: load, disks, running jobs and a one-hour sparkline per runner — `autop-dev/web` — ≤ 160 lines — after US8

## Spec
Control `specs/028-runner-console-upgrade/` — spec.md (US1–US12, FR-001…FR-054, SC-001…SC-007), plan.md, tasks.md (T001–T094), research.md, DECISIONS.md F028-1…F028-30, checklists/, quickstart.md.

## Backwards compatibility
Backwards compatible (see Rollout).

## Depends on
- autop-dev/atc#115 (spec 035 epic) — runner `main` at protocol 19 before US1's runner PR.

Integration branch: epic/028-runner-console-upgrade
Integration repositories: atc, runner, web
Release order: atc → runner → web

## Links
- Control spec: `specs/028-runner-console-upgrade/` (pinned SHA on every sub-issue)
- Evidence: control DECISIONS.md F028-17…F028-30 (2026-10-11 amendment), spec.md §Context 7

## Out of scope / notes
"Update all runners", scheduled/automatic updates, downgrades, direct-host console actions, a console cleanup button, plane-side job refusal on a low disk, pruning anything Autop did not create, cleaning worktrees outside `reap_worktrees`, alerts/metrics export, install.sh or release-workflow changes, console roles.
