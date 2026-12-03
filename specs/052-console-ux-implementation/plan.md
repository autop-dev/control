# Implementation Plan: Console UX system

**Branch**: `052-console-ux-implementation` | **Date**: 2026-10-16 | **Spec**: [spec.md](spec.md)

## Summary

32 bounded web stories implement the full published blueprint: Stage 0 library compatibility, Stage 1 correctness/recovery, Stage 2 navigation/forms/density, Stage 3 conditional component adoption over eight surface groups. One epic in `autop-dev/web` and one child per story. Control owns this packet, not product code.

## Technical Context

- TypeScript ~6.0.2, React 19.2.8, Vite ^8.3.0 SPA, plain CSS and Playwright ^1.63.0; exact installed values are in pinned web package/lock. No Ant is currently installed.
- Existing fetch/client/session/resource/router/safe-content boundaries remain. No database, schema, API endpoint, wire, config-key, GitHub-label or board-field contract changes.
- New local contract: Work route, Jobs-only return_to query, memory-only dirty navigation coordination and presentational adapters. Existing URLs remain canonical. Consumers: web pages/router only; no API/runner rollout order.
- Target: existing static same-origin console under unchanged Vite/Firebase CSP. No new browser persistence (existing sidebar preference alone remains).
- Scale: current bounded collections, jobs/sweeps sample up to 100; no totals/pagination assumption. No invented latency/SLA target.

## Constitution Check

Pre-research and post-design review: PASS. Tenancy and organisation ownership unchanged; no credential crossing or plane/runner changes; existing guards, server authority and protocol preserved; no live deployment/scheduling. UI requests remain workspace-scoped, CSRF stays in memory, safe text/links and token boundaries remain. Native private-content concealment outranks stale-template convenience. Every story has acceptance tests, required final gates, one repo PR and upper bound below 300; generated lockfile-only exception is explicit D051-04.

## Phase 0 research

Read current source and copied input documents pinned at `autop-dev/web@dea4ae1da40cc2796b1fa1389656e0e6615731e8`. Official Ant docs accessed 2026-10-16 document zeroRuntime/static extraction, motion and wave settings; they do not prove current app behavior. US1 is the empirical admission gate. See `inputs/research.md` for primary URLs and rejected alternatives. No unresolved product question; runtime compatibility remains a required test, not an authoring ambiguity.

## Phase 1 design and contracts

Essential implementation contract: declared `contracts/ui-contract.md`; all four original documents declared under `inputs/`. Tasks bind to that contract and the copied original designs. Reconcile source on assigned integration branch before editing; do not overwrite unrelated work or copy historical source blindly. Supplementary `inputs/data-model.md`/`inputs/quickstart.md` summarize the same rules.



US1 pins exact dependencies and a production-build probe. Expected minimum candidate subset is Button, Typography, Alert and Tag. Extra form/input/list/description primitives are optional and require explicit admission evidence. Ant Select, Modal, Drawer, Table, notification portals and pagination are not blanket-admitted. Native select is the required foundation; NativeDialog or tested inline fallback owns confirmation. If the minimum subset fails, stop adoption and report a blocking no-go. Independent native correctness/hierarchy stories may proceed. No CSP, security/session policy, deployment identity, API or protocol change is allowed.

Static extractor output is an ignored build artifact consumed as a same-origin asset. Do not check generated CSS into Git or use inline style attributes. Exact versions and admitted subset live in `web/docs/ux-audit/052-console-ux-implementation/compatibility.md` and later story PR evidence; they do not require changing this pinned input spec. Changes to this behavioral contract require new control publication/re-pinning.

## State and navigation

Jobs return_to accepts only a single-leading-slash /jobs route and allowlisted project/state/kind query. Reject protocol-relative/external URLs, credentials, hashes, unexpected paths, malformed escapes and unknown query keys; canonicalize known query values against current filter options, retaining a selected project id as opaque same-workspace query context. No arbitrary redirects or credentials in state. Default is the existing project-filtered Jobs URL. Only links originating from Jobs carry that context; reuse of JobTable elsewhere stays unchanged.

Dirty settings coordinator owns Identity/JSON dirty bits, current project/config_version and the single-flight ref. Before a save replaces a dirty sibling: Stay (no request), or Discard sibling and save (one request, reset only on successful authoritative response). Refusal preserves drafts. Quiet refresh with newer config_version cannot silently reset or allow a stale whole-config submission: show Stay/Reload; Reload requires explicit discard, then fetches/reset from server. Do not shallow-merge unvalidated JSON drafts.

Router draft blocker supports normal in-app links, browser Back/Forward, and beforeunload. Stay cancels destination; Discard proceeds once; multiple attempted destinations do not queue multiple mutations/dialogs. Use explicit unblocked session navigation for sign-out, access revocation and workspace switching; all private content/drafts clear immediately. Browser modified clicks remain native. Pending voluntary task departure is disabled and announced, not queued for automatic later execution.

Project /projects/:id remains Overview. /projects/:id/work reuses the current component with section prop and preserves current panel implementations/order. Overview shows identity/summary/routing/coverage; Work shows Implement, Queue, Pulls, Plan work and Recent jobs. Map legacy #implement, #queue, #pulls, #plan-work and #recent-jobs to Work plus same anchor; unsupported anchors stay safe on Overview. Existing settings, board and authoring URLs remain. Settings link owner-only. Danger zone lives last in owner Settings and retains typed-slug deletion semantics. Any same-project section change under a dirty settings guard follows its decision first.

