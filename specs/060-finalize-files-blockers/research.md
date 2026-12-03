# Research: Finalize files the defects it finds

Inspected read-only on 2026-11-05: `autop-dev/atc` main `4909339c0209c3d4fb0a81b81cad6137bebd35af`, `autop-dev/runner` main `4bb009328f1a9bfbbb55c8110cabf0ad0c780877` (0.2.29), `autop-dev/web` main `b956574c`, `autop-dev/skills` main `8877f884`.

## 1. How a finalize ends today

- Runner `autop_runner/executor/epic.py`: `build_prompt` ends with "If a gate cannot go green, stop and explain." plus `SIBLING_READ_GATE` (R031), `CONTAINER_RUNTIME_GATE` (R037), `HUMAN_ONLY_CHECK` (R041); with a declared-gates block (spec 059) the stop sentence is the block's. `execute`: after the agent, `publication.pr_for_branch` → a PR (publish path), `None` → `publication.publication_failure(outcome, repo, None, saved=…)` with "— the agent said: <≤ 400 chars>", or a lookup failure. `_preserve_local_work` pushes `attempt-preserve/<branch>-<sha12>` when HEAD moved or the tree is dirty (spec 059 US2). `report_run(outcome, cap=…, pr=…, issue=…, branch=…, detached=…, **facts)` → `Outcome(state, {"run": to_wire(), **facts})`.
- Wire: `TerminalBody.outcome` is a schema-less dict (`api/runner_v1.py:547`), redacted by `redact()` (`MAX_STRING` 8,192, `MAX_ITEMS` 200) before `LeaseStore.finish(..., settle=outcomes.settle_hook)`. Adding a fact key is a wire-message change by the workspace rule (protocol bump) but no schema change.
- Plane `atc/flows/outcomes.py` `_epic_finalize` (:888): `run.ok and pr` → `deploy_gate.reconcile`, label, `published` (link, ready, card), `single_release`; `run.ok` → `counters.reset(epic_key)`; else (not cancelled) `record_last_failure(epic_key, run.result, preserved_branch)`; `finish_run(run, cap)` → `succeeded`/`failed`/`exhausted` with a 120-char note. `on_claim` (:319) bumps the charged key (`epicfinal:` via `epic.counter_key`: `epicfinal:{repo}#{n}` or `epicfinal:{repo}<{epic_repo}#{n}` for a per-target release) and stores `charged` on the claim event; `settle_hook` (:1278) passes it to the handler. `counters.refund(conn, ws, pid, key, charged)` (store/counters.py:68) undoes one charge only if nobody charged since.
- The cap: `gates.check` (`epic_finalize`, gates.py:150) stops at `MAX_FIX_ATTEMPTS = 2` with `epic-finalize-retry-cap`, quoting `last_failure`. `epic.reset_finalize_counters` (epic.py) deletes every `epicfinal:` key of the epic; `intake.resume_epic_finalize` (intake.py:475) calls it when a person with write access removes `needs-human`.

## 2. Structured outputs the runner already returns

- `executor/ci_verdict.py` (spec 020): a worktree file `.autop/ci_verdict.json` — `clear` before the run, `read` after it (lstat, `tracked` fail-closed check via `git ls-files --cached`, `_load` through a directory fd with `O_NOFOLLOW`, `MAX_BYTES` 65,536, then `clear`), vocabulary/shape validation with `invalid: <reason>` strings, `redact_text` + caps; `instructions()` is the prompt paragraph. The plane re-validates (`ci_rerun.validate`). This is the model for the findings file.
- `executor/human_followups.py` (spec 023): `parse_followups` validates the analyst's final message as JSON (exact field set, caps, repo allow-list, redaction, size ≤ `MAX_JSON_BYTES`), "never a partial list". The plane's `human_followup_results.validate` repeats it and `settle` plans one action per identity in its own group.
- `executor/audit_findings.py` (spec 035): `fingerprint(repo, category, rule, path)` recomputed on both sides; `atc/flows/audit_actions.py` dedups filings by an `Audit-finding: <fp>` body line (`_classify`, `existing`), a per-fingerprint advisory lock (`_filing_lock`) and "a closed match is the regression's predecessor".

## 3. Plane-side issue filing with links

