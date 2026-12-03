# Implementation Plan: Let every project owner add members

**Feature**: `076-owner-project-members` | **Date**: 2026-11-14 | **Spec**: [spec.md](spec.md)
**Authoring branch**: `authoring/822600ad-84dc-4985-92c2-f94337a5bbea`

## Summary

Extend the existing member-add API to accept an exact username of a waitlist-approved account, independent of who admitted it. Replace the project Members tab's candidate selector with a labeled username input. Keep the existing numeric request, owner-specific candidates, member permissions, removals and response shapes during ATC-first rollout. Two P2 stories, one per product repository; no runtime implementation is included in this authoring change.

## Technical Context

- ATC: Python 3.13, FastAPI/Pydantic, psycopg 3, PostgreSQL 17; existing `ProjectMemberStore` and `v1_members` router. Tests use pytest and disposable PostgreSQL.
- Web: React, TypeScript, Vite; existing typed API client, `ProjectMembers`, `useResource`, `useAction`, and Playwright. Keep the current Members tab from spec 066.
- No schema migration, new dependency, provider call, runner change, protocol negotiation change, or production configuration change.
- One exact-name database lookup per add; no autocomplete, new browsing endpoint, or polling of platform identities. There is no requested latency SLA or new benchmark target.
- Scope: one existing project form, request validation and a workspace-scoped transactional lookup. Sizes and verification runtimes are in tasks.md.

## Constitution Check

Pre-design and post-design: PASS.

- Every membership query/mutation is rooted in the constructor's workspace and the target project; prove current ownership before resolving a cross-tenant account. Platform admission facts are eligibility metadata, not workspace access. No unscoped tenant-search service is added.
- Existing authenticated/session, CSRF/Origin and owner-only dependencies remain. Members/Viewers never gain management or admission rights.
- Resolve a username to one immutable account in the membership transaction. Lock target identity/admission rows for that transaction, preserve project/workspace locking and one audit per actual grant. Account deletion, renaming and duplicate requests must not select another account or create an unaudited grant.
- No GitHub mutation is added, so no new lease-epoch boundary is introduced. Existing revocation, attached-runner cleanup and project-only authority remain covered by full gates.
- The console API change is additive. The runner wire protocol is unchanged, so no runner range bump is needed.
- Deployment remains the already-authorized repository CI release path. No credentials, production data changes, live scheduling changes or manual production operations are requested.

## Source evidence and prerequisite

Read-only local `origin/main` snapshots inspected on 2026-11-14:

| Repo | Inspected default-branch head | Required foundation release ancestor |
|---|---|---|
| atc | `6a2a2f71d9412ebfc13b4a7a65604270f53260cf` | `3d8d96a2ad6973899f51ba1ccf95188e6a2efe07` (spec 061, release PR #315) |
| web | `9cdacb050065c73f1416b470acde94657deecf1a` | `09ac54c3f575371dbf877dee1d77d442625884d1` (spec 061, release PR #265) |

The physical working trees are older and must not be used to infer missing functionality. The files below exist in those default-branch snapshots. Live issue and ref reads were unavailable in this session; no issue number, open blocker, deployment health or live branch state is invented. The merged source foundation suffices for this incremental code plan. Research and rejected alternatives are in the declared `inputs/research.md`.

## Design and contracts

`contracts/exact-member-add.md` defines the additive request, validation, lookup, errors, audit and compatibility behavior. `inputs/data-model.md` records reuse of existing relations; `inputs/quickstart.md` describes implementation verification. All three and the research notes are declared in inputs.json. Implementers need no undeclared spec 061 artifact.

ATC accepts exactly one of the existing `github_user_id` and the new `login` field. Keep the numeric path's existing owner-admission filtering. The username path performs bounded exact lookup of a tenant with an admission row, within the current workspace/project-owner scope, and grants using the same atomic mutation and audit behavior. Do not materialize a platform directory, put login input in URL paths, or return a candidate list from this path.

The web adds a username API helper and uses it from `ProjectMembers`; no suggestion request occurs while typing. Preserve the current member list, remove confirmation and action guard. Success uses the server-returned identity and deduplicates the row; failure retains input and existing members. Existing response types remain valid. A narrow typed-input style adjustment may replace the select-specific selector.

## Project Structure

Control artifacts: spec.md, plan.md, tasks.md, DECISIONS.md, analysis.md, checklists/, inputs.json, contracts/exact-member-add.md, inputs/{research,data-model,quickstart}.md.

ATC production changes: `atc/store/project_members.py`, `atc/api/v1_members.py`, `openapi.json` (generated API contract, conservatively counted). Tests: `tests/test_project_members.py`, `tests/test_project_members_api.py`, existing `tests/test_member_api.py`, `tests/test_admin_waitlist.py`, `tests/test_openapi_snapshot.py` and `tests/test_canaries.py`.

Web production changes: `src/components/ProjectMembers.tsx`, `src/api/endpoints.ts`, `src/styles/projects.css`. Tests/fixtures: `tests/project-members.spec.ts`, `tests/support/mockApi.ts`, `tests/support/openapi.json`, existing screenshot coverage. No other production file is expected; any necessary new production path consumes the story's total cap and requires a revised per-file budget before proceeding.

## Delivery and rollout

- One epic in `autop-dev/atc`, with US1 in atc and US2 in web. Both use `epic/076-owner-project-members`. One child PR per story, in its own repository, into that integration branch. No shared-branch push by an implement job and no sibling-repository publication.
- Setup/Foundational phases introduce no shared work: both stories build independently against the declared additive contract; the web's mock and contract fixture can implement the additive change without fetching an unmerged ATC branch. Existing foundation is already merged. No native external blocker is claimed; no human task.
- Authorized integration-branch creation uses a fetched default branch containing the required foundation commit above. Before implementation, check that commit is an ancestor of the assigned integration base. Because this prerequisite already reached default branches, no post-prerequisite refresh is planned. If an unexpected pre-existing base lacks it, report an automated refresh/merge-policy prerequisite with exact repository and ancestry evidence; do not start importing work. Inspected `atc/flows/targetmerge.py` uses squash, so an ordinary refresh PR cannot be promised to preserve ancestry without a separate automated merge-policy change. Do not bypass this with a direct push, rebase or force-push.
- Final release PRs target main in order **atc → web**. Keep the old numeric request and candidate list working after ATC deploys and before web deploys. Web's contract fixture includes only the additive request schema, not an unrelated schema rewrite. No incompatible SQL/API or runner rollout exists.
- Existing main CI can deploy ATC and web; state this consequence in each release PR. If the new UI must be rolled back, the old UI remains supported by the expanded API. Keep accepted memberships and their audit records; no destructive data rollback.

## Verification strategy

Implement and write all named scenario coverage first, self-review the complete diff, finish fixes, then run repository gates once before PR publication. No baseline tests or stepwise test execution. Each command runs separately through `autop-tool-output` with a progress reporter; failures require a completed repair batch before relevant reruns. tasks.md enumerates exact gates and observed/unknown runtimes. UI proof is local inspected desktop/mobile captures, ignored in Git; CI does not supply browser proof. Native issue–PR association must be verified through the authorized plane/publication path; a body reference alone is insufficient.

## Complexity Tracking

No constitution exception. Separate owner-only exact-name add from legacy discovery to keep compatibility and avoid expanding the product's account directory. Budget is 285 changed production-code lines for US1 and 190 for US2, counting additions and deletions; detailed bounds are in tasks.md.
