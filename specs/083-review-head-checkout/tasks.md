# Tasks: PR review runs in a read-only checkout of the PR head with a stated turn budget

**Input**: spec.md, plan.md, constitution.
**Delivery**: an epic in `autop-dev/atc`; one story issue and one PR per user story. US1 in `autop-dev/runner`, US2 in `autop-dev/atc`. Both repositories are direct repositories (one story each, no cross-repository blocker): each story PR targets its repository's default branch (`main`) as that repository's release; no `epic/083-…` integration branch exists. The stories are independent; US1 reads whatever cap the plane sends, US2 only changes the default the plane sends. Release order is irrelevant: either order works.
Tests are authored with the change and run once the story and its self-review fixes are complete. Paths are relative to the story's repository.

## Story size budget

Count added + deleted nonblank production lines; exclude comments, docstrings, docs and tests. Estimates against runner `19561b9` (0.2.35) and atc `main` of 2026-11-21.

| Story | File | Estimate | Evidence / assumptions |
|---|---|---:|---|
| US1 | autop_runner/executor/review_checkout.py (new) | 90–130 | context manager: `clone_of` lookup, lock, `fetch --prune`, `rev-parse --verify <sha>^{commit}`, `worktree add --detach`, orphan sweep of `<clone>--review-*` not `is_busy`, finally remove/prune; typed `HeadMoved` / `CheckoutFailed` results (modelled on `audit._checkouts`/`_remove` :440-525, :659-690) |
| US1 | autop_runner/executor/review.py | 60–90 | `make_reviewer` `cwd` argument replacing the scratch directory when set (:175-188); `environment_paragraph(head_sha, path)` with its no-checkout branch and `budget_paragraph(cap)` appended after the rubric (:63-81, :124-141); `make_pr_review_executor` enters the checkout inside the `TokenBroker` block, passes cwd and paragraphs, maps `HeadMoved` to the head-moved `ReviewResult` and `CheckoutFailed` to a failed outcome with `reviewer_healthy` False (:572-610); `input_prefix` includes the paragraphs (:277) |
| US1 | autop_runner/executor/review_diff.py | 0–10 | optional wording helper for the checkout failure note |
| US2 | atc/projectconfig/schema.py | 1–4 | `DEFAULTS["pr_review"]["max_turns"]` 8 → 24 with a why comment (:90) |

Totals (estimate; limit 300 each): US1 150–230 · US2 1–4.

Excluded test work ≈ US1 250 lines (new `tests/test_review_checkout.py` with a temporary bare origin and clone; additions to `tests/test_review.py`), US2 20 lines (`tests/test_projectconfig.py`).

Gates and runtime: runner ruff format/check (seconds), `pytest -v` (≈8 min Linux CI; 26–30 min on a Mac), `bash -n` and `shellcheck -S warning` on hooks (unchanged, seconds); atc ruff format/check (seconds), `pytest -v` with disposable PostgreSQL (≈1.5 min locally with xdist; CI three shards 5–6 min; rerun a named flake with `-n 0`), compose `config -q` (seconds). One full run plus an affected re-run fit the job deadline; no gate skipped, no timeout raised.

Assumptions: the review job's token is read-only and the credential helper serves it to `git fetch` as it does for `gh` today; GitHub serves a `fetch --prune origin` that brings the PR branch, after which the packet's head SHA is reachable or the head has moved; `gitops.is_busy` marks worktrees of live jobs on this runner, so an unmarked `<clone>--review-*` worktree is an orphan.

## Phase 1: Foundational (none)

No shared foundation. US1 and US2 are independent.

## Phase 2: User Story 1 — Review head checkout and budget (P1, runner)

**Goal**: a pr_review job on a runner with the clone runs the reviewer in a detached read-only worktree at the PR head, tells it so, states its budget, cleans up; without the clone it runs as today plus the budget paragraph.
**Independent test**: `.venv/bin/pytest -v tests/test_review_checkout.py tests/test_review.py` after implementation and self-review.

