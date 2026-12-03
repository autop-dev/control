# Presentation contract: Overview human attention

Owner: `autop-dev/web`, US1. No API/schema/protocol/config/label/board-field changes.

- Input: Existing workspace escalation response and released spec006 Overview resource state.
- Valid displayed target: Original label linked through existing targetUrl/GitHubLink; same repository/number, HTTPS GitHub, new-tab safe attributes and keyboard access. Existing /issues/N destination supports PR targets via GitHub redirect. Do not infer a related PR for an issue reference.
- Invalid target: Readable text with no invented link.
- Overview: Preserve open filtering, row selection, metadata, ordering, other categories, loading/empty/error/stale/retry behavior.
- Project detail: No human-escalation block, dedicated escalation resource or derived open state; preserve other resources/actions/sections.
- Accessibility: Long linked target readable, visible keyboard focus, no document horizontal overflow at 1280×900 and 390×844.
- Ordering: Implement after control#1 final release. This contract supersedes spec006 S6.1's escalation placement only; inherited conflicting assertions change in this follow-up.
