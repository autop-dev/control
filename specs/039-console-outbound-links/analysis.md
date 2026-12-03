# Analysis: cross-artifact consistency

Checked on 2026-10-10 after writing spec.md, plan.md and tasks.md (manual `/speckit-analyze` pass over the spec-kit templates). spec.md carries zero `[NEEDS CLARIFICATION]` markers; no intake question was needed, the inferences are stated in §Clarifications for veto.

## Coverage: requirement → scenario → test task

| FR | Scenarios | Test tasks |
|---|---|---|
| FR-001 | S1.1, S1.2, S1.3 | T003 (prefixed, bare fixtures), T004 (S1.1 `pull/57`; S1.4 `valid` table with `issues`/`pull` hrefs) |
| FR-002 | S1.1, S1.2, S1.5 | T004 (accessible name `acme/api#57 (opens GitHub)`, visible label, `rel`, Tab focus; long `pr:` target → `/pull/4242`) |
| FR-003 | S1.4 | T003 (extended `MALFORMED_TARGETS` incl. `project:` scope), T004 (S1.2: raw text, no anchor, no `javascript:`) |
| FR-004 | S1.5, S1.6 | T004 (S1.4 count, order, policy, time, project link), T007 (captures at both sizes) |
| FR-005 | S2.1, S2.4, S2.5 | T014 (`_blank` only in ExternalLink.tsx), T015 (every `a[target=_blank]` has glyph, rel, suffix on every listed page) |
| FR-006 | S2.1, S2.6 | T015 (svg attributes; exactly one glyph), T016 (captures) |
| FR-007 | S2.2 | T015 (suffix by host; name unchanged by glyph) |
| FR-008 | S2.3 | T015 (`a:not([target=_blank]) svg.ext-link__glyph` count 0; nav and project links have no `target`) |
| FR-009 | S2.5 | T015 (outcome link and image marked; `javascript:`/`http:` stay text) |
| FR-010 | S2.6 | T015 (no overflow at both sizes), T016 (Overview and `/orgs` captures in the CI artifact) |

Every FR appears in at least one Given/When/Then scenario; every scenario (S1.1–S1.6, S2.1–S2.6) has a named test task tagged with its story; every task names its exact file paths.

## Consistency

- spec.md §Context, plan.md §Source Code and tasks.md T001–T005, T008–T013 name the same lines on web `main` `37c6363` (format.ts 79; Overview.tsx 149; ui.tsx 178–186; OutcomeText.tsx 17–23, 40, 45; OrgGuide.tsx 67, 99–103, 158–162, 166–170, 200–204; SignIn.tsx 80–82; App.css 140; mockApi.ts 366–393) and on atc `main` (actions.py 395; sweep.py 574; incidents.py 54; review_health.py 53; v1_runners.py 478).
- The two stories touch disjoint production files (plan §Design, tasks §Phase 2), so no foundational phase and no blocker between them; both target the epic's integration branch.
- Size budgets (US1 17–32, US2 72–123) list exactly the production files plan.md names; tests are excluded and still required (T003, T004, T015, T016).
- The ` (opens GitHub)` suffix is unchanged for github.com hosts in both stories, so spec 010's accessible-name assertions keep passing through story 2 (plan §Constitution Check hazard; T017).
- Decisions on the hidden `issue:`/`pr:` prefix and on the single component are in DECISIONS.md and referenced from spec.md §Clarifications and plan.md §Constitution Check.

## Findings

None requiring a change. Two notes for the implementers: (1) story 2's test must not depend on story 1 having merged first; it only needs some outbound link on `/`, which the stub's default escalation provides whether or not its target is prefixed (bare targets link too). (2) The `white-space: nowrap` wrapper in T013 is optional; the acceptance is no overflow, not no wrap.
