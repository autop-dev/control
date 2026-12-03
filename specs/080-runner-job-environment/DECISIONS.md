# Decisions: 080 customisable runner environment and isolated job Docker

All operator-chosen in the authoring session on 2026-11-19.

## D1 — Owner customisation is an override file plus a derived Dockerfile (2026-11-19)

**Decision:** setup and every compose call load an owner-written
`runner-host/compose.override.yml`; an owner-written `runner-host/Dockerfile`
(`FROM ${AUTOP_BASE_IMAGE}`) is rebuilt on each install and upgrade and its
image ID pinned. Autop never writes either file.

**Why:** setup rewrites `compose.yml` on every `--upgrade`, and the helper's
unattended upgrade drops `--image`; owners had no change that survives.

**Rejected:** declarative extra packages/env/mounts in `runner.json` (a
growing schema that still cannot express arbitrary services); an override file
only (cannot add packages to the image the agent runs in); preserving hand
edits of `compose.yml` (merge conflicts on every template change).

## D2 — Job Docker is opt-in privileged Docker-in-Docker per slot (2026-11-19)

**Decision:** `--job-docker` adds one privileged `docker:dind` service per
slot after an explicit warning; off by default. The runner service stays
unprivileged with no socket.

**Why:** integration suites with several containers are a common final gate,
and `where = "ci"` defers their failures to CI.

**Supersedes:** for opted-in slot daemons only, runner R037's "no container
runtime" and spec 028 F028-1's rejection; the socket mount stays rejected.
Spec 059 P5 is answered by this feature.

**Rejected:** requiring the sysbox runtime (Linux-only; excludes Docker
Desktop and Colima, where most owners run); mounting the host socket
(root-equivalent and no isolation between jobs).

## D3 — Slot-pinned daemons, not per-job daemons started by the helper (2026-11-19)

**Decision:** daemons are static compose services, one per slot, reset between
jobs.

**Rejected:** the host helper starting a fresh daemon per job (a new
runner-to-helper request channel, slower job start, more failure modes for the
same isolation between concurrent jobs).

## D4 — A runner-assigned per-slot environment contract (2026-11-19)

**Decision:** every job gets `AUTOP_JOB_SLOT`, `AUTOP_PORT_BASE`,
`AUTOP_PORT_COUNT` and `COMPOSE_PROJECT_NAME`.

**Supersedes:** control C58's rejection of "a runner-assigned port variable".
The collision class is now general (any repository's integration suite), not
one repository's Playwright port; web's path-derived port stays valid.

**Rejected:** relying on daemon isolation alone (host-side processes such as
dev servers still collide); repository-side derivation only (every repository
reinvents it).

## D5 — Reset keeps the image cache (2026-11-19)

**Decision:** after each job, containers, networks and volumes go; images and
build cache stay.

**Rejected:** recreating the daemon's data volume per job (every job pulls and
builds from scratch). Cache size limits are out of scope.

## D6 — Services are reached through `AUTOP_DOCKER_HOST_ADDR` (2026-11-19)

**Decision:** published ports live on the slot daemon's host name; the runner
exports it as `AUTOP_DOCKER_HOST_ADDR` and `TESTCONTAINERS_HOST_OVERRIDE`, and
repositories default to `localhost` elsewhere.

**Rejected:** sharing the daemon's network namespace with the runner (all
slots would share one namespace again, defeating per-slot isolation).
