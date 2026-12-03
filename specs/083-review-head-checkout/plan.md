# Implementation Plan: PR review runs in a read-only checkout of the PR head with a stated turn budget

**Branch**: `083-review-head-checkout` (spec identifier; authoring on control main) | **Date**: 2026-11-21 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `specs/083-review-head-checkout/spec.md`

## Summary

Two stories in two repositories, both direct (one story each, no integration
branch). US1 (`autop-dev/runner`, P1): the pr_review executor checks out the
PR head read-only in a detached worktree of the job repository's base clone,
runs the reviewer there for every chunk and provider, tells it so, states the
turn budget, removes the worktree in a finally path, and falls back to the
scratch directory with the spec 082 wording when the runner holds no clone.
US2 (`autop-dev/atc`, P2): the default `max_turns` for the pr_review flow
becomes 24. No wire, protocol, schema or API change.

## Technical Context

**Language/Version**: Python 3.13 in both repositories.
**Primary Dependencies**: runner: `autop_runner.executor.review` (:143
`make_reviewer`, :230 `compute_verdict`, :572 `make_pr_review_executor`),
`review_diff.reviewer_failure_detail`, `review_coverage` (prompt ceiling),
`gitops.repo_lock`, `audit._checkouts`/`_remove` (:440-525, :659-690, the
fetch-and-detach code), `runtime.run_flow_agent` (cwd argument),
`external.run_external_agent` (Codex `--sandbox read-only`, Gemini
`--approval-mode plan`, cwd argument), `RunnerConfig.clone_of`
(`config.py` :165). atc: `projectconfig/schema.py` `DEFAULTS` (:90),
`projectconfig/resolve.py` `_default_turns` (:182), `routing.flow_route`.
**Storage**: none new. The worktree lives beside the base clone like every
other runner worktree.
**Testing**: runner `pytest -v` with `FakePlane`, the fake `claude`/`gh`
scripts of `tests/test_review.py` and a real temporary git clone; atc
`pytest -v` (`tests/test_projectconfig.py`, `tests/test_routing.py`).
**Target Platform**: runner on Linux container and macOS direct-host; atc on
the VM.
**Project Type**: service (runner executor) and configuration default (atc).
**Performance Goals**: checkout preparation under a few seconds on a warm
clone (one `git fetch`, one `worktree add`); no change to review latency
otherwise.
**Constraints**: the review token is read-only (`contents`, `pull_requests`,
`issues`); the base clone's working tree, index, `HEAD` and merge state are
never touched; prompt prefix stays inside `REVIEW_INPUT_MAX_CHARS`.
**Scale/Scope**: one worktree per pr_review job; a runner serves a handful of
reviews a day per project.

## Constitution Check

- **I Tenancy**: no store or API path changes. Pass.
- **II Credential separation**: the checkout uses the job's existing read-only
  token through the credential helper; nothing new crosses the protocol,
  prompt or logs (the prompt names a SHA and a local path, never a token). Pass.
- **III Durable state and fenced mutations**: no GitHub mutation is added;
  the job's fencing is unchanged. Pass.
- **IV Trusted intake and bounded execution**: the reviewer stays bounded by
  the route cap; the budget paragraph states the cap, never raises it; Codex
  keeps its read-only sandbox; the worktree is disposable. Pass.
- **V Versioned contracts and core semantics**: no wire change; the review
  prompt gains an environment and a budget paragraph, recorded in
  `DECISIONS.md` (supersedes part of spec 082 FR-016). Pass.
- **VI Self-development boundaries**: a runner version bump on `main` publishes
  (C40); the story PR says so. atc `main` deploys after gates. Pass.

## Design

### US1 — Review head checkout and budget (runner)