- `atc/authoring_actions.py` (spec 042): `issue` creates with labels after a marker lookup (`_find`), saves number/node (`save_progress`) before `_card` (board `meta`, `issue_board_item`/`add_item`, `set_status` Todo, `set_single_select` Priority); `_links` (:352) adds the native sub-issue (`refs.add_sub_issue`, 422 tolerated when the parent already holds it), native blocked-by (`issues.blocked_by` read first, `issues.add_blocked_by`), and `_blocked_by_lines` (:501) appends missing `Blocked-by:` lines to a body with digest bookkeeping and edit-history recovery. Every write is fenced (`_fence` → `store.claim_current`).
- `atc/human_followup_task.py` (spec 023): `_text` neutralises model text (`redact_text`, `<!--`, `@`, `Blocked-by:` lines via zero-width space), `find` lists all-state issues for the marker and refuses an unreadable listing, `CREATE_LEASE_LEFT_SECONDS = 120`, `hold_claim` for the completion's records.
- GitHub helpers: `github/issues.py` `create_issue` (:557), `edit_body` (:576), `blocked_by` (:589), `add_blocked_by` (:601), `ensure_label` (:520), `status_context(kind)` → `Autop / <kind>` (:35); `github/refs.py` `add_sub_issue` (:157); `github/reads.py` `sub_issues` (:222); `github/board.py` `meta`, `add_item`, `issue_board_item`, `set_status`, `set_single_select`.
- `actions.py` `HANDLERS` (:1100-1135): kinds `status`, `comment`, `escalate`, `release_status` (marker-addressed comment edited in place, :911), `file_issue` (title-dedup filing used by main-CI failures, :971), `card`, `board_item`. `_Context` resolves `ctx.repo` from `action.repo_id` (must be a project repo of the organisation) and exposes `org`, `board_number`, `bot`, `permissions`, `token`.

## 4. The deploy gate (the model for decision 2)

- `atc/flows/deploy_gate.py` (spec 300 / D94): record `deploy-gate:<repo>#<pr>` in `counters` evidence; `reconcile` returns `status` (kind `deploy-blockers`) + `deploy_gate_comment` actions only on change; `on_head` for `pull_request.synchronize` (`intake_pr.deploy_gate_head`, :607); `pending` read by `targetmerge._deploy_gate_pending` (:431) → `wait:deploy-blockers-pending` in `consider` (:180); `candidates`/`release_candidates` (pure) list `(epic card, repo, pr, head)` for every open final PR of an open epic, whatever the card's status. The sweep (`sweep.py:231-234`) builds `gated` from them, reads native blockers also for gated cards (`boardsnap.native_blockers(..., also=…)`), reads `states, human_tasks = boardsnap.ref_details(gh, token, refs)` and calls `_deploy_gates` (:776). `release_order.py` (spec 012) is the same shape with only a status.
- The status executor `_status` skips without `Commit statuses: write` (D45) and posts on the PR's current head when `sha` is empty.

## 5. Why the sweep re-queues finalize by itself

`boardrules.rule_finalize_epic` (:751) skips an epic with open sub-issues (unless deploy-time human tasks) and with open blockers (`blockers` from `card_blocker_refs(card, native)`: native links, else body lines); once all are closed it yields `epic_finalize` (single-repo) or `epic_release` (multi-repo, `epic_release.release` → `epic_finalize` per READY member). The filed bugs are sub-issues and blockers of the epic, so no new rule is needed. The builder's own re-check `epic.open_blocker_labels` parses only body `Blocked-by:` lines (`parse_blockers`); native links are read only by the sweep (`boardsnap.native_blockers`) — FR-017 closes that gap.

## 6. Console and skills

- web `src/pages/JobDetail.tsx`: `EXPLANATION_FIELDS = ['reason', 'note', 'error', 'headline', 'result']`, `RUN_FIELDS = ['headline', 'result']`; the outcome detail is rendered generically (`OutcomeText`). A new `run.subtype` string and a `findings` list need no component.
- `autop-dev/skills` `autop-status`: explains board/PR states; could later mention `Autop / epic-findings`. Not required for the feature to work.

## 7. The incident's artefacts

example-shop/shop-api#422 (epic, `epic/2034-shop-auth`, five repositories); finalize jobs `c58efc06-c347-4472-b89b-e30e9a8efff7`, `b92a0126-9cfe-408b-b511-053e8598d32c`; hand-filed bugs shop-web#325, storefront-web#28; shop-api#542; sibling release PRs shop-web#324, storefront-web#27 open with the defects.
