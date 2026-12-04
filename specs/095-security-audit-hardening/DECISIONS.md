# Decisions: 095 security audit hardening

## D1 — Admin identity is a code constant user id (2026-12-04)

The platform administrator is GitHub user id 14872445, a constant in
`atc/api/deps.py`. Rejected: an `ATC_PLATFORM_ADMIN_IDS` repository variable,
which would need an operator step before the release (a deploy-time human
task) and adds configuration for a single fixed identity. The id is immutable
and public, so a constant carries no secret.

## D2 — Generated lock file outside the line budget (2026-12-04)

`requirements.lock` is tool output (versions plus hashes); its length tracks
the transitive dependency count, not reviewed logic. It is excluded from
US3's code-line count; the hand-edited Dockerfile, CI and test lines count.
Rejected: splitting the lock across stories, which cannot produce a valid
partial lock.

## D3 — Refuse program-executing local git config, allow standard LFS (2026-12-04)

Runner-account git refuses repository-local and worktree keys that name a
program (FR-012) instead of overriding them one by one: wildcard keys
(`filter.*`, `diff.*.textconv`) cannot be overridden by command-scope config.
The standard Git LFS filter values are allowed because ordinary repositories
carry them. Rejected: ignoring all repository config (breaks remotes and
branches); an allowlist of safe keys (too easy to miss a legitimate key and
fail ordinary jobs).

## D4 — Shared-account container start needs explicit opt-in (2026-12-04)

Container execution that cannot separate accounts exits unless
`AUTOP_ALLOW_SHARED_ACCOUNT=1`. Rejected: keep logging only (the documented
compose file then silently runs agents with access to the runner credential);
refuse with no opt-in (blocks hosts whose container engine cannot grant
`SETUID`/`SETGID` without a migration path).

## D5 — Public wording (2026-12-04, operator)

The repositories are public; the spec states required properties and tests,
not exploitation detail. The review notes stay with the operator.
