# Decisions — 076 Owner project members

## D076-1 — 2026-11-14: Extend owner eligibility independently of admission

The user explicitly confirmed that other project owners must be able to add members to their own projects. This supersedes spec 061's requester-as-admitter restriction for this follow-up. Rejected: treating the request as expanding platform waitlist administration. Waitlist authority stays with example-user as an inference from the confirmed scope; candidate discovery was open at initial drafting and is resolved by D076-3 below.

## D076-2 — 2026-11-14: Reuse the membership foundation

Plan an incremental follow-up to spec 061. Rejected: reimplementing project membership against the older Owner/Viewer checkout, which would duplicate the existing planned foundation. Inspected atc head a95bd1b and web head 5faa5ed; neither inspection proves production release state. Verify prerequisite state before bounding implementation or proposing blockers.

## D076-3 — 2026-11-14: Exact username entry, approved accounts only

The user selected exact GitHub username entry for an approved account. Rejected: giving every owner a list of all approved accounts. Approval continues to mean a waitlist-admission record; neither signup nor waitlist administration expands. Preserve the old owner-specific list and numeric add contract for rolling compatibility, but the updated console uses username entry for every owner. Do not add a global candidate directory or partial-name search.

## D076-4 — 2026-11-14: Use the existing identity and Members tab

Resolve case-insensitive, whitespace-trimmed names against the last-known tenant login, reject ambiguous matches, and store only the existing immutable identity. Rejected: live GitHub discovery and mutable-name membership keys. Explain rename refresh through sign-in. Extend the existing POST request with an exclusive login alternative; preserve the old numeric request. Rejected: replacing the API incompatibly or adding a separate discovery endpoint.

The newer web origin/main includes spec 066 and places ProjectMembers on the Members tab. Use it rather than recreating member settings under Settings.

## D076-5 — 2026-11-14: Foundation is already in default-branch history

Supersedes the release uncertainty in D076-2: local ATC origin/main includes 3d8d96a2ad6973899f51ba1ccf95188e6a2efe07 (release PR #315); web includes 09ac54c3f575371dbf877dee1d77d442625884d1 (release PR #265). The working trees were older. Neither remote issue search nor product ls-remote was accessible; that restriction is not a human-task requirement or evidence the release failed. No outstanding external blocker is inferred.

Create the follow-up integration bases from default branches containing those immutable commits and check ancestry before implementation. Rejected: creating a stale integration base and promising a later refresh, since inspected targetmerge.py uses squash and cannot preserve imported default-branch ancestry. If unexpected missing ancestry is observed, report the owning repository's automated prerequisite through the existing handoff; do not direct-push shared branches. This design does not depend on a branch refresh.

## D076-6 — 2026-11-14: Pin the additive schema, keep story development independent

Both inspected default-ref OpenAPI documents are byte-identical. Declare the exact replacement MemberAdd schema in the contract so the API exporter and web fixture can independently produce the same addition. Rejected: making the console depend on fetching an unmerged sibling artifact with a repo-scoped token, or manually guessing a shape. No shared Foundational phase is required; ordered ATC-first release provides runtime availability.

## D076-7 — 2026-11-14: Preserve the authoring push guard and record the failed publication gate

The control suite completed with 48 passing and two failing tests. Both failures are fixture pushes refused by the active authoring git guard, exactly the known problem described in spec 075. Rejected: changing PATH to an unguarded git, changing broker/socket configuration, skipping tests, editing the installed runner or treating this as a product human-task. The runner clone's inspected origin/main also has no push_scratch/inside_scratch implementation.

The automated prerequisite is the existing runner-owned spec 075 outcome: broker-owned per-job scratch and a guarded local-only push allowance, with remote/outside-scratch refusals preserved. Acceptance is the full control suite passing in an authoring session with that support. Keep the membership requirements ready locally, but do not push or submit a filing proposal until the authoring gate can pass. This is a publication-environment dependency, not a change to the two product stories or a reason to add human-only work. No issue identifier was verified and no issue was filed.

## D076-8 — 2026-11-14: Publish under the user's explicit authoring test waiver

The user instructed: “Ignore these tests for now. Lets create issues”. This supersedes D076-7's publication hold for this feature: accept the two recorded disposable-fixture push test failures for this authoring publication, retain their failed results, and proceed with the reviewed issue proposal after pushing the spec to the authorized authoring branch. Reject waiting for runner spec 075 as a prerequisite to this proposal because the user explicitly waived that wait; also reject reporting a green suite, weakening the push guard, or waiving future ATC/web implementation gates.

Only authoring documentation changes in this update. Preserve the completed shell/provenance evidence; verify declared input hashes and document consistency without rerunning the waived suite. The console confirmation flow files the issues; this planning session does not create or modify issues or PRs. No human-task or product-story blocker is added.

## D076-9 — 2026-11-15: Implement interactively instead of filing the proposal

The operator needed a non-`example-user` owner to add a member right away and asked to
implement it now, after the proposal's filing kept failing on body metadata
(`Integration branch` lines on the stories). Both stories were implemented in one
interactive session against this spec: ATC `POST …/members` accepts `{login}`
(exactly one selector, trimmed GitHub-username shape, 422 otherwise); the login
resolves to one tenant by case-insensitive exact match, share-locked under the
project lock, ambiguity before admission, owner refusal before the admission
check, the admission row locked; unknown, unadmitted and ambiguous names are one
404. The grant reuses the existing transaction and audit. The console Members tab
replaces the candidate select with a "GitHub username" form and names a refused
login in its own message instead of the generic not-found text. The legacy
`{github_user_id}` path and `candidates` list are unchanged.

The authoring session's proposal is discarded, not filed: filing would schedule
the same work again. Rejected: filing the epic and closing the stories by hand,
which would create an integration branch and board cards for code already on
`main`. Implementation gates were run in full; the D076-8 waiver covered only
the authoring publication tests.
