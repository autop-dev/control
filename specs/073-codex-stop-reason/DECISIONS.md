# Decisions: A Codex revise that stops on purpose says why

## 2026-11-12 — Record the last stream event for external runtimes; keep the core's classifier

The classifier is the core's (a7d0b2e / 2e83b2d): only an unknown stream
after zero or one turn is a start failure, because a named event may be real
work. The defect was the input: the Codex/Gemini adapter never set
`last_event_type`. Setting it from the same `stream_event_type` label the
Claude path uses makes a Codex session that ended on `turn.completed` an
ordinary completion miss. Rejected: special-casing Codex turn counts in the
classifier (diverges from the core's rule for every runtime); counting Codex
tool calls as turns (changes telemetry and turn caps).

## 2026-11-12 — An unbuilt project environment is setup, not a missing tool

The spec 059 contract says a local gate that cannot run stops for a human.
A declared `.venv/bin/…` command in a fresh worktree is the repository's own
environment, built by its documented setup command (atc and runner
`AGENTS.md`); implement runs did it, and revises usually reuse their
worktree, which is why this surfaced only on a hand-opened PR. The block now
says so before the stop rule; a genuinely missing tool (shellcheck, Docker)
still stops. Rejected: the runner building every repository's venv before a
job (repository-specific; the setup command lives in each repo's
instructions); rewriting atc's declaration to `python -m ruff` (the venv is
still needed for the dependencies pytest imports).
