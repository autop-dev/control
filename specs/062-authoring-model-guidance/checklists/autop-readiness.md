# Autop readiness checklist: Issue authoring recommends the most capable model

**Purpose**: Pre-proposal requirements-quality review: one PR per story, <=300 changed production lines, FR/scenario/test coverage.
**Created**: 2026-11-09
**Feature**: [spec.md](../spec.md)

**Review Ownership**: Author acting as requirements reviewer. `[x]` means requirements quality was reviewed and satisfied; it does not mean implementation is complete. No product tests were run; the product checkouts were read at skills `96db09e`, atc `05bd1bd`, web `b956574`.

## Reviewed criteria

- [x] CHK001 — Zero `[NEEDS CLARIFICATION]` markers in spec.md; the one open product question (the Codex default) is outside the spec and named in the authoring report. [Completeness, Spec §Clarifications, §Assumptions]
- [x] CHK002 — Each story is independently testable and shippable as ONE pull request in ONE repository (US1 skills, US2 atc, US3 web); US3 degrades gracefully against an older plane, so it is shippable on its own branch once US2 is on the integration branch. [Coverage, Tasks §Dependencies]
- [x] CHK003 — Every FR-001…FR-013 appears in at least one Given/When/Then scenario (FR-009 in S2.2; FR-005 in S2.4; FR-012 in S3.2–S3.5). [Coverage, Spec §Requirements]
- [x] CHK004 — Every acceptance scenario has a named test task tagged with its `[USn]`: S1.1–S1.4 → T103; S2.1–S2.4 → T205; S2.5, S2.6, S2.8 → T206/T207; S2.7, S2.9 → T207; S3.1–S3.5 → T305; S3.6, S3.7 → T306. [Coverage, Tasks]
- [x] CHK005 — Every task names exact repository-prefixed file paths (and line anchors where a test is edited in place). [Clarity, Tasks]
- [x] CHK006 — Each story has at most 12 tasks (4/8/7) and passes the sizing gate (upper bounds 0/163/62). [Scope, Tasks §Story size budgets]
- [x] CHK007 — Foundational work (the `choices` contract, the string `model`, the relaxed policy) is US2's (P1); US3 is Blocked-by US2; US1 is P1 and independent. [Consistency]
- [x] CHK008 — plan.md names every contract change and consumer: the additive `route.choices`, the string `model` and its 422, the configuration semantics, the skill text, the control playbook; explicitly no wire or protocol change and no runner file. [Completeness, Plan §Contracts and consumers]
- [x] CHK009 — No constitution principle is contradicted; the constitution's own D100 sentence is amended in this commit (1.1.3) as its governance section requires; the departure from D100 and from the core's implement-eligibility invariant boundary are dated decisions with rejected alternatives. [Consistency, Plan §Constitution Check, DECISIONS]
- [x] CHK010 — A fresh agent can implement each story from spec + plan + its tasks: exact function names, signatures, precedence rules, label format, option texts, test names and the mock fixture values are stated; no `contracts/` file is needed (no `inputs.json`). [Clarity]
- [x] CHK011 — Per-file estimates are evidence-based (inspected line ranges and today's file sizes) with combined upper bounds <=300 (0/163/62), repeated in each issue body. [Scope]
- [x] CHK012 — Three repositories, one contract: one epic with an integration branch in skills, atc and web, `Release order: atc → web`, explicit blocker US2 → US3. [Coverage, Plan §Rollout, DECISIONS]
- [x] CHK013 — Gates and observed runtime are recorded separately from size (skills ≈ 30 s; atc suite CPU-bound/sharded with the known flake recovery; web Playwright local only), with headroom noted and no gate skipped or timeout raised; the web picker's visual check is human verification in the US3 issue. [Feasibility, Plan §Verification and runtime]
