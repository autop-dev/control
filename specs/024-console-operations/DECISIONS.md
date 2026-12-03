# Decisions: Console operational clarity

## C024-1 — 2026-10-09: History-only move, P2, right-chevron inset

Operator answers: only board sweep HISTORY moves into Jobs list; Sweep now remains on Project. Priority P2. Dropdown chevron remains on right and shifts slightly left to increase right inset. Rejected: moving the mutation, escalating priority, or relocating chevron to the left side. These are user choices; the quantitative defaults below are authoring choices.

## C024-2 — 2026-10-09: Additive read contracts and bounded mixed sample

Provide runner attribution as live/current or latest historical attempt in one workspace batch. Add one all-project workspace sweep read with optional project filter. Default Jobs merges100 jobs/100 sweeps into latest100 using creation/start time and deterministic type/id ties. Existing job-only State/Kind filters exclude sweeps with a visible hint. These limits/filter/tie rules are chosen design defaults, not user-specified numbers. Rejected: N+1 details/projects, fabricated sweep jobs/runners/PRs, or a choose-project-only view that hides default history. No runner wire/schema/scheduler change; rollout atc then web.

## C024-3 — 2026-10-09: Problem-first Overview

Give escalation the full-width lead panel,≥1.8×each desktop secondary, show10 escalation items versus5 offline/paused items, and remove Inventory/Recent jobs and positive empty-state/complete-step copy. Width ratio/counts and neutral `No items to display.` are chosen defaults implementing most-space/no-positive intent. Preserve unavailable/stale source warnings and unfinished setup. Rejected: equal cards, merely reordering with unchanged statistical clutter, or suppressing errors as zero problems. Supersedes contradictory presentation parts of specs006/010 only; pinned historical files are unchanged.

## C024-4 — 2026-10-09: One browser-local appearance preference

User request to remember collapse supersedes spec015 FR-012/no-storage presentation condition and web's API-only reload-state convention narrowly. Store only exact true/false under autop.sidebar.collapsed.v1, write after explicit toggle, tolerate read/write failure. No token, session, identity or operational state. Rejected: API/SQL machinery for a local appearance choice, sessionStorage that loses browser-reopen preference, storing account data, or deleting existing security gates. Amend web/AGENTS convention and security allowlist as part ofUS6; preserve all credential non-persistence checks. No cross-tab/cross-device sync.

## C024-5 — 2026-10-09: Seven bounded repo-local stories

Split read contracts, job context, mixed history, Overview, shell preference and select spacing into seven≤300-code-line stories and one epic in ATC, with atc/web integration branches and explicit dependencies. Budget counts additions+deletions including markup/styles, with tests excluded but mandatory. Rejected: one oversized console issue or one issue per low-level task. No foundational phase, so independent stories do not gain an invented blocker. Main CI deployment remains a later release consequence under the existing exception; authoring implements/deploys nothing.

## C024-6 — 2026-10-09: Quantify slight chevron movement

Choose normal-mode0.6rem right inset with0.5–0.75rem tolerance, preserve native single-select semantics and forced-colour fallback. This is an implementation default, not an exact measurement demanded by user. Rejected: arbitrary left-side icon, remote icon/CSP exception or bespoke select widget.
