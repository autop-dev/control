# Research: Foreground verification

## Decision: Reject explicit background verification at the existing request boundary

`verification_guard.main()` reads `tool_input.command` but ignores `tool_input.run_in_background`. Its existing parser already denies shell background syntax and identifies pytest, unittest and supported package/test launchers. Reusing this boundary is the smallest enforceable correction to the observed structured-flag bypass.

Rejected: banning every background Bash command, widening TaskOutput/TaskStop/Monitor permissions, or inventing a general shell sandbox. These change unrelated behavior and exceed the proven verification defect.

## Decision: Describe the actual wrapper lifecycle

`tool_output.progress_command` already appends pytest verbosity 1; the wrapper records progress while running but returns bounded external output at completion. The incident's foreground until-loop polled a detached task output for summary words, a different command from the wrapper tracked by the watchdog. Instructions must use foreground command completion and real exit status.

Rejected: attributing the failure to `pytest -q`, matching words such as passed/failed/error to infer exit, emitting fake keepalives or increasing watchdog deadlines. The evidence does not support those fixes.

## Evidence limits

The review dump is local-only: `~/.autop/runs/autop-review-roalopgi-20261003T231313.log`. The job's complete suite evidence under `~/.autop/runs/tool-output/b7446aa0-cea8-42e0-956f-4316c17b785e/` continued until 19:14:08 UTC, after the 19:13:14 UTC job finish. It reports 1116 collected tests and ends with FileNotFoundError for the removed scratch checkout. An earlier failure at 78% cannot be causally assigned from this investigation. Do not attach raw dumps, credentials, full commands containing secrets, or a false assertion that the whole suite would pass after the fix.

No external research, new library or unresolved technical clarification is needed.
