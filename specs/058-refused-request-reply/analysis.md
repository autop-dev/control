# Specification Analysis Report

Reviewed 2026-10-22 after task generation. Scope: spec.md, plan.md, tasks.md, research.md, constitution. Requirements-quality review, not implementation validation.

## Findings and resolution

| ID | Severity | Finding | Resolution |
|---|---|---|---|
| A1 | HIGH | An early draft keyed the reply by (PR, reason) like `_refuse_mention`; two people refused for the same reason would have collapsed into one reply and the second would again see nothing. | FR-003: the key and token derive from the trigger id; recorded in DECISIONS.md. |
| A2 | HIGH | The draft replied on every `Work.job` refusal, including the Reviewer App's rounds (`no BLOCKING finding`), which would start bot-to-bot comment threads. | FR-005 and T004: the callback is passed only for human actors (`login != reviewer`, after the bot/marker gates); S4 and S7 test it. |
| A3 | MEDIUM | Replying to `automation hold`, `is not open` and vanished-trigger refusals would answer nothing or contradict intake's silent handling of held PRs. | FR-004 and the silent set, with a default-to-reply rule for unknown texts (DECISIONS.md). |
| A4 | MEDIUM | The reason text could in principle carry sensitive shapes. | FR-006: `redact_text` and a 500-character clip; S6 asserts it with token and URL shapes. |
| A5 | LOW | An `@` mention of the requester in a bot comment could read as a command or ping unrelated handles. | Plain-text login with a link (FR-006). |
| A6 | LOW | Issue-side paths were ambiguous in scope. | Clarification: not wired; the generic hook makes it a stated follow-up. |

All findings resolved. No constitution change.

## Coverage

| Requirement | Scenarios | Tasks |
|---|---|---|
| FR-001 reply on a refused mention or command | S1, S8 | T001, T003, T004, T005, T008 |
| FR-002 reply on refused write-standing feedback | S2, S8 | T001, T003, T004, T005, T008 |
| FR-003 once per (PR, trigger), idempotent | S1, S2, S3 | T002, T003, T006 |
| FR-004 silent set with a note | S5 | T002, T003, T007 |
| FR-005 never for bots or the plane's own comments; no loop | S4, S7 | T004, T006, T007 |
| FR-006 reply content: login, link, marker, token, redacted reason, hint | S1, S6 | T002, T003, T005, T008 |
| FR-007 planned as `comment_once` in the delivery's transaction, posted as Autop ATC | S1, S3 | T003, T005, T006 |
| FR-008 delivery outcome records refusal and reply/silence | S1, S5 | T001, T003, T005, T007 |

SC-001 → T005/T008; SC-002 → T006; SC-003 → T007/T006; SC-004 → T008.

## Metrics and readiness

Eight requirements, eight acceptance scenarios, nine tasks, one story. Scenario-to-named-test coverage: 100%. Budget: upper bound <= 80 production lines across two files in one repository. One plain issue in `autop-dev/atc`, PR to `main`, no wire, schema or API change. Gate runtime: atc suite CPU-bound (~0.5 s CPU per test), ~1.5 min locally on four workers per AGENTS.md, PR CI sharded; runner wall clock unknown.

## Authoring verification

2026-10-22: authored interactively in a control worktree cut from origin/main, from a read-only inspection of atc main `1bcb0963f71560d223acdacc18d4caa1b2b88401`; control gates run before the commit.
