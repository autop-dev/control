# Specification Analysis Report

Reviewed 2026-11-05 after task generation. Scope: spec.md, plan.md, tasks.md, research.md, data-model.md, contracts/findings.md, constitution. Requirements-quality review, not implementation validation.

## Findings and resolution

| ID | Severity | Finding | Resolution |
|---|---|---|---|
| A1 | HIGH | A runner at 26 reporting findings to a plane below 26 would settle as a successful run with no PR: `run.ok` true, no `pr` → today's `counters.reset` and `succeeded`, nothing filed, the finalize silently "done". | Release order atc → runner (plan §Rollout, contract §Range); the field is optional so an older runner degrades to today's behaviour instead. Recorded in DECISIONS (no `min_protocol`). |
| A2 | HIGH | A finding naming a repository with no integration branch would file a bug that `implement` refuses (parent branch missing in the child's repo). | V6: the allowed set is the release set (`{job repo} ∪ packet.release_repos`), whose members have the branch by construction; the whole report is rejected otherwise (FR-005, S1.2). |
| A3 | HIGH | Refunding by `counters.reset` would forgive an earlier real failure and let findings rounds extend the finalize cap indefinitely. | FR-006 uses `counters.refund(charged)` (undo one charge, only if nobody charged since) and never resets; S1.1 asserts the counter value; the separate rounds counter caps findings at 3 (FR-007). |
| A4 | HIGH | Two finalize jobs of one multi-repository epic can report the same defect in the same minute and both find no issue. | The fingerprint is the action's group and dedup key (FR-008) and the executor holds a per-fingerprint advisory lock from lookup to create (plan US2 step 1, `audit_actions._filing_lock` shape); edge case recorded. |
| A5 | MEDIUM | The payload originally carried a `priority` the settle cannot know (the finalize packet has no epic labels). | Contract and FR-008 amended: no priority in the payload; the executor reads the epic's labels (it reads the epic for the body line anyway) — S2.1 asserts `P2` from the epic's label. |
| A6 | MEDIUM | The rounds key must be identical from every release repository's finalize and from `reset_finalize_counters` (which receives the repo name as given). | Key is the lowercased epic reference everywhere (FR-007, data-model, T105 `repo.lower()`). |
| A7 | MEDIUM | The builder's execution-time blocker check (`epic.open_blocker_labels`) parses only body lines; a filing whose body-line step failed but whose native link landed would be invisible to a webhook- or console-triggered finalize. | FR-017 / US3 T305: the builder reads native blockers too, fail closed; the filing writes both (FR-012). |
| A8 | MEDIUM | The epic-comment dedup key was written as `job:<id>:findings`; `Plan.add` actually keys `job:<id>:settle:<attempt>:<name>`. | data-model and FR-008 say "through `Plan.add`, deduplicated per job"; the contract names the call. |
| A9 | LOW | Pinning the epic's `Spec:` on a bug would make the reviewer review the fix against story scenarios that do not describe the defect. | No `Spec:` line; `## Acceptance criteria` built from the finding (FR-011, DECISIONS). |
| A10 | LOW | A model could forge `Integration branch:`, `Spec:`, `Finding:` or `Blocked-by:` lines inside a finding's text. | `_text` neutralises those line starts, mentions and `<!--` (FR-011, S2.5; contract §Bug issue). |
| A11 | LOW | A findings gate that re-posts on every sweep would spam statuses. | FR-014: record versioning; actions only on a state/refs/head change (S3.3 "a further unchanged sweep writes nothing"). |
| A12 | LOW | The runner's `repo` canonical spelling was stated as "the project's", which the runner cannot know. | FR-002 says the packet's spelling; the plane re-resolves against the project (V6). |

All findings resolved. No constitution amendment: the finalize-contract change (a reproduced defect is a finding, not a stop) is recorded in this feature's DECISIONS.md with its rejected alternative (constitution V).

## Coverage

| Requirement | Scenarios | Tasks |
|---|---|---|
| FR-001 prompt: never fix, findings file, environmental stop kept | S4.5 | T403, T404, T407 |
| FR-002 file discipline, validation, redaction, fingerprint | S4.2, S4.3, S4.6 | T402, T403, T406 |
| FR-003 outcome shape, ignore rules, no publish | S4.1, S4.4 | T405, T407 |
| FR-004 protocol 26 both sides | S1.8 (atc), S4.7 (runner) | T101, T401, T107, T406 |
| FR-005 acceptance conditions, re-validation, whole-or-nothing | S1.1, S1.2, S1.3, S1.6 | T102, T104, T106, T107 |
| FR-006 refund, never reset | S1.1 | T103, T107 |
| FR-007 rounds, cap, reset on resume | S1.4, S1.5 | T103, T105, T107 |
| FR-008 record, filing actions, comment | S1.1, S1.7 | T103, T107 |
| FR-009 job state and note | S1.1 | T103, T107 |
| FR-010 lookup, reuse, predecessor | S2.2, S2.3 | T201, T202, T204 |
| FR-011 bug content and neutralisation | S2.1, S2.5 | T201, T204, T205 |
| FR-012 native links, body line, card | S2.1, S2.4 | T202, T204, T205 |
| FR-013 fencing, save-before-write, retries | S2.6, S2.7 | T202, T203, T205 |
| FR-014 gate record, status, comment, no-op when unchanged | S3.1, S3.3, S3.5 | T301, T306 |
| FR-015 sweep, synchronize, merge wait | S3.1, S3.2, S3.4 | T302, T303, T304, T306 |
| FR-016 unfiled counts open; unknown leaves alone | S3.6 | T301, T306 |
| FR-017 builder reads native blockers | S3.7 | T305, T307 |
| FR-018 existing re-queue, counter intact | S3.8 | T306 |
