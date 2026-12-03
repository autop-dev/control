# Implementation Plan: Finalize files the defects it finds as blocking bugs

**Branch**: `060-finalize-files-blockers` | **Date**: 2026-11-05 | **Spec**: [spec.md](spec.md)
**Delivery**: one epic, four stories. **Integration branch** `epic/060-finalize-files-blockers` in `autop-dev/atc` and `autop-dev/runner`; `Integration repositories: atc, runner`; `Release order: atc → runner`.

## Summary

`epic_finalize` gets a third ending. The runner (US4) tells the agent it never fixes a defect and reads `.autop/findings.json` after the run: a valid file with no PR becomes a `run.subtype = "epic_findings"` report carrying validated, redacted, fingerprinted findings (protocol 26 on both sides, optional field). The plane (US1) re-validates the report against the epic's release set, refunds the attempt the claim charged, counts a round (cap 3, the 4th escalates `needs-human`), records the findings and plans one `file_epic_finding` action per fingerprint plus one comment on the epic. The executor (US2) files each finding as a `bug` sub-issue of the epic in the repository at fault — natively blocking the epic, with a `Blocked-by:` body line, on the board as Todo — found again by its fingerprint. The gate (US3) holds every open release PR of the epic in a repository with an open finding under a pending `Autop / epic-findings` status and one comment, modelled on the deploy gate, and makes the finalize builder honour native blockers. Closing the bugs re-queues finalize through the sweep's existing rules; nothing new re-queues anything.

## Technical Context

- **atc**: Python 3.13, FastAPI, psycopg 3, pytest with disposable PostgreSQL (`tests/world.py`, `tests/fakegithub.py` with `dependencies`, sub-issue and status routes). Settle: `atc/flows/outcomes.py` `_epic_finalize` (:888), `record_last_failure` (:937), `epic_key` (:264), `on_claim` (:319), `settle_hook` (:1278, passes `charged`), `Plan.add/escalate/flush` (:121-219). Counters: `atc/store/counters.py` `bump` (:54), `refund` (:68), `reset` (:88), `evidence`/`set_evidence` (:96/:105). Finalize build: `atc/flows/epic.py` `parse_blockers`, `open_blocker_labels`, `build_epic_finalize_job`, `counter_key`, `reset_finalize_counters`. Gate model: `atc/flows/deploy_gate.py` (`reconcile`, `on_head`, `pending`, `candidates`, `release_candidates`); consumers `atc/flows/sweep.py` (`gated` :231-234, `_deploy_gates` :776), `atc/flows/targetmerge.py` (`consider` :152, `_deploy_gate_pending` :431), `atc/flows/intake_pr.py` (`synchronize` :576, `deploy_gate_head` :607). Filing models: `atc/human_followup_task.py` (`_text`, `find`, `CREATE_LEASE_LEFT_SECONDS`, `hold_claim`), `atc/authoring_actions.py` (`_links` :352, `_card` :189, `_blocked_by_lines` :501), `atc/flows/human_followup_results.py` (`covered`, `validate`, `settle`), `atc/flows/audit_actions.py` (`_filing_lock`, predecessor rule). Executor registry: `atc/actions.py` `HANDLERS` (:1100-1135), `_release_status` (:911), `_status` (:329), `NEW_WORK`. GitHub: `github/issues.py` (`create_issue`, `edit_body`, `blocked_by`, `add_blocked_by`, `ensure_label`, `status_context`), `github/refs.py` `add_sub_issue`, `github/reads.py` `sub_issues`, `github/board.py`. Redaction: `atc/redact.py`.
- **runner**: Python 3.13, pytest, `tests/fakeplane.py`, `world.run(...)` fixture (`tests/test_pr_flows.py` :1431-1720 finalize tests). Flow: `autop_runner/executor/epic.py` (`build_prompt`, `execute`, `_preserve_local_work`), `publication.pr_for_branch`/`publication_failure`, `flowkit.report_run`, `outcome.RunOutcome`. File discipline: `executor/ci_verdict.py` (`FILE`, `path`, `tracked`, `_load`, `clear`, `read`, `instructions`). Redaction: `autop_runner/redact.py`.
- Inspected revisions: atc `4909339c0209c3d4fb0a81b81cad6137bebd35af`, runner `4bb009328f1a9bfbbb55c8110cabf0ad0c780877`.

## Constitution Check

Pre-design and post-design: PASS.

