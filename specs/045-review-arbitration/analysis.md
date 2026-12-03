# Analysis: cross-artifact consistency

Checked on 2026-10-11 after writing spec.md, plan.md and tasks.md (manual `/speckit-analyze` pass over the spec-kit templates). spec.md carries zero `[NEEDS CLARIFICATION]` markers; the operator's survey answers and the author's inferred decisions are in §Clarifications and DECISIONS.md F045-1…F045-11.

## Coverage: requirement → scenario → test task

| FR | Story | Scenarios | Test tasks |
|---|---|---|---|
| FR-001 | US1 | S1.1 | US1 T009 (declined pre-review settle plans the `enqueue`; C34 evidence kept) |
| FR-002 | US1 | S1.2 | US1 T009 (bot `reply` completion plans the `enqueue`; `pushed`/human plan none) |
| FR-003 | US1 | S1.3, S1.4 | US1 T009 (packet fields, redaction, refusals) |
| FR-004 | US1 | S1.5 | US1 T009 (ruled fingerprint excluded; all ruled → refusal) |
| FR-005 | US1 | S1.6 | US1 T009 (third arbitration → `needs_human`, `review-arbitration-cap`; new head resets) |
| FR-006 | US1 | S1.7 | US1 T009 (live arbitration skips a second one and a same-head pre-review) |
| FR-007 | US1 | S1.8 | US1 T009 (eleven findings → `review-arbitration-too-many-findings`) |
| FR-008 | US2 | S2.1, S2.2, S2.4, S2.5 | US2 T005 (one fresh call, prompt order, head checks, focus diff and clip) |
| FR-009 | US2 | S2.1, S2.3, S2.6 | US2 T005 (JSON validation, one retry, outcome shapes, login fault) |
| FR-010 | US3 | S3.4, S3.5, S3.6 | US3 T010 (rejected block, withheld post, replay and stale lease) |
| FR-011 | US3 | S3.1 | US3 T010 (one Reviewer App comment with marker, head, fenced texts, rulings, job marker) |
| FR-012 | US3 | S3.1, S3.3 | US3 T010 (evidence merge; per-head counter reset, round counter unchanged) |
| FR-013 | US3 | S3.1, S3.2, S3.9 | US3 T010 (forced review / address_review follow-ups; approval and request-changes paths), T011 (address_review builder) |
| FR-014 | US3 | S3.3 | US3 T010, T011 (pre_review anchor and upheld repair paragraph) |
| FR-015 | US1, US2 | S1.9, S2.7 | US1 T009, T010; US2 T006, T007 (ranges 16..22, claim gating, registry, `FLOWS`) |
| FR-016 | US3 | S3.4, S3.7, S3.8, S3.10 | US3 T010 (declined-again hand-offs, terminal tuple, failed arbitration, resume path) |
| FR-017 | US1, US2, US3 | S2.2 (prompt), S1.3 (packet redaction), S3.1 (comment) | US2 T005; US1 T009; US3 T010 |
| FR-018 | US4 | S4.1 | US4 T002 |

Every FR appears in at least one Given/When/Then scenario; every scenario (S1.1–S1.9, S2.1–S2.7, S3.1–S3.10, S4.1) has a named test task tagged with its story; every task names its exact repository-prefixed file paths.

## Consistency

- Line references are the same across spec.md §Context, plan.md §Source Code and tasks.md: atc `24cd90b` (`protocol.py` 56/98; `outcomes_pr.py` 42–146, 64, 148, 154–235, 192, 198; `gates.py` 73–172, 274–339, 390; `verdicts.py` 81, 96, 139, 254, 273, 480, 494; `store/verdicts.py` 35; `review.py` 340, 355–467, 414–421, 438; `review_context.py` 668; `pr_jobs.py` 197–312, 260–261; `followups.py` 37–138, 146, 182; `outcomes.py` 1022, 1028–1044; `rubric.py` 345), runner `9281bbd` (`protocol.py` 54, 63, 72–82; `review.py` 143; `review_diff.py` 45, 467; `review_completion.py` 106, 193; `pre_review_outcome.py` 178, 249; `rubric.py` 516–531), web `d57081f` (`Jobs.tsx` 20–32).
- The protocol number (22), the constant name (`REVIEW_ARBITRATION`) and the fallback rule ("next free value on both sides, recorded in F045-10") are identical in spec FR-015, plan §Contract Changes, tasks US1 T001 / US2 T001 and DECISIONS F045-10.
- The packet, outcome, `enqueue` payload and evidence shapes are spelled identically in spec US1 S3 / Key Entities, plan §Contract Changes and tasks US1 T003–T004, US2 T004, US3 T004.
- The job notes and policy ids (`CAP_NOTE`, `TOO_MANY_NOTE`, `PENDING_NOTE`, `PRE_REVIEW_PENDING_NOTE`, `FAILED_NOTE`, `DECLINED_AGAIN_NOTE`, `MOVED_NOTE`; `review-arbitration-cap`, `-too-many-findings`, `-failed`, `-declined-again`) match between spec FR-005…FR-016, plan §US1/§US3 and tasks T003/T005 (US1), T002/T004 (US3).
- The caps (two arbitrations per head, ten findings, 1 200-character reasons, 2 000-byte findings, 4 000-byte rationale, 6 000-byte payload, 20 KiB JSON, one format retry) are the same numbers in spec, plan and tasks.
- The follow-up matrix (stage × ruling → `pr_review forced` / `address_review review_id` / `pre_review issue`) is identical in spec FR-013, plan §US3 `settle`, tasks US3 T004 and DECISIONS F045-9.
- The counter interactions are stated the same way everywhere: the per-head pre-review attempt counter resets on a posted ruling for the `pre_review` stage only; the C50 round counter, the approved-head (C55) and readied-head (spec 040) marks and the final review's caps are untouched; the terminal tuple is set on a declined-again hand-off for the `pr_review` stage only (spec FR-012/FR-016, plan §Constitution Check, tasks US3 T004, DECISIONS F045-5/F045-9).
- Story sizes: US1 162–223, US2 136–193, US3 174–249, US4 1–1; each ≤ 300 and ≤ 12 tasks; tests excluded and named.

## Findings

None open. Two ambiguities were resolved during analysis:

1. The race between the sweep's stranded-draft pre-review and the arbitration's follow-up pre-review for the same head: resolved by reading the rulings from head-keyed evidence in the `pre_review` builder (F045-6) and by skipping a pre-review build while an arbitration is live for the head (FR-006); spec, plan and tasks agree.
2. Whether a failed arbitration falls back to today's loop: resolved as a `needs-human` hand-off (F045-7, FR-016); the login-fault exception follows spec 029's existing settle, which runs before any kind's settler.
