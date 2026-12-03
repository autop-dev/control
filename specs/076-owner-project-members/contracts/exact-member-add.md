# Contract: exact-username project member addition

This is a proposed additive change to the inspected default-branch API. It does not claim the new request is already implemented. Prefix P = `/api/v1/workspaces/{workspace_id}/projects/{project_id}`.

## Existing behavior retained

`GET P/members` returns `{members: [Member], candidates: [Candidate]}`. Member fields are `tenant_id`, `github_user_id`, `login`, `name`, `avatar_url`, `granted_at`; add responses also return `unchanged`. Candidates remain limited to accounts admitted by the requesting owner; do not expand that legacy list to all admitted tenants. The updated console ignores candidates for adding.

`POST P/members` with `{github_user_id: positive integer}` retains the existing candidate rule, status codes and shape. `DELETE P/members/{tenant_id}` retains idempotent 204, project scope, revocation audit and attached-runner cleanup. Existing project-only member authority remains unchanged.

## New alternative request

`POST P/members` additionally accepts `{login: string}`. Exactly one selector must be non-null and supplied: login or github_user_id; reject both, neither or null selectors with 422 and no store mutation. Do not silently choose a selector when both are present. Preserve legacy positive numeric-ID validation.

Normalize login by trimming outer whitespace and matching case-insensitively. After trim require 1–39 ASCII letters/digits/hyphens, beginning and ending with a letter/digit; reject spaces, URLs, `@`, wildcards and other punctuation. This is the input contract, not a GitHub availability check. Empty/invalid input returns 422. No prefix, substring, fuzzy match or alias lookup.

Keep `authenticated`, `_owner_scope`, workspace scope, CSRF and Origin protections. For a known member or Viewer the management route is denied (403); inaccessible workspace/project returns 404; unauthenticated requests retain existing behavior. Verify the project belongs to the scoped workspace and the actor owns it before resolving target identity. Authorization failures must not reveal whether a username exists.

## Transaction and identity

Keep all new lookup behavior on `ProjectMemberStore(db, workspace_id)` with `project_id` and `actor_tenant_id` arguments. Extend the existing grant transaction without copying its insert/audit code. Lock project/workspace in the existing order; verify current owner is the actor. Resolve against `tenants.login`, not the historical admission login, using one case-insensitive exact match among known tenants. Detect ambiguity before filtering approval: multiple tenants with that name must fail, even if only one is admitted. Bound result examination to at most two matches; never return these matches as a directory. Lock the selected tenant and its `waitlist_admissions` row before committing the grant and recheck its name/eligibility under those locks. No grant is allowed from stale pre-lock lookup results.

A valid target is one existing tenant with a waitlist-admission record, regardless of `admitted_by`. Existing allowlist-only tenants without that record are unavailable. Membership remains keyed by immutable tenant/GitHub identity. A missing/removed admission or renamed/deleted target at revalidation returns the same unavailable refusal, with no mutation. No tenant, workspace or admission is created.

Owner-as-target remains 409 (`the workspace owner is always a member`); conflicting Viewer remains 409 (`remove Viewer access first`). Check owner-as-target after authorized identity resolution, before ordinary target-approval refusal, matching the legacy owner's special rejection. A valid approved account already in this project returns 200 with `unchanged: true`; a new grant returns 201 with `unchanged: false`, both with the existing Member shape. Unavailable/unknown/not-approved/ambiguous names return 404 with the existing generic `member candidate does not exist` detail, without disclosing another account or its admission state.

Reuse existing membership uniqueness, workspace/project locking, and transactional audit: exactly one `project.member.granted` event per actual grant, containing project ID, target tenant/GitHub IDs and actor tenant ID, within the workspace. No typed username, credential or new platform metadata is logged. Existing revoke audit and runner-detachment transaction remain unchanged. Concurrent identical requests result in one row and one grant audit; failure rolls back both. Existing account data changes still preserve membership identity.

Username means the name most recently recorded in Autop at admission or sign-in. A rename outside Autop is not polled. The user can sign in again to refresh it; only the then-stored name resolves, and duplicate cached names are refused. Do not claim live GitHub-name validation.

## Console behavior

Use the existing owner-only Project Members tab and typed same-origin API client. Provide a labeled “GitHub username” input and Add action with help text “Enter the exact GitHub username of an account approved for Autop.” State in help/validation that an account renamed on GitHub may need to sign in to refresh its name. No suggestion list or API call on keystrokes.

Retain initial member-list loading/error/retry and empty-member states. Empty or invalid input cannot submit; keep focus visible and permit keyboard submission. Preserve the single-flight guard across add/remove, disable while pending, and submit one POST per action. On success use the returned member, deduplicate by tenant_id, clear the input and retain removal confirmation. On failure retain the input and current members, use the shared inline error treatment, and allow correction/retry. A failed grant never adds a visual row. Unknown and unapproved names have identical user-facing messaging. An existing membership stays one row on idempotent success.

No owner controls or members requests are introduced for members/Viewers. Do not add waitlist navigation for non-admins; the existing example-user-only affordance may remain. Form and error text must fit 1280×900 and 390×844 without horizontal overflow; local screenshots of both are required and ignored in Git.

## OpenAPI snapshot coordination

The inspected ATC `openapi.json` and web `tests/support/openapi.json` are byte-identical before this feature. Both stories can independently apply the same bounded schema change without a sibling publication token. Preserve the document's sorted keys, two-space indentation, Unicode handling and final newline. Only replace `components.schemas.MemberAdd` with this agreed schema; route and response schemas remain unchanged. Runtime validators enforce selector exclusivity, trimmed login syntax and presence rules; optional-null schema branches do not authorize an explicitly null selector at runtime.

```json
{
  "properties": {
    "github_user_id": {
      "anyOf": [
        {"exclusiveMinimum": 0.0, "type": "integer"},
        {"type": "null"}
      ],
      "default": null,
      "title": "Github User Id"
    },
    "login": {
      "anyOf": [
        {"maxLength": 39, "minLength": 1, "type": "string"},
        {"type": "null"}
      ],
      "default": null,
      "title": "Login"
    }
  },
  "title": "MemberAdd",
  "type": "object"
}
```

ATC regenerates through its existing exporter and asserts this schema in its snapshot coverage; web applies the same schema to its test fixture. Unrelated upstream schema changes are not overwritten. Before final release, the normal cross-repository contract comparison must pass; any drift is a repo-local automated repair, not a human step. This contract is sufficient to derive the intended identical bytes against the inspected baseline.
