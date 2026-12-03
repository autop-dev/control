# Data model: Existing verification request

No persistent data model changes.

- Existing shell-tool hook payload: `tool_input.command` string and optional `tool_input.run_in_background` boolean. Read only the supported explicit boolean; preserve existing uncertainty behavior for malformed payloads.
- Existing hook decision: empty object to allow, or `hookSpecificOutput` with `hookEventName=PreToolUse`, `permissionDecision=deny` and a static reason. No payload text is echoed.
- Existing output evidence: full command log, progress marker, completed bounded tool result and real exit status. Progress is distinct from completion.

State sequence: request evaluated -> rejected before launch, or admitted foreground -> real progress -> actual command completion. Existing genuine-stall handling remains unchanged. No new queue, terminal state, protocol field or durable storage is introduced.
