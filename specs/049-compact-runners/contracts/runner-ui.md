# Runner UI contract

## Routes

Proposed `/runners/:id` is a detail destination, keyed by workspace and runner identity. Existing `/runners/new` and `/runners/:id/edit` remain specific routes; register them before the detail route. Names on active/revoked list entries link to details. Detail provides Runners back navigation in success, loading and error states. Edit save/back returns to details. Runner creation/enrollment behavior remains unchanged.

## Existing API boundary

Use existing typed endpoints through the current credentialed/CSRF client. Reads: GET `/api/v1/workspaces/{workspace}/runners`, GET that path plus `/{id}`, and GET `/api/v1/workspaces/{workspace}/projects`. Existing mutations: PATCH runner, POST runner `/{id}/drain` with existing drain boolean, POST runner `/{id}/enrollment`, DELETE runner `/{id}`. No request/response schema changes. Foreign/missing runner reads retain API error behavior, no cached fallback from another identity.

## Display and lifecycle

List rows: linked name, status, distinct drain intent when set, Configured projects summary only. Null/absent repo policy selects every current workspace project; [] none; explicit list intersects project member/control IDs. Include paused projects. Deduplicate by ID and preserve API project order. Plain-text names wrap. Unknown associations show Loading projects or Projects unavailable with retry; successful empty selection shows No configured projects. Project read failures leave runner navigation usable. Poll runner/project resources every 15 seconds while visible, once per workspace list rather than per row; return from edit reloads current configuration.

Detail retains current Runners.tsx information and Edit, Drain/Resume claiming, Re-enroll and Revoke semantics. Existing confirmations, action errors, disabled busy controls and refreshes remain. Revoked records are readable with no mutation controls. Existing EnrollmentPanel handles re-enrollment in memory and clears on Done, navigation or reload; no browser storage/logging. Preserve workspace and CSRF boundaries.

US1 temporarily leaves original list details/actions intact while creating usable detail links. US2 deletes the old list details/actions/enrollment state. Final detailed implementation exists only on the detail screen. Both routes support keyboard navigation and no horizontal page overflow at 1280×900 and 390×844; screen captures remain ignored and CI artifacts hold proof.
