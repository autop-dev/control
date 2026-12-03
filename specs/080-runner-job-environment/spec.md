# Feature: Customisable runner environment and isolated job Docker

**Feature branch:** `080-runner-job-environment` · **Created:** 2026-11-19 · **Status:** ready to file
**Repositories:** `autop-dev/runner`

## Problem

Customer environments differ, and the runner offers no supported way to adapt
to them. `autop runner setup` renders `~/autop/runner-host/compose.yml` from a
template and rewrites it on every run, including the console-triggered
`--upgrade` the host helper performs (`setup/wizard.py` `_write`,
`setup/helper.py` upgrade argv). `docker compose` is always invoked with that
single `-f` (`setup/container.py` `compose_argv`), so an override file is never
read, and a custom `--image` is dropped by the next unattended upgrade. An
owner who needs an extra system package, a mount, or a service has to
hand-edit a file that Autop will overwrite (`docs/multiple-runners.md`).

Many projects finish an implementation by running an integration suite that
starts several containers with `docker compose` and talks to them on fixed
ports. A job cannot do that today: the runner container has no Docker socket,
no Docker-in-Docker and no sysbox (runner R037, control spec 028 F028-1), and
such gates are declared `where = "ci"` (spec 059). Even with Docker, jobs on
one runner (`max_concurrent_jobs` claim slots, `worker.py`) share one network
namespace, `/tmp` and any daemon, so two jobs' suites collide on the same
ports and compose project names — the class control C58 met with Playwright
port 4173 and fixed in one repository.

This feature gives the runner owner two preserved customisation points (an
override file and a derived image), a per-slot environment contract that keeps
concurrent jobs' ports and compose names apart, and an opt-in per-slot Docker
daemon so a job can run multi-container integration suites without seeing
another job's containers.

## Glossary

- **Runner host directory**: `<home>/runner-host/` (default
  `~/autop/runner-host/`), where setup writes `compose.yml`.
- **Override file**: `compose.override.yml` in the runner host directory,
  written only by the owner.
- **Derived Dockerfile**: `Dockerfile` in the runner host directory, written
  only by the owner, building on the published runner image.
- **Slot**: one of the worker's ordinary claim loops, numbered `1..N` where
  `N = max_concurrent_jobs`; the interactive lane is slot `0`.
- **Slot daemon**: the Docker-in-Docker service `docker-slot-<n>` that setup
  adds to the runner's compose project for slot `n` when job Docker is on.

<a id="user-story-1"></a>
## User Story 1 — The owner's compose override is loaded and preserved (P1)

As a runner owner, I put my changes in `compose.override.yml` next to the
generated compose file, and every Autop command that starts, stops or upgrades
the runner uses it, while setup and upgrades never touch it.

**Acceptance scenarios**

1. **S1.1** Given a container install with `runner-host/compose.override.yml`
   present, When setup, the host helper or `autop runner` runs any
   `docker compose` command for the runner, Then the argv names
   `-f compose.yml -f compose.override.yml` in that order. [FR-001]
2. **S1.2** Given no override file, Then the argv is unchanged from today
   (one `-f`). [FR-001]
3. **S1.3** Given an override file, When `autop runner setup` or
   `setup --upgrade` rewrites `compose.yml`, Then the override file's bytes
   and mode are unchanged afterwards. [FR-002]
4. **S1.4** Given an override file that makes the merged project invalid
   (`docker compose config -q` fails), When setup runs, Then it stops before
   pulling, writing or restarting anything and prints compose's error and the
   override's path; the running container is untouched. [FR-003]
5. **S1.5** Given an override file, When setup finishes, Then it prints one
   line naming the override as applied. [FR-003]

<a id="user-story-2"></a>
## User Story 2 — The owner's derived image is rebuilt on every install and upgrade (P2)

As a runner owner, I write a `Dockerfile` in the runner host directory that
starts `FROM` the published runner image and adds what my projects need, and
setup and every upgrade build it on the new base image and pin the result.

**Acceptance scenarios**

1. **S2.1** Given `runner-host/Dockerfile` declaring `ARG AUTOP_BASE_IMAGE`
   and `FROM ${AUTOP_BASE_IMAGE}`, When setup runs without `--build`, Then it
   resolves the published image to its digest as today, builds the derived
   Dockerfile with `--build-arg AUTOP_BASE_IMAGE=<digest ref>` and the runner
   host directory as context, and pins the built image ID in `compose.yml`.
   [FR-004]
2. **S2.2** Given the same, When the host helper runs the unattended
   `setup --upgrade --to-version X`, Then the derived image is rebuilt on
   version X's digest and pinned; nothing the owner wrote is changed. [FR-004, FR-005]
3. **S2.3** Given a derived Dockerfile without `ARG AUTOP_BASE_IMAGE`, When
   setup runs, Then it stops before building with a message naming the
   required `ARG` and `FROM` lines. [FR-006]
