# Core drift after the port base

Audit, 2026-09-28. Autop's runner executors and plane flows were ported from
Autopilot core commit `48839d0` (2026-09-15; see the runner commits `a44a1da`,
`3eb57b6`, `ff9e075`). Since then the core's `main` gained 43 commits
(`48839d0..829afa7`) and the old control repo `autop-dev/control`
gained spec packages 296–306. Nothing in that range was ported. The
invariant "preserve the core's semantics" (AGENTS.md) makes every row below
either a port or a `DECISIONS.md` entry saying why not (D75).

Method: read-only `git show` of each commit in the core checkout, the spec
folders of `autop-dev/control`, and a grep of `atc/`, `runner/`, `web/`
for the behaviour. Evidence paths are as of `atc`/`runner` `main` on
2026-09-28.

## Summary

| Verdict | Commits |
|---|---|
| Port (runner, atc, web, or both) | 35 |
| Needs an operator decision first | 4 (formatter chain ×3, Muse/MAI) |
| Already present by design | 1 (`b57e461`, per-call App tokens) |
| Not applicable (self-updater, template migrations, docs) | 3 |

Spec-only packages (never implemented in the core): 300, 304, 305, 306; 301
exists only on the unmerged core branch `feat/issue-473`.

**Live gap, highest priority:** an implement that ends without publishing and
without a known subtype, or whose worktree setup raises, settles as plain
`failed` with no counter and no hold (`atc/flows/outcomes.py:179-184`,
`outcomes_implement.py:73-74`), and the card stays pickable
(`boardrules.py:544`). Each sweep can re-dispatch it and spend LLM turns
indefinitely. Package P1 closes this.

## Work packages, in suggested order

Port the **end state** of each chain, not the intermediate commits.

### P1 — Bound re-dispatch loops (atc + runner)

**Status:** ported and pushed (D76); runner `31a9a5f`, atc `f924cca`, web `6121170`.