- I Tenancy: every new record is `counters` evidence scoped by workspace and project; the allowed repository set comes from the project's own repositories in its organisation (`covered`); `_Context` refuses a `repo_id` outside the project; cross-tenant ids never resolve.
- II Credentials: the ATC installation token files issues (as the authoring filing does); no token, prompt or transcript reaches a finding: every string is redacted on the runner and again on the plane, bounded, and neutralised before it reaches an issue body or comment.
- III Durable state and fencing: refund, round, record, filing plan and comment commit in the terminal transaction under the lease epoch; every GitHub write of the filing executor runs under the action's live claim with progress saved before the next write; the gate's record and its actions commit together; a retry reconciles by marker before any create.
- IV Bounded execution: a runner report cannot widen policy — the plane re-validates every field, resolves repositories itself and recomputes fingerprints; rounds are capped at 3; the finalize cap is untouched (refund, never reset); `needs-human` and `human-task` holds are respected (the epic's release stays held while labelled).
- V Versioned contracts and core semantics: `PROTOCOL_MAX` 25 → 26 in both repositories in one epic (release order atc → runner); the finalize contract ("stop and explain") changes for one cause only — a reproduced defect — and `DECISIONS.md` records it with the rejected alternative; flow names, labels and automerge rules are unchanged.
- VI Self-development: atc deploys on merge and is inert until a runner reports findings; the runner publishes on its next version bump; tests use the fakes and disposable databases.

## Design and sequence

### US1 — Accept the findings report (atc, P1, first)

1. `atc/atc/protocol.py`: `PROTOCOL_MAX = 26`; `EPIC_FINDINGS = 26` with the history line (contract §Range).
2. New `atc/atc/flows/epic_findings.py`: `MAX_FINDINGS = 10`, `MAX_FINDING_ROUNDS = 3`, `LIMITS`, `KEY_RE`, `MAX_JSON_BYTES = 32 * 1024`; `fingerprint(epic_ref, repo, key)`; `epic_ref(job)` (`packet.epic_repo` or `job.repo`, `#`, `job.number`); `allowed(conn, job)` = `{job.repo} ∪ packet.release_repos` resolved through `human_followup_results.covered`; `validate(detail, epic_ref, allowed) -> list[dict]` raising `Invalid(reason)` for V1–V11 (plane variant: `fingerprint` required and compared, over-cap rejected, exact duplicates collapsed); `rounds_key`, `record_key`; `settle(conn, plan, job, detail, charged)` per contract §Plane acceptance (refund, bump, cap, record merge keeping `issue`, `outbox.plan` per fingerprint with `rearm`, `plan.add("comment", "findings", job.number, at_repo=job.issue_repo_id, body=…)`, note); `record_filed(conn, ws, pid, epic_ref, fp, issue)` for US2; `comment_body`, `cap_reason` text builders.
3. `atc/atc/flows/outcomes.py` `_epic_finalize`: before the `run.ok and pr` branch, `if run.get("ok") and run.get("subtype") == "epic_findings" and not pr: return epic_findings.settle(conn, plan, job, detail, charged)`; a rejected report falls through the settle's own failure return (charge kept, `record_last_failure`).
4. `atc/atc/flows/epic.py` `reset_finalize_counters`: also delete `epicfindings-rounds:<repo>#<n>` (the rounds key uses the epic's own repository, so one exact delete).
5. Tests: `tests/test_epic_findings.py` (validation table V1–V11 as one parametrised test; `FINGERPRINT_EXAMPLE` literal; S1.1–S1.7 through `World.report`), `tests/test_runner_protocol.py` (S1.8).

### US2 — File each finding (atc, P1, blocked by US1)

1. New `atc/atc/epic_finding_task.py` (modelled on `human_followup_task.py`): `ACTION = "file_epic_finding"`, `LABELS` (`autop`, `bug` `d73a4a`, `P0`–`P3` from `authoring_actions.LABELS`), `marker(fp)`, `_text(value, cap)` (contract neutralisation incl. `Integration branch:`/`Spec:`/`Finding:`/`Predecessor:`/closing keywords), `normal_title`, `render(payload, predecessor)`, `find(ctx, epic_repo, epic_number, target_repo, fp, title) -> (open match | None, closed predecessor | None)` over `reads.sub_issues` (unreadable → raise, never create), `file(ctx, a)`: fence helpers (`claim_current`, `CREATE_LEASE_LEFT_SECONDS`), labels, lookup, create + `save_progress({"issue", "node_id"})`, `refs.add_sub_issue(epic_repo, epic_number, child_id)`, `issues.blocked_by(epic)` then `add_blocked_by(epic_repo, epic_number, child_id)` if missing, epic body line (read, append, `edit_body`, read back; ≤ 3 writes), board card (`board.meta`, `issue_board_item`/`add_item`, `set_status("Todo")`, `set_single_select` Priority), then in one transaction `hold_claim` + `epic_findings.record_filed` + `store.complete`. Per-fingerprint advisory lock from lookup to create (`audit_actions._xact_lock` shape) so two finalize jobs' filings of one finding never both create.
2. `atc/atc/actions.py`: `HANDLERS[epic_finding_task.ACTION] = epic_finding_task.file`; add the kind to `NEW_WORK` (a paused project files nothing new); docstring bullet.
3. Tests: `tests/test_epic_finding_task.py` S2.1–S2.7 through `World` and `actions.run_due`.

### US3 — Hold release PRs and honour native blockers (atc, P1, blocked by US1)

1. New `atc/atc/flows/findings_gate.py` (modelled on `deploy_gate.py`): `STATUS_KIND = "epic-findings"`, `MARKER`, `key(repo, pr)`, `pending(conn, ws, pid, repo, pr)`, `description(refs, unfiled)`, `comment_body(refs, unfiled)`, `refs_for(record, repo, states) -> (refs, unfiled) | None` (None when a filed bug's state is unknown), `reconcile(conn, ws, pid, *, repo_id, repo, pr, epic, refs, unfiled, head)` returning `status` + `release_status` actions only on change, `on_head(...)`.
2. `atc/atc/flows/sweep.py`: `_findings_gates(gated, states)` after `_deploy_gates`: read each gated epic's `epicfindings:` record; read states of recorded bug refs missing from `states` with `boardsnap.ref_states`; reconcile per PR in one transaction and `outbox.plan(group=f"findings-gate:{repo_id}#{pr}")`.
3. `atc/atc/flows/targetmerge.py`: `_findings_gate_pending` → `wait:epic-findings-pending`, after the deploy-gate check in `consider`.
4. `atc/atc/flows/intake_pr.py`: `findings_gate_head(w, pull)` beside `deploy_gate_head` on `synchronize`.
5. `atc/atc/flows/epic.py` `open_blocker_labels`: union the body refs with `issues.blocked_by(epic)` refs (`owner/repo#N` from each dependency's `repository_url` and `number`); an unreadable list raises → the builder's caller defers (`Rejected("blockers unreadable — finalize deferred")`).
6. Tests: `tests/test_findings_gate.py` S3.1–S3.6 and S3.8 (sweep + `targetmerge.consider` + synchronize through `World`), `tests/test_outcomes.py` S3.7 (builder refuses on a native-only blocker; unreadable list defers).

### US4 — The runner reports findings (runner, P2, blocked by US1)

1. `runner/autop_runner/protocol.py`: `PROTOCOL_MAX = 26`, `EPIC_FINDINGS = 26`, history line.
2. `runner/autop_runner/executor/ci_verdict.py`: give `path`, `tracked`, `_scratch`, `clear`, `_load` a `name: str = FILE` parameter so `epic_findings` reuses the file discipline unchanged for `.autop/findings.json`.
3. New `runner/autop_runner/executor/epic_findings.py`: `FILE = ".autop/findings.json"`, caps, `KEY_RE`, `fingerprint(epic_ref, repo, key)` (identical to atc's), `validate(doc, allowed, epic_ref) -> list | str` (V1–V11, runner variant: cut at caps, collapse exact duplicates, no `fingerprint` input), `clear(wt)`, `read(wt, allowed, epic_ref) -> (list | None, note)` (`"invalid: …"` or `""`), `instructions(repos)` — the prompt paragraph (contract §Findings file; never fix; conflicts of the merge are finalize's; environmental stop stays).
4. `runner/autop_runner/executor/epic.py` `build_prompt(..., findings_repos=())`: replace "If a gate cannot go green, stop and explain. " with "If a gate cannot go green because of a defect in the code, record it as a finding (below) instead of fixing it; if it cannot run for an environmental reason, stop and explain. " in the undeclared variant, append `epic_findings.instructions(repos)` in both variants (after `HUMAN_ONLY_CHECK`).
5. `execute`: `epic_findings.clear(wt)` before `run_flow_agent`; after it `found, note = epic_findings.read(wt, allowed, epic_ref)`; when `outcome.ok` and `lookup is None` and `found`: `outcome = RunOutcome(ok=True, subtype="epic_findings", result=…)` (keep turns/session fields via `dataclasses.replace`), `facts["findings"] = found`, skip `publication_failure`, keep `_preserve_local_work`; when `found` and a PR exists → `facts["findings_ignored"] = "PR opened"`; when not `outcome.ok` and a file existed → `"run failed"`; when `note` → `facts["findings_ignored"] = note`.
6. Tests: `tests/test_epic_findings.py` (validation table, `FINGERPRINT_EXAMPLE`, file discipline S4.2/S4.3/S4.6), `tests/test_pr_flows.py` S4.1, S4.4, S4.5 and the updated prompt assertions of the existing finalize tests.

## Contracts and consumers

- **Wire** `findings` / `findings_ignored` on the `epic_finalize` terminal report; `run.subtype = "epic_findings"` — [contracts/findings.md](contracts/findings.md), declared in `inputs.json`. Consumers: runner `epic.py`/`epic_findings.py`, atc `outcomes.py`/`epic_findings.py`. Protocol 25 → 26 in both repositories.
- **Worktree file** `.autop/findings.json` (agent → runner).
- **Outbox kind** `file_epic_finding` (payload in the contract) — new executor `epic_finding_task.file`; **existing kinds** `comment`, `escalate`, `status`, `release_status` reused with new payloads/markers.
- **Records** `epicfindings-rounds:<epic ref>`, `epicfindings:<epic ref>`, `findings-gate:<repo>#<pr>` — [data-model.md](data-model.md).
- **GitHub** label `bug`; status context `Autop / epic-findings`; comment marker `<!-- autop:epic-findings -->`; issue marker `<!-- autop:epic-finding:<fp> -->`; `Finding:`/`Predecessor:` body lines; escalation policy `epic-findings-round-cap`; merge wait reason `epic-findings-pending`. The console renders the new note, subtype and wait reason verbatim (no web change).

## Project Structure

Control: spec.md, plan.md, tasks.md, research.md, data-model.md, quickstart.md, analysis.md, DECISIONS.md, contracts/findings.md, inputs.json, checklists/.

| Story | Repo | Files |
|---|---|---|
| US1 | atc | `atc/protocol.py`, new `atc/flows/epic_findings.py`, `atc/flows/outcomes.py`, `atc/flows/epic.py`; tests |
| US2 | atc | new `atc/epic_finding_task.py`, `atc/actions.py`; tests |
| US3 | atc | new `atc/flows/findings_gate.py`, `atc/flows/sweep.py`, `atc/flows/targetmerge.py`, `atc/flows/intake_pr.py`, `atc/flows/epic.py`; tests |
| US4 | runner | `autop_runner/protocol.py`, `autop_runner/executor/ci_verdict.py`, new `autop_runner/executor/epic_findings.py`, `autop_runner/executor/epic.py`; tests |

## Verification and runtime

- atc: `ruff format --check`, `ruff check`, `pytest -v` (disposable PostgreSQL; CPU-bound, sharded in CI — memory "atc suite runtime profile"), compose config, secret-canary suite. One full run after self-review, one affected re-run after fixes.
- runner: ruff, `bash -n`/`shellcheck` (no shell change), `pytest -v` (≈ 8 min on Linux CI, 26–30 min on a Mac — a job's "Pytest gate timeout" is budget, not failure).
- Three atc stories each fit one job; the runner story's suite runtime is the known constraint and is unchanged by this feature.

## Rollout and complexity

1. Epic branch `epic/060-finalize-files-blockers` in atc and runner. US1 first; US2, US3 and US4 after it (US2 and US3 in parallel; US4 may start once US1's `FINGERPRINT_EXAMPLE` literal is on the branch).
2. Release order atc → runner: the plane understands and gates findings before any runner reports one (a plane below 26 would settle a findings report as a PR-less success).
3. After release: nothing to configure. The next epic whose finalize reproduces a defect exercises SC-001; `autop-status` may later document `Autop / epic-findings` (not a story here).

Complexity tracking: a second gate module instead of parametrising `deploy_gate` (spec 300's module and tests stay untouched; the comment reuses `release_status`, so no new executor kind); two validators of one contract (atc and runner share no code by design; identical V1–V11 tables and one fingerprint literal keep them aligned).
