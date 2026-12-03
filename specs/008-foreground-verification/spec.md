# Feature Specification: Foreground verification in runner jobs

**Feature identifier**: `008-foreground-verification`
**Created**: 2026-10-03
**Status**: Ready for implementation
**Input**: User description: "Stuck on https://app.autop.dev/jobs/b7446aa0-cea8-42e0-956f-4316c17b785e Could you check the reason? If this is bug in autop, create issue with P0 on board."

## Context

A runner review job detached its full verification suite and waited for summary text from an output file. The runner killed the silent wait after its existing phase-stall limit, produced no review verdict, and removed the temporary checkout while the detached suite was still running. This is a runner verification execution defect. Reviewers must run verification through the supported foreground path and decide completion from the command result.

The confirmed incident is job `b7446aa0-cea8-42e0-956f-4316c17b785e`, reviewing `autop-dev/atc#15` at head `9c10875b055583720487ddca4394136fa449a337`: started 2026-10-03 19:04:25 UTC and failed 19:13:14 UTC with `phase_stall`. Seventy-five touched tests passed; the complete suite was launched separately with a structured background flag. The output wrapper already normalizes pytest verbosity and records real progress internally. Its external bounded result appears upon command completion, so polling the external output file cannot substitute for waiting on that command. The complete suite's evidence continued after job termination and ends with missing-checkout errors; its underlying early failure cause is undetermined and is not the claim of this feature.

## User Scenarios & Testing

### User Story 1 - Complete verification within its runner job (Priority: P0)

As a project operator, I want runner verification to remain attached to the job so reviews receive command completion evidence instead of stalling on a detached command's output file.

**Why this priority**: The confirmed defect blocks an actual review and permits verification to outlive the temporary checkout. The operator explicitly requested P0 for an Autop defect.

**Independent Test**: Feed the verification guard the observed wrapped pytest command with the explicit background flag, assert a pre-execution denial, then exercise the same command in foreground and assert admission. Use fake runtime launches to inspect shared execution instructions and existing wrapper status/progress tests; no live provider CLI or network is required.

**Acceptance Scenarios**:

1. **Given** a recognized verification command using the required output wrapper and an explicit request to run in the background, **When** the runner's existing verification hook evaluates the shell-tool request, **Then** it denies the request before launch and explains that verification must run in the foreground through the output wrapper. (FR-001, FR-002)
2. **Given** the same supported wrapped verification command with the background flag absent or false, including the supported environment assignments and launchers, **When** the hook evaluates the request, **Then** it admits the foreground command and preserves the existing command-text guards against pipelines, redirection, shell chains and shell background operators. (FR-001, FR-004)
3. **Given** an unrelated command, inert text mentioning tests, or malformed hook input, **When** the hook evaluates that input, **Then** its existing unrelated-command and uncertainty behavior remains unchanged and this fix does not impose a blanket denial on unrelated background commands. (FR-004)
4. **Given** a tracked runner execution or read-only review receiving shared verification instructions, **When** its runtime prompt is assembled, **Then** the instructions require foreground verification without the explicit background flag, supported bounded shell-tool timeouts, and completion from the actual command result; they prohibit replacing command completion with summary-text or output-file polling and explain that the wrapper's external result is emitted on completion. (FR-003)
5. **Given** foreground verification that emits real progress and later exits nonzero, **When** the wrapper captures it, **Then** it records progress before completion, retains the real failure exit status, and does not accept the presence or absence of words such as passed, failed or error as completion authority. (FR-005)
6. **Given** a denied verification request containing a secret-like environment value, **When** the hook returns its explanation, **Then** the explanation provides actionable foreground guidance without including the supplied command or secret-like value. (FR-002, FR-006)
7. **Given** a genuinely silent stalled foreground command or an attempt to use deferred-completion tools, **When** the runner applies its existing watchdog and tool policy, **Then** the configured phase-stall and job deadlines and current deferred-completion tool denials remain unchanged; this fix introduces no fake progress or permissive workaround. (FR-005, FR-006)

### Edge Cases

- The explicit shell-tool background flag is independent of an ampersand in command text; a valid wrapped command alone is insufficient proof of foreground execution.
- Environment assignments and supported launchers must use the existing recognition semantics rather than a new narrow string match for pytest.
- Malformed payloads retain the guard's current fail-open usability policy; this feature does not create a general shell sandbox.
- A bounded command can genuinely fail or stall. The fix cannot classify the incident's full-suite failures as code regressions or make failed verification pass.

## Requirements

### Functional Requirements

- **FR-001**: The existing guarded verification path MUST reject recognized verification commands explicitly requested as background shell-tool work, even when their command text satisfies all current wrapper rules; foreground equivalents MUST remain available.
- **FR-002**: A background-verification rejection MUST happen before launch and include actionable foreground-wrapper guidance without echoing the supplied command.
- **FR-003**: Shared runner execution instructions MUST require foreground, bounded verification, explain the wrapper's external completion behavior, and require actual command completion/exit status instead of polling output files for summary text.
- **FR-004**: Existing test-command recognition, command-text restrictions, unrelated-command behavior and malformed-input behavior MUST be preserved; unrelated background requests MUST NOT gain a new blanket restriction.
- **FR-005**: Real progress tracking, wrapper command exit-status preservation, configured watchdog and job deadlines MUST remain unchanged; neither synthetic progress nor increased timeouts may be used to bypass the failure.
- **FR-006**: Deferred-completion tool denials and credential/log boundaries MUST remain unchanged, and rejection messages MUST NOT expose supplied secret-like values.

### Key Entities

- **Verification request**: A shell-tool input containing a recognized verification command and an optional explicit background flag, evaluated before execution.
- **Command completion evidence**: The command's completed tool result and exit status, distinct from progress markers and matched words in output.

## Success Criteria

### Measurable Outcomes

- **SC-001**: Every explicit-background verification regression case is denied before launch; every supported foreground equivalent remains admitted.
- **SC-002**: The confirmed wrapped-pytest/background incident request cannot start a detached verification process through the existing guarded path.
- **SC-003**: All shared-instruction, real-progress, exit-status, malformed-input, unrelated-command and secret-canary regressions pass with unchanged timeout and deferred-tool policies.

## Assumptions and boundaries

- One P0 runner story, one PR, no external blockers. The defect belongs to `autop-dev/runner` because the hook and shared runtime instructions govern local verification execution.
- No plane, console, public API, runner wire protocol, SQL schema, board field, label or configuration change is required.
- This is a bounded correction to the inherited execution guard/prompt semantics, recorded in DECISIONS.md; it does not redesign process cancellation, scratch-checkout cleanup, watchdog attribution or provider tool permissions.
- Explicit detachment prevention is enforced by the existing Claude verification hook. Other configured providers receive the common instruction contract; adding a new provider-specific hook is out of scope.
- Automatic detachment performed internally by a provider despite a foreground request is not newly guaranteed by this story. Instructions must use the provider's supported foreground timeout behavior without raising the runner's deadlines.
- Do not rerun or manipulate the failed production job, alter live scheduling, restart the active runner, edit its installed package, or attribute all observed suite failures to checkout cleanup.
- Implementation must fit the per-file added-plus-deleted production-code budget in plan/tasks. All tests and required gates remain mandatory.

## Clarification review — 2026-10-03

No critical ambiguities require a user question. The request supplies P0 and authorizes filing a confirmed bug; the inspected guard and prompt determine repository scope. The explicit-background path is the proven defect and the narrow acceptance boundary. Other lifecycle redesigns are excluded rather than guessed.
