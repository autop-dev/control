# Research: workspace sharing

2026-10-12. All technical uncertainties resolved by code inspection at the ATC/web commits in plan.md.

- Decision: separate console membership access from IdentityStore ownership enumeration. Rationale: installation webhook callers enumerate the existing method. Rejected: broadening owner methods.
- Decision: derive Owner from workspaces.tenant_id and store Viewer relations only. Rationale: no ownership migration/promotion or duplicate authority. Rejected: generic role engine or user/tenant rewrite.
- Decision: positive Viewer dashboard GET allowlist plus unsafe-method denial in workspace_scope. Rationale: newly landed authoring conversations are outside dashboard scope and future capability reads must fail closed. Rejected: all-GET-is-safe assumption and scattered mutation checks.
- Decision: per-event/idle live access checks with explicit in-flight semantics. Rationale: current 55-second connection window is too stale; no transaction crosses network yield. Rejected: session-expiry-only revoke and impossible recall of transmitted data.
- Decision: memory-only selector, keyed subtree and bounded /me refresh. Rationale: existing router/resource/stream patterns can be reused without browser storage or a new dashboard. Rejected: new persisted selected-workspace backend preference.
- Unknown operational measurements: full product gate runtimes and configured job deadline; implementation must reserve headroom as plan.md states. No fabricated performance benchmark or production test is claimed.
