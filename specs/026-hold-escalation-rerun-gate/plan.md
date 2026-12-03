# Implementation Plan: Hold escalation cause and re-run gate

**Branch/spec identifier**: `026-hold-escalation-rerun-gate` | **Date**: 2026-10-09 | **Spec**: [spec.md](spec.md)

## Summary

Two plane-only fixes in `autop-dev/atc`, one PR each on the epic integration branch. US1: when an implement report ends `implementation_blocked` with the unverified-hold sentinel, settlement plans an escalation (comment + `needs-human`) under the existing `implement-hold-unverified` policy, ahead of the Blocked card move, so the sweep's freeform rule never describes the card. US2: `implement.build_job` refuses a held issue (`needs-human`, `human-task`, `blocked-on-question`, or a `human-task` root epic; unreadable holds refuse too) with a `Rejected` reason every caller already maps (console: HTTP 422; sweep and intake: a note). No runner wire change, migration, label or permission change.

## Technical Context

- Language/runtime: Python 3.13, FastAPI, psycopg 3, PostgreSQL 17; pytest + ruff. Tests use the disposable database and the fake GitHub/API harness in `atc/tests` (`impl`, `api`, `world` fixtures); no live I/O.
- Storage: existing tables only (`attempts.runner_id` TEXT, `runners.id` UUID + `name`, outbox actions). No migration.
- Target: the running plane (`api.autop.dev`), deployed by the existing atc main CI after the epic release; nothing deploys from story PRs.
- Performance: one extra bounded read per settlement (runner name by id in the workspace) and, in the builder, zero extra GitHub reads for labels (the builder already reads the issue) plus the existing ≤3-hop parent walk only when the issue has a parent.
- Constraints: Constitution II (no secrets in comments: reuse `redact.redact_text`), III (escalation and card move planned in the same settlement transaction, executed by the fenced outbox), IV (runner reports cannot widen policy: a report can only *add* a hand-off, never remove one; holds preserved), V (no protocol change; core semantics kept, deviations recorded in `DECISIONS.md`).
- Scale: a handful of settlements per minute; irrelevant.

## Constitution Check

