# Decisions: Foreground verification

## D1 — 2026-10-03: Enforce the structured foreground boundary

Deny recognized verification commands when the existing Claude Bash hook receives explicit `run_in_background=true`, and require foreground completion in the shared runner instructions. This corrects the inherited guard's command-text-only blind spot, demonstrated by job `b7446aa0-cea8-42e0-956f-4316c17b785e`. Keep unrelated-command behavior, current deferred-tool denials and real-progress watchdog protections.

Rejected: allowing TaskOutput/TaskStop/Monitor to recover detached work, banning all unrelated background shell activity, or treating quiet pytest as the cause. The wrapper already normalizes verbosity and supported foreground verification provides the existing completion channel.

## D2 — 2026-10-03: Bound the P0 to prevention of the proven detach path

One runner story with a 110-line production-code upper bound, one PR, no plane/protocol/configuration change. Prompt guidance prohibits summary-text/output-file polling as a substitute for completion. Process cancellation, scratch cleanup and watchdog attribution redesign are outside this ticket; do not alter the live runner or retry the incident during authoring.

Rejected: broad lifecycle repair or timeout increases. They are unnecessary to prevent the verified explicit-background request and cannot be credibly hidden in this bounded urgent story. The full suite's underlying failure remains unknown; later missing-checkout errors establish detached lifetime, not that every failure was caused by cleanup.

## D3 — 2026-10-03: File under the operator's existing authorization

The operator explicitly requested P0 board filing for a confirmed Autop bug. The workspace rule says interrupt only for its listed hazards; this bounded ticket/spec preparation triggers none of them. Proceed without a redundant confirmation. No live scheduling configuration is changed; P0 follows the project's existing issue lifecycle.

Rejected: pausing the authorized investigation-to-ticket task for a second approval of ordinary issue creation.
