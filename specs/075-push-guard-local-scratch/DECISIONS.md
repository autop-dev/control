# Decisions: 075 push guard local scratch

## D1 — Exempt only the job's broker-owned scratch directory (2026-11-13)

**Decision:** pushes skip the FR-038 allowances only when every resolved
push URL is a local path whose realpath is inside a per-job scratch
directory named by the token broker, which the executor also exports as
`TMPDIR`/`TMP`/`TEMP`.

**Why:** control's helper tests push into `tempfile` bare repositories; under
the authoring shim they fail and session `a0717fae` stopped before
publishing. The scratch root comes from the broker (runner process), so the
agent cannot widen it by setting variables, and it excludes the runner's
clones and worktrees.

**Rejected:** exempting every local path or `file://` remote (operator's first
proposal) — the runner's clones and worktrees are local, so it would let an
authoring agent write refs into repositories other jobs publish from,
weakening FR-038. Prompt-only guidance that these failures are expected —
leaves the control suite red in every authoring job and relies on the agent
judging which failures to ignore. Operator chose the narrow exemption in
chat, 2026-11-13.
