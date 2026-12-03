# Specification Analysis Report

Reviewed 2026-11-09 after task generation; re-reviewed 2026-11-10 after the operator's revision (job visibility, attached member runners, project runner list). Scope: spec.md, plan.md, tasks.md, research.md, data-model.md, contracts/member-access.md, constitution. Requirements-quality review, not implementation validation.

## Findings and resolution

| ID | Severity | Finding | Resolution |
|---|---|---|---|
| A1 | HIGH | `patch_project` re-verifies organisation ownership with the acting tenant's login; `_owner_installation` records the acting tenant's role before raising. A member widening `repo_ids` or setting `board_number` would record a non-admin role on the owner's organisation and pause the project. | FR-010: `Scope.owner_login` for the refresh, `board_number` 403 for members before any GitHub read; S3.4 asserts which login the fake saw. |
| A2 | HIGH | A viewer who is also a member would need a precedence rule in every filtered handler. | Mutual exclusion at grant time in both stores (FR-005, S1.3, S4.2). |
| A3 | HIGH | Listing all tenants as candidates lets any owner enumerate every account; listing all admissions leaks as soon as a second administrator exists. | FR-006: candidates = admissions by the requesting owner, minus the owner; S4.1. |
| A4 | HIGH | The console calls `/orgs` and `/runners` on Overview and `orgs` on a waiting project for every role; a member would collect 403 banners. | FR-013, T603/T604; S6.2 asserts the recorded requests. |
| A5 | HIGH (2026-11-10) | A shadow whose policy is the union of its projects' repositories includes the shared control repository, so a plain repository filter would offer a member's runner another project's control-repository job. | `claim_next(project_ids=…)` predicate, `prepare_repo` excepted (addressed by `packet.runner_id`); S9.2 uses a B job on the control repo; DECISIONS. |
| A6 | HIGH (2026-11-10) | Every `/api/runner/v1` handler builds its stores from the credential's workspace; a shadow's lease lives in the project's workspace, so heartbeat/events/finish/token would 404 or, worse, be looked up in the wrong workspace. | `_lease_identity` resolves the lease's workspace and verifies the lease's runner is the source or one of its shadows (FR-018, T904, S9.2). |
| A7 | HIGH (2026-11-10) | `claim_next` counts held leases per (workspace, runner); a runner with one shadow could hold one lease per workspace against `max_concurrent_jobs = 1`. | `peer_runner_ids` and a held count over `l.runner_id = ANY(%s)` without the workspace filter (runner ids are UUIDs); S9.2. |
| A8 | HIGH (2026-11-10) | The event stream re-validates workspace access per poll (047) but not the job's project; a member removed from the project would keep receiving events until the stream ended. | `_stream_access_current` gains the project test for members (FR-013, T304, S3.4). |
| A9 | MEDIUM | `upsert_tenant` and the grant both create the tenant; a race could leave two default workspaces or a lost waitlist row. | FR-003 locks the row `FOR UPDATE`, `ON CONFLICT DO NOTHING`, partial-unique default workspace; S2.3. |
| A10 | MEDIUM | `/sweeps` without `project_id` cannot be filtered by `sweeps.history`. | FR-009: 403 for members; the console's only caller passes one. |
| A11 | MEDIUM | Non-admin on `/api/v1/admin/*`: 403 would reveal the surface; the console needs to know whether to show the page. | FR-001: 404 for others, `platform_admin` on `/me`. |
| A12 | MEDIUM | The hard-coded login is mutable. | Operator decision recorded twice with the trade-off and mitigation. |
| A13 | MEDIUM (2026-11-10) | After a shadow clones an owner repository, the member runner's next `register` reports a clone outside its own workspace's permitted set and would be audited as "outside policy" at every registration. | FR-018: shadow-matched names are subtracted from the source's `ignored_repos`; S9.1 asserts no such audit. |
| A14 | MEDIUM (2026-11-10) | Owner mutations on a shadow row (PATCH, re-enroll, drain, control, revoke) would act on a row with no credential or would drain the member's machine from the owner's console. | FR-018/FR-021: 409 "detach instead"; US11 hides the controls; S9.4, S11.1. |
| A15 | MEDIUM (2026-11-10) | A member's attach picker must not read the owner workspace's `/runners` (403 and a leak); it needs the member's own runners. | FR-020: the picker reads `runners(ws)` for the member's owned workspaces from `me.workspaces`; S11.2. |
| A16 | MEDIUM (2026-11-10) | Detaching while a job is leased: the shadow row disappears and the lease's heartbeat can no longer resolve. | Recorded consequence: the lease expires and recovers by policy as a revoked runner's (FR-017, §Edge Cases, DECISIONS); no graceful hand-back in scope. |
| A17 | MEDIUM | The OpenAPI snapshot test fails in any atc story that adds routes; web's fixture must match. | T204/T403/T1003 regenerate; T505/T704/T1105 copy. |
| A18 | LOW | An admitted account that never signs in has a stale login/name. | §Edge Cases; refreshed at first sign-in. |
| A19 | LOW | A "decline" button would re-insert on the next attempt. | Out of scope (DECISIONS). |
| A20 | LOW | A member's last membership revoked leaves a selected workspace that no longer resolves. | 047's access refresh handles it. |
| A21 | LOW (2026-11-10) | Shadow name `carol/macmini` can collide with an existing runner name in the owner's workspace (`UNIQUE (workspace_id, name)`). | Numeric suffix (FR-017, §Edge Cases). |
| A22 | LOW (2026-11-10) | Does the runner package need a change (protocol bump)? | No: the runner never compares `packet.runner_id` with its own id (research.md); register/claim/lease/token shapes unchanged; FR-015/FR-018, T910 keeps `test_runner_protocol.py` unchanged. |