Before research and after design: PASS. Workspace scope is kept (runner lookup and outbox rows carry `workspace_id`; the builder works inside the project's repos). No credential crosses a boundary; the escalation text is redacted and never includes packet, token or URL. Lease fencing and outbox grouping are unchanged. Runner reports gain no new power: the unverified sentinel already ends the job `needs_human`; this adds the visible hand-off. No wire message changes, so no protocol range bump. The builder refusal is a plane gate that mirrors the sweep's and intake's existing label rules (core semantics preserved; the only new semantic is "unreadable holds refuse", recorded as C026-2).

## Project Structure

### Documentation (this feature)

```text
specs/026-hold-escalation-rerun-gate/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── escalation-comment.md
│   └── console-rerun-refusal.md
├── checklists/
│   └── requirements.md
├── DECISIONS.md
└── tasks.md
```

### Source Code (autop-dev/atc)

```text
atc/flows/outcomes_implement.py   # US1: unverified-hold branch of _settle
atc/flows/implement_holds.py      # US1: reason text gains runner + cause
atc/flows/implementation_hold.py  # US1: verify_report marks plane-side verification
atc/flows/implement.py            # US2: hold gate in build_job
tests/test_outcomes.py            # US1
tests/test_sweep.py               # US1 (freeform rule after the hand-off)
tests/test_implement_jobs.py      # US2
tests/test_api_console.py         # US2 (rerun 422)
tests/test_intake.py              # US2 (P0 path unchanged)
```

**Structure Decision**: existing modules only; no new module. Each story touches disjoint production files, so the two PRs do not conflict on the integration branch.

## Contract Changes

1. **US1 — settlement of an unverified-hold ending.** In `_settle`, inside the existing `subtype == "implementation_blocked"` branch: when `run.result` equals `implementation_hold.UNKNOWN`, call `plan.escalate("issue", implement_holds.UNVERIFIED_POLICY, reason)` **before** the existing `plan.add("card", "card-blocked", …)` and `plan.status(...)`; return `("needs_human", UNKNOWN)` as today. `reason` = `implement_holds.unverified_reason(issue, runner=<name or id>, cause=<redacted>)` (signature extended with keyword defaults so the outbox caller is unchanged). Runner: `SELECT runner_id FROM attempts WHERE workspace_id=%s AND job_id=%s ORDER BY ordinal DESC LIMIT 1`, then `SELECT name FROM runners WHERE workspace_id=%s AND id::text=%s`; name when found, else the id. Cause: `redact.redact_text(run.headline or run.result-adjacent last log or "the runner recorded no reason", max_len=500)`; when `run.get("hold_verification") == "plane"` the cause is prefixed "the plane's own terminal re-check could not read the holds". `implementation_hold.verify_report` sets `run["hold_verification"] = "plane"` when it rewrites the report (a plane-internal detail field; the wire format is unchanged because the runner never reads it). Dedup: `Plan.escalate` already keys the row `job:<id>:<step>:escalate:implement-hold-unverified`, and `actions._escalate` skips the comment when `needs-human` is present and remembers `commented`, which satisfies FR-003. Confirmed reasons (any other `result`) keep the current branch byte-for-byte (FR-005). The sweep's `freeform_blocked`/`rule_unblock` already skip `needs-human` cards; US1 adds a sweep test proving the card from this hand-off is not escalated (FR-004) and changes no board rule.
2. **US2 — builder hold gate.** In `implement.build_job`, right after the pull-request refusal and only when `recover is None`: `labels = issues.label_names(issue)` when `issue` is a dict, else refuse `Rejected("could not verify the holds on #N (issue unreadable); no new implement run")`. For each of `needs-human`, `human-task`, `blocked-on-question` present: `Rejected("#N carries the <label> label — remove it and return the card to Todo before re-running")`. Then, when the issue has a parent (`issue.get("parent")`-free check is not available on REST, so always call) `reads.root_epic(svc.github, token, repo, issue_number)`: a root with `human-task` refuses `"#N belongs to human-task epic <ref> — no new implement run"`; a `None` root is "no parent or failed lookup" today (fail open in `intake.human_task_epic`); to satisfy FR-007 without a second API shape, treat `None` as no hold only when the `/parent` read returned 404 — `reads.root_epic` returns `None` for both, so US2 adds a tiny variant or a `strict=True` flag that distinguishes "no parent" (404) from "unavailable" (refuse). The ATC installation token is already minted in the builder (move the `token = …` line above the gate). Callers: `v1_console.rerun_job` → `followups.build` → `Rejected` → HTTP 422 `{detail}` (existing handler); `sweep._job` and `intake.Work.job` note the refusal. The P0 intake and sweep pick still check labels first from their own snapshots; the builder gate is the single late check for every path. Exact-SHA recovery (`recover is not None`) is exempt (FR-009). No change to `v1_console.py` beyond, at most, its docstring.

No configuration key, label, board field, migration, GitHub App permission or runner wire change.

## Delivery and Dependencies

Epic in `autop-dev/atc` with `Integration branch: epic/026-hold-escalation-rerun-gate`, `Integration repositories: autop-dev/atc`. One PR per story, both target the integration branch; the epic's release PR targets `main`. US1 and US2 are independent (disjoint files, no shared helper); no Foundational phase, so no blocker between them. Both P1.

## Size Budgets

Added + deleted nonblank production lines, excluding comments, docstrings, docs and tests.

- US1: `atc/flows/outcomes_implement.py` 25–45 (sentinel branch, runner lookup helper, reason assembly, ordering); `atc/flows/implement_holds.py` 6–12 (`unverified_reason` keyword extension); `atc/flows/implementation_hold.py` 2–4 (plane marker). Total 33–61, **upper bound 80**.
- US2: `atc/flows/implement.py` 25–45 (gate helper + call + token hoist); `atc/github/reads.py` 4–10 (distinguish no-parent from unavailable). Total 29–55, **upper bound 70**.

Recheck after self-review; split before publishing if a story exceeds 300.

## Verification and Runtime

ATC gates (both stories): `.venv/bin/ruff format --check .`; `.venv/bin/ruff check .`; disposable PostgreSQL `.venv/bin/pytest -v` (includes secret canaries); `docker compose -f deploy/compose.yml --env-file deploy/.env --profile prod config -q`; `shellcheck -S warning` on deployment shell scripts. Observed runtime of the full pytest run on a runner: not measured in this session (atc docs report about 1.5 min parallel); treat as unknown and keep the configured job deadline; no gate skipped, no timeout raised. Finish code, tests and self-review before running gates; run commands separately with progress output (`autop-tool-output` in runner jobs).

Control: `python3 -m unittest discover -s tests -v` is unaffected (no scripts or skills change here).

## Complexity Tracking

No constitution violation. The only semantic addition (unreadable holds refuse at build time) is recorded in `DECISIONS.md` C026-2 with the rejected alternative (fail open as the webhook path does today).
