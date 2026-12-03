# AUTOP task intake

Use the public `autop-dev/skills` repository's `autop-add-issue` skill from this
checkout (install with `autop skills install`). Control repository:
`autop-dev/control`; board: https://github.com/orgs/autop-dev/projects/1.

Collect only missing information:

- Title and problem/why (observed behavior, desired result, affected users).
- Type: feature, fix, tech-debt, infra or docs.
- Priority: P0 immediate, P1 foundations, P2 features (default), P3 cleanup.
- Affected repositories: infer from their roles; confirm ambiguous scope.
- Breaking API/schema/protocol changes and every affected consumer.
- Human-only steps, dependencies, links, constraints and non-goals.

The skill carries the model guidance (the most capable model available at high
reasoning, strongly recommended; spec 062) and the confirmation flow. Acceptance criteria
come from spec-kit Given/When/Then scenarios. Run specify → clarify → plan →
tasks → analyze → readiness; assign every task to a story and name file paths.
Foundational work belongs to the P1 story, and later dependent stories block
on it. Apply the skill's sizing gate: at most 300 changed production-code lines
per story across all repos (added + deleted; comments, blank lines, docs and
tests excluded), and at most 12 tasks. Record per-file ranges and a credible
upper bound in tasks.md and the issue body. Oversized or uncertain work becomes
an epic with multiple bounded stories; keep required tests/gates and account
for their runtime separately. This also applies when spec-kit is unavailable.

Push the completed spec before using:

```text
Spec: autop-dev/control@<40-hex-sha>:specs/NNN-slug/spec.md#user-story-<n>
Blocked-by: autop-dev/repo#N
```

`autop issue add` supplies the labels, board card, and native relationships.
Do not use generic spec-kit task-to-issue conversion: Autop files one issue per
story. Keep `## Acceptance criteria` exact for an unpinned issue. If a pinned
story already exists, read it instead of creating a second Feature Design.
