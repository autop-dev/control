# Implementation Plan: Declared gates — the runner proves what it can, CI proves the rest

**Branch**: `059-runner-capabilities` | **Date**: 2026-10-23 | **Spec**: [spec.md](spec.md)
**Delivery**: two standalone stories to `main` (US1 atc, US2 runner) and one epic for US3–US5.
**Integration branch** (epic only): `epic/059-declared-gates` in `autop-dev/atc`, `autop-dev/runner` and `autop-dev/skills`; `Integration repositories: atc, runner, skills`; `Release order: atc → runner → skills`.

## Summary

Five bounded stories. US1 (atc) makes the CI-fix, conflict-fix and pre-review repair caps quote the last failure and every cap name a preserved ref, generalising `fc58223`. US2 (runner) pushes the work an epic finalize, CI fix or conflict fix stopped on to an `attempt-preserve/…` ref (R029's mechanism). US3 (atc) parses `.github/autop-gates.toml` at a PR's base and holds the merge until each declared CI gate's check succeeded on the head. US4 (runner) parses the same file at the base and gives all seven gate-running flows one `## Required gates` block: local gates to make green, CI gates never to stop for. US5 (skills) teaches `autop-setup-project` to propose a declaration. Without a declaration nothing changes. No wire schema or protocol change.

## Technical Context

- atc: Python 3.13, FastAPI, psycopg 3, pytest with disposable PostgreSQL. Caps: `atc/flows/gates.py` (`ci-fix-retry-cap` :103, `conflict-fix-retry-cap` :117, `epic-finalize-retry-cap` :125-135, `pre-review-head-attempt-cap` :351). Evidence: `atc/flows/outcomes.py` `record_finalize_failure` (:926), `last_finalize_failure` (:937), `FINALIZE_FAILURE_MAX_CHARS` (:923), `counters.set_evidence`/`counters.evidence` (the pre-review counter already stores `head` in its evidence — writes must merge keys, not replace). Outcome handlers: ci_fix/conflict_fix (outcomes.py:780-845), pre-review (`outcomes.py` `_pre_review` :1007, `outcomes_pr.py` `_pre_review_retry` :364). Merge: `atc/flows/mergepolicy.py` `evaluate` (reasons, `checks_state` :86, `pending_contexts`), caller `atc/flows/targetmerge.py` (rollup GraphQL :51-56). File read: `atc/github/queries.py` `repo_file` (:163). Redaction: `atc/redact.py` `redact_text`.
- runner: Python 3.13, pytest, fake plane. Prompts: `autop_runner/executor/prompts.py` (`CODING_CONTRACT` :105, `implement_contract` :139, `with_contract` :268, `build_task_packet` :286, `task_packet` :330). Flows: implement.py:582, implement_pre_review.py:231-233, fixes.py:182/:308, issue_mention.py:280, address_review.py:315, epic.py:150-210. Preservation: `gitops.preserve_unpublished_work(..., preserve_label=)` (:581), `preserve_ref_name` (:659), outcome field `preserved_branch` (outcome.py:229). Model for a pre-spawn repository read: `executor/toolchain.py` (`tomllib`, `declared()`), called from `runtime.py:221`.
- skills: `skills/autop-setup-project/SKILL.md`; CI validates manifest and front matter.
- Inspected revisions: atc `f8a88cb11f13307d17eb02d6663a677dfcd322fe`, runner `71edb0eb3f76a288f4265bdb6f8c85ae72125a15`, skills `8877f884b65f194e4df229b3c0b2057caeec1a44`.

## Constitution Check

Pre-design and post-design: PASS, with one recorded semantics change.

- I Tenancy: the plane reads the declaration with the project's ATC installation for a repo the project already covers; no new store table; counter evidence stays workspace-scoped (`counters.*` take `ws`).
- II Credentials: no token in prompts or outcomes; preservation pushes go through the job's credential helper; failure evidence is `redact_text`-ed before storage and quoting.
- III Fencing: preservation pushes are part of the leased job, under its epoch, to a new content-addressed ref, never the PR head (no reconciliation hazard). The new escalation (FR-012) is planned through the existing escalation outbox with a dedup key.
- IV Bounded execution: the attempt caps are unchanged; the merge guard only adds reasons. Runner reports cannot widen policy: the plane reads the declaration itself at the base, never from a runner report (FR-009/FR-011).
- V Core semantics: "full gates until green" is a carried-over core rule; this changes it for repositories that declare gates. Root decision C82 records it with the rejected alternatives. No wire change: `gates_declaration` is a fact inside the schema-less `outcome` dict; protocol range stays 16–25.
- VI Self-development: the atc merge-guard change deploys on merge (D84/D90); it is inert until a base branch carries a declaration, and no autop repository carries one.

## Design and sequence

### US1 — Caps quote the last failure (atc, standalone)

1. `atc/flows/outcomes.py`: generalise `record_finalize_failure`/`last_finalize_failure` into `record_last_failure(conn, ws, pid, key, result, preserved=None)` and `last_failure(conn, ws, pid, key) -> tuple[str, str]` (text, preserved ref): same redaction, collapse and 500-char clip; evidence keys `last_failure`, `preserved_branch`, merged into existing evidence (pre-review's `head` survives). Keep the finalize names as thin wrappers or update their two call sites.
2. Call it where ci_fix (failed, or succeeded without a new head), conflict_fix (failed) and pre-review repair (failed or no new head) charge their counter; take `run.result` (fallback `run.headline`) and `detail.get("preserved_branch") or run.get("preserved_branch")`.
3. `atc/flows/gates.py`: the four cap texts append "The last attempt ended with:\n\n> {last}" when present and "Unpublished work from that attempt was pushed to `{ref}`." when a ref is present.
4. Tests in `tests/test_outcomes.py` / `tests/test_gates.py` (whichever hosts each cap today): S1.1–S1.4.

### US2 — Preserve stopped work (runner, standalone)

1. `executor/epic.py`: on the no-PR path (:292-309, before reporting `publication_failed`) call `gitops.preserve_unpublished_work(repo, issue, branch, wt, env=env, preserve_label=branch, timeout_seconds=…)` when `HEAD` differs from the starting head or the tree is dirty; set `preserved_branch` on the outcome; on `None` add the note "preservation failed".
2. `executor/fixes.py`: the same for ci_fix and conflict_fix when the run ends without moving the PR head (no push observed, `remote_head_after == remote_head_before`) and local work exists.
3. Never preserve to the job's branch, never force; reuse the R029 call shape exactly (`review_worktree.py:417-420`).
4. Tests in `tests/test_pr_flows.py` (finalize, ci_fix, conflict_fix) with a fake agent and a local bare remote: S2.1–S2.4.

### US3 — Merge guard on declared CI gates (atc, epic)

1. New `atc/flows/gatedecl.py` (≤ 150 lines): `parse(text) -> Declaration | str` per [contracts/gates-declaration.md](contracts/gates-declaration.md), `tomllib`, all rules and messages; `PATH = ".github/autop-gates.toml"`; `read(apps, client, inst, repo, base_ref) -> Declaration | None` (404/None → None; invalid → None with a debug log of the error; `GitHubUnavailable` propagates).
2. `atc/flows/mergepolicy.py`: `evaluate(..., declared: Declaration | None = None)`; for each `declared.ci()` gate, collect rollup entries whose `name` or `context` equals `ci_check`; none, or any `SKIPPED`/`NEUTRAL`/failing → `declared-check-missing:<ci_check>`; any pending → nothing extra (the existing `checks-pending` already holds). Pure function, no I/O.
3. `atc/flows/targetmerge.py` (and any other `evaluate` caller, e.g. the epic release merge): read the declaration at `baseRefName` once per evaluation and pass it; an unavailable read leaves the PR unmerged this sweep (existing unavailable handling).
4. FR-012 escalation: where targetmerge acts on reasons, when a `declared-check-missing:` reason is present and `pending_contexts(rollup)` is empty, plan one escalation `declared-ci-gate-missing` keyed `declared-gate:{repo}#{pr}:{sha12}` with "declared CI gate `<name>` (check `<ci_check>`) never ran on `<sha12>`; the base branch's `.github/autop-gates.toml` holds this PR until it passes".
5. Tests: `tests/test_gatedecl.py` (V1–V13 table), `tests/test_mergepolicy.py` (S3.1–S3.5), `tests/test_targetmerge.py` (S3.6, base-ref read, unavailable read).

### US4 — Declared local gates in every flow (runner, epic; blocked by US3)

1. New `autop_runner/executor/gatedecl.py` (≤ 150 lines): the same `parse` as US3 (copy, same V1–V13 tests), `read(clone, base) -> Declaration | str | None` via `git show origin/<base>:.github/autop-gates.toml` (missing path → None).
2. `executor/prompts.py`: `declared_gates_block(decl, base) -> str` rendering the contract's block; `with_contract(..., declared=None)` and `implement_contract(..., declared=None)` swap their "full gates" sentences for "Run the declared gates below once the changes are ready…" when `declared` is set (wording otherwise identical).
3. Wire each flow: read once per job after the fetch, before prompt build (implement, implement_pre_review, fixes ci_fix + conflict_fix, issue_mention, address_review, epic finalize); when valid pass `gates=declared_gates_block(...) + <flow extras>`; when invalid add `gates_declaration: "invalid: <error>"` to the outcome facts; epic finalize drops `SIBLING_READ_GATE` and `CONTAINER_RUNTIME_GATE` when valid. The base is the PR's base ref; for finalize the integration branch, read before the merge.
4. `docs/gates-declaration.md` in the runner (format, examples, base-branch rule, merge guard) and one line in `AGENTS.md` pointing at it.
5. Tests: `tests/test_gatedecl.py` (V1–V13 + `read` from a local bare remote with a modified worktree copy, S4.4), `tests/test_prompts.py` / `tests/test_pr_flows.py` (S4.1–S4.3, S4.5: block present in all seven, absent-file prompts byte-identical to snapshots taken from today's builders).

### US5 — Onboarding proposes a declaration (skills, epic; blocked by US4)

1. `skills/autop-setup-project/SKILL.md`: a "Declare gates" step in the repository-files phase: read `.github/workflows/*.yml` job names and `AGENTS.md` gates; propose a TOML file; explain local vs ci, base-branch rule, merge guard, the no-CI rule; never commit it unasked.
2. A short `references/gates-declaration.md` with the format and the mail-style example.
3. Skills validation gate; read the changed `SKILL.md`.

## Contracts and consumers

- **New file contract** `.github/autop-gates.toml` v1 — [contracts/gates-declaration.md](contracts/gates-declaration.md); consumers: runner `gatedecl.py`, atc `gatedecl.py`, skills docs. Declared in `inputs.json`.
- **Merge reason** `declared-check-missing:<ci_check>` and escalation kind `declared-ci-gate-missing` — consumed by the plane's merge sweep, the console's merge-reason display (renders unknown reasons verbatim; no web change).
- **Outcome fact** `gates_declaration` (runner → plane, free-form dict entry, redacted and bounded by the plane like any fact). No `TerminalBody` change; protocol range unchanged.
- **Cap texts** — four escalation strings gain optional suffixes.

## Project Structure

Control: spec.md, plan.md, tasks.md, research.md, DECISIONS.md, analysis.md, quickstart.md, contracts/gates-declaration.md, inputs.json, checklists/.

| Story | Repo | Files |
|---|---|---|
| US1 | atc | `atc/flows/outcomes.py`, `atc/flows/gates.py`, tests |
| US2 | runner | `autop_runner/executor/epic.py`, `autop_runner/executor/fixes.py`, tests |
| US3 | atc | new `atc/flows/gatedecl.py`; `atc/flows/mergepolicy.py`, `atc/flows/targetmerge.py`; tests |
| US4 | runner | new `autop_runner/executor/gatedecl.py`; `executor/prompts.py`, `implement.py`, `implement_pre_review.py`, `fixes.py`, `issue_mention.py`, `address_review.py`, `epic.py`; `docs/gates-declaration.md`, `AGENTS.md`; tests |
| US5 | skills | `skills/autop-setup-project/SKILL.md`, new `skills/autop-setup-project/references/gates-declaration.md` |

## Verification and runtime

- atc: `ruff format --check`, `ruff check`, `pytest -v` (sharded CI; locally CPU-bound, see memory "atc suite runtime profile"), compose config, secret-canary suite.
- runner: ruff, `bash -n`/`shellcheck` (no shell changes), `pytest -v` (≈ 8 min Linux CI, 26–30 min on a Mac; "Pytest gate timeout" in a job is budget — run locally, then Todo).
- skills: the repository's manifest/front-matter validation.
- Each story: one full gate run after self-review, one re-run of affected gates after fixes.

## Rollout and complexity

1. US1 and US2 to `main` independently (atc deploys on merge; runner publishes on its next version bump).
2. Epic `epic/059-declared-gates`: US3 (atc) → US4 (runner, Blocked-by US3) → US5 (skills, Blocked-by US4). Release order atc → runner → skills guarantees the guard is live before any runner skips a gate.
3. After release: commit a declaration to mail-web (Functions tests `ci`) and mail-admin (`db-types-sync` `ci`) through their normal review; replay SC-001; then retire runner `AGENTS.md`'s CI-authoritative prose in favour of a runner declaration. These are follow-ups, not stories here.
4. Later, R031/R037 can be removed once every repository that needs them carries a declaration (not in this feature: the absent-file behaviour must stay identical).

Complexity tracking: two parsers of one contract (atc and runner) instead of a shared package — the repositories share no code by design (separate releases, separate trust); the shared contract file and identical V1–V13 tests keep them aligned.
