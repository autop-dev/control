# Feature: A Codex revise that stops on purpose says why

**Feature branch:** `073-codex-stop-reason` · **Created:** 2026-11-12 · **Status:** implemented interactively (operator request)
**Repositories:** `autop-dev/runner`

## Problem

autop-dev/atc#340's revise (job `8d7ef94d`, Codex `gpt-6-astra`) ran two
sessions of 60–90 s each. Both read the PR and code, found `.venv/bin/ruff`
and `.venv/bin/pytest` missing in a fresh worktree (the PR was opened by
hand, so no implement run had built a venv to reuse), and stopped as the
declared-gates contract says for a missing tool. The runner reported
`agent_start_failed` and the plane handed the PR to a human with that
reason; the agent's own message ("Blocked by the declared local ruff format
gate…") never reached the PR.

Two defects:

1. `external.py` never set `RunOutcome.last_event_type`, so every
   Codex/Gemini session read as an unknown stream; a Codex session is one
   turn however much it does. `is_agent_start_failed` (core a7d0b2e: an
   unknown stream after zero or one turn) therefore matched any Codex
   completion miss.
2. The declared-gates block treats an unbuilt project-local environment as
   a missing tool, so the agent stops instead of running the repository's
   documented setup.

## Acceptance

1. A Codex run's outcome carries the last stream event's label
   (`turn.completed` for a finished turn); a one-turn completion miss that
   ended on a named event is not a start failure and takes the ordinary
   charged path with its own reason.
2. The declared-gates block tells the agent that a gate run through
   `.venv/` or `node_modules/` that the checkout has not set up is created
   with the repository's documented setup command before the gate runs; a
   genuinely missing tool still stops.
3. A truly empty/unknown stream after zero or one turn is still a start
   failure (core semantics unchanged for it).
