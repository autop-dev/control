# Autop readiness checklist: Waitlist admission in the console, per-project members and attached member runners

**Purpose**: Pre-proposal requirements-quality review: one PR per story, <=300 changed production lines, FR/scenario/test coverage.
**Created**: 2026-11-09 · **Re-reviewed**: 2026-11-10 (operator revision)
**Feature**: [spec.md](../spec.md)

**Review Ownership**: Author acting as requirements reviewer. `[x]` means requirements quality was reviewed and satisfied; it does not mean implementation is complete. No product tests were run.

## Reviewed criteria

- [x] CHK001 — Zero `[NEEDS CLARIFICATION]` markers in spec.md. [Completeness, Spec §Clarifications: eight operator decisions over two sessions, nine recorded authoring defaults]
- [x] CHK002 — Each story is independently testable and shippable as ONE pull request in ONE repository. [Coverage, Tasks §Dependencies: US1–US4, US8–US10 atc; US5–US7, US11 web; no runner story]
- [x] CHK003 — Every FR-### appears in at least one Given/When/Then scenario. [Coverage, analysis.md §Coverage, FR-001…FR-021]
- [x] CHK004 — Every acceptance scenario has a named test task tagged with its `[USn]`. [Coverage, Tasks §Traceability, 44 scenarios]
- [x] CHK005 — Every task names exact file paths. [Clarity, Tasks]
- [x] CHK006 — Each story has at most 12 tasks and passes the sizing gate. [Scope, Tasks: 9/10/10/8/11/10/10/9/10/8/10 tasks; upper bounds 265/211/190/128/239/181/232/232/247/106/244]
- [x] CHK007 — Foundational work (migration 0019, records, access resolution, member store) is US1's; every later story is Blocked-by US1 directly or transitively and the issue bodies carry explicit `Blocked-by:` lines including US1; US8 is the second foundation for US9/US10/US11 and is named in their blockers. [Consistency]
- [x] CHK008 — plan.md and contracts/member-access.md name every contract change and consumer (two migrations, `Scope`, `MEMBER_ROUTES`, admin/members/project-runners routes, `/me.platform_admin`, `Runner.attached`, shadow behaviour on the runner API, `claim_next` parameters, web types/endpoints/routes, OpenAPI snapshot) and state that no wire message changes. [Completeness]
- [x] CHK009 — No constitution principle is contradicted; the hard-coded administrator, immediate account creation, member authority boundary, job-visibility rule, shadow design, project-filtered claim and project runner list have dated decisions with rejected alternatives. [Consistency, Plan §Constitution Check, DECISIONS]
- [x] CHK010 — A fresh agent can implement each story from spec + plan + tasks + the declared contract (named modules, line references, SQL, route tables, store signatures, test names). [Clarity, inputs.json]
- [x] CHK011 — Per-file estimates are evidence-based (named existing modules and their sizes in research.md) with combined upper bounds <=300 per story, counting added + deleted production lines and excluding tests, docs and the generated snapshot. [Scope]
- [x] CHK012 — Multi-story cross-repo work is one epic with the integration branch `epic/061-waitlist-and-project-members` in atc and web, a release order and explicit blockers; the attachment work was split into store (US8), claim path (US9), API (US10) and UI (US11) to stay within budget. [Coverage, Plan §Rollout, DECISIONS]
- [x] CHK013 — Gates and observed runtime are recorded separately from size (atc ≈1.5 min local / sharded CI; web Playwright runtime unknown and budgeted, never skipped). [Feasibility, Plan §Verification]
