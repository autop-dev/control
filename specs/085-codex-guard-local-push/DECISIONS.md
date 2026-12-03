# Decisions: 085 Codex guard local push

## D1 — Exempt only the run's own scratch directory (2026-11-25)

**Decision:** the Codex/Gemini `git` guard skips its push-to-main and
force-push denials only when every resolved push URL is a local path inside a
per-run scratch directory, fixed when the run starts and exported as
`TMPDIR`/`TMP`/`TEMP`. This is the same boundary spec 075 D1 chose for the
authoring wrapper.

**Why:** the runner's own test fixtures push `origin main` into bare
repositories under pytest's temporary directory; under the guard, epic 079's
finalize failed twice and hit its retry cap (jobs `95a1c1c5`, `3542e8db`,
`b1489b08`). Pointing `TMPDIR` at the scratch directory puts those fixtures
inside it without the agent's cooperation.

**Rejected:** exempting every local path or `file://` remote (the first
proposal in chat on 2026-11-25): the runner's clones and worktrees are local
paths, so an agent could rewrite `main` in a repository other jobs publish
from, the reason spec 075 D1 rejected it too. Stripping the guard from
`PATH` in the runner's tests: fixes one repository, and any customer suite
with the same fixture shape keeps failing. Prompt guidance to ignore the
failures: leaves the gate red and relies on the agent's judgement.

**Divergence from the core:** the core's `_guard_script` denies unconditionally;
this narrows it for the run's own scratch directory only.
