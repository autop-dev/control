# Read-only intake evidence seed

2026-10-16. Web baseline: `5df90490738ebd8d0e65d2a307e35bf5a1ce292d`. Control baseline: `2afd121a0bd153c43015677e62793b53fdfdd7f2`. These observations guide the assigned audit; verify them against its actual checkout before reporting findings. They do not substitute for its complete route/state review.

| Surface / source at baseline | Verified intake fact / audit lead |
| --- | --- |
| `src/App.tsx`, `lib/session.ts`, `SessionProvider.tsx` | Existing owner-only management routes, viewer reads, public guides, safe sign-in return paths and workspace access barriers must be preserved. Collection/detail navigation already exists for Projects, Organisations and Runners. |
| `src/pages/ProjectDetail.tsx` | One page includes summary, flow routing, implement issue, queue, pulls, conversations, recent jobs and delete. Evaluate hierarchy and section/task navigation; do not duplicate existing collection/detail work. |
| `src/pages/ProjectDetail.tsx`, `TriggerImplement` | `Number.parseInt(issue,10)` with a positive-integer check accepts a numeric prefix such as `1abc`; proposed strict input validation must preserve server validation. Repository load errors outside the paused-coverage case can leave the implement panel showing Loading. Source-verified, not browser-reproduced in intake. |
| `src/pages/ProjectSettings.tsx`, `DetailsForm` | Board number uses parseInt without the new-project form's full-string comparison; inspect numeric validation consistency. |
| `src/pages/ProjectSettings.tsx`, page remounts | Identity and JSON config forms send the whole config, serialize saves, then remount the sibling form. This prevents stale writes but can discard unsaved sibling edits. Preserve concurrency protection while proposing an explicit draft policy. |
| `src/pages/ProjectNew.tsx` | Existing numbered fieldsets are one scrolling form. It already validates full-string board number, organization ownership, repository coverage and paused control coverage. Assess progress/review/back/cancel guidance without inventing absent safeguards. |
| `src/components/ui.tsx`, `ConfirmButton` | Confirmation is inline with generic Keep. Pending disables confirm but not Keep; cancelling/rearming while a mutation runs warrants review. Proposed common confirmation should explain impact and prevent pending reentry/dismissal. |
| `src/pages/Jobs.tsx` | URL filters and bounded merged job/sweep ordering already exist; limit 100 is not disclosed in the page, no clear/reset action, projects-resource errors are not surfaced with its selector. Avoid inventing true totals or backend pagination. |
| `src/pages/JobDetail.tsx` | Back link always uses project-filtered jobs, losing prior state/kind/all-project collection context. Outcome, timing, attempts, logs and safe re-run/cancel rules already exist. |
| `src/pages/Overview.tsx` | Attention-first categories, independent stale/error states and unfinished onboarding already exist. Offline runner entries lack links to the newly available item page; propose contextual recovery. |
| `src/pages/RunnerNew.tsx`, `Enrollment.tsx` | Enrollment token is masked and volatile by design; Done returns to the list instead of the created runner's item page. Assess completion/recovery without storing token or putting it in a URL. |
| `src/pages/Runners.tsx`, `RunnerDetail.tsx`, `RunnerDetails.tsx` | Current compact runner collection and item route are already implemented. Preserve control capability gates, pending/revoked behavior, policy/reported differences and explicit force-action warnings. |
| `src/pages/Chat.tsx`, `ChatHistory.tsx` | An invalid explicit project selection can silently fall back to the first project. Evaluate wrong-context risk and recovery. |
| `tests/chat.spec.ts`, test `New chat uses its explicit model when the project default is unusable` | Do not classify ignoring route.ok as an unconditional bug: explicit selected chat models intentionally override an unusable project default. Preserve this tested behavior. Assess inconsistent entry-point explanation instead. |
| `ProjectBoard.tsx`, `ProjectQueue.tsx`, `ProjectPulls.tsx` | Board is read-only with caching/truncation disclosure; queue has plane start order/holds; pull rows explain evaluated merge decisions. No proposed reordering/moving/merge controls without new product authorization. |
| `vite.config.ts`, `firebase.json`, `tests/security.spec.ts` | CSP uses local assets and style-src/script-src self. Keep current policy unchanged; Ant zeroRuntime alone does not prove every dynamic style/overlay is compatible. |
| `tests/console-design.spec.ts` | Current brand is light/cream with gold accent, with contrast/focus/forced-colors/reduced-motion/mobile checks. Older dark-style design records are not the current direction. |

Parent-session fictional fixture observations: long project detail mixes the sections listed above; at 390×844 the Jobs filters occupy much of the initial viewport before the table. Treat these as seed observations to reproduce or label unverified, not current screenshots or proof supplied to this job.

Known open work: https://github.com/autop-dev/web/issues/105 (setup entry points/checklist) and https://github.com/autop-dev/web/issues/106 (write-plan confirmation/progress). Audit independent; integrate their intended UX, do not create replacements or require their merge first.

Primary Ant references checked 2026-10-16:
- https://ant.design/docs/react/customize-theme/ — zeroRuntime from v6, static CSS/import/extraction options; no blanket CSP compatibility guarantee.
- https://ant.design/components/config-provider/ — dynamic wave styles and wave disabled option; assess motion and dynamic effects.

No product tests, production operations, App installations, credentials reads or source-core changes were performed during authoring. A temporary metadata-only Ant dependency probe changed no product files; future dependency adoption needs its own approved implementation and the operator's generated-lockfile-only exception. This docs story installs nothing.
