# Decisions: Compact runners

## 2026-10-15 — Preserve existing capabilities in a web-only presentation change

Keep existing detailed facts and Edit, Drain/Resume claiming, Re-enroll and Revoke behavior on a dedicated screen, preserving the shared edit form. Reject new telemetry, job history and runtime controls as unrelated to the requested relocation. Existing workspace-scoped reads/mutations suffice, so reject an API/schema/protocol change. Evidence: web src/pages/Runners.tsx, RunnerEdit.tsx, src/api/endpoints.ts and src/api/types.ts at 527733753aa6e3257547b47e8384ac342c55da3d.

## 2026-10-15 — Show configured project membership

The user selected Configured projects over Reported-ready projects. Derive membership from policy repository identifiers intersecting each project's repo_ids and control_repo_id, including paused projects. Null/absent policy is unrestricted; an explicit empty list is none. Deduplicate by project identity and keep project names visible with wrapping. Reject capabilities.repos and runtime eligibility as membership sources; readiness is separate. Evidence: ATC atc/store/runners.py permitted_repo_ids and workspace_repo_ids at 18b5353c82f6d281afef36b5413c2e91630c3d3c; web src/lib/projectRepos.ts confirms inclusion of control repositories. No organisation-repository requests are needed.

## 2026-10-15 — Split destination and overview into two bounded stories

US1 is the P1 foundation; US2 is P2 and blocked by US1. Epic priority remains P2. Both use epic/049-compact-runners in web. US1 temporarily copies the current detailed presentation into a new page, preserving list behavior until US2 removes it. Reject a shared-component extraction in US1: both sides of a move count against the 300-line limit and add work with no final reuse. US1 limit 265; US2 limit 295, including deletions. Final state has only the new detail implementation. Existing web main CI may deploy under D90; no new human-only step or infrastructure action.

## 2026-10-15 — Isolate resource identity and distinguish unavailable summaries

Key resource-owning views by workspace and runner as appropriate because useResource retains previous data on refresh failure. Reject changing the generic hook for a local presentation feature. Project-load errors show unavailable with retry and retain detail navigation; they never imply no configured projects. Preserve the existing 15-second visible-tab refresh and add one workspace project read per overview refresh, not per row.
