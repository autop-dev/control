# Specification Analysis Report: 042 issue-authoring chat

Run 2026-10-11 after `/speckit-tasks`, read-only over spec.md, plan.md,
tasks.md and the constitution (v1.1.2). Scripted checks: every FR-001 …
FR-066 is tagged by at least one acceptance scenario; every `[Sn.m]` tag in
the requirements names an existing scenario; 13 stories, 102 tasks, every
story 4–11 tasks, every story has tasks; zero `[NEEDS CLARIFICATION]`.

| ID | Category | Severity | Location(s) | Summary | Resolution |
|----|----------|----------|-------------|---------|------------|
| U1 | Underspecification | MEDIUM | tasks.md T049 | `NEW_WORK` membership of the filing kinds was left to the implementer | Decided: included (a paused project files nothing; actions wait for resume, as `retro_file`). tasks.md edited. |
| I1 | Inconsistency | LOW | plan.md §US7 item 3 vs tasks.md T076/T085 | Plan hedged on which story registers the session route | Plan edited: US7 registers the list route, US8 the session route. |
| I2 | Terminology | LOW | spec.md, contracts | "session" (data, API) vs "conversation" (console copy) | Intentional: the console says "conversation" to people; code and API say `session`. Recorded here; no change. |
| C1 | Coverage | LOW | SC-003 (5 s visibility) | A latency criterion needs a test | Covered by T087 ("reply within one poll" against the mock) and quickstart §3 on staging. |
| C2 | Coverage | LOW | SC-004 (no secret escapes) | Needs test tasks on both sides | T043 (canary routes), T035 (packet), T068/T070 (outcome), T057 (`redaction_would_alter`). |
| A1 | Ambiguity | LOW | spec.md US8.2 "within 5 seconds of the turn settling" | Depends on the 3 s poll plus request time | Acceptable: 3 s poll + one request < 5 s; the spec names both numbers. |
| D1 | Dependency | LOW | tasks.md US7 "Depends on: none inside the console" | US7's pages 404 against a plane without US11 | The release order (atc before web) prevents it; noted in plan §Rollout. |

**Constitution alignment**: no conflict. I (tenancy): every new store function and route is workspace-scoped (T002, T003, T038–T040, T042). II (credentials): the plane runs no model; the runner's token is the per-job Coder token for the control repository and the shims refuse filing (T063–T065); the plane files with the ATC token in outbox actions (T047–T048); the canary suite is extended (T043). III (durable, fenced): transitions and audit events share a transaction (T003); actions are fenced by `claim_current` and reconciled by marker (T047); job leases are unchanged. IV (intake): CSRF/Origin on every mutating route (T038–T040, T042); bounded sizes everywhere. V (contracts): protocol 19 on both sides in one story (T014–T021); flow names, labels, epic semantics preserved; the route default change is F042-4. VI (release boundaries): fakes and disposable databases only; the runner release consequence is stated in its PR (T071).

**Coverage summary**: 66/66 requirements tagged by scenarios; 13/13 stories with a named test task per scenario (T005, T012, T019–T020, T025–T026, T035, T042–T043, T051–T052, T057, T068–T069, T078, T087, T096, T102); 0 unmapped tasks (the self-review, gates and PR tasks belong to their story and change no file by design).

**Metrics**: requirements 66 · success criteria 7 · tasks 102 · coverage 100% · ambiguity findings 1 (accepted) · duplication 0 · critical 0.

**Next actions**: none blocking; proceed to the readiness checklist and filing.
