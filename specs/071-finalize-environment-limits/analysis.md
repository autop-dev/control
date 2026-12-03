# Analysis: Epic finalize proceeds past environment limits and reads the epic from its packet

Cross-artifact check of spec.md, plan.md, tasks.md, contracts/epic-finalize-packet.md, research.md and the constitution, 2026-11-10.

## Findings

| ID | Severity | Finding | Resolution |
|---|---|---|---|
| A1 | HIGH | C88 rejected "another finalize prompt carve-out" and spec 059 FR-007/FR-008 hold the legacy finalize prompt unchanged; US1 changes it. | Recorded as a dated supersession in `DECISIONS.md` (one rule replaces three carve-outs, undeclared repositories only, declared prompt byte-identical — FR-006, S1.5, T105). The operator set this direction; the report flags it for veto. |
| A2 | HIGH | C82 rejected "the agent classifying failures as environmental (unverifiable, model-dependent)"; the rule asks the agent to recognise an environment limit. | Spec §Clarifications and FR-001/FR-003 name four classes and the after-start exclusions, and FR-002 requires the CI job name — the verifiable form the operator approved for R031/R037. `DECISIONS.md` records it. |
| A3 | MEDIUM | US3 reads fields US2 defines; the two stories are in different repositories and cannot share a PR (per-job token is repo-scoped). | `contracts/epic-finalize-packet.md` fixes names, bounds and protocol 28 for both; US3 is `Blocked-by:` US2; `Release order: atc → runner`. Mixed versions are safe (spec §Edge Cases, plan §Rollout). |
| A4 | MEDIUM | The plane's `redact_text` truncates by characters while the excerpt bound is in bytes; a naive byte cut can split a multibyte character. | FR-009 specifies a character-boundary cut (`decode(errors="ignore")` + marker); contract E2 and T205 assert valid UTF-8 at ≤ 2,048 bytes. |
| A5 | MEDIUM | `prompts._bounded` is module-private; US3 needs it for the second clip. | Same-package import (plan §US3 step 1); T305 asserts the runner's marker on a 6,000-byte excerpt (E5). |
| A6 | MEDIUM | Untrusted epic text could carry instruction-shaped lines. | Rendered only inside the labelled block (FR-013), never in the instruction line (FR-015, S3.5, T306); bounded twice; machine lines and HTML comments removed on the plane (FR-009). |
| A7 | LOW | "The run proceeds" must not let a gate nobody runs pass silently. | FR-002 keeps "a gate no workflow runs is a stop"; T104 asserts it; the release PR stays human-reviewed and its approver reads `Gates not run locally`. |
| A8 | LOW | Skipped-for-missing-service tests are neither failures nor findings. | FR-004 and the fourth clarification; T103 asserts the clause. |
| A9 | LOW | Three existing runner tests name removed constants. | T103/T105 replace or rename them; `DECISIONS.md` records the rename; `tests/test_prompts.py` is the FR-007 proof (T106). |
| A10 | LOW | The epic issue in atc's `_epic` test helper has no title. | T206 adds `title=` to the helper. |

## Coverage

| Requirement | Scenarios | Tasks |
|---|---|---|
| FR-001 environment rule, record, proceed, aggregate lanes | S1.1, S1.3, S1.6 | T101, T102, T103, T105 |
| FR-002 CI job named; gate CI does not run stops | S1.2 | T101, T104 |
| FR-003 after-start failures excluded | S1.2 | T101, T104 |
| FR-004 skipped tests recorded | S1.3 | T101, T103 |
| FR-005 constants and stop sentence removed; R041 and findings text unchanged | S1.4 | T101, T102, T103, T104, T106 |
| FR-006 declared prompt byte-identical | S1.5 | T102, T105 |
| FR-007 other flows unchanged | S1.7 | T106 |
| FR-008 both keys on every finalize packet | S2.1, S2.2 | T202, T203, T206, T207 |
| FR-009 title and excerpt shaping and bounds | S2.1, S2.3, S2.4 | T201, T202, T205 |
| FR-010 redaction | S2.3 | T202, T205 |
| FR-011 protocol 28 on the plane; `min_protocol` unchanged | S2.2, S2.5 | T203, T204, T206, T207 |
| FR-012 nothing else changes | S2.6 | T203, T208 |
| FR-013 untrusted block, title instruction, runner clip, executor pass-through | S3.1, S3.4, S3.7 | T301, T302, T303, T305, T307 |
| FR-014 scope sentences in every variant | S3.2, S3.3 | T301, T302, T306 |
| FR-015 first line and other text unchanged; title only in the block | S3.3, S3.5 | T302, T306 |
| FR-016 runner protocol 28 | S3.6 | T304, T307 |

Every scenario has a named test task tagged with its story; every task names its file; 7 + 9 + 8 tasks (≤ 12 each); upper bounds 65 / 37 / 41 lines (≤ 300 each). Constitution: PASS (plan.md §Constitution Check). No `[NEEDS CLARIFICATION]` remains. `inputs.json` declares the contract with its sha256.
