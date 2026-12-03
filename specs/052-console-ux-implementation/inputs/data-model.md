# UI state model

No persisted/API schema changes. Task drafts bind workspace+resource and transition clean → dirty → confirming discard → pending → clean on authoritative success, or dirty with errors on refusal. New server config_version while dirty yields conflict and blocks stale submission until Stay/explicit Reload resolution. Access/workspace changes immediately clear state and bypass blockers.

Jobs collection context is allowlisted /jobs with project/state/kind, accepted only after canonicalization. It never contains credentials or cross-workspace operational data. Project section is an existing project id plus Overview/Work/Board/Settings; Settings owner-only. Library admission is exact versions+component names+test evidence, not browser configuration. Enrollment token is existing volatile state, destroyed on completion/unmount.
