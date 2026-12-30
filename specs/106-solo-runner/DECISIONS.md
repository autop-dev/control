# Decisions: 106-solo-runner

## R1 — The agent never touches the forge (owner, 2026-12-30)

Under the solo setting the runner puts the task and the findings into the
prompt; the agent commits, pushes the task branch as today, and leaves its
change description (`.autop/pr.md`) or reply (`.autop/reply.md`) in a file;
the runner registers them with the plane. The agent keeps pushing because
the publish guard and the runner's publication proof already assume it,
and a push to the local directory needs no credential.
**Rejected**: making the per-job `gh` shim answer from the plane. It is the
fake `gh` rejected on 2026-12-21, and it would keep about 43 prompt
passages describing a GitHub that is not there.

## R2 — One explicit switch on the runner, checked against the plane (owner, 2026-12-30)

`AUTOP_PROFILE=solo` on the runner, `profile: "solo"` in the plane's
register reply; a mismatch stops the runner before it claims.
**Rejected**: letting the plane select solo behaviour per job. A remote
plane could then tell a cloud runner to open local paths.

## R3 — A minimal setup command belongs to this feature (owner, 2026-12-30)

`python -m atc.solo.setup` registers a project, repositories and identity,
issues a runner enrolment token, creates a task and prints its state,
directly against the database on the plane's machine.
**Rejected**: waiting for the shell and the console; the feature would end
with tests only.

## R4 — One lease-bound forge route with named operations (2026-12-30)

`POST /api/runner/v1/jobs/{id}/forge` with an operation name, solo only.
Reads for every kind; `open_pull` and `comment` for mutating kinds, scoped
to the job's branch, task and change request, after the epoch check.
**Rejected**: (a) putting records in the job packet: they go stale during
a long job and writes would still need a route; (b) one REST route per
operation: six routes with the same lease, scope and error code; (c)
passing GitHub-shaped paths through: the plane would have to parse a path
language it does not own.

## R5 — Local file transport under the solo setting only (2026-12-30)

The runner's own git allows the `file` transport and no network transport
under solo. Git's local transport runs the destination's configuration and
hooks in a child that drops command-scope hardening; that is why the cloud
runner forbids it. It is accepted here because the destination is the one
directory the local plane names, owned by the same operator who runs the
runner, and every job verifies its clone's origin is that directory.
**Rejected**: serving the directory over a loopback `https` remote to keep
the cloud hardening. It adds a server, a certificate and a credential for
no isolation between two processes of one user.

## R6 — Runner forge functions dispatch by profile, through the broker (2026-12-30)

`forge/calls.py` keeps its 20 signatures and results; under solo a
decorator sends each call to a local counterpart that reads the git
directory or asks the plane. The plane is reached through the job's broker
(which already holds the lease) and only from the runner's own process. A
guard keeps "local or named unavailable" complete.
**Rejected**: threading a forge object through the executors: about 40
call sites and their tests change for no behaviour.

## R7 — The commit identity is required under solo (2026-12-30)

A solo plane never falls back to the Coder bot's identity; a project
without `git_identity` gets no job. The setup command always writes one.
**Rejected**: letting the runner use the machine's global git identity. The
runner replaces the global git configuration for its own safety, and an
identity the plane does not know cannot be shown or checked.

## R8 — No question channel and no holds yet (2026-12-30)

The solo implement contract drops ask-on-issue, human-task filing,
blocked-by and spec-deviation comments. Open questions and deviations go
into the change description; an agent that cannot proceed ends unpublished
and the job fails for a human. The "waiting for you" state is a console
feature. Read repositories, inline review comments and dependency holds
answer "none".

## R9 — The agent's `gh` and pushes are fenced (2026-12-30)

Under solo the per-job `gh` always refuses, so the operator's own `gh`
login is never used by an agent, and pushes are pinned to the job's git
directory and task branch. A read-only `gh` under the operator's login is
part of the later GitHub-as-user feature.

## R10 — Scope, priority and order (2026-12-30)

Thirteen stories, P1, in `autop-dev/atc` and `autop-dev/runner`, released
atc first. The real-runner test lives in atc beside `tests/test_seam.py`
and runs against the runner checkout the job pins; CI skips it.
