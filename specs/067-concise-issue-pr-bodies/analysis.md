# Cross-artifact analysis — 067 concise issue and PR bodies

Checked 2026-11-10 across spec.md, plan.md, tasks.md, DECISIONS.md and the constitution, after the operator's four decisions (evidence under `<details>`; `## Done when` plus spec link; machine-enforced ceilings; all four producers). No blocking findings.

## Coverage

| Requirement | Scenarios | Tasks |
|---|---|---|
| FR-001 skill template and rules | S1.1–S1.6 | T101, T102, T103, T104 |
| FR-002 chat prompt restates the shapes and ceilings | S2.1, S2.2 | T201, T203 |
| FR-003 `autop issue add` ceiling | S2.3–S2.6 | T202, T204 |
| FR-004 plane per-kind ceilings | S3.1–S3.6 | T301, T302, T303 |
| FR-005 story PR shape in the contract | S4.1, S4.5 | T401, T402, T404, T405 |
| FR-006 pre-publication human-part check and repair | S4.2–S4.6 | T403, T405 |
| FR-007 release PR shape | S5.1–S5.4 | T501, T502, T503 |

Success criteria: SC-001 (bodies under the ceilings; a 065 story refiled under 2,500 bytes) is proven by T104 and the US2/US3 ceiling tests; SC-002 (parser tests unchanged) by every story's self-review task and the unchanged existing suites; SC-003 (PR human part under 2,048 bytes, table still read) by T405; SC-004 (skill and prompt aligned) by US1 and US2 in the same epic; SC-005 is the human outcome the shapes exist for.

## Findings

| ID | Category | Severity | Location | Summary | Resolution |
|---|---|---|---|---|---|
| C1 | Consistency | LOW | spec §US4 S4.4, FR-006, Q5 | The first draft said "one repair"; the gate's budget is two repairs and eight invocations. | Reworded to "a repair round from the existing budget"; plan §US4 step 3 and T403 describe the budget check. |
| C2 | Terminology | LOW | spec §Contract, plan, tasks | "Human part", "summary", "brief" used for related ideas. | "Human part" is the PR term (defined in §Key Entities); "brief" is the issue body; "summary" is the opening prose of either. Consistent in plan and tasks. |
| A1 | Assumption | LOW | spec §Assumptions | GitHub renders Markdown inside `<details>` with a blank line after `<summary>` and keeps HTML comments. | Verified against GitHub's Markdown behaviour in existing PRs that use `<details>`; T405 asserts the marker search over the new shape. |
| G1 | Gap | LOW | spec §Non-goals, Q6 | No machine ceiling for release PRs. | Deliberate: the pre-PR guard runs only for implement jobs and release PRs are human-reviewed; recorded with the rejected alternatives. |

No duplication, no unresolved placeholder, no constitution conflict: no store, API, wire or credential path changes; the published PR description stays the reviewed text (C12/D35); prompt-shape changes carry a dated decision (constitution V).

## Metrics

- Requirements: 7 FR, 5 SC. Scenarios: 28. Tasks: 24 (US1 5, US2 5, US3 4, US4 6, US5 4). Coverage: 100 % of FRs and scenarios.
- Ambiguities: 0. Duplications: 0. Critical: 0.