4. **S2.4** Given the derived build fails, When setup or an upgrade runs, Then
   nothing is written and the running container keeps its previous image; the
   upgrade reports `failed` with the build's last meaningful line. [FR-006]
5. **S2.5** Given `--build` and a derived Dockerfile, Then the derived build
   uses the locally built image ID as its base. [FR-004]

<a id="user-story-3"></a>
## User Story 3 — Every job gets a per-slot environment contract (P1)

As a repository maintainer, my test setup reads a slot number, a reserved port
block and a compose project name from the job environment, so two jobs running
at once on one runner never bind the same port or share compose resources.

**Acceptance scenarios**

1. **S3.1** Given a runner with `max_concurrent_jobs = 3`, When jobs run on
   ordinary slots, Then each job's environment has `AUTOP_JOB_SLOT` = its slot
   (1–3), `AUTOP_PORT_BASE` = `base + slot × per_slot`, `AUTOP_PORT_COUNT` =
   `per_slot`, and `COMPOSE_PROJECT_NAME` = `autop-slot<slot>`, with defaults
   `base = 20000`, `per_slot = 100`. [FR-007, FR-008]
2. **S3.2** Given two jobs running at the same time, Then their slots differ
   and their port ranges `[AUTOP_PORT_BASE, AUTOP_PORT_BASE + AUTOP_PORT_COUNT)`
   do not overlap. [FR-007]
3. **S3.3** Given a job on the interactive lane, Then it gets slot 0 and the
   block starting at `base`. [FR-007]
4. **S3.4** Given `runner.json` `"job_ports": {"base": 30000, "per_slot": 50}`,
   Then the variables follow those values; a block whose end would exceed 65535,
   a `base` below 1024 or a `per_slot` below 10 is refused when the config
   loads, naming the field. [FR-008]
5. **S3.5** Given a job's base environment already sets any of the four
   variables, Then the runner's values replace them. [FR-007]
6. **S3.6** Given declared gates in the prompt, Then the prompt tells the agent
   to start services on ports inside its block and to keep
   `COMPOSE_PROJECT_NAME` as set. [FR-009]

<a id="user-story-4"></a>
## User Story 4 — Setup adds opt-in per-slot Docker daemons (P2)

As a runner owner who accepts the risk, I turn on job Docker in setup and the
runner's compose project gains one isolated Docker daemon per slot, reachable
only by the runner over TLS.

**Acceptance scenarios**

1. **S4.1** Given `autop runner setup --job-docker` and an explicit
   confirmation of the printed privileged-container warning (or `--yes`), Then
   `runner.json` records `"job_docker": true` and `compose.yml` gains services
   `docker-slot-1..N` (N = `max_concurrent_jobs`) running the digest-pinned
   Docker-in-Docker image `privileged`, each with its own data volume, on an
   internal network shared only with the `runner` service. [FR-010, FR-011]
2. **S4.2** Given job Docker on, Then the daemons listen only on TLS port
   2376 on that internal network, publish no host port, and the `runner`
   service mounts each slot's client certificates read-only; the `runner`
   service keeps `cap_drop: [ALL]`, `no-new-privileges` and no Docker socket.
   [FR-011]
3. **S4.3** Given an install with `"job_docker": true`, When `setup --upgrade`
   runs (including the unattended helper upgrade), Then the daemons are
   rendered again without asking; `--no-job-docker` removes them and records
   `false`. [FR-012]
4. **S4.4** Given no flag on a fresh install, Then no daemon service, network
   or certificate mount is rendered and `job_docker` is `false`. [FR-010]
5. **S4.5** Given the confirmation is declined, Then nothing is written. [FR-010]

<a id="user-story-5"></a>
## User Story 5 — A job uses its slot daemon and leaves it clean (P2)

As a repository maintainer, my job's `docker compose up` runs on the job's own
daemon, my tests reach the services by a host name the runner provides, and the
next job on that slot starts with no leftover containers, networks or volumes.

**Acceptance scenarios**

1. **S5.1** Given job Docker on, When a job runs on ordinary slot n, Then its
   environment has `DOCKER_HOST=tcp://docker-slot-<n>:2376`,
   `DOCKER_TLS_VERIFY=1`, `DOCKER_CERT_PATH` = slot n's client cert directory,
   `AUTOP_DOCKER_HOST_ADDR=docker-slot-<n>` and
   `TESTCONTAINERS_HOST_OVERRIDE=docker-slot-<n>`, and the runner image
   provides the `docker` CLI with the compose plugin. [FR-013, FR-014]
2. **S5.2** Given job Docker off, or a job on the interactive lane, or a slot
   number above the rendered daemon count, Then none of those variables is
   set. [FR-013]