1. **Checkout helper** `executor/review_checkout.py` (new, ~90-130 lines), a
   context manager `head_checkout(config, session, repo, head_sha, env) ->
   HeadCheckout | None`:
   - `clone = config.clone_of(repo)`; `None` → yield `None` after
     `sink.activity(f"no clone of {repo} on this runner; reviewing from the inline diff")` (FR-008).
   - Under `gitops.repo_lock(clone)`: `git fetch -q --prune origin` with the
     job env (the helper serves the read-only token, as `audit._checkouts`
     does), then `git rev-parse --verify -q <head_sha>^{commit}`; a failed
     verify is the head-moved outcome (FR-007): return a typed
     `HeadMoved` result so `make_pr_review_executor` returns
     `ReviewResult(False, "PR head changed before review — no verdict",
     head_moved=True)` exactly as `compute_verdict` does today.
   - `git worktree add --detach <dir> <head_sha>` with `dir =
     clone.parent / f"{clone.name}--review-{job_id[:8]}"` (the sibling
     naming of `gitops.worktree_path`, so the existing reaper and
     `reap_worktrees` records cover it; FR-006). A failed fetch or add is
     FR-009: a `CheckoutFailed(step, reason)` that the executor reports as
     `Outcome("failed", {"note": f"review checkout failed: {step} for {repo}: {reason}", "reviewer_healthy": False, ...}, effect_free=True)` through `report`.
   - `finally`: `git worktree remove --force <dir>`, `git worktree prune`
     under the lock, best effort (as `audit._remove`). Before adding, remove
     any `<clone>--review-*` worktree that is not `gitops.is_busy` (orphan of
     a dead job; FR-006).
   - If `read_repos.checkouts` from spec 079 (runner#180) is on `main` when
     this story runs, build on it instead of copying from `audit.py`; the
     spec 079 story that lands second adopts this helper's call shape.
     Record the choice in the PR body (DECISIONS.md, 2026-11-21).
2. **Executor wiring** (`review.py` `make_pr_review_executor` :572-610,
   ~25-40 lines): inside the `TokenBroker` block, enter `head_checkout`
   before `make_reviewer`; pass `cwd=checkout.path if checkout else None`
   and `environment=review_environment(checkout, sha)` into `make_reviewer`;
   `report` gets the head-moved or failed outcomes above. `sink.update(...)`
   gains `last_action="reviewing <sha[:8]> in checkout"` vs `"… from inline diff"`.
3. **Reviewer cwd** (`make_reviewer` :143-190, ~10-15 lines): a `cwd`
   argument; when set, `run_flow_agent(route, cwd, …)` replaces the
   `TemporaryDirectory` scratch; when `None`, today's scratch stays. Every
   chunk reuses the same `cwd` (FR-003). Codex and Gemini receive the same
   cwd through `run_flow_agent` → `run_external_agent`; no provider branch.
4. **Prompt** (`review.py` `review_instructions`/`reviewer_prompt` :63-141,
   ~30-45 lines): two new functions, `environment_paragraph(head_sha,
   checkout_path)` and `budget_paragraph(cap)`, appended after the rubric
   and before the project `append`:
   - With a checkout: "Your working directory is a read-only checkout of
     this repository at the PR head `<sha>`. The diff below is what you are
     reviewing. Read files locally when a changed line references something
     outside the diff. Do not fetch repository content over the network
     (`gh api` contents, trees, compare): the checkout already holds it, and
     GitHub reads stay limited to this repository. Never modify, commit or
     push anything." (FR-004)
   - Without: the spec 082 sentences ("There is no repository checkout. The
     inline diff and supplied context are the evidence. GitHub reads are
     limited to this repository; other repositories answer 404 by design.").
     runner#187 adds this text on `epic/082-review-dependency-wait`; this story
     writes it as the no-checkout branch of `environment_paragraph` so the
     epic 082 release merges onto one function (adapt the merge, keep one copy).
   - Budget: "You have at most `<cap>` turns in this run; each tool call ends
     a turn. Stop reading with at least two turns left. Your final message
     must begin with the `VERDICT:` line. Anything you could not verify is a
     finding (SHOULD or NIT, BLOCKING only when the diff itself is wrong),
     never a reason to withhold the verdict." (FR-005), with `cap =
     route.full.max_turns`, the value `run_flow_agent` passes as `--max-turns`.
   - `test_default_gate_prompt_is_byte_identical` (test_review.py :429)
     compares the head against the core's text; the new paragraphs go after
     the rubric so the head stays byte-identical, and the test gains the
     paragraph assertions.
5. **Prompt measurement** (`make_reviewer` :163-172, ~5 lines): the
   environment and budget paragraphs are part of `prompt` before
   `rt.input_limit_outcome`, and `compute_verdict`'s `input_prefix` (:277)
   includes them so `diff_input_limit` reserves their length (FR-011).
6. **Tests** (`tests/test_review.py`, new `tests/test_review_checkout.py`):
   - executor test with a real temporary bare origin and clone in
     `RunnerConfig.repos`: the fake reviewer logs `review-cwd.txt`; assert the
     cwd is `<clone>--review-*`, `git -C <cwd> rev-parse HEAD == SHA`, the
     prompt carries both paragraphs with the cap from the packet route, the
     worktree is gone and `git worktree list` in the clone shows only the
     clone after the job, and the clone's `HEAD`/index/status are unchanged
     (S1.1-S1.5, S1.10).
   - no clone: cwd is `autop-review-*`, the 082 wording and the budget
     paragraph are present, the sink carries the log line (S1.7).
   - head moved: the fake origin's branch advanced past the packet SHA (the
     SHA is unreachable) → `head_moved` outcome, no worktree (S1.6).
   - fetch failure (origin path removed) → failed outcome naming the repo
     and step, `reviewer_healthy` False, no worktree (S1.8).
   - orphan sweep: a pre-existing `<clone>--review-dead` worktree not marked
     busy is removed before the job's own add; a busy one is kept (FR-006).
   - cancel during review removes the worktree (S1.5).
   - `test_executor_reports_a_verdict_bound_to_the_head` (:641) keeps its
     scratch assertion for the no-clone config it already uses.

### US2 — Default pr_review cap (atc)

1. `projectconfig/schema.py` `DEFAULTS["pr_review"]["max_turns"] = 24`
   (:90), with a comment naming spec 083 and why pre_review stays 8.
2. Tests (`tests/test_projectconfig.py`): `routing.flow_route(cfg,
   "pr_review")["full"]["max_turns"] == 24` with no override; an explicit
   `agents.flows.pr_review.max_turns: 6` resolves to 6; `pre_review_route`
   still 8; the `*` default still 30. The runner's note "configured PR review
   24-turn cap reached" is covered by runner `test_chunk_failure_reports_no_verdict_with_the_configured_cap`
   (:202), which already takes the cap from the route.
3. No console change: `max_turns` is an existing key with existing help.

## Contracts and consumers

- **Runner ↔ plane**: unchanged. The runner reads `packet["route"]["full"]["max_turns"]`
  as today; `protocol.py` is untouched (FR-010).
- **Runner ↔ reviewer runtime**: new prompt paragraphs; `cwd` is the
  checkout. Codex `--sandbox read-only` and Gemini `--approval-mode plan`
  unchanged.
- **Runner ↔ git**: one detached worktree per job beside the base clone,
  removed by the job, swept by the next review on that clone and by
  `reap_worktrees`.
- **Spec 082 FR-016**: the "no checkout" sentence becomes the no-clone
  branch of `environment_paragraph` (DECISIONS.md).
- **Spec 079 US4/US5**: sibling `read_repos` checkouts and this job-repo
  checkout coexist; whichever helper lands second reuses the first.

## Size budget

| Story | File | Estimate (code lines) | Notes |
|---|---|---|---|
| US1 | `autop_runner/executor/review_checkout.py` (new) | 90-130 | context manager, fetch/verify/add/remove, orphan sweep, typed results |
| US1 | `autop_runner/executor/review.py` | 60-90 | `cwd` in `make_reviewer`, environment and budget paragraphs, executor wiring, head-moved and failed outcomes, prefix measurement |
| US1 | `autop_runner/executor/review_diff.py` | 0-10 | optional note wording for the checkout failure |
| US2 | `atc/projectconfig/schema.py` | 1-4 | default and comment |

Totals (estimate; limit 300 each): US1 150-230 · US2 1-4.

Excluded test work ≈ US1 250 lines (new `test_review_checkout.py` with a
temporary git origin and clone, additions to `test_review.py`), US2 20 lines.

Gates and runtime: runner ruff (seconds), `pytest -v` (≈8 min Linux CI;
26-30 min on a Mac), `bash -n`/`shellcheck` unchanged; atc ruff, `pytest -v`
with disposable PostgreSQL (≈1.5 min locally with xdist; CI shards 5-6 min),
compose `config -q`. One full run plus an affected re-run fit the job
deadline; no gate skipped, no timeout raised.

## Quickstart (validation after the PRs open)

1. Runner: in a checkout of the story branch, `.venv/bin/pytest -v
   tests/test_review_checkout.py tests/test_review.py` passes; the new tests
   name S1.1-S1.10.
2. atc: `.venv/bin/pytest -v tests/test_projectconfig.py -k pr_review` shows
   24 for the default and the override unchanged.
3. Live proof (after both release): re-request the review of
   `stargaze-org/stargaze-front#850` with `@autop review`; the job detail shows
   `last_action` "reviewing 0315aad1 in checkout", tool lines reading files
   under the checkout path instead of `gh api contents`, and a `VERDICT:` line
   within the cap; the status is `Autop / review` success or a
   REQUEST_CHANGES review, not "cap reached".

## Project Structure

### Documentation (this feature)

```text
specs/083-review-head-checkout/
├── spec.md
├── plan.md
├── tasks.md
├── DECISIONS.md
└── checklists/requirements.md
```

### Source Code

```text
runner/autop_runner/executor/review_checkout.py   (new)
runner/autop_runner/executor/review.py
runner/tests/test_review_checkout.py              (new)
runner/tests/test_review.py
atc/atc/projectconfig/schema.py
atc/tests/test_projectconfig.py
```

**Structure Decision**: existing module layout of both repositories; one new
runner module under 200 lines with one responsibility (the review checkout).

## Complexity Tracking

No constitution violations to justify.
