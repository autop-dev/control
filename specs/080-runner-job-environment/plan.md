# Plan: Customisable runner environment and isolated job Docker

**Spec:** `spec.md` · **Repository:** `autop-dev/runner` (against `05884b7`,
release 0.2.34) · **Decisions:** `DECISIONS.md` D1–D6

## Summary

All work is runner-local: setup (`autop_runner/setup/`), the worker's claim
loops, the job environment and the published image. No plane change, no wire
message, no protocol bump: slot numbers, port blocks and daemons never cross
the protocol, and the plane keeps seeing `max_concurrent_jobs` as capacity.

## Contracts

| Contract | Shape | Consumers |
|---|---|---|
| Owner files | `<home>/runner-host/compose.override.yml`, `<home>/runner-host/Dockerfile` (must declare `ARG AUTOP_BASE_IMAGE`) | setup, host helper, `autop runner` compose calls; owners; `docs/customising-the-runner.md` |
| `runner.json` keys | `job_ports: {base: int ≥ 1024, per_slot: int ≥ 10}` (optional, defaults 20000/100); `job_docker: bool` (optional, default false) | `config.py` `RunnerConfig`, setup `runner_json`, worker |
| Job env | `AUTOP_JOB_SLOT`, `AUTOP_PORT_BASE`, `AUTOP_PORT_COUNT`, `COMPOSE_PROJECT_NAME=autop-slot<n>`; with job Docker: `DOCKER_HOST`, `DOCKER_TLS_VERIFY=1`, `DOCKER_CERT_PATH`, `AUTOP_DOCKER_HOST_ADDR`, `TESTCONTAINERS_HOST_OVERRIDE` | agents and the repositories' test setups; documented in `docs/job-environment.md` |
| Setup flags | `--job-docker`, `--no-job-docker` | operators, `skills` docs later (not in this epic) |
| Compose services | `docker-slot-<n>` (n = 1..max_concurrent_jobs), network `autop-jobs` (internal), volumes `docker-slot-<n>-data`, `docker-slot-<n>-certs` | runner service, helper `stop`/`drain` (project label unchanged) |

`COMPOSE_PROJECT_NAME` in a job names the *job's* compose project on the slot
daemon (or on an owner-provided daemon); it never reaches the runner's own
`autop-runner` project, which setup addresses with `name:` and `-f`.

## Design — US1 (override file)

- `setup/layout.py`: `Spot.override` = `runner-host/compose.override.yml`
  (container mode only).
- `setup/container.py` `compose_argv`: append `-f <override>` when it exists.
  Every compose call (up, stop, logs, wait_registered, the helper's upgrade
  stop) already goes through it; `drain_shared_install` uses labels and is
  unchanged.
- `setup/wizard.py`: after writing the candidate compose to a temp path and
  before pull/up, run `docker compose -f <tmp> -f <override> config -q`; on
  failure stop with the path and compose's last meaningful line. `_write`
  never touches the override (FR-002 is a test assertion, not new code).
  Print "Applied <override>" on success.
- Helper backups (`compose.yml.previous`) are unchanged; the override is
  owner state and is not backed up or rolled back.

## Design — US2 (derived image)

- `setup/layout.py`: `Spot.derived` = `runner-host/Dockerfile`.
- `setup/container.py`: `build_derived(base_ref, *, context, tag)` runs
  `docker build --build-arg AUTOP_BASE_IMAGE=<base_ref> -t
  autop-runner-derived:<version> <runner-host>` and returns the image ID via
  `local_image_id`. Tagging keeps hygiene's dangling-image prune
  (`setup/hygiene.py`) from removing the pinned image.
- `setup/wizard.py` `_image` (around :1010-1030): after resolving the base
  digest (or `--build` ID), if `Spot.derived` exists, check for the line
  `ARG AUTOP_BASE_IMAGE` (regex, case-sensitive), then build it and return the
  derived ID as `image_ref`. `compose_yaml` already accepts a local image ID.
  The build runs before `_write`, so a failure writes nothing (FR-006).
- The helper's unattended upgrade already re-runs `setup --upgrade`, so it
  takes this path with no helper change (FR-005). Its `SETUP_TIMEOUT` covers
  a pull plus build; a derived build is the owner's cost (assumption: a few
  minutes).

## Design — US3 (slot environment)

- `autop_runner/slots.py` (new): a `threading.local` holding the current
  slot; `bind(slot)` context manager; `slot_env(slot, ports) -> dict`.
- `worker.py` `run`: pass `slot` = 1..N to each ordinary `_loop` thread and 0
  to the interactive lane; `_loop` wraps `self.execute(job)` in
  `slots.bind(slot)`.
- `credentials/env.py` `job_env`: merge `slots.slot_env(...)` last (FR-007).
  Every executor already builds the agent environment through `job_env`
  (implement, fixes, address_review, review, pre_review, epic, audit,
  issue_mention, suggestion).
