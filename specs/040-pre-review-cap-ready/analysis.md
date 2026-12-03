# Analysis: cross-artifact consistency

Checked on 2026-10-10 after writing spec.md, plan.md and tasks.md (manual `/speckit-analyze` pass over the spec-kit templates). spec.md carries zero `[NEEDS CLARIFICATION]` markers; the four intake questions were answered by the operator and are recorded in §Clarifications.

## Coverage: requirement → scenario → test task

| FR | Scenarios | Test tasks |
|---|---|---|
| FR-001 | S1 | T008 (job `skipped` + `HANDOFF_NOTE`; no `escalate` action; no escalations row; no `needs-human`) |
| FR-002 | S1, S5 | T008 (planned kinds in order `comment, ready, card, reviewers`; a skipped `ready` leaves card and reviewers unexecuted) |
| FR-003 | S2 | T008 (comment names the round count, "ready for review", the request and the re-draft instruction; one comment) |
| FR-004 | S2, S9 | T008 (quote built from the fake's newest `CHANGES_REQUESTED` Reviewer App review) |
| FR-005 | S2, S9 | T008 (fenced BLOCKING lines; mention/tag/link inert; clipped over 6 000 bytes; fence longer than the backtick run; `NO_FINDINGS_LINE`) |
| FR-006 | S2, S3, S4 | T008 (obligatory reviewer requested; designated fallback; no-reviewer note; `epic/` base requested), T009 (explanation content and identity) |
| FR-007 | S1, S2 | T008 (card payload without `approved_head`; card Ready for Review after `ready`) |
| FR-008 | S5 | T008 (held issue skips `ready` with the reason; PR stays a draft) |
| FR-009 | S6, S7, edge case | T008 (same head → `ALREADY_HANDED_NOTE`, no actions; new head → fresh sequence; counters reset; `{"readied": head}`; unreadable head → `UNREADABLE_HEAD_NOTE`) |
| FR-010 | S8 | T008 (no `approved` evidence; no `success` pre-review status) |
| FR-011 | S10 | T008 (existing per-head cap, timeout hold and approval-skip tests kept unchanged) |

Every FR appears in at least one Given/When/Then scenario; every scenario (S1–S10) and the unreadable-head edge case have a named test task tagged `[US1]`; every task names its exact file paths.

## Consistency

- spec.md §Context, plan.md §Source Code and tasks.md T003–T007 name the same lines on atc `main` `8cd7586` (gates.py 193–221, 242–297, 269–281; actions.py 281–300, 374–390, 456–502; issues.py 255, 302, 316, 318, 403; verdicts.py 527–556; outcomes_pr.py 146–224; intake_pr.py 460; review_context.py 44, 544; rubric.py 91, 367; outcomes.py 53).
- The three job notes (`HANDOFF_NOTE`, `ALREADY_HANDED_NOTE`, `UNREADABLE_HEAD_NOTE`) are spelled identically in spec FR-001/FR-009/§Edge Cases, plan §Design and tasks T001/T004/T008.
- The action order comment → ready → card → reviewers is the same in spec FR-002, plan §Design and tasks T001/T008; the reviewer request's draft safety rests on that order plus `request_reviewers`'s re-read (spec FR-006, plan §Constitution Check, tasks T006).
- The size budget (87–140) lists exactly the production files plan.md names; tests are excluded and still required (T008, T009).
- Decisions on narrowing C50 and C28 are in DECISIONS.md and referenced from spec.md §Clarifications, plan.md §Constitution Check and tasks T001/T006/T011.

## Findings

None open. One ambiguity was resolved during analysis: an unreadable packet head at the cap could not be protected by the readied mark, so the spec's edge case, FR-009, plan §Design step 3 and tasks T004/T008 now stop without actions and let the next sweep re-read.
