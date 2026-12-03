# UI implementation contract

The copied inputs retain audit/proposal/wireframes/rollout at their exact published bytes. This contract resolves implementation-specific choices without changing those historical documents.

## Admission and architecture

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
