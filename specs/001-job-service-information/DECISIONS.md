# Feature decisions

## 2026-09-30 — F001: Console detail scope and accounting definition

The user confirmed on 2026-09-30 that “job description” means console JobDetail. Display model/reasoning per actual invocation, sum execution intervals excluding queue gaps, and aggregate observed usage with partial/unavailable provenance. Rejected: GitHub description/comment changes, last-result-only totals and created-to-updated job duration.

## 2026-09-30 — F002: Durable presence-aware telemetry and approximate cost

Use a protocol 6 allowlisted normalized summary stored on each attempt, compatible with protocols 1–5. Preserve explicit zero vs absent data, cumulative session accounting and reported/rate-table USD estimate provenance. Rejected: folding last 500/pruneable events, missing-to-zero coercion, live billing and pricing requests.

## 2026-09-30 — F003: One issue, coordinated repository PRs

One US1 in atc names runner/web. For this cross-repo story, readiness's “one PR per story” means one PR per affected repository, as required by canonical control/AGENTS.md and constitution. Rejected: synthetic epic or a single impossible multi-repository GitHub PR. Additive rollout keeps main releasable.

## 2026-10-02 — F004: Superseded by spec 004

The single cross-repo story exceeded the 300-line story cap (C8): its plane half alone reached 525 production lines on `feat/issue-2` and the job timed out. The operator asked to rework `autop-dev/atc#2` as an epic and to start fresh. Spec 004 carries this feature's accepted behaviour in bounded stories and adds status, time and progress. Rejected: re-pinning #2 to this spec, and continuing the stalled branch.
