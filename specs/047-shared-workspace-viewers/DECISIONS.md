# Decisions — 047 Shared workspace Viewer dashboards

## D047-01 — 2026-10-12: Keep ownership separate from explicit Viewer grants

Accepted: existing workspace tenant is the only Owner; registered identities receive an explicit workspace Viewer relation. Existing owner-only enumeration remains unchanged, because webhooks and GitHub linking use it. Rejected: generic user/tenant redesign, role engine, automatic org-member admission, owner promotion. This implements the user’s accepted minimal manual-sharing scope.

## D047-02 — 2026-10-12: Audited operator command; no invitations

Accepted: inspect/grant/revoke one known workspace/registered numeric GitHub identity, expected owner confirmation, operator attribution/reason, transactional audit and idempotence. Alpha admission and first sign-in remain explicit prerequisites. Rejected: email/token invitations, member management UI, automatic account creation and automatic grant at deploy. Real production grants are outside this authoring/implementation authorization.

## D047-03 — 2026-10-12: Fail-closed dashboard allowlist and bounded live revocation

Accepted: central Viewer GET allowlist, deny every workspace mutation and non-dashboard read, including authoring conversations. Recheck session/access per emitted stream event and idle poll; no connection held across yield. Next authorization after revoke fails; already-authorized in-flight data cannot be recalled. Rejected: permitting every GET, frontend-only gating, session-expiry-only revoke and impossible zero-byte instantaneous recall.

## D047-04 — 2026-10-12: Reuse console with memory-only selection and role boundaries

Accepted: native selector, explicit role, keyed workspace subtree, owner controls hidden/management routes blocked, 15-second visible access refresh and focus validation. Transient failures conceal scoped data but retain signed-in identity. Rejected: separate Viewer dashboard, browser-stored operational identity/selection and a new selected-workspace preference service.

## D047-05 — 2026-10-12: Eight bounded repo-local stories; ATC then web

Accepted: four ATC and four web stories, per-file upper bounds ≤300 changed production lines and ≤12 tasks, one PR each. Full gates remain required, historical ATC pytest timing is not treated as an observed run. Rejected: one oversized API/UI story or lowering verification to fit. Additive migration still obeys ATC exact-revision checks: forward fixes, no automatic post-migration binary/database rollback.

## D047-06 — 2026-10-12: User-selected Astra authoring for this request

Accepted: the user explicitly said “Astra is better than sol, use astra and continue.” This session therefore authors with Astra under the user override to the default skill D100 route. Rejected: stopping again for a model change or modifying global authoring policy. The user’s request to create the epic authorizes spec/backlog publication; no live security configuration/access change is performed.


## D047-07 — 2026-10-13: Reject unknown console roles before mounting workspace pages

Accepted during web PR #124 repair: missing/unrecognized roles render a neutral
access-unavailable screen with the workspace selector, Retry and Sign out. Only
an explicitly owned default receives selection priority; otherwise retain the
API's first accessible workspace. This makes US5's fail-closed requirement real
before US6/US7 add the known Viewer control restrictions. Rejected: merely
computing `canManage=false` while still mounting all management forms, or
expanding this repair into those later stories. Focus follows the committed
workspace change in the shell instead of uncancelled animation callbacks.

## D047-08 — 2026-10-13: Run existing web CI on epic-targeted pull requests

Accepted: include `epic/**` in web CI's pull-request base filter, so story PRs
receive the same gates and screenshot artifact as main-targeted PRs. Keep push
and deployment conditions restricted to main. Rejected: relying solely on
worker-local proof or retargeting child PRs to main to obtain checks.
