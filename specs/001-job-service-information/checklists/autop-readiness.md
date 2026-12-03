# Autop readiness checklist

Run as `/speckit.checklist autop readiness: one PR per story, every FR has a scenario, every scenario has a test task` after `/speckit.tasks` and `/speckit.analyze`. Every item must be `[x]` before any issue is filed. A failing item sends the author back to `/speckit.specify`, `/speckit.clarify`, `/speckit.plan`, or `/speckit.tasks` — never to a weaker issue.

- [x] CHK001 — Does spec.md contain zero `[NEEDS CLARIFICATION]` markers? [Completeness, Spec]
- [x] CHK002 — Is every user story independently testable and shippable as ONE pull request against the current codebase? [Coverage, Spec §User Scenarios]
- [x] CHK003 — Does every FR-### appear in at least one Given/When/Then acceptance scenario? [Coverage, Spec §Requirements]
- [x] CHK004 — Does every acceptance scenario have a named test task in tasks.md tagged with its story (`[USn]`)? [Coverage, Tasks]
- [x] CHK005 — Does every task in tasks.md name the exact file path(s) it changes? [Clarity, Tasks]
- [x] CHK006 — Does every story have at most 12 tasks (split the story otherwise)? [Scope, Tasks]
- [x] CHK007 — Are Foundational-phase tasks assigned to the P1 story, with later stories marked as depending on it? [Consistency, Tasks]
- [x] CHK008 — Does plan.md name every contract change (schema, API, config key, label, board field) and its consumers? [Completeness, Plan]
- [x] CHK009 — Does the constitution reflect this workspace's architecture invariants and code-review hazards, and does the spec contradict none of them? [Consistency, Constitution]
- [x] CHK010 — Can a fresh agent implement each story from spec.md + plan.md + its `[USn]` tasks alone, with no chat history? [Clarity, Gap]


## Review evidence — 2026-09-30

Requirements reviewed against spec S1–S7 and tasks coverage table: 9/9 FRs, 7/7 scenarios, 12/12 tasks tagged US1 with exact target paths. No Foundational phase. Constitution PASS before/after design; data/API/protocol contracts and compatible rollout are named. CHK002 follows canonical control/AGENTS.md and constitution: ONE PR per affected repository for this single cross-repo story, recorded in DECISIONS F003. A fresh implementer needs no chat history. Checkmarks certify authoring readiness, not implementation.