Mobile filter density threshold: in a fictional loaded Jobs fixture at 390×844 with active filters, determine whether filters/status push the first existing job link below y=844. Also inspect 200% zoom and source-error cases. If reproduced, native disclosure on phone with summary/count/Clear outside; desktop stays expanded. If not, no filter-collapse code ships. Record fixture/measurement/disposition in `web/docs/ux-audit/052-console-ux-implementation/mobile-filters.md`. Error message height alone is not evidence that hiding controls helps recovery.

## Common templates and preservation

Templates are presentational and accept source name/data-present/error/retry/back/stale policy. Fetching remains in established endpoints/useResource. Default stale data is usable only when caller permits it. Access boundaries always conceal old content; RunnerDetail intentionally conceals on any refresh error and Board keeps existing replace-with-retry behavior. Do not weaken those policies to satisfy generic P-06 language.

Shared controls keep one primary per task region, secondary navigation/refresh and last destructive actions. Existing safe Link/ExternalLink/GitHubLink/OutcomeText/LogStream remain adapters; never replace text rendering with unsafe HTML. Tokens remain masked, one-display and memory-only; no generated commands include secrets.

Adoption stories replace only named wrappers/actions/state/header markup and small CSS areas. They do not replace entire page bodies or mechanically migrate every tag. Keep existing semantic HTML where a candidate has no admission evidence. Recount added+deleted code and split/re-pin before broadening the story. This is explicit native integration, not an unapproved alternative library fallback.

## Verification and publication

Each story writes named acceptance tests alongside implementation, self-reviews, then runs npm run lint, npm run typecheck, npm test separately with observable output (autop-tool-output in runner jobs). No baseline tests or intermediate red/green runs. UI changes additionally capture relevant 1280×900 and 390×844 screenshots, inspect both, and run applicable 200% zoom/reduced motion/forced colors/keyboard cases. CI screenshots-<head sha> is proof of record; ignored local images never enter Git. US1's compatibility suite additionally fails on CSP console/securitypolicyviolation, injected styles/inline attributes and remote asset requests. Do not skip full gates or extend deadlines to fit.

One bounded PR/story in web targets epic/052-console-ux-implementation. The final epic release alone targets main and can deploy through existing CI after all gates. Jobs never merge, change scheduling, broaden tokens or invoke production operations. Proposed decisions in PR body transfer to control when job cannot publish there. Preserve existing setup #105 and open write-plan #106/PR156; exact overlap is inspected on the integration branch before editing.


## Project Structure

`web/src/design/` holds narrowly admitted theme/provider/candidate seam; `web/scripts/extract-ant-styles.ts` emits ignored build CSS. Shared presentational adapters live in `src/components/`; integer/return/router helpers in `src/lib/`; existing pages/styles own behavior. Tests use `tests/support/mockApi.ts`, existing per-family specs and new narrowly named UI specs. No runtime code in control.

## Delivery stages and dependencies

There is no shared Foundational task phase: native correctness stories are independent of the Ant experiment. US1 is a validation story; only Stage 3 depends on its green outcome via US18. US2–US10 deliver P1 correctness; US11–US17 bounded hierarchy/form/native-dialog increments; US18–US32 conditional theme/templates/surface adoption. Actual story dependencies are listed in tasks.md and issue bodies, with native blocked-by links added only after confirmation. US13 may deliberately finish with evidence and no layout change. US1 cannot be marked complete if its minimum subset fails; report a blocking no-go and keep adoption blocked.

Integration branch: epic/052-console-ux-implementation
Integration repositories: autop-dev/web
Release order: web

All child PRs branch from/target that branch. No integration refs or issues are created before Step4 explicit yes. Release PR CI may deploy existing web target under the existing exception; no operator infrastructure/deployment action is bundled. Existing closed #105 is preservation context, open #106/PR156 owns write-plan feature; no blanket blocker or duplicate deliverable.

## Verification runtime and deadline feasibility

Every story: npm run lint; npm run typecheck; npm test, separately, after implementation/test coverage/self-review. Visual changes: capture/inspect target pairs plus relevant keyboard, 200% zoom, reduced motion and forced colors; keep CI screenshot artifact. US1 extends production-CSP checks to the candidate subset; tests are not live I/O.

Prior measured runtimes from source rollout: lint 0.5s, typecheck 3.6s, full suite 1.8min (352 pass); npm ci 1.6s. New suite, screenshot capture and inspection runtime unknown. Current assigned runner deadline is not in the authoring packet. Plan small targeted edits, reserve at least the observed suite time plus unknown visual/test/review/publication time, and verify the assigned deadline before implementation. If headroom is insufficient, split scope/re-pin rather than skip gates or raise timeout. US1 has the highest uncertainty and must not absorb migration work.

## Complexity Tracking

No constitution exceptions. Generated lockfile metadata only uses previously approved D051-04; count/report actual delta, with all handwritten code/config/scripts/styles budgeted. Static generated CSS stays ignored build output. Every scenario has a named test; tasks per story stay 4–8 and code upper bounds 20–250. Size ranges describe small wrapper/guard changes with current page bodies retained; tests/fixtures/documentation are excluded but mandatory.