- `config.py`: parse and validate `job_ports` (FR-008), exposing
  `RunnerConfig.job_ports`.
- `executor/prompts.py`: a `job_environment_block()` rendered wherever the gates
  section is (declared gates or the undeclared fallback), naming the variables (FR-009).
- Supersedes C58's rejection of a runner-assigned port variable (D4); web's
  path-derived Playwright port stays valid and may adopt `AUTOP_PORT_BASE`
  later.

## Design — US4 (slot daemons in setup)

- `setup/templates/compose.yml.tmpl`: a `$job_docker` placeholder rendered by
  `layout.compose_yaml` from a second template
  `setup/templates/job-docker.yml.tmpl` per slot. Each service:
  `image: <dind digest>`, `privileged: true`, `hostname: docker-slot-<n>` (so
  the generated server certificate's SAN matches), `environment:
  DOCKER_TLS_CERTDIR=/certs`, volumes `docker-slot-<n>-data:/var/lib/docker`
  and `docker-slot-<n>-certs:/certs`, `networks: [autop-jobs]`, no `ports`,
  `restart: unless-stopped`. The runner service gains
  `networks: [default, autop-jobs]` and
  `docker-slot-<n>-certs:/home/autop/.docker-slots/<n>:ro` (it reads
  `client/`). The `autop-jobs` network is `internal: true`.
- The Docker-in-Docker image is pinned by digest in code
  (`setup/jobdocker.py` constant `DIND_IMAGE = "docker@sha256:…"`, the
  `docker:<version>-dind` digest at implementation time), resolved like the
  runner image; `compose_yaml` refuses a tag for it too.
- `setup/wizard.py`: flags, the warning text (privileged containers are
  root-equivalent on the host; any job code can reach its slot daemon), the
  confirmation, recording `job_docker` in `runner_json`, and on `--upgrade`
  reading the previous `runner.json` value (FR-012).
- Assumption to verify in implementation: the dind entrypoint writes the
  client key world-readable (0444) in `/certs/client`; if not, the service
  command adds a `chmod` before `dockerd-entrypoint.sh`.

## Design — US5 (job wiring and reset)

- `deploy/Dockerfile`: install the static `docker` CLI and the compose
  plugin at pinned versions (`ARG DOCKER_CLI_VERSION`,
  `ARG COMPOSE_VERSION`), per `TARGETARCH`, like `gh`.
- `slots.py`: `docker_env(slot, cfg)` returns the five variables when
  `cfg.job_docker` and `1 <= slot <= cfg.max_concurrent_jobs`; `job_env`
  merges it.
- `autop_runner/executor/slotreset.py` (new): `reset(slot, run)` runs, with
  the slot's Docker env and a timeout: `docker ps -aq` → `docker rm -f …`,
  `docker network prune -f`, `docker volume prune -af`; `ready(slot)` runs
  `docker version`. Images and build cache are kept (D5).
- `worker.py` `_loop`: before each claim on a slot with a daemon, call
  `reset` once per finished job (and at start, FR-015); on failure log, back
  off (`self.sleep`, capped) and retry without claiming (FR-016). Reset runs
  after the lease is settled, so it never delays reporting a result.

## Constitution check

- Credential boundaries: no secret enters the slot env or the daemons; the
  daemons hold no credentials; TLS client keys stay in a runner-only mount.
  Job tokens are unchanged.
- Deterministic plane / LLM on runner: unchanged; nothing on `atc`.
- Protocol: no wire change, no range bump (slots are local).
- Confinement: the runner service keeps `cap_drop: [ALL]`,
  `no-new-privileges` and no socket. The privileged daemons are an explicit,
  opt-in, recorded exception (D2) that reverses R037/F028-1 only for them.
- Tenancy: runner-local; one runner serves one workspace already.
- Secrets in logs: reset logs carry daemon errors only, never env values.

## Rollout

Stories land on `epic/080-runner-job-environment` in runner and release
together in one runner version. Order: US1 → US2 (both edit the setup image
and compose paths), US3 → US4 → US5. Existing installs see no change until the
owner adds a file or passes `--job-docker` (SC-004).

## Gates and runtime

Runner gates (`AGENTS.md`): `ruff format --check`, `ruff check`,
`bash -n` + `shellcheck -S warning` on scripts, `pytest -v`. Observed suite
runtime: ~8 min on Linux CI, 26–30 min on a Mac. Tests assert argv and
rendered text; no test starts Docker. The Dockerfile change is exercised by
the release image build only.

## Quickstart (human, after release)

1. `autop runner setup --upgrade --job-docker` with `max_concurrent_jobs: 2`.
2. In a test repository, a gate `docker compose -p "$COMPOSE_PROJECT_NAME" up
   -d` of postgres on `5432:5432` plus a test that connects to
   `$AUTOP_DOCKER_HOST_ADDR:5432`.
3. File two issues at once; both jobs pass; `docker exec autop-runner-docker-slot-1-1
   docker ps -a` is empty after each.