All findings resolved; no constitution amendment needed (I: `workspace_id` on every new relation, the shadow is a row of the project's workspace; II: no new credential, per-job tokens unchanged; IV: explicit allowlists, CSRF intact; V: no wire change).

## Coverage

| Requirement | Scenarios | Tasks |
|---|---|---|
| FR-001 administrator constant, `/me` flag, 404 | S2.1, S2.4 | T202, T203, T206, T209 |
| FR-002 waitlist listing | S2.1 | T201, T203, T206 |
| FR-003 grant transaction | S2.2, S2.3 | T201, T203, T207, T208 |
| FR-004 admitted sign-in | S2.2 | T205, T207 |
| FR-005 membership rows, audit, refusals, revoke detaches | S1.1–S1.4, S4.2, S4.3, S8.4 | T101–T104, T106–T108, T405, T406, T804, T808 |
| FR-006 candidates | S4.1 | T101, T401, T404 |
| FR-007 role resolution, projects, owner_login | S1.1, S3.1 | T102, T103, T302, T105, T306 |
| FR-008 allowed member routes, binding, filtered reads | S3.1, S3.2, S10.4 | T301–T304, T306, T307, T1002 |
| FR-009 denied member routes | S3.3 | T301–T304, T308 |
| FR-010 owner identity | S3.4 | T303, T309 |
| FR-011 members routes | S4.1–S4.4 | T402, T403, T404–T407 |
| FR-012 waitlist page | S5.1–S5.4 | T501–T504, T506–T509 |
| FR-013 member role in console, filtered views, stream re-check | S3.4, S6.1–S6.3 | T304, T309, T601–T604, T606–T608 |
| FR-014 members section | S7.1–S7.3 | T701–T703, T706–T708 |
| FR-015 unchanged behaviour, no runner change | S1.4, S2.4, S3.4, S4.4, S6.3, S10.4 | T108, T209, T309, T407, T608, T910, T1007 |
| FR-016 keyboard and viewports | S5.4, S6.4, S7.4, S11.4 | T509, T609, T709, T1109 |
| FR-017 attachments and shadow rows | S8.1–S8.4, S10.2, S10.3 | T801–T804, T805–T808, T1005, T1006 |
| FR-018 shadow claim/lease/token path, console guards | S9.1–S9.4 | T901–T905, T906–T909 |
| FR-019 project runners routes, serving list | S8.4, S9.3, S10.1–S10.4 | T803, T1001–T1003, T1004–T1007 |
| FR-020 project runners UI, read-only attached runners | S11.1–S11.3 | T1101–T1105, T1106–T1108 |
| FR-021 isolation of member runner and owner | S9.4 | T905, T909 |

Every FR has at least one scenario; every scenario has one named test task; every story has ≤ 12 tasks and an upper bound ≤ 300.
