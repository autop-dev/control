# Pinned discovery evidence — 2026-10-16

Source docs and inspected product source: `autop-dev/web@dea4ae1da40cc2796b1fa1389656e0e6615731e8` (remote main, merged audit PR #158). The four copied document inputs are byte-for-byte files from `docs/ux-audit/051-console-ux-system/` at this SHA. They are design evidence, not runtime proof.

Workspace/control/web AGENTS and constitution were read. Control origin is git@github.com:autop-dev/control.git; board is autop-dev/1; web owns console code. Preserve all unrelated dirty worktrees. No product implementation performed during authoring.

Verified code observations:
- ProjectDetail TriggerImplement and Settings DetailsForm use parseInt; ProjectNew board validation uses equality to trimmed input but lacks shared safe-integer check.
- Settings IdentityForm and ConfigForm each submit the whole config. configSaving ref serializes saves, onSaved increments the sibling key; DetailsForm is a partial patch. Quiet audit refusal can re-fetch the project.
- ConfirmButton in components/ui.tsx only disables confirm while busy; Keep unsets armed; current consumers include project pause, job cancel/re-run, Orgs unlink, RunnerDetails actions and ProposalCard.
- Jobs uses URL project/state/kind, keyed resource responses, LIMIT=100, merge and running/queued/done group functions. JobTable is reused by Overview/project pages; current detail Back is project-only. Do not globally add collection context to those other tables.
- ChatPage uses matching explicit project or available[0]. NewChat preserves explicit model override, first-send session reuse and draft on refusal.
- RunnerEnrollment extends Runner and includes id; endpoints.createRunner returns RunnerEnrollment. ATC api/v1_runners.py _enrollment includes _runner (with id). No API change is needed for completion. Treat absent/malformed runtime id defensively.
- Router is a small useSyncExternalStore history wrapper; Link calls navigate and respects modified clicks. App and SessionProvider initiate session/workspace redirects. Dirty blocking must explicitly bypass those boundaries.
- RunnerForm has checkbox choices and numeric inputs, no select. Do not invent a select migration there.
- ProjectDetail can serve sections through a prop, preserving panel bodies and imports. Avoid moving/copied panel implementations. Board stays existing URL and cached read-only behavior.
- RunnerDetail intentionally conceals detail on any resource error; maintain this stronger policy even though shared state templates allow stale data elsewhere.
- Source styles are plain CSS; Ant is absent. Static extraction output belongs in ignored build output, not committed generated CSS.

External overlap checked through GitHub: web#105 closed 2026-10-16T16:38:58Z, implementation already available; preserve setup entries/checklist. web#106 remains open, PR #156 feat/issue-106 owns write-plan-specific card/confirmation/progress/retry. Shared primitives must integrate whichever version exists at execution and must not recreate its deliverable or invent a blocker on the whole epic.

Sizing authorization: control spec 051 DECISIONS D051-04 (2026-10-16) records operator approval for generated dependency-lockfile changes alone above 300 lines. It does not exclude handwritten package/build config, markup, styles or scripts. Only US1 may use this exception; count and disclose its actual generated lockfile delta separately.

Observed gate runtimes from pinned rollout.md: npm ci 1.6s; lint 0.5s; typecheck 3.6s; full suite 1.8min, 352 passed, screenshot cases intentionally skipped in that prior documentation job. Screenshot and new compatibility/accessibility suite runtime unknown. These are prior measurements, not authoring execution or guarantees.
