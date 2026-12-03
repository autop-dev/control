# Decisions: 094 runner agent isolation

## 2026-12-02 — Direct-host mode states its boundary (operator)

Direct-host runners keep one account; the token-socket check applies and
`autop runner status` and the docs say so. Rejected: refusing agent jobs in
direct-host mode (breaks existing installs) and a second local account through
sudo (system configuration Autop should not own).

## 2026-12-02 — Upgrade migrates automatically (operator)

`autop runner setup --upgrade` moves the credential and adjusts ownership; no
re-login. Rejected: requiring a fresh setup.

## 2026-12-02 — Privilege drop inside the runner, not a root helper (authoring)

The container starts as uid 0 with only `SETUID` and `SETGID`; the runner
drops to its own account at once, keeps those two capabilities and starts
agents under the agent account. `no-new-privileges` stays: it limits gains
through `execve`, not a capability holder's `setuid`. Rejected: a long-lived
root spawn helper (a second privileged process and a request protocol to
defend), a setuid wrapper (blocked by `no-new-privileges`), and bubblewrap or
user namespaces (unavailable under Docker's default seccomp profile without
more capabilities).

## 2026-12-02 — The credential reaches the container through the environment (authoring)

Docker sets `AUTOP_URL` and `AUTOP_RUNNER_TOKEN` from a 0600 host file that no
mount exposes; the runner already prefers them over the file. Rejected:
keeping the file in the mounted state directory (bind mounts on Docker Desktop
do not enforce per-account permissions) and moving all runner state to a
named volume (host commands read it; a larger change for no secret).

## 2026-12-02 — Session-bound token sockets (authoring)

A socket serves the job's agent session and the runner's own session, read
from peer credentials. Rejected: a per-job secret in the agent environment
(readable by any process of the same account in direct-host mode), process
ancestry (races with reparenting, platform-specific), and per-job accounts as
the only separation (impossible in direct-host mode).

## 2026-12-02 — One agent account per runner, shared group (authoring)

Concurrent jobs share uid 1001; clones and worktrees are shared through the
invoking user's group with `core.sharedRepository=group` and umask 002.
Rejected: an account per slot (more ownership churn for a default of one
slot; the token check already separates tokens) and changing the clones'
owner (host tools would lose access).
