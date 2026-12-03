# Research: chat history management

Read-only evidence from origin/main on 2026-10-16, not a port from the source Autopilot core.

- Decision: use active-workspace history. `web/src/components/ChatHistory.tsx` selects the current/first project and slices twenty sessions; `AuthoringStore.list` already sorts one project's sessions by updated_at, created_at, id. Reject client fanout across projects: it multiplies requests and complicates partial failures; use one additive workspace query with project labels.
- Decision: hard-delete conversation/messages only. `atc/db/migrations/0011_authoring_sessions.sql` already cascades message deletion; AuthoringStore currently only transitions closed. Reject soft-delete because the user explicitly wants database removal. Preserve existing close for older consumers and old records.
- Decision: block active work. Queue/confirm/discard use session row locking. `atc/authoring_actions.py` transitions to filed after issue/link steps, before merge; discard queues branch deletion. `flows/authoring_filing.unsettled` protects incomplete filing via retained session state. Reject cancel-and-delete because it widens cancellation, reconciliation and external-mutation scope. Keep filing protected even after failed actions.
- Decision: adopt the normal shell geometry. `web/src/styles/shell.css` uses expanded `min(13rem, 25% - 2 * var(--gutter) - 0.25rem)` and collapsed 3.5rem; chat.css overrides desktop with 13rem/4rem. Reject a navigation redesign; share the existing widths and keep chat's history column.
- Decision: no new roles/protocol/schema. `workspace_scope` preserves owner-only authoring access and CSRF/Origin; api.delete already handles 204, while useAction returns undefined both for void success and failure. Explicitly distinguish successful deletion in web. Reject changing generic client behavior for this local action.

Gate runtimes unknown; no product tests run during planning. Current CLI/board and origin were verified by the coordinating session. No external research was required to choose repository-local contracts.
