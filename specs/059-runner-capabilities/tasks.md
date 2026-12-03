# Tasks: Declared gates — the runner proves what it can, CI proves the rest

**Input**: spec.md, plan.md, research.md, contracts/gates-declaration.md (declared in inputs.json), constitution.
**Delivery**: US1 (atc) and US2 (runner) are standalone stories to `main`. US3–US5 are one epic; their PRs branch from and target `epic/059-declared-gates` in their repository.
Tests are authored with the change and run once the story and its self-review fixes are complete. Paths are prefixed by repository.

## Story size budgets

Count added + deleted nonblank production lines; exclude comments, docstrings, docs and tests. Estimates against atc `f8a88cb`, runner `71edb0e`, skills `8877f88`.

| Story | Repo/file | Estimate | Evidence / assumptions |
|---|---|---:|---|
| US1 | atc/atc/flows/outcomes.py | 30–55 | generalise `record_finalize_failure`/`last_finalize_failure` (≈ 25 lines today) to a keyed pair with evidence merge; three call sites |
| US1 | atc/atc/flows/gates.py | 15–30 | four cap texts gain two optional suffixes via one helper |
| US2 | runner/autop_runner/executor/epic.py | 15–30 | one guarded `preserve_unpublished_work` call on the no-PR path + outcome field |
| US2 | runner/autop_runner/executor/fixes.py | 25–45 | same for ci_fix and conflict_fix, head-unmoved check |
| US3 | atc/atc/flows/gatedecl.py (new) | 90–140 | parser + `read`; 13 validation rules |
| US3 | atc/atc/flows/mergepolicy.py | 20–35 | `declared` parameter, rollup match, reason |
| US3 | atc/atc/flows/targetmerge.py | 25–50 | base read, pass-through, one deduplicated escalation |
| US4 | runner/autop_runner/executor/gatedecl.py (new) | 90–140 | parser copy + `git show` read |
| US4 | runner/autop_runner/executor/prompts.py | 30–50 | `declared_gates_block`, `declared` switches in two contracts |
| US4 | runner/autop_runner/executor/{implement,implement_pre_review,fixes,issue_mention,address_review,epic}.py | 35–70 | read once + pass block per flow (7 flows), finalize drops R031/R037 when valid, invalid fact |
| US5 | skills/skills/autop-setup-project/** | 0 (docs) | Markdown only |

Upper bounds: US1 ≤ 85, US2 ≤ 75, US3 ≤ 225, US4 ≤ 260, US5 0. All ≤ 300.
Excluded test work: US1 ≈ 120 lines; US2 ≈ 150; US3 ≈ 250 (V1–V13 table, mergepolicy cases, targetmerge); US4 ≈ 300 (V1–V13 copy, read, seven prompt snapshots); US5 none.
Gates and runtime: atc full suite (CPU-bound; sharded in CI); runner full suite (≈ 8 min Linux CI, 26–30 min Mac — a job's "Pytest gate timeout" is budget); skills validation (seconds). One full run plus one affected re-run fits each job.

## Phase 1: US1 — Every capped escalation says why the last attempt stopped (P1, atc, standalone)

**Goal**: ci_fix, conflict_fix and pre-review caps quote the last failure; all four caps name a preserved ref.
**Independent test**: S1.1–S1.4 with atc's fakes.

- [ ] T101 [US1] In atc/atc/flows/outcomes.py replace `record_finalize_failure`/`last_finalize_failure` with `record_last_failure(conn, ws, pid, key, result, preserved=None)` and `last_failure(conn, ws, pid, key) -> tuple[str, str]` (redact_text, collapse whitespace, ≤ 500 chars; evidence keys `last_failure`, `preserved_branch`, merged into existing evidence); keep epic finalize behaviour identical (FR-001).
- [ ] T102 [US1] In atc/atc/flows/outcomes.py (ci_fix and conflict_fix handlers, :780-845) and atc/atc/flows/outcomes.py `_pre_review` / atc/atc/flows/outcomes_pr.py `_pre_review_retry`, record the last failure where each counter is charged, from `run.result` (fallback `run.headline`) and `preserved_branch` (FR-001, FR-002).
- [ ] T103 [US1] In atc/atc/flows/gates.py add one helper that appends "The last attempt ended with:\n\n> {last}" and "Unpublished work from that attempt was pushed to `{ref}`." and use it in `ci-fix-retry-cap`, `conflict-fix-retry-cap`, `pre-review-head-attempt-cap` and `epic-finalize-retry-cap` (FR-001, FR-002).
- [ ] T104 [US1] Tests in atc/tests/test_outcomes.py and atc/tests/test_gates.py: `test_ci_fix_cap_quotes_last_failure` (S1.1), `test_conflict_and_pre_review_caps_quote_last_failure` (S1.2), `test_caps_name_the_preserved_ref` (S1.3, all four), `test_last_failure_cleared_on_reset_and_redacted` (S1.4), `test_pre_review_evidence_keeps_head` (merge rule).
- [ ] T105 [US1] Self-review (tenancy of counter keys, redaction before storage), atc gates, one PR to `main`.

## Phase 2: US2 — Work a job stopped on is pushed, never left in a worktree (P1, runner, standalone)

**Goal**: finalize, ci_fix, conflict_fix preserve local work to `attempt-preserve/…` and report it.
**Independent test**: S2.1–S2.4 with a fake agent and a local bare remote.

- [ ] T201 [US2] In runner/autop_runner/executor/epic.py, on the no-PR path before `publication_failure`, call `gitops.preserve_unpublished_work(repo, issue, branch, wt, env=env, preserve_label=branch, timeout_seconds=…)` when the worktree has commits beyond the starting head or is dirty; set `preserved_branch`; on `None` add "preservation failed" to the outcome note (FR-003).
- [ ] T202 [US2] In runner/autop_runner/executor/fixes.py do the same for ci_fix and conflict_fix when the PR head did not move and local work exists (FR-003).
- [ ] T203 [US2] Tests in runner/tests/test_pr_flows.py: `test_finalize_without_pr_preserves_the_merge` (S2.1; epic branch unmoved, ref content-addressed), `test_ci_and_conflict_fix_preserve_unpushed_work` (S2.2), `test_nothing_to_preserve_pushes_nothing` (S2.3), `test_failed_preservation_keeps_the_outcome` (S2.4).
- [ ] T204 [US2] Self-review (never the job's branch, never forced, credential helper only), runner gates, one PR to `main`.

## Phase 3: US3 — The plane refuses to merge while a declared CI gate has not passed (P1, atc, epic)

**Goal**: base-branch declaration parsed; `evaluate` holds on missing/skipped declared checks; one escalation per head.
**Independent test**: S3.1–S3.6 with atc's GitHub fakes.

- [ ] T301 [US3] New atc/atc/flows/gatedecl.py: `PATH`, `Gate`, `Declaration`, `parse(text) -> Declaration | str` exactly per contracts/gates-declaration.md, and `read(apps, client, inst, repo, base_ref)` over `queries.repo_file` (None on absent/invalid, `GitHubUnavailable` propagates) (FR-004, FR-011).
- [ ] T302 [US3] In atc/atc/flows/mergepolicy.py add `declared: Declaration | None = None` to `evaluate` and the `declared-check-missing:<ci_check>` rule (exact name/context match; absent, SKIPPED, NEUTRAL or failing → reason; pending → existing reason only) (FR-010).
- [ ] T303 [US3] In atc/atc/flows/targetmerge.py (and every other `mergepolicy.evaluate` caller found by grep) read the declaration at `baseRefName` and pass it; unavailable read keeps the PR unmerged this sweep (FR-010, FR-011).
- [ ] T304 [US3] In atc/atc/flows/targetmerge.py plan the `declared-ci-gate-missing` escalation once per `declared-gate:{repo}#{pr}:{sha12}` when a declared reason is present and no check is pending (FR-012).
- [ ] T305 [US3] Tests atc/tests/test_gatedecl.py: V1–V13 as one parametrised table.
- [ ] T306 [US3] Tests atc/tests/test_mergepolicy.py: `test_declared_check_missing_holds` (S3.1), `test_declared_check_pending_or_skipped` (S3.2), `test_declared_check_success_passes` (S3.3), `test_no_or_invalid_declaration_is_unchanged` (S3.4).
- [ ] T307 [US3] Tests atc/tests/test_targetmerge.py: `test_declaration_read_at_base_not_head` (S3.5), `test_missing_declared_check_escalates_once_per_head` (S3.6), `test_unavailable_declaration_read_fails_closed`.
- [ ] T308 [US3] Self-review (no runner input reaches the decision, escalation dedup, inert without a file), atc gates, PR to `epic/059-declared-gates`.

## Phase 4: US4 — Every gate-running flow runs exactly the declared local gates (P2, runner, epic; Blocked-by US3)

**Goal**: one shared block from the base's declaration in all seven flows; absent file = today.
**Independent test**: S4.1–S4.5 with the runner's prompt builders and a local bare remote.

- [ ] T401 [US4] New runner/autop_runner/executor/gatedecl.py: the contract's `parse` (same rules and messages as atc) and `read(clone, base)` via `git show origin/<base>:.github/autop-gates.toml` (FR-004, FR-009).
- [ ] T402 [US4] In runner/autop_runner/executor/prompts.py add `declared_gates_block(decl, base)` rendering the contract text (backticks in values → `'`; CI paragraph only when CI gates exist) and a `declared` switch in `with_contract`/`implement_contract` replacing only their full-gates sentences (FR-005, FR-006).
- [ ] T403 [US4] Wire runner/autop_runner/executor/implement.py, implement_pre_review.py, fixes.py (ci_fix, conflict_fix), issue_mention.py, address_review.py: read once after fetch at the PR/target base, pass the block plus the flow's extras; invalid → `gates_declaration` outcome fact (FR-005, FR-008).
- [ ] T404 [US4] Wire runner/autop_runner/executor/epic.py: read at the integration branch before the merge; with a valid declaration use the block and omit `SIBLING_READ_GATE`/`CONTAINER_RUNTIME_GATE`; without, unchanged (FR-007).
- [ ] T405 [US4] Add runner/docs/gates-declaration.md (format, examples, base-branch rule, merge guard) and one pointer line in runner/AGENTS.md.
- [ ] T406 [US4] Tests runner/tests/test_gatedecl.py: V1–V13 table and `test_read_uses_base_not_worktree` (S4.4).
- [ ] T407 [US4] Tests runner/tests/test_prompts.py and runner/tests/test_pr_flows.py: `test_declared_block_in_every_gate_flow` (S4.1, seven builders), `test_finalize_drops_r031_r037_only_when_declared` (S4.2), `test_absent_or_invalid_declaration_prompts_unchanged` (S4.3, byte-identical against today's output; invalid fact present), `test_local_gate_that_cannot_run_is_a_stop` (S4.5, block text).
- [ ] T408 [US4] Self-review (no shell execution of `run`, no worktree read, absent-file identity), runner gates, PR to `epic/059-declared-gates`.

## Phase 5: US5 — Onboarding proposes a gate declaration (P3, skills, epic; Blocked-by US4)

**Goal**: the setup skill explains and proposes `.github/autop-gates.toml`.
**Independent test**: read the skill; skills validation green.

- [ ] T501 [US5] In skills/skills/autop-setup-project/SKILL.md add a "Declare gates" step: derive a proposal from `.github/workflows/*.yml` job/check names and `AGENTS.md`; local vs ci; base-branch rule; merge guard; no CI ⇒ local only; never commit unasked (FR-013, S5.1, S5.2).
- [ ] T502 [US5] Add skills/skills/autop-setup-project/references/gates-declaration.md with the v1 format and a Testcontainers + sibling-repo example, linked from SKILL.md.
- [ ] T503 [US5] Run the skills validation, read the changed SKILL.md end to end, PR to `epic/059-declared-gates`.

## Dependencies and delivery

- US1, US2: no blockers; standalone issues to `main`.
- Epic `059 declared gates` (integration branch `epic/059-declared-gates` in atc, runner, skills; release order atc → runner → skills): US3 → US4 (Blocked-by US3) → US5 (Blocked-by US4).
- No human task. The atc release deploys on merge (inert without declarations); the runner release needs its version bump.
