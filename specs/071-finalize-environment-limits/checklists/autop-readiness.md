# Autop readiness checklist: Epic finalize proceeds past environment limits and reads the epic from its packet

Generated 2026-11-10 after tasks.md and analysis.md. One epic in `autop-dev/atc`; three stories: US1 (runner), US2 (atc), US3 (runner, blocked by US2).

- [x] CHK001 — spec.md contains zero `[NEEDS CLARIFICATION]` markers (ten authoring defaults recorded in §Clarifications and `DECISIONS.md`). [Completeness, Spec]
- [x] CHK002 — Each story is independently testable and shippable as one PR into its repository's `epic/071-finalize-environment-limits`: US1 (prompt text, `tests/test_pr_flows.py`), US2 (packet builder, protocol, fakes), US3 (prompt text, executor pass-through, protocol). [Coverage, Spec §User Scenarios]
- [x] CHK003 — FR-001…FR-016 each appear in at least one Given/When/Then scenario (analysis.md §Coverage). [Coverage, Spec §Requirements]
- [x] CHK004 — S1.1…S1.7, S2.1…S2.6, S3.1…S3.7 each map to a named test task tagged `[USn]` (tasks.md coverage lines). [Coverage, Tasks]
- [x] CHK005 — Every task names its exact file path(s), with line references into the inspected commits. [Clarity, Tasks]
- [x] CHK006 — 7 / 9 / 8 tasks and upper bounds 65 / 37 / 41 changed code lines. [Scope, Tasks]
- [x] CHK007 — No Foundational phase; the shared contract is a document (`contracts/epic-finalize-packet.md`), and US3 is explicitly blocked by US2. [Consistency, Tasks]
- [x] CHK008 — plan.md §Contracts names the packet keys, the protocol constant, the prompt changes and their consumers (every finalize builder path; the executor; the release approver; the unchanged merge guard). [Completeness, Plan]
- [x] CHK009 — The constitution's invariants hold: no new query path; redaction before the packet and a second clip on the runner; no token moves; caps, holds and publication verification unchanged; protocol bumped in both repositories; semantic change dated in `DECISIONS.md` (plan.md §Constitution Check). [Consistency, Constitution]
- [x] CHK010 — spec.md + plan.md + tasks.md + the contract give an implementer every constant, sentence, bound, line reference and test name; no chat context needed. [Clarity, Gap]
- [x] CHK011 — Per-file estimate ranges with evidence in tasks.md §Story size budgets; combined upper bounds 65 / 37 / 41 ≤ 300, counting added + deleted production lines and excluding comments, docs and tests; each issue body carries its bound. [Scope, Tasks, Issue]
- [x] CHK012 — Not oversized; the work is split by outcome and repository with the contract and blocker explicit. [Coverage, Spec, Dependencies]
- [x] CHK013 — Gates and observed runtime recorded in tasks.md and plan.md (runner pytest ≈ 8 min Linux / 26–30 min Mac; atc pytest ≈ 1.5 min local / 5–6 min CI shards; ruff, shellcheck, compose seconds) with implementation, review and publication headroom inside the 3600 s deadline; no gate skipped, no timeout raised. [Feasibility, Plan, Issue]
- [x] CHK014 — Every issue body is under its ceiling (4,096 bytes story, 6,144 bytes epic; spec 067), measured with `wc -c` on the assembled files. [Issue]
