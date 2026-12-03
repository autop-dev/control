# Decisions: 079 read-only sibling repositories

## D1 — Operator-declared, read-only, single-repo tokens for sibling repositories (2026-11-19)

**Decision:** a project config key `read_repos` declares, per repository, up
to five repositories of the same project that its agent jobs may read. The
plane freezes the resolved list into the job packet; the token endpoint mints
a read-only Coder token for one listed repository at a time; the runner's
path-aware credential helper and gh wrapper choose the token by repository;
read repositories get fresh detached worktrees. Push scope is unchanged.

**Why:** example-co/envoy#354 (PR #369, 2026-11-18) could not refresh proto
copies from example-co/api: every sibling read answered "Repository not found",
the stale sibling clone was mid-merge, and the PR ended `needs-human` for a
copy a script does in seconds. The incident is the class R031 left to the
operator; an operator declaration keeps the boundary explicit and auditable.

**Supersedes:** the token-widening rejection in runner R031 and the
"widening the Coder token" rejection in control C24, for declared read
repositories only. The platform baseline D-A (token scoped to the job's
repository) now reads: job repository read/write plus operator-declared
read-only repositories. C24's unreadable-sibling-blocker rule is unchanged
for undeclared repositories.

**Rejected:** widening the job token to `repository_ids=[job, siblings]`
(gives write on siblings and changes every job); an org-wide read token
(breaks the per-repo boundary); a local-clone fallback without fetch (stale
inputs, the incident's second cause); letting the runner request any project
repository (the runner could widen its own scope; the frozen packet is the
authority).

## D2 — Claim-gate packets that carry `read_repos` at protocol 32 (2026-11-19)

**Decision:** a packet with a non-empty `read_repos` has `min_protocol >= 32`.

**Why:** a runner below 32 would start the agent without its declared inputs
and reproduce the incident. Waiting for an upgraded runner is the operator's
choice (2026-11-19), over the brief's "older runners ignore the field".

**Rejected:** ungated packets (old runners fail the same way as today).

## D3 — Console lists the key; editing stays in the JSON editor (2026-11-19)

**Decision:** the console adds `read_repos` (and the missing `limits`) to its
config key help; no structured editor.

**Why:** the console has no per-repository config forms; every repo-keyed
key is edited in the JSON textarea, and the plane's 422 message is shown.
Operator choice, 2026-11-19.

**Rejected:** a dedicated `read_repos` form (80–150 lines for one key).

## D4 — Orphan read worktrees are swept by lock, not only by `reap_worktrees` (2026-11-19)

**Decision:** each job's read worktrees live under `.autop-read/<job_id>/`
next to the base clone, owned by a held `flock`; the next read checkout on
that clone and the `reap_worktrees` job remove directories whose lock is
free.

**Why:** `reap_worktrees` runs only when the plane schedules it for a
repository and today reaps only `<repo>--<slug>` siblings; a crashed job's
read worktree must not block the next job's checkout. A kernel-released lock
tells a dead job from a live one without a runner-wide registry.

**Rejected:** startup-only sweeps (a job crash without a runner restart
leaks); age-based removal (can remove a long-running live job's checkout).
