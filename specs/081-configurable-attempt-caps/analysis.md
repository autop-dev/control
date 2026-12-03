# Analysis: The per-head pre-review and review attempt caps become project limits

Cross-artifact check of spec.md, plan.md, tasks.md, research.md, data-model.md against the constitution (2026-11-19).

| ID | Category | Finding | Resolution |
|---|---|---|---|
| A1 | Consistency | spec.md's first draft said `null` is treated as absent "as spec 068's keys are"; atc `main` `policy.limits` (:370-379) reports `null` as a problem and defaults it. | Fixed: spec edge case, data-model and research now state the shipped behaviour; T105 asserts it. |
| A2 | Coverage | A fourth "rounds exhausted" message exists (`intake_pr._external_cap`). | Already configurable (`review.feedback.max_rounds_per_head`, spec 070); listed in spec Out of Scope. |
| A3 | Ambiguity | Two constants named `MAX_REVIEW_ATTEMPTS`. | Distinct keys (`review_attempts`, `reviewer_rounds`); research R4; every task names its module. |

Coverage: FR-001 → S1.1, S1.2; FR-002 → S1.3; FR-003 → S1.4–S1.8; FR-004 → S1.4, S1.6, S1.7; FR-005 → S1.2; FR-006 → S1.1, S1.8; FR-007 → S1.9; FR-008 → review-time diff check (tasks.md). Every scenario maps to a test task (tasks.md coverage line). Constitution: no conflict (plan.md §Constitution Check). No CRITICAL or HIGH issues remain.
