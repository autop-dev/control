# Research: Declared gates

Inspected read-only on 2026-10-23: `autop-dev/atc` main `f8a88cb11f13307d17eb02d6663a677dfcd322fe`, `autop-dev/runner` main `71edb0eb3f76a288f4265bdb6f8c85ae72125a15` (0.2.24).

## 1. Where each runner flow asks for gates

Shared helpers (`autop_runner/executor/prompts.py`): `build_task_packet` (:286) / `task_packet` (:330) render each flow's `gates=` string under `## Required gates` (:313). `with_contract` (:268) appends `CODING_CONTRACT` (:105): "Run the repository's full gates once the changes are ready, before creating a PR or pushing a repair …"; its headless part (:124-131) skips human-only gates as `Visual verification: pending human`. `implement_contract` (:139, implement and issue_mention) adds "Then run all full gates once …" (:180-186) and the deferred-PR ending "End after committed local work, a complete .autop/pr.md, and green local gates" (:242).

| Flow | `gates=` / stop sentence |
|---|---|
| implement.py:582 | "Run all repository gates. Run the stack for contract changes in the background only. Visual verification of UI is human-only…" |
| implement_pre_review.py:231-233 | "rerun affected tests and all repository gates…"; :108 refuses "pre-review repair did not complete its gates" |
| fixes.py:182 (ci_fix) | "Run the repository's full gates after the fix and self-review are complete, before pushing." :171 "If you cannot fix it, stop and explain." |
| fixes.py:308 (conflict_fix) | "Run the repository's full gates after resolving conflicts." :298 stop on product decisions |
| issue_mention.py:280 | "Run all repository gates; visual-verify UI and run the stack for contract changes." |
| address_review.py:315 | "Run applicable repository gates before pushing." |
| epic.py:182-208 | "run this repo's full gates until green" … "If a gate cannot go green, stop and explain." + `SIBLING_READ_GATE` (:150, R031) + `CONTAINER_RUNTIME_GATE` (:163, R037) |

pre_review.py:153 and review_task.py:109 only say not to leave a gate running (no change).

## 2. Per-repository configuration on the runner

Nothing parses `AGENTS.md` or `.autop/*` from the repository; `.autop/` is job scratch (`pr.md`, `ci_verdict.json`, `spec/`). The only repository-file reader is R033 `executor/toolchain.py` (`declared()` :159, `tomllib` at :32/:103), called from `runtime.py:221` before the agent spawns — the model for the declaration reader. runner `AGENTS.md:100-105` already names CI-authoritative gates in prose (spec 055).

## 3. A run that ends without publishing

- Runner: `publication.publication_failure()` (publication.py:591-610) → `ok=False`, `subtype="publication_failed"`, "No PR could be found for the successful run in {repo}"; finalize appends "— the agent said: …" (≤ 400 chars). Finalize keeps a detached worktree (epic.py:320-321) and pushes nothing. R036 keeps the full local `runs/*.log`.
- Implement already preserves: `publication_failed` ∈ `PRESERVE_SUBTYPES` (implement.py:93-104) → `gitops.preserve_unpublished_work` (gitops.py:581), UNVERIFIED commit, recovery branch.
- R029 (`review_worktree.py:417-420`): `preserve_unpublished_work(repo, pr, branch, wt, env=env, preserve_label=branch)` pushes to `attempt-preserve/<label>-<sha12>` (`preserve_ref_name`, gitops.py:659), never forced; the outcome carries it (outcome.py:229). Plane `reap.py:34` knows the namespace.
- Wire: `Outcome(state, detail, retryable, effect_free)`; `detail = {"run": RunOutcome.to_wire(), **facts}`; `TerminalBody.outcome` is a schema-less dict, redacted (`MAX_STRING=8192`). Adding a fact key is not a wire-schema change. Protocol range 16–25 on both sides.

## 4. Plane caps and reasons

`finish_run` (outcomes.py:220-243) keeps 120 chars as the job note. `fc58223`: `_epic_finalize` (outcomes.py:913-919) → `record_finalize_failure` stores `redact_text(result)`, collapsed, ≤ `FINALIZE_FAILURE_MAX_CHARS = 500`, as `last_failure` via `counters.set_evidence` on the epic counter (cleared on reset); the cap (gates.py:125-135) appends "The last attempt ended with: > {last}".

| Cap | Text | Quotes reason |
|---|---|---|
| ci_fix (gates.py:103) | "CI-fix retry cap: Autop reached {MAX_FIX_ATTEMPTS} attempts without a green result…" | no |
| conflict_fix (gates.py:117) | conflict cap | no |
| pre-review (gates.py:351) | "Autop stopped pre-reviewing after {N} attempts without a new PR head…" | no |
| epic finalize (gates.py:125) | finalize cap | yes |
| address_review (gates.py:393) | "…Last failure: {reason}" | yes |
| implement | `implement-publication-recovery` with headline | yes |

ci_fix outcomes (outcomes.py:803-836): a success without a new head is "no published fix"/"publication unverified" and keeps the charge; a pushed fix resets the counter.

## 5. The merge gate and repository reads

- `mergepolicy.evaluate` builds `reasons` (mergepolicy.py ~340-375); `checks_state(rollup)` (:86) requires every rollup entry to be ok; `pending_contexts` names pending ones. `targetmerge.py` fetches the rollup (GraphQL :51-56, no `isRequired`) and calls `evaluate`.
- The plane reads no branch protection, required checks or rulesets. autop repositories have no protection on main (C80 consequences).
- `queries.repo_file(apps, client, atc_installation_id, repo, path, ref)` (queries.py:163) returns raw contents at a ref or None; `GitHubUnavailable` propagates.
- C15 (intake_review.py:12-14): review is dispatched before CI completes; CI gates the merge (mergepolicy.py:360-367).

## 6. CI coverage today

C80: web CI runs lint, typecheck, `build:prod` — no Playwright; atc/runner run their suites on PRs; main pushes only release. So "CI proves it" holds only for gates a workflow actually runs on PRs; a declaration's `ci_check` must name such a check, and US3 makes that verifiable.
