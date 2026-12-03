# Decisions: chat history management

## CHM1 — 2026-10-16: workspace history and stable navigation

Interpret all projects as every project in the active workspace; use one additive ATC summary query and keep new-chat selection independent. Share the normal shell's navigation widths with chat. Rejected client per-project fanout and a navigation redesign: both widen a focused consistency fix. Include all history rows in the scroll area rather than silently keeping the twenty-row cap.

## CHM2 — 2026-10-16: permanent conversation deletion with work protection

Remove session/messages and write a metadata-only audit atomically. Retain the legacy close API for compatibility but replace console close. Reject deletion for queued/running/filing or pending/running authoring work, including filed merge and discard cleanup; use the session lock shared by work-starting mutations. Filing after partial failure remains protected so execution holds survive. Rejected soft-delete (contradicts requested database removal) and automatic cancel-and-delete (requires broader reconciliation). The operator explicitly approved the assembled publication plan, including this busy-deletion policy, on 2026-10-16.

Delete no GitHub artifact, operational job/audit/outbox row or provider session. Rejected global privacy erasure as a different contract. No schema or runner protocol change. Release additive ATC operations before the new console.
