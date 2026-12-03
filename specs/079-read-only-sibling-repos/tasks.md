# Tasks: Operator-declared read-only sibling repositories for Autop jobs

**Delivery:** epic in `autop-dev/atc`. Integration repositories atc and
runner (`epic/079-read-only-sibling-repos`); `autop-dev/web` is direct (US6
targets `main`). No Foundational phase. Blockers: US2 ← US1, US4 ← US3,
US5 ← US4.

## Story size budget

Added + deleted nonblank production lines, excluding comments, docstrings,
docs and tests. Against atc `8e99882`, runner `05884b7`, web `fe6765a`.

| Story | File | Estimate | Evidence / assumptions |
|---|---|---:|---|
| US1 | atc/projectconfig/__init__.py | 35–55 | key, field, accessor, value checks, `validate(repos=)` membership |
| US1 | atc/api/v1.py | 10–25 | resolve repo names for create (:468) and patch (:508) |
| US1 | atc/flows/read_repos.py (new) | 40–60 | filter, id/default branch lookup, epic branch check, `apply` |
| US1 | 6 builders (implement, issue_mention, pr_jobs, review ×2, epic) | 12–25 | 2–4 lines each |
| US1 | atc/protocol.py | 2–3 | `PROTOCOL_MAX`, `READ_REPOS` |
| US2 | atc/api/runner_v1.py | 10–20 | body field, permissions choice, audit detail |
| US2 | atc/store/leases.py | 20–35 | `read_repo` branch mirroring audit (:621-635) |
| US3 | credentials/env.py | 3–6 | `useHttpPath`, names env |
| US3 | credentials/git_helper.py | 15–25 | path parse and selection |
| US3 | credentials/broker.py | 20–35 | request parse, read set, `recv(256)` |
| US3 | client.py | 3–6 | `read_repo` body |
| US3 | credentials/gh_wrapper.py | 20–35 | `-R`/`--repo`/`gh api repos/` target |
| US3 | protocol.py | 1–2 | `PROTOCOL_MAX` |
| US4 | executor/read_repos.py (new) + audit.py refactor | 70–110 | checkout, lock, remove, sweep; audit switches to shared helpers |
| US4 | implement, issue_mention, fixes, address_review | 25–45 | try/finally, broker arg, env |
| US4 | executor/reap.py | 3–8 | call `sweep_orphans` |
| US4 | executor/prompts.py (+ prompt builders of fixes/address/issue_mention) | 20–35 | section helper, two wording changes |
| US5 | review.py, pre_review.py, epic.py | 25–45 | wiring and prompt section |
| US5 | executor/epic.py wording | 8–15 | `TOKEN_SCOPE`, `ENVIRONMENT_LIMIT_GATE` |
| US6 | web/src/pages/ProjectSettings.tsx | 1–3 | `CONFIG_KEYS` |

Upper bounds (estimate; limit 300 each): US1 ≤ 170, US2 ≤ 55, US3 ≤ 110,
US4 ≤ 200, US5 ≤ 60, US6 ≤ 3. Excluded test work ≈ 250 (atc), ≈ 450 (runner).

## Phase 1: User Story 1 — The operator declares read repositories and the plane freezes them into job packets (P1)

- [ ] T101 [US1] `atc/projectconfig/__init__.py`: `read_repos` key, field, `read_repos_for`, value checks, `validate(..., repos=)` membership. [FR-001, FR-002]
- [ ] T102 [US1] `atc/api/v1.py`: pass project repository names to `validate` on create and patch. [FR-002]
- [ ] T103 [US1] `atc/flows/read_repos.py`: `for_packet` (membership filter, id, ref rule, fail closed) and `apply` (key + `min_protocol`). [FR-003, FR-004, FR-005]
- [ ] T104 [US1] Call `read_repos` in `flows/implement.py`, `issue_mention.py`, `pr_jobs.py`, `review.py` (pr_review, pre_review), `epic.py` (finalize). [FR-003]
- [ ] T105 [US1] `atc/protocol.py`: history line, `PROTOCOL_MAX = 32`, `READ_REPOS = 32`. [FR-006]
- [ ] T106 [US1] `tests/test_projectconfig*.py`: valid map accepted (S1.1); outside-org, non-project, self, duplicate, >5, non-list refused with named message (S1.2); API create/patch 422 leaves config unchanged.
- [ ] T107 [US1] `tests/test_read_repos_packets.py` (new): epic branch present → epic ref (S1.3); absent / non-epic base → default branch (S1.4); non-404 GitHub error fails the build; removed target filtered; audit/arbitration/authoring packets lack the key (S1.6); one builder per listed kind carries the key.
- [ ] T108 [US1] `tests/test_runner_protocol.py`: max 32, `READ_REPOS == 32`; a `read_repos` packet is not offered at 31 and is at 32; a packet without it keeps today's `min_protocol` (S1.5).

## Phase 2: User Story 2 — The token endpoint mints a read-only token for a frozen read repository (P1)

