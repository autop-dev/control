# Decisions: Show queued and running work above finished entries in the Jobs list

## 2026-10-11 — Standalone issue against `main`, not a child of the closed epic

web#65 was filed as a child of epic atc#81 on 2026-10-09 and detached four minutes later; the epic closed and its integration branch was released to `main` in web PR #66 on 2026-10-10. The body kept `Integration branch: epic/024-console-operations` without a native parent, so every sweep claimed the card, set it to In Progress, then refused the job (`epic-base: declared epic has no native parent`) with no visible hold. The story is now a standalone issue: no parent, no `Integration branch:` line, one PR from a branch off `main` targeting `main`, which deploys the console under the approved CI exception (D84/D90). The issue is re-pinned to this commit; the 2026-10-10 entry above records the original epic placement.

Rejected alternatives: re-attaching the issue to atc#81 (closed and Done; its branch is nine commits behind `main` and would need a second release); filing a fresh issue (loses the operator's P1 label and the authored body for no gain).

## 2026-10-10 — A new spec under epic atc#81, not an edit of spec 024

The request arrived as a change to epic atc#81, whose seven children pin `autop-dev/control@1641c78…:specs/024-console-operations/spec.md`. Editing spec 024 would require re-pinning every filed child (and two are already merged), so this feature is a separate numbered spec that cross-references 024, filed as an eighth child of the epic on the same `epic/024-console-operations` integration branch. The epic body's story map gains the new child at filing time; the pinned 024 files stay immutable.

Rejected alternatives: amending spec 024 and re-pinning seven issues (churn for a presentation change); filing the story without a spec (loses the readiness gate and the recorded defaults).

## 2026-10-10 — The user's answers to the three open questions

- **Group composition and order (user).** The in-flight group is every non-terminal job (`queued`, `leased`, `reconciling`, the State filter's existing `Queued or running` set) plus every running board sweep. Inside it, running entries come first (`leased` and `reconciling` jobs and running sweeps, newest first as today), then queued jobs oldest first, so the queue reads in pickup order. Rejected: the author's default of keeping the plain newest-first order inside the group (hides which queued job runs next); only `queued` and `leased` with sweeps left chronological (a running sweep is the plane's own in-flight work and `reconciling` is not finished).
- **Sweeps among the running entries (author's assumption, stated for veto).** A running sweep has no queued state, so it is a running entry sorted by start time among the `leased` and `reconciling` jobs, never among the queued jobs. Rejected: a fixed position for sweeps (first or last in the group), which would misstate their timing relative to running jobs.
- **The bounded sample (user kept the default).** Partition the same newest-100 merged sample; no extra request, spec 024 FR-016 holds; an in-flight job older than the 100 newest entries stays out of the sample as today. Rejected: a third read for non-terminal jobs per refresh (complete in-flight group at the cost of amending 024 FR-016/S4.4 and a third request every five seconds; a possible follow-up if the sample proves too small in practice).
- **Presentation (user kept the default).** Labelled group rows inside the one table (`Queued or running (N)`, `Finished`), shown only when both groups have entries, so a single-group list (for example under a State filter) looks as it does today. Rejected: two tables (column widths diverge, two captions, more markup to keep aligned); a divider without text (does not say what the division means).

## 2026-10-10 — Supersedes spec 024 FR-013 narrowly for the Jobs page

Spec 024 FR-013 required one deterministic newest-first list of at most 100 entries. The same 100 entries are now shown in two groups: the in-flight group ordered running-newest-first then queued-oldest-first, and the finished group newest first; the merge, cap, tie rule, 100 limit, sweep rows, filters and the two-read budget are unchanged. Spec 024 FR-012's "row order is unchanged" continues to govern the project detail table and is replaced on the Jobs page by the grouped order. The reason is the user's explicit request that in-flight work always sit above finished work, with the queue in pickup order.

## 2026-10-10 — Unknown states are finished, cancelling jobs are running, queued order is creation order

Author's decision. A state the console does not recognise (a newer plane) is never promoted to the top; only the known in-flight set is. A `leased` job with `cancel_requested` is still running until the plane reports `cancelled`, so it stays a running entry with its existing `cancelling` note. Queued jobs are ordered by creation time (identifier on ties): the plane leases by priority before age, but reproducing that in the console would duplicate scheduler policy; creation order is the stable, explainable approximation, and the project queue page remains the authority on the exact pickup order.

Rejected alternatives: promoting any non-terminal-looking unknown state (a typo or new terminal state would claim the top); moving cancelling jobs to the finished group early (misreports what the runner is doing); sorting queued jobs by priority then age (scheduler policy copied into the console, and it would drift).

## 2026-10-10 — Scope: web only, Jobs page only, one story, no blocker

The plane already returns `state` on the list read and `finished_at` on the sweep read; no ATC change. The project detail Recent jobs table keeps the plane's order (it links to the project's grouped Jobs list). Estimated 55–140 changed production lines in two web files; one P2 issue in `autop-dev/web`, child of `autop-dev/atc#81`, `Integration branch: epic/024-console-operations`, no blocker (web#51 and web#52 are merged into the branch; open web#55 shares no file), no human-only step.

## Verification record

Authoring checks: one story with seven scenarios, ten FRs each mapped to a scenario, four success criteria, eight tasks, per-file ranges with a 140-line upper bound, zero clarification markers after the user's 2026-10-10 answers, both checklists complete. Evidence: `autop-dev/web` `origin/epic/024-console-operations` (`6620515`) `src/pages/Jobs.tsx` 12–18, 36, 54–67, 122–185, 257, 304; `src/api/types.ts` `JobState`, `TERMINAL_STATES`, `SweepHistoryEntry`; `src/pages/ProjectDetail.tsx` 21, 274–284; `src/styles/jobs.css`; `src/App.css` 161, 441–470, 935; `tests/sweep-history.spec.ts`, `tests/console-design.spec.ts` (S5.1, S5.3, `shared_job_context_mobile_keyboard_no_fanout`, `readJobRows`, `measureJobsFit`), `tests/runners-jobs.spec.ts` 134–138, `tests/screenshots.spec.ts` 174–178, `tests/support/mockApi.ts` fixtures; `autop-dev/atc` `origin/main` `atc/api/v1_runners.py` 397–408. Implementation and gates are future assigned work; gate runtime unknown.
