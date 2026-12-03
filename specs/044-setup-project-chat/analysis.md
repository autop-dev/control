# Specification Analysis Report: 044 project setup in the console chat

Run 2026-10-11 after `/speckit-tasks`, read-only over spec.md, plan.md,
tasks.md and the constitution (v1.1.2). Scripted checks: every FR-001 …
FR-056 is tagged by at least one acceptance scenario; every `[Sn.m]` tag in
the requirements names an existing scenario; 11 stories, 80 tasks, every story
3–11 tasks, every story has tasks; zero `[NEEDS CLARIFICATION]`.

| ID | Category | Severity | Location(s) | Summary | Resolution |
|----|----------|----------|-------------|---------|------------|
| I1 | Inconsistency | HIGH | spec.md S4.1/FR-020 vs runner `gitops.prepare_worktree` | The spec said "default branch's fetched tip" and "no fetch"; `prepare_worktree` fetches when `origin/<base>` is absent, which fails without a credential | spec, plan, tasks (T036) and research edited: cut from the existing `origin/<default>` reference verified first; a clone without it is "not prepared"; no fetch, no freshen. |
| U1 | Underspecification | MEDIUM | spec.md S2.3 "each one's clone expectation" | A vague phrase in the packet list | Removed; the runner resolves clones itself (S4.1). |
| D1 | Dependency | MEDIUM | tasks.md US2, US5, US6, US7, US10 | Stories import spec 042 modules that are unreleased | Every such story is blocked on US11 (the branch refresh) and on the 042 story it imports; US1 and US9 are not (F044-12). |
| I2 | Terminology | LOW | spec.md, contracts, data-model.md | "write plan" (contract), `plan` (API field), the `proposal` jsonb slot (storage) | Intentional: the slot is 042's column reused by kind; the API and the card say `plan`. Recorded; no change. |
| C1 | Coverage | LOW | SC-002 (runner-verified commands) | Needs tests on both sides | T039/T040 (executor runs and attaches `verification`; nothing committed), T046 (plane validation), T074 (card marks). |
| C2 | Coverage | LOW | SC-004 (no secret escapes) | Needs test tasks on both sides | T005/T006 (facts route, canaries), T025 (packet), T039 (environment, outcome), T055 (actions, token narrowing). |
| C3 | Coverage | LOW | SC-005 (idempotent writes) | Needs a rerun test | T055 (rerun → no duplicate; crash between branch and PR → reuse). |
| A1 | Ambiguity | LOW | spec.md S1.2 "repositories beyond the fortieth (by name)" | Ordering of the cap | `_repos` orders by `lower(full_name)` (workspace.py 338); the cap follows that order. Acceptable; T003 names the order. |
| N1 | Numbering | LOW | contracts/protocol-setup-turn.md "21" | Protocol numbers depend on merge order | The contract states the renumbering rule and T023/T024 record the number taken; precedent in `protocol.py`. |

**Constitution alignment**: no conflict. I (tenancy): facts, kind, plans and actions are workspace-scoped through the store and `_Context` (T003, T004, T020, T045, T052). II (credentials): the plane runs no model; a setup turn has no credential at all (T036, T039); labels use the ATC token and commits/PRs a narrowed fresh Coder token (T051, T052, T055); login state is four words (T003, T005); the canary suite is extended (T006). III (durable, fenced): 042's transitions share a transaction with their audit event; every write is an outbox action fenced by `claim_current` and reconciled before writing (T052, T055). IV (intake): CSRF/Origin on confirm/discard unchanged (T047); the allow-list and caps are enforced on both sides (T030, T043); command output never leaves the runner (T037). V (contracts): the protocol rises in both repositories in one story (T023, T024); no flow name, label or board semantics change; F044-7 records the route reuse. VI (release boundaries): fakes and disposable databases only; the runner release consequence is stated in its PR (T042); the only operator step is US11.

**Coverage summary**: 56/56 requirements tagged by scenarios; 11/11 stories with a named test task per scenario (T005–T006, T025–T026, T031, T039–T040, T046–T047, T055, T065, T074, T014, T080, T017); 0 unmapped tasks (the self-review, gates and PR tasks belong to their story and change no file by design).

**Metrics**: requirements 56 · success criteria 6 · tasks 80 · coverage 100% · ambiguity findings 1 (accepted) · duplication 0 · critical 0.

**Next actions**: none blocking; proceed to the readiness checklist and filing.
