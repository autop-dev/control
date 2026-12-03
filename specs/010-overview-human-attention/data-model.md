# Data model: Overview human attention

No entity, schema, endpoint or state-transition changes.

Existing `Escalation` fields in `web/src/api/types.ts`: `target`, `policy_id`, `status`, `reason`, `project_id`, `created_at`. Workspace scoping remains in existing endpoint calls.

The target is an owner/repo#number reference or fallback text. It has no issue/PR discriminator. Existing `targetUrl` supplies a canonical GitHub issue/PR destination only for matching references; existing `GitHubLink` validates its destination.

Overview retains existing open-only filtering, ordering/row selection and metadata. Project detail stops consuming escalations because its block is removed. Escalation lifecycle remains entirely unchanged.