- [ ] T201 [US2] `atc/api/runner_v1.py`: `TokenBody.read_repo`, read-only permissions, audit detail. [FR-007, FR-008]
- [ ] T202 [US2] `atc/store/leases.py` `publishing_scope`: `read_repo` branch against the stored packet, protocol ≥ 32, existing checks for that id, both-selectors refusal. [FR-007, FR-009]
- [ ] T203 [US2] `tests/test_read_repo_tokens.py` (new, modelled on `test_audit_tokens.py`): mint is single-repo and all-read, `fresh`, audit row without the token (S2.1); undeclared, non-project, cross-org and body-only repos 422 with nothing minted (S2.2); parametrized lease/epoch/paused/ownership/removed/uninstalled/transferred/old-protocol refusals (S2.3).
- [ ] T204 [US2] `tests/test_runner_protocol.py` (:966-1052): the existing job-repo token assertions unchanged without `read_repo`; `audit_repo` + `read_repo` is 422 (S2.4).

## Phase 3: User Story 3 — The runner's credentials select a token by repository path (P1)

- [ ] T301 [US3] `autop_runner/credentials/env.py`: `useHttpPath=true`, read names env. [FR-010]
- [ ] T302 [US3] `autop_runner/credentials/git_helper.py`: path selection. [FR-011]
- [ ] T303 [US3] `autop_runner/credentials/broker.py` and `autop_runner/client.py`: `token <repo>`, read set, `recv(256)`, `read_repo` body. [FR-012, FR-013]
- [ ] T304 [US3] `autop_runner/credentials/gh_wrapper.py`: `-R`/`--repo`/`--repo=`/`gh api repos/` selection. [FR-014]
- [ ] T305 [US3] `autop_runner/protocol.py`: history line, `PROTOCOL_MAX = 32`. [FR-006]
- [ ] T306 [US3] `tests/test_credentials.py`: env sets `useHttpPath=true` (S3.1); helper returns job token for the job path and for a request without path, read token for `org/api` and `org/api.git` with one plane call each and no cache (S3.2); undeclared paths get nothing and no plane call (S3.3); push to a read repo refused by the guard (S3.4); gh wrapper forms and fallback (S3.5).
- [ ] T307 [US3] `tests/test_protocol.py` and `tests/test_client*.py`: max 32; `read_repo` only sent when given (S3.6).

## Phase 4: User Story 4 — Coding jobs get fresh read-only checkouts of their read repositories (P1)

- [ ] T401 [US4] `autop_runner/executor/read_repos.py` (new) and `executor/audit.py`: shared fetch/verify/detached-add/remove; `checkouts` context manager with job lock; `sweep_orphans`. [FR-015, FR-016, FR-019, FR-020]
- [ ] T402 [US4] `executor/implement.py`, `issue_mention.py`, `fixes.py`, `address_review.py`: wrap with `checkouts`, pass the read set to `TokenBroker`, add env. [FR-015, FR-017, FR-021]
- [ ] T403 [US4] `executor/reap.py`: call `sweep_orphans` for the reaped repository. [FR-019]
- [ ] T404 [US4] `executor/prompts.py` and the fixes/address/issue-mention prompt builders: "Read-only repositories" section; `implement_contract` and `HUMAN_INTERVENTION_POLICY` wording. [FR-018, FR-022]
- [ ] T405 [US4] `tests/test_read_repos.py` (new, real git in tmp dirs, fake broker): detached at the fetched sha; base clone tree, index, `HEAD` and a planted `MERGE_HEAD` unchanged (S4.1); env JSON and `AUTOP_READ_REPO_API` (S4.2); removed on success, failure and exception; orphan with a free lock swept, a held lock kept (S4.3); missing clone and refused fetch fail before the agent with the repo named and no worktree left (S4.4).
- [ ] T406 [US4] `tests/test_implement*.py` / `test_fixes*.py`: a `read_repos` packet runs the fake agent with the env and prompt section; a packet without it is unchanged (S4.2, S4.5).
- [ ] T407 [US4] Update `tests/test_implement_pre_review.py:674` and `tests/test_implementation_hold.py:82` to the FR-022 wording (S4.6).

## Phase 5: User Story 5 — Review and finalize jobs get the same read checkouts (P2)

- [ ] T501 [US5] `executor/review.py`, `executor/pre_review.py`, `executor/epic.py`: `checkouts`, broker read set, env, prompt section. [FR-015–FR-021]
- [ ] T502 [US5] `executor/epic.py`: `TOKEN_SCOPE`, `ENVIRONMENT_LIMIT_GATE` wording. [FR-022]
- [ ] T503 [US5] `tests/test_pr_flows.py` (:1699-1774): finalize prompts with and without `read_repos` (S5.2, S5.3); review and pre-review executors with `read_repos` get checkouts removed afterwards (S5.1).

## Phase 6: User Story 6 — The console lists the new key (P3)

- [ ] T601 [US6] `web/src/pages/ProjectSettings.tsx`: `CONFIG_KEYS` gains `limits` and `read_repos`. [FR-023]
- [ ] T602 [US6] Existing web lint, typecheck and build pass; if a Playwright spec asserts the key list, update it (S6.1).

Coverage: S1.1–S1.2 → T106; S1.3–S1.4, S1.6 → T107; S1.5 → T108; S2.1–S2.3 → T203; S2.4 → T204; S3.1–S3.5 → T306; S3.6 → T307; S4.1–S4.4 → T405; S4.2, S4.5 → T406; S4.6 → T407; S5.1–S5.3 → T503; S6.1 → T602.