| Commit (PR) | Change | Autop today | Target | Size |
|---|---|---|---|---|
| `26704e1` (#396) | Worktree-setup failure charges a `:worktree-missing` counter → `needs-human` at the recovery cap; an escaped job exception charges `:unhandled` → `unhandled-job-crash` at `MAX_FIX_ATTEMPTS`. | no — `implement.py:287-292` catches only `WorktreeBusyError`; worker reports bare `failed` | runner `implement.py` typed refusal; atc `outcomes_implement._refusal`, `outcomes.settle` counters | M |
| `3c06dbd` (#401) | Stale `worktree list` entry → `git worktree prune` under the repo lock, recreate; delete the local branch only when remote absence is proven. | no — `gitops.py:281-283` ignores it, `worktree add` raises | runner `gitops.prepare_worktree` | S |
| `ca2c722` (#509) | Fingerprint an "unchanged" `needs_human` implement (branch SHAs, worktree digest, issue update/comment/labels); suppress matching picks, fail open. | no | atc suppression record + pre-dispatch check; runner reports worktree digest | M |
| `1d78186` (#518) | Separate counter for unchanged outcomes, capped before the agent starts; identical incidents coalesce with `incident_count`. | no | atc `gates.py`, `store/counters.py` | S |
| `b24bb7f` (#520) | Add `pr_present` to the fingerprint, only from a complete snapshot. | no (`prs_complete` exists) | atc `boardsnap.py` | S |
| `c6248f2` (#430) | The head-scoped PR-review terminal tuple also blocks bot `address_review`; human activity clears the tuple but keeps `needs-human`. | partial — gates `pr_review` only (`intake_pr.py:593-598`) | atc `intake_pr.py`, `gates.py` | S |

### P2 — Publication and credentials (runner + atc)

Order: `5e418e2` → `b4c1b5d` → `fb0ed26` → `0471f06`+`f597b8d` → `5885ecf`.

**Status:** ported and pushed (D77, D78) including `5885ecf`'s exact-SHA recovery under protocol 4 (D91).

| Commit (PR) | Change | Autop today | Target | Size |
|---|---|---|---|---|
| `5e418e2` (#417) | ls-remote failure is `publication_check_failed`, not `unpublished_work`; PR head equal to expected SHA is proof; absent branch + clean tree at SHA → runner pushes and opens the draft. | partial — unknown maps to `unpublished_work` (`publication.py:132-151`) | runner `publication.py`, `implement._publish`; atc `PRESERVE_SUBTYPES` | M |
| `b4c1b5d` (#421) | Runner-owned push of a changed HEAD after the agent exits (no force), proven, one retry; not after cancel. | no — only the agent pushes | runner `publication.py`, `implement.py`, pre-review repair | M |
| `fb0ed26` (#439) | Branch-ref API as positive-only fallback; unresolved auth → `publication_check_auth_failed`, one per-org alert instead of per-issue `needs-human`. | partial — fresh token per call already structural | runner `publication.py`; atc workspace/org incident | M |
| `0471f06` (#432) + `f597b8d` (#469) | Pre-agent read-only credential check; `credential_invalid` is retryable, uncharged, no board move; deduplicated incident. | no — agent runs even when fetch fails (`gitops.py:311-322`) | runner per-flow preflight; atc incident + no-charge refusal; optional Coder-App coverage check in `flows/sweep.py` | M–L |
| `5885ecf` (#464) | Credential pause per (project, org), cleared by success; one incident task; no-agent exact-SHA recovery of a kept checkout. | partial — pause exists only for lost ownership (`scheduler.py:157`) | atc pause reason, incident, recovery job; runner no-agent publish | L |

Adaptations: Autop has one credential source (the Coder App), so incidents key
on (workspace, project, org) and live in PostgreSQL with their audit event.
Classify auth failures from the **broker's refusal reason**, not the core's
stderr regex (the helper prints nothing on refusal); a stale-lease refusal is
fencing, never a credential incident. `5885ecf`'s recovery needs runner
affinity for the recovery job (the `prepare_repo` claim predicate is the
pattern).

### P3 — Address-review completion contract (runner + atc)

**Status:** ported and pushed (D79).

End state is `2b3bc73` + `66ffb7a` (confirmed by `829afa7`, docs only).

| Commit (PR) | Change | Autop today | Target | Size |
|---|---|---|---|---|
| `f429aeb` (#412) | No-op retry widened to `completion_missing` with (turns ≤ 2 **or** unknown last event); bounded stdout/stderr tails and presence probes. | partial — older predicate; semantic miss not retried (`address_review.py:317-331`) | runner `address_review.py`, `outcome.py` | M |
| `0272b4b` (#397) + `e36f1fc` (#402) | Review-worktree preflight failures typed `worktree_missing` / `probe_failed` (repair + retry) vs `worktree_dirty` (hand-off only on proven residue). | no — any preflight failure → `review-response-dirty-worktree` | runner `review_worktree.py`, `address_review.py`, `pre_review.py`; atc mapping | M |
| `ae8fb3d` (#431), `2e83b2d` (#438) | Intermediate reply-only contracts; **superseded** — take only `agent_start_failed` and the handled-comment redelivery record. | no | via `2b3bc73` | — |
| `2b3bc73` (#508) | Completion = exact remote head moved to the agent's commit, **or** a fresh trusted coder reply with both markers, trigger marker and `NO_CHANGE` reason (conversation or inline thread, paginated). | no — reply always required (`review_worktree.py:730-731`) | runner `review_worktree.py`, prompt; atc reply-id dedup | M |
| `66ffb7a` (#501) | One resumed turn naming the missing effect; else a marker reply + `needs-human`, feedback not consumed. | no | runner resume (reuse `runtime.py:160-164`); atc fallback reply | M |
| `a7d0b2e` (#470) | Unknown-stream fast exit also caught at completion check; `first_stream_event` evidence; fail closed. | partial — loop ends before the check (`address_review.py:303-337`) | runner `address_review.py`, `outcome.py` | M |

The attempt refund stays plane-owned (`outcomes.py:471`); `agent_start_failed`
needs the same no-charge handling and a failure identity in `review_retry.py`.

### P4 — Review coverage and aborts (runner + atc)

**Status:** ported and pushed (D80).

| Commit (PR) | Change | Autop today | Target | Size |
|---|---|---|---|---|
| `307aa9d` (#416) | Adaptive coverage: coalesce files under a UTF-16 input cap; over budget, review a risk-ranked subset with a non-approving partial verdict naming omitted paths; `review_coverage` metadata. | no — aborts on budget (`review.py:296-305`) | runner `review.py`, `review_diff.py`; atc `verdicts.py` | L |
| `d209ab4` (#413, spec 297) | One marked comment per (head, reason) explaining a `diff-coverage` / `all-files-excluded` abort. | no | runner structured abort; atc comment | M |
| `99ef7f8` (#382) | Per-runtime input-limit preflight (Kimi); turn-cap partial output attached as non-verdict evidence. | no | runner `review_diff.py`, runtime table; atc posting | M |
| `3d40aa5` (#471), prompt line only | "This is a read-only review… Do not run formatters, linters, tests, or repository commands." | no (`review.py:74-78`) | runner `review.py` | S |
| `ed6add5` (#403) | Strict `DECLINE:` / `reason:` block for pre-review repair; attempt cap per PR head, cap on an unchanged head → `needs-human`. | no — cap publishes the draft (`gates.py:125-141`) | runner `rubric.py`, `pre_review.py`; atc `gates.py` | M |
| `3ad2da6` (#510) | Reviewer startup fault (0 turns, < 10 s) retried once; per-(project, runtime) health, alert, requeue on recovery. | partial — `invocation_fault` retry only | runner `review.py`, `pre_review.py`; atc runtime-health table + requeue | L |

`307aa9d`, `99ef7f8`, `3ad2da6` add report fields; if they reach typed wire
messages, bump `protocol_min/max` in both repos in the same change set.

### P5 — Watchdogs and diagnostics (runner)

**Status:** ported and pushed (D81).

| Commit (PR) | Change | Autop today | Target | Size |
|---|---|---|---|---|
| `a7a5bd3` (#502) + `8197c16` (#517) | Shell-phase stall watchdog (300 s, only matching command output re-arms), `phase_stall` subtype with redacted tail, `CI=true` in agent env, frozen-lockfile prompts. | no | runner `runtime.py`, `tools/tool_output.py`, `setup/agentenv.py`, `prompts.py`; atc subtype | L |
| `b998e0b` (#422) | pytest gate timeout reports the last test id and stdout tail; timer/EOF race closed. | no | runner `transport.py`, `runtime.py`; needs a runner-injected pytest plugin for customer repos | S–M |
| `d0aed3e` (#442) | Freeze `time.monotonic` in the watchdog test — Autop has the same latent flake (`tests/test_run_agent.py:365`). | no | runner tests | S |

### P6 — Board, epics, intake, console (atc + runner + web)

**Status:** `5484f86`, `eef7e7b`, `23baf41` (retry part) ported and pushed (D85). `f10f526` review surfaces ported (D86); issue mentions under protocol 4 (D92). Spec 306 reaper under protocol 5 (D96). Specs 300 and 301 built (D97); 304 skipped, 305 deferred (D94); formatter step skipped (D94); Muse/MAI cancelled (D93). `c81652d` queue view (D87).

| Commit (PR) | Change | Autop today | Target | Size |
|---|---|---|---|---|
| `5484f86` (#433) | `human-task` on an epic holds every sub-issue (sweep, P0, question resume, comments, finalize). | partial — own label only (`boardrules.py:534`) | atc `boardsnap.py`, `boardrules.py`, `intake.py`, `flows/epic.py` | S–M |
| `eef7e7b` (#482, spec 302) | Timeout-draft hand-off record; move to Blocked from In Progress or Ready for Review, sweep retries on full evidence; draft excluded from stranded `pre_review`. | partial — In Progress only, no retry (`outcomes_implement.py:221`) | atc `outcomes_implement.py`, `boardrules.py`, `sweep.py` | M |
| `23baf41` (#423), retry part | Pre-review repair `incomplete_review` with rc=0 is `retrying` on the same head; repair runs keep a run dump. | no — `fix_failed` terminal (`outcomes.py:539-541`) | runner `pre_review.py`; atc `_pre_review`, `retro.py`; web state label | M |
| `f10f526` (#415, spec 298) | `@coder` in review bodies and inline comments; `issue_mention` job on plain issues. | no — conversation only (`intake_pr.py:222`) | atc intake; runner new executor | L |
| `c81652d` (#391, spec 296) | Queue view in start order with "waiting on" reasons, persisted in the sweep record. | partial — jobs list only | atc queue API; web panel | M |

## Needs an operator decision

1. **Pre-review formatter step** — `23baf41` (formatter part), `b0b8440`
   (#437), `88a567a` (#465), `69214c4` (#500), rest of `3d40aa5`. The runner
   would run the customer repo's own Ruff (untracked `.venv/bin/ruff`, then
   `PATH`; a git-tracked binary is untrusted PR content) and commit only its
   edits before the repair agent, with a per-(workspace, project, profile)
   failure counter. Python-specific and executes a customer-repo binary on
   the runner. If accepted, port the end state (`69214c4` resolution order).
2. ~~**Muse and MAI runtimes**~~ — cancelled by the operator (D93). — `969246d` (#357). D32 said they come "when that
   work reaches the core's `main`"; it has. MAI delivers `MAI_API_KEY` into a
   Kimi config file, which D34 forbids; Muse via its own CLI OAuth fits D34
   but the `*-contributor` data-sharing refusal needs a tenant policy.
   Changes `RUNTIMES` in both repos.
3. **Spec-only packages** — 300 (open the final epic PR despite deploy
   blockers, with a pending status), 301 (review-body `NO_CHANGE` trigger;
   unmerged in core), 304 (native "Blocked by" writer; needs a runner intake
   skill first), 305 (per-job check runs and reactions; **needs Checks: write
   on an App — restricted**), 306 (stalled-worktree reaper; Autop has no
   reaper at all, not even the core's closed-issue one).

## Not applicable

- `9fa837b` (#484), `d5c77ff` (#486): self-updater and template migrations (D38).
- `829afa7` (#519): docs; covered by P3.
- `b57e461` (#443): already present — every git/gh call fetches a fresh
  per-job token (`credentials/git_helper.py`, `broker.py:78-87`).

## Quick wins (S, independent)

`d0aed3e` test flake, `3d40aa5` prompt line, `3c06dbd` stale-worktree prune,
`c6248f2` bot address-review gate, `1d78186`/`b24bb7f` once `ca2c722` lands.

## Keeping this current

The core keeps shipping (four commits on 2026-09-28 alone). When a package
lands, cite its core commits in the Autop commit body and update this file's
base: the next audit is `829afa7..origin/main`.
