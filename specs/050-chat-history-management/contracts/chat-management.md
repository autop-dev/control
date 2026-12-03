# Console chat management contract

## Workspace history (US1 server, US2 consumer)

GET /api/v1/workspaces/{workspace_id}/authoring returns 200 JSON:

```json
{"sessions":[{"id":"session-uuid","project_id":"project-uuid","project_name":"Project name","title":"Conversation title","state":"open","created_at":"2026-10-16T10:00:00+00:00","updated_at":"2026-10-16T10:30:00+00:00"}]}
```

All fields are required; title may be empty; timestamps are existing ISO timestamp serialization. All existing session states are included. Return every matching summary ordered updated_at DESC, created_at DESC, id ASC, with no twenty-row cap. Project join is scoped on workspace_id and project_id. No transcript/route/identity/filing data. Existing owner-only authoring policy applies; do not expand viewer dashboard allowlist. Unknown/foreign workspace returns standard 404; normal unauthenticated response is 401.

The right panel preserves server order, shows project_name as text and builds `/projects/<project_id>/authoring/<id>` from each row. Project selection does not filter. Empty/loading/failure/retry and phone disclosure retain their current semantics; remove the project-specific All conversations link because the panel contains the complete workspace list. On workspace switch reset prior history before it can render, and ignore late responses. Poll with existing ten-second visible-tab cadence and reload on route changes.

## Permanent deletion (US1 server, US3 consumer)

DELETE /api/v1/workspaces/{workspace_id}/projects/{project_id}/authoring/{session_id}, no body, owner authorization and normal Origin/CSRF, returns 204 no body. Unknown/deleted/foreign-workspace/wrong-project identifiers return standard 404. Viewer denied 403; unauthenticated handling follows existing guards (unsafe missing protections can be 403 before auth).

After locking the correctly owned session, refuse queued/running/filing state, a live referenced turn job or any pending/running plane_action in this workspace/project's `authoring:<session_id>` group. Refusal is 409 `{"error":"busy","detail":"<explanation of work that must finish or stop>"}`. Never cancel/rearm/skip work. Filing remains protected after terminal failures, preserving existing unsettled issue holds. A filed session's pending merge and a discarded session's pending cleanup are busy.

Allowed idle states: open, failed, proposed, filed, closed. Delete session and all messages using existing FK cascade and write metadata-only `authoring.deleted` audit in one transaction. Preserve operational jobs/outbox/audits and every GitHub artifact. No external operation is scheduled. Repeat deletion returns 404. Legacy POST close and project history APIs stay unchanged.

Web uses typed api.delete<void>; handle its undefined 204 success explicitly. Show confirmed Delete conversation for owner on every idle state, explain permanent transcript removal and preserved filed work, prevent duplicates, and expose failures outside composer-only branches. Known active turn/filing disables deletion with an explanation; hidden pending work is authoritatively refused by server. No cancellation or close fallback. On success navigate `/chat?project=<project_id>` and refresh history; the project list reloads on return. Failed deletion retains transcript and route.

## Navigation geometry (US4)

For fixed viewport and expanded/collapsed preference, chat welcome/conversation navigation width matches Overview within one CSS pixel. Adopt existing shell formula and 3.5rem collapsed width through shared CSS values; keep right history panel, mobile disclosure/drawer and saved preference. Compare 1024/1280/1440 desktop and 800 intermediate widths; inspect desktop 1280×900 and phone 390×844 proof. Keyboard focus and zero phone horizontal page overflow are required.