- [ ] T101 [US1] `autop_runner/executor/review_checkout.py` (new): `head_checkout(config, session, repo, head_sha, env)` context manager per plan US1.1 — `clone_of` None yields `None` and logs the inline-diff line; otherwise, under `gitops.repo_lock`, sweep orphan `<clone>--review-*` worktrees that are not busy, `git fetch -q --prune origin` with the job env, verify `<head_sha>^{commit}` (missing → `HeadMoved`), `git worktree add --detach <clone>--review-<job_id[:8]> <head_sha>`; any other failure → `CheckoutFailed(step, reason)` with a redacted reason; `finally` removes the worktree with `--force` and prunes, best effort. Never touches the base clone's working tree, index, `HEAD` or merge state. [FR-001, FR-002, FR-006, FR-007, FR-008, FR-009]
- [ ] T102 [US1] `autop_runner/executor/review.py` `make_reviewer`: a `cwd: pathlib.Path | None` argument; when set, `run_flow_agent` runs there for every chunk and every provider; when `None`, today's `autop-review-` scratch directory. An `environment: str` argument carried into `reviewer_prompt`. [FR-003]
- [ ] T103 [US1] `autop_runner/executor/review.py`: `environment_paragraph(head_sha, checkout_path)` (checkout branch per plan US1.4; no-checkout branch carries the spec 082 sentences, written so the epic 082 release merges onto this one function) and `budget_paragraph(cap)` (the configured number, each tool call ends a turn, stop reading with two turns left, final message begins with `VERDICT:`, unverified context is a finding). Both appended after the rubric and before the project `append` in `reviewer_prompt`; the pre-review and promotion heads are unchanged. [FR-004, FR-005]
- [ ] T104 [US1] `autop_runner/executor/review.py` `make_pr_review_executor`: enter `head_checkout` inside the `TokenBroker` block; `sink.update(last_action=…)` names the checkout SHA or the inline diff; pass `cwd` and the paragraphs (with `route.full.max_turns`) to `make_reviewer`; map `HeadMoved` to `ReviewResult(False, "PR head changed before review — no verdict", head_moved=True)` and `CheckoutFailed` to `Outcome("failed", {"note": "review checkout failed: <step> for <repo>: <reason>", "reviewer_healthy": False, "head_moved": False}, effect_free=True)` through `report`; `compute_verdict`'s `input_prefix` includes the paragraphs so `diff_input_limit` reserves their length. [FR-003, FR-007, FR-009, FR-011]
- [ ] T105 [US1] `tests/test_review_checkout.py` (new), with a temporary bare origin and a clone registered in `RunnerConfig.repos` and the fake `claude`/`gh` scripts of `tests/test_review.py`: `test_reviewer_runs_in_a_detached_checkout_at_the_head` (cwd is `<clone>--review-*`, `rev-parse HEAD` equals the packet SHA, base clone `HEAD`/index/status unchanged; S1.1, S1.2, SC-003), `test_a_reviewer_that_reads_eight_files_locally_still_verdicts` (fake reviewer reads eight paths under the checkout, one per turn, then writes `VERDICT:` within a cap of 24; SC-001), `test_prompt_names_the_checkout_and_the_budget` (both paragraphs, cap from the packet route, "There is no repository checkout" absent; S1.3, S1.4), `test_checkout_is_removed_after_verdict_failure_and_cancel` (`git worktree list` shows only the clone; S1.5), `test_orphan_review_worktree_is_swept_and_a_busy_one_kept` (FR-006), `test_unreachable_head_sha_is_the_head_moved_outcome` (S1.6), `test_fetch_failure_fails_before_the_reviewer_with_repo_and_step` (`reviewer_healthy` False, no worktree, fake reviewer never invoked; S1.8).
- [ ] T106 [US1] `tests/test_review.py`: `test_no_clone_reviews_from_the_inline_diff_with_the_budget` (cwd `autop-review-*`, spec 082 wording and budget paragraph present, sink log line names the repo, job succeeds; S1.7, SC-004); extend `test_default_gate_prompt_is_byte_identical` (:429) so the head stays byte-identical and the paragraphs follow the rubric; `test_review_prefix_measures_the_paragraphs` (the measured prefix includes both paragraphs; S1.10); `test_chunk_failure_reports_no_verdict_with_the_configured_cap` (:202) asserts the cap named in the note equals the route's `max_turns` (S1.9, SC-002); every chunk of a multi-chunk review shares one cwd (FR-003).
- [ ] T107 [US1] After implementation and self-review (concurrency on the repo lock, no secret in the prompt, log or note, worktree always removed), run the runner gates with observable output: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `.venv/bin/pytest -v`; the PR body says the version bump publishes a release (C40) and records the helper choice (audit copy vs spec 079 `read_repos`) for transfer to `specs/083-review-head-checkout/DECISIONS.md`.

## Phase 3: User Story 2 — Default pr_review cap 24 (P2, atc)

**Goal**: the plane sends 24 as the pr_review cap when a project sets none; explicit values and every other flow's default are unchanged.
**Independent test**: `.venv/bin/pytest -v tests/test_projectconfig.py -k pr_review` after implementation.
**Depends on**: none.

- [ ] T201 [US2] `atc/projectconfig/schema.py` `DEFAULTS["pr_review"]["max_turns"]` → 24, with a why comment naming spec 083 (checkout makes a lookup one turn; pre_review already runs in a worktree and keeps 8). [FR-012, FR-014]
- [ ] T202 [US2] `tests/test_projectconfig.py`: `test_pr_review_default_cap_is_24` (`routing.flow_route(cfg, "pr_review")["full"]["max_turns"] == 24` with no override; S2.1), `test_explicit_pr_review_cap_is_kept` (`agents.flows.pr_review.max_turns: 6` → 6; S2.2, SC-005) [FR-013], `test_other_flow_defaults_unchanged_by_083` (pre_review 8, `*` 30, implement 140; S2.3). S2.4 is covered on the runner by T106 (the note is built from the route the plane sends).
- [ ] T203 [US2] After implementation and self-review, run the atc gates with observable output: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `.venv/bin/pytest -v` (disposable PostgreSQL), `docker compose -f deploy/compose.yml --env-file deploy/.env --profile prod config -q`; the PR body says the `main` merge deploys the plane (D90).

## Dependencies and delivery

- US1 → `autop-dev/runner`, one PR targeting `main` (direct repository). US2 → `autop-dev/atc`, one PR targeting `main` (direct repository). The epic issue lives in `autop-dev/atc` (source of truth for plane semantics); its body records `Integration branch: epic/083-review-head-checkout` (required by the epic shape; no repository has that branch) and `Direct repositories: autop-dev/runner, autop-dev/atc`.
- No foundational work; no blocker between the stories; no `Blocked-by:` lines.
- Contracts: none changed on the wire (`protocol.py` untouched, FR-010). The review prompt gains two paragraphs (consumers: the three review runtimes). The pr_review default cap changes (consumer: every project without an explicit value). Compatible in either release order.
- No human-task: the token is already read-only, the clone already exists on enrolled runners, and the fallback keeps today's behaviour.
- Live validation after both release (plan §Quickstart): re-request the review of `stargaze-org/stargaze-front#850` and read the job detail.
