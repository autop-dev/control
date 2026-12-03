# Tasks: Subscription rotation feasibility

**Input**: spec.md, plan.md, constitution; declared inputs/research.md and inputs/quickstart.md.
**Prerequisites**: clarified research-only scope. No implementation or account authorization is implied.

## Story size budgets

| Story | Repo/file | Estimated code lines (low–high) | Evidence / assumptions |
| --- | --- | --- | --- |
| US1 | control/docs/research/subscription-rotation-feasibility.md | 0–0 | Prose report and tables only; file is story output, not an existing implementation. |
| US1 | control/specs/046-subscription-rotation-feasibility/DECISIONS.md | 0–0 | Dated prose decision appendix only. |

Combined upper bound: **0 production-code lines** across repos. Count added + deleted production code; docs, blanks, comments and tests excluded. No foundational code or test scripts. Excluded required test work: six named manual document-review tests in inputs/quickstart.md and existing control gates. No new automated tests for low-impact prose. Required gates and initial runtime: full unittest suite, Bash syntax, CI-pinned ShellCheck, input hashes, diff whitespace; unknown until run. Allow source review, writing, self-review, gates and publication headroom; never extend the job timeout or skip gates.

## User Story 1 — Decide whether automatic subscription rotation is valid (P2)

**Goal**: A dated provider-specific go/no-go report; Unverified/no-go is a complete result.
**Independent test**: R1–R6 in inputs/quickstart.md; one control documentation PR.

- [ ] T001 [US1] In control/docs/research/subscription-rotation-feasibility.md, consolidate the pinned preliminary evidence and review only remaining applicability/conflict questions for automatic post-limit switching by one account owner; record current source dates and applicable plans, documenting missing evidence without live account access. Covers FR-001/FR-002.
- [ ] T002 [US1] In control/docs/research/subscription-rotation-feasibility.md, finalize separate Claude and Codex permission verdicts, unsent exact provider questions, and official exhaustion alternatives with plan/spending qualifications; missing or conflicting permission is Unverified/no-go and provider replies are not completion prerequisites. Covers FR-001/FR-002/FR-004.
- [ ] T003 [US1] In control/docs/research/subscription-rotation-feasibility.md, assess the six FR-003 technical areas with documented/inferred/untested labels and proposed pass/fail validation evidence, while executing no PoC, real login/probe or quota test. Covers FR-003.
- [ ] T004 [US1] In control/docs/research/subscription-rotation-feasibility.md, state per-provider implementation-planning readiness, provisional ownership, remaining blockers, the separate implementation/security gate and zero live/operational actions; append the decision and rejected alternative in control/specs/046-subscription-rotation-feasibility/DECISIONS.md. Covers FR-005/FR-006.
- [ ] T005 [US1] After the complete report and self-review fixes, execute named document-review tests R1_provider_permission_scope, R2_missing_evidence_fails_closed, R3_technical_risk_labels, R4_supported_alternatives, R5_documentation_boundary and R6_separate_implementation_gate from inputs/quickstart.md, recording each PASS/FAIL and report-section evidence in control/docs/research/subscription-rotation-feasibility.md. Covers scenarios 1–6 and FR-001–FR-006; fix any failure before publication.
- [ ] T006 [US1] After acceptance review, run full control AGENTS.md gates with progress output (autop-tool-output in dispatched jobs): unittest discover -s tests -v, bash -n for every tracked shell script, ShellCheck 0.11.0 -S warning for every tracked shell script, input hash verification and git diff --check; record results/timings and unchanged production-code scope in control/docs/research/subscription-rotation-feasibility.md. No provider tests or added test scripts.

## Dependencies and Delivery

T001 → T002 → T003 → T004 → self-review/fixes → T005 → T006 → one control documentation PR. No independent parallel agent work, foundational phase, epic, blockers or contract consumers. Do not contact providers, inspect credentials, change product repos or activate rotation. No human task is required to finish: draft questions are the deliverable; contact and any later code are separately authorized work. Do not modify pinned spec.md/plan.md/tasks.md/research.md/quickstart.md as execution outputs.