3. **S5.3** Given a job ends in any outcome (success, failure, cancel,
   timeout), When the slot's next claim would start, Then the runner has
   removed every container (forced), every non-default network and every
   volume on slot n's daemon and kept its images and build cache. [FR-015]
4. **S5.4** Given the reset or a reachability check fails, Then that slot
   claims no job, logs the daemon error once per attempt, and retries with
   backoff; other slots keep claiming. [FR-016]
5. **S5.5** Given the runner starts with job Docker on, Then it resets every
   slot daemon before any slot claims. [FR-015]

## Requirements

- **FR-001** Every runner `docker compose` invocation built by
  `container.compose_argv` adds `-f <runner-host>/compose.override.yml` after
  the generated file when that file exists.
- **FR-002** Setup and upgrade never create, modify, move or delete the override
  file or the derived Dockerfile.
- **FR-003** Before any pull, build, write or restart, setup validates the
  merged project with `docker compose … config -q` and stops on failure with
  the override's path and compose's message; on success it reports the
  override as applied.
- **FR-004** When `runner-host/Dockerfile` exists, setup builds it with the
  runner host directory as context and `--build-arg AUTOP_BASE_IMAGE=<pinned
  base>`, where the base is the resolved published digest or the `--build`
  image ID, and pins the derived image ID in `compose.yml`.
- **FR-005** The unattended helper upgrade takes the same derived path with
  no new helper argument.
- **FR-006** A derived Dockerfile without an `ARG AUTOP_BASE_IMAGE` line is
  refused before building; a failed derived build writes nothing.
- **FR-007** Every job's environment carries `AUTOP_JOB_SLOT`,
  `AUTOP_PORT_BASE`, `AUTOP_PORT_COUNT` and `COMPOSE_PROJECT_NAME` for its
  slot, set last so they override inherited values; the interactive lane is
  slot 0.
- **FR-008** `runner.json` accepts an optional `job_ports` object with integer
  `base` (≥ 1024) and `per_slot` (≥ 10); every slot's block, including slot
  `max_concurrent_jobs`, must end at or below 65535; defaults 20000 and 100.
- **FR-009** The agent prompt's gates section names the four variables and
  instructs services to bind within the block and keep the compose project.
- **FR-010** Setup's `--job-docker` / `--no-job-docker` set `job_docker` in
  `runner.json` after a confirmation that states the slot daemons run as
  privileged containers on the host; default off.
- **FR-011** With `job_docker` true the compose file renders one
  `docker-slot-<n>` service per slot from a digest-pinned Docker-in-Docker
  image with TLS, a named data volume each, an internal network joined by the
  runner, no published ports, and read-only client-certificate mounts into the
  runner; the runner service's confinement is unchanged.
- **FR-012** Upgrades keep the recorded `job_docker` choice without prompting.
- **FR-013** With `job_docker` true, ordinary-slot jobs whose slot has a
  daemon get the Docker client variables and `AUTOP_DOCKER_HOST_ADDR` /
  `TESTCONTAINERS_HOST_OVERRIDE`; no other job gets them.
- **FR-014** The published runner image includes the `docker` CLI and the
  compose plugin, pinned by version.
- **FR-015** After every job on a slot with a daemon, and for every slot at
  runner start, the runner force-removes all containers, prunes non-default
  networks and all volumes on that daemon, and keeps images and build cache.
- **FR-016** A slot whose daemon reset or reachability check fails does not
  claim until a later reset succeeds; retries back off; other slots continue.

## Success criteria

- **SC-001** An owner adds a system package by writing a two-line-plus
  Dockerfile, and it survives a console-triggered upgrade with no further step.
- **SC-002** Two jobs on one runner each run `docker compose up` of the same
  multi-service project publishing the same ports, both succeed, and neither
  sees the other's containers.
- **SC-003** After any job, `docker ps -a`, `docker network ls` (non-default)
  and `docker volume ls` on its slot daemon are empty.
- **SC-004** With job Docker off and no owner files, the generated compose
  file and compose argv are byte-identical to today's apart from the version
  pin.

## Out of scope

- Direct-host installs (`AUTOP_EXECUTION=direct-host`): unchanged.
- Hand-written multi-runner installs (`docs/multiple-runners.md`): they may
  copy the rendered services; setup does not manage them.
- Image-cache size limits on slot daemons; owners prune the daemon volumes.
- Changing declared-gates syntax (spec 059) or moving `where = "ci"` gates
  local automatically; repositories opt in themselves.
- Keeping a custom `--image` across unattended upgrades; the derived
  Dockerfile is the supported path.
- Any plane, wire-protocol or console change: slots and daemons are
  runner-local.

## Visual verification

None: the runner has no UI. A person may follow `quickstart` in plan.md to
watch two concurrent jobs' compose suites on one machine after release.
