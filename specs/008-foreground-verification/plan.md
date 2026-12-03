# Implementation Plan: Foreground verification in runner jobs

**Feature**: `008-foreground-verification` | **Date**: 2026-10-03 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `specs/008-foreground-verification/spec.md`

## Summary

Close the existing verification hook's structured-background gap and add explicit foreground/completion guidance to the shared runtime instruction. Keep the wrapper, process/watchdog model and permissions intact. One runner PR implements US1; no shared foundation or cross-repo consumer changes are needed.

## Technical Context

**Language/Version**: Python 3.13.
**Primary Dependencies**: Standard-library JSON/shlex parsing; existing Claude PreToolUse hook settings; existing runtime output wrapper.
**Storage**: Existing local job evidence; no new storage or state.
**Testing**: pytest with existing fake subprocess/runtime fixtures; no live providers or network.
**Target Platform**: Existing runner direct-host/container platforms.
**Project Type**: Runner CLI/executor package.
**Performance Goals**: Reject unsupported explicit background requests before process launch; no extra per-output processing.
**Constraints**: Preserve current guard uncertainty behavior, credential boundaries, default tool denials, watchdog defaults and wrapper exit-status/progress semantics.
**Scale/Scope**: Two existing production files, one story, one PR, <=110 changed production-code lines.

## Constitution Check

Pass before and after design. No tenancy or plane-store path changes; no GitHub mutation, credential access, publication authority or protocol changes. Real progress remains observable through the wrapper, and gates run only after implementation and full self-review. Coder/reviewer policy and watchdog protections remain unchanged. The bounded correction to inherited core semantics is recorded in this control feature's DECISIONS.md; do not write decision files in the product repo.

## Project Structure

```text
runner/autop_runner/tools/verification_guard.py
runner/autop_runner/executor/runtime_prep.py
runner/tests/test_verification_commands.py
runner/tests/test_run_agent.py
runner/tests/test_phase_watchdog.py                 # existing preservation suite
control/specs/008-foreground-verification/
  spec.md plan.md tasks.md research.md data-model.md quickstart.md
  DECISIONS.md checklists/requirements.md checklists/autop-readiness.md
```

## Design and contracts

1. Extend the existing verification request evaluation to inspect the structured `tool_input.run_in_background` boolean in addition to `command`. For a recognized test invocation, true is denied even if command text is valid. Reuse existing tokenization/launcher recognition; do not add brittle pytest-only prefix checks. Keep absent/false foreground requests valid and malformed inputs fail-open as today. Preserve ordinary unrelated commands, including inert test-looking text.
2. Keep a static actionable rejection message. The hook output remains the existing PreToolUse deny shape and contains no agent-supplied command or environment values.
3. Extend `runtime_prep.TOOL_OUTPUT_INSTRUCTION`, used by tracked executions and review-only launches, with explicit foreground/no `run_in_background`, supported bounded shell-tool timeout guidance, wrapper external-output-on-completion explanation, and actual command result/exit-status completion. Forbid shell loops polling output files or searching summary words as a substitute for completion. Preserve no-pipeline/no-redirection guidance and real progress instructions.
4. Do not change `tool_output.progress_command`: pytest is already normalized to verbosity 1. Keep output capture, marker attribution and returned command status intact. Tests use the existing wrapper fakes to prove progress before exit and nonzero preservation.
5. Existing hook wiring already reaches read-only review runs (`publish=False, verification=True`). Add launch assertions for the foreground contract; do not widen tools or attach publication hooks to reviews.

**Contract changes and consumers**: Internal guard request handling now denies explicit-background verification; the consumer is the existing Claude Bash PreToolUse hook. Internal shared prompt text changes for tracked runtime consumers. No schema, REST endpoint, wire message, protocol range, config key, label or board-field changes. No contracts directory is needed for this purely internal correction.

## Size budget

| Story | Production file | Added + deleted code estimate | Evidence and assumptions |
|---|---|---:|---|
| US1 | `runner/autop_runner/tools/verification_guard.py` | 20–80 | Existing 145-line JSON hook and command recognition; carry one structured flag through bounded recognition with static denial text. No new parser, cancellation state or provider adapter. |
| US1 | `runner/autop_runner/executor/runtime_prep.py` | 8–30 | Change only existing shared instruction string; production prompt string content counts as code. Existing hook wiring remains sufficient. |

Total **28–110** changed production-code lines, upper bound 110 (<300), counted as added plus deleted nonblank code, not net growth. Exclude comments, docstrings, documentation and tests. Excluded test work: parameterized guard payload/launcher/secret/malformed cases in `test_verification_commands.py`, prompt launch assertions in `test_run_agent.py`, and existing wrapper/watchdog preservation coverage. No foundation code is omitted. If inspection uncovers a need for cancellation/cleanup/attribution redesign, stop and split a separate feature instead of exceeding this story.

## Verification and feasibility

Run runner's complete required gates once implementation, coverage and self-review fixes are ready: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `.venv/bin/pytest -v`, `bash -n` and `shellcheck -S warning` on tracked hooks/scripts, plus skills manifest/frontmatter checks (and read any changed SKILL.md). No deploy files or skills are planned to change; existing manifest tests still run. Use `autop-tool-output` in dispatched jobs and separate foreground commands with progress output.

Observed runtime for runner's full current gates is **unknown** in this investigation; no baseline gates are run during ticket authoring. The incident's 75 passing ATC tests and 300-second silent wait are evidence, not a runner-suite duration estimate. Budget implementation, full gates, review and publication within the configured job deadline; do not skip gates, extend deadlines, or hide work in detached processes to make it fit. Runtime feasibility must be checked against the current configured job route before implementing; split unrelated work if required.

## Delivery

One plain P0 issue in `autop-dev/runner`, board `autop-dev/1` Todo, pinned to this control spec commit. No epic, integration branch or blockers. Implement in the assigned runner checkout and publish one verified PR using the existing route; installing/restarting the active runner and any production action remain outside the story.
