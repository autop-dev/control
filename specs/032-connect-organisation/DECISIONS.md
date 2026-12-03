# Decisions — 032 connect organisation

Dated, with the rejected alternative. Operator statements are quoted or cited from the authoring prompt (`output/onboarding-epics/02-app-install-control-repo.md`, 2026-10-10); inferred details are marked so the operator can veto them.

## F032-1 — The control repository stays in the customer's organisation

2026-10-10, operator decision. Vendor hosting of the control repository was considered and rejected: it breaks the one-organisation invariant (D-B), moves customer specs and decisions onto Autop infrastructure with new legal and backup obligations, and the Coder and Reviewer Apps could not act on a repository outside the customer's installations. Not reopened in clarify.

## F032-2 — Repository creation runs with Autop ATC's installation token, under a newly granted permission; D41's refusal is superseded

2026-10-10, operator recommendation ("ATC App installation token if US1 proves it; one new repository permission, operator-approved"). GitHub lists `POST /orgs/{org}/repos` under the repository permission *Administration (write)*, usable with an installation token, which is exactly why the platform baseline's D41 (2026-09-27) refused it ("no App gets Administration permission"). The operator now accepts that trade-off for a shorter onboarding; the permission is added by hand (US1, human-task) and the plane decides availability per organisation from the installation's *stored* permissions (`app_installations.permissions`, updated on `new_permissions_accepted`), never from the registration. The creation token is minted fresh and narrowed to `administration: write`, `metadata: read`. Rejected: the prompt's fallback of a one-shot user consent with the `repo` scope. GitHub App user access tokens carry no scopes; they hold the intersection of the App's permissions and the user's, so creation through Autop ATC's sign-in would still need Administration on the App and would act as the user. A fourth, classic OAuth App with `repo` scope was also rejected (a new credential that acts as the user on every repository, the PAT problem D-B removed). The existing prefilled "create it on GitHub" link remains the path whenever the permission is absent.

## F032-3 — Both repository selections are shown; "All repositories" is the simple path

2026-10-10, operator recommendation. The console presents GitHub's "All repositories" as the simple path (covers repositories created later, including the control repository) and "Only select repositories" as the strict path, with the coverage table showing the consequence; neither is hidden or preselected by Autop (the choice is made on GitHub's page). Rejected: recommending "All repositories" only (customers with many unrelated repositories reasonably want the strict path) and hiding the strict path's consequence until the project refuses the repository (today's behaviour).

## F032-4 — A project may exist while its control repository is uncovered

2026-10-10, operator recommendation ("yes, paused with a reason, so the customer never has to redo the form"). Creation stores the project `paused` with `paused_reason = control_repo_uncovered`; the delivery that completes coverage activates it in the same transaction. Rejected: refusing the project (today; three more bounces) and creating it `active` with the sweep skipping work (the customer sees "active" and nothing happens).

## F032-5 — Only the control repository may be uncovered; product repositories keep today's rule

2026-10-10, inferred. The console offers only covered product repositories, every job needs all three Apps on its repository, and the sweep already skips uncovered refs per repository (`coder_app_uncovered`). The control repository is the only one the customer cannot have shared in advance when it is created after the installs. A later loss of coverage on the control repository pauses the whole project (every job reads it); a loss on a product repository keeps today's per-ref skip. Rejected: accepting any uncovered repository and pausing until all are covered (widens behaviour on a path the console never takes, and turns a per-repository skip into a whole-project pause).

## F032-6 — Coverage is reconciled in the delivery's transaction and before every sweep

2026-10-10, inferred, mirroring ownership. The `installation` and `installation_repositories` handlers call the coverage rule inside the transaction that claimed the delivery and applied the repository change, for every workspace linked to the organisation (each statement workspace-scoped); `sweep_due` re-checks after ownership and records "control repository not covered". Rejected: a periodic coverage sweep only (minutes of lag after the customer's fix) and a background task after the response (not atomic with the dedup row).

## F032-7 — The created repository is private, `<slug>-autopilot`, and initialised with a default branch

2026-10-10, inferred. D41's name is kept; `auto_init: true` gives the repository a default branch so epic integration branches, spec pushes and `autop issue add --spec` work from the first job. The description is the one the prefilled link already uses. Rejected: a truly empty repository (the prompt said "empty"; without a default branch nothing can branch from it until someone pushes a first commit) and a template repository (none exists; epic 3 may introduce one).

## F032-8 — The permission change is a human-task story that blocks no code story

2026-10-10, inferred. Changing an installed App's permissions is restricted (workspace rules), so it is US1, a `human-task` story with the exact steps. The plane and console branch on the stored installation permissions at run time, so every code story is complete and testable with the fake GitHub whether or not the permission has been granted; without it the console shows the manual path and the plane answers the acceptance hint. Rejected: blocking US3 and US5 on US1 (stalls the epic on an operator action the code does not need) and making the spike a code story (it has no code).

## F032-9 — Spike: repository creation under a "selected" installation (to be recorded by the operator)

Pending US1. Record: the HTTP status of `POST /orgs/<org>/repos` with an installation token narrowed to `administration: write`, `metadata: read`; whether an `installation_repositories` *added* delivery followed for the ATC App; whether `GET /installation/repositories` listed the new repository. The design relies on neither answer (research R2).

2026-10-10: the T002 responses were not on #15 or in the workspace when US1's documentation was published; this body is replaced when the operator supplies them (no statuses are inferred).

## F032-10 — Spike: adding a repository to another App's installation with Autop ATC's user token (to be recorded by the operator)

Pending US1. Record: the HTTP status of `PUT /user/installations/<coder installation id>/repositories/<repo id>` and the same for the reviewer installation, with a user access token obtained through Autop ATC's authorization for an organisation owner. A success is a candidate follow-up ("add it to every App" from the console); it changes nothing in this feature (research R3).

2026-10-10: as for F032-9, the T002 (c) responses were not yet supplied; whether an "add it to every App" follow-up is possible stays open until they are.

## Filed (2026-10-10)

Spec pinned at `autop-dev/control@6ef1ef133290138af94dffac724f8b4f04558148`.
Epic `autop-dev/atc#106` (integration branch `epic/032-connect-organisation`
in `atc`, `web`, `skills`, `control`); stories US1 `control#15`
(`human-task`), US2 `atc#107`, US3 `atc#108`, US4 `web#67`, US5 `web#68`
(blocked by web#67), US6 `skills#2` (blocked by web#67, web#68). Spec 033
(board provisioning) was authored in parallel and landed on main first; this
spec was rebased onto it before pushing, no number reused.

## F032-11 — US1: the Autop ATC registration holds Administration: write; the checklist's statuses cell is corrected

2026-10-10, observed (registration only). The operator reported the permission change on #15 ("Added permissions"). `GET /apps/autop-atc` (public App metadata) the same day lists `actions: write`, `administration: write`, `checks: read`, `contents: write`, `issues: write`, `members: read`, `metadata: read`, `organization_projects: write`, `pull_requests: write`, `statuses: write`. Against the checklist in `docs/platform-baseline/github-apps.md` that is `administration: write` added plus one older drift: the registration holds `statuses: write`, which the operator approved and applied as platform-baseline D45 (`docs/platform-baseline/DECISIONS.md`, "Phase 6 — executed (2026-09-27)": "D45 approved and applied"; `atc` checks it before posting `Autop / …` statuses), while the checklist still said *Commit statuses: read*. US1 corrects that cell to match the registration; it changes no permission. `Autop ATC Dev` is not publicly readable (`GET /apps/autop-atc-dev` answers 404), so its registration, which T001 changes first, is not verified here. Autop Coder and Autop Reviewer are unchanged. The `autop-dev` installation's stored row (`app_installations.permissions`) is the operator's production read (T001) and is not visible to a job. Rejected: inferring the registration from the issue's checked task alone, and leaving the stale *read* cell, which would make a new registration that follows the checklist skip status posting.

## F032-12 — The US1 branch merges the pinned spec commit, because the epic branch predates spec 032

2026-10-10, observed. `epic/032-connect-organisation` in control was cut at `38d3a6b`, before spec 032 landed on `main` (`6ef1ef1`), so `specs/032-connect-organisation/` did not exist on the integration branch and US1 could not edit F032-9/F032-10 there. The US1 branch merges `6ef1ef1` (three spec-only commits already on `main`); the release PR to `main` therefore adds no new content from them. Rejected: re-creating `DECISIONS.md` on the epic branch (an add/add conflict at release) and rebasing the epic branch (rewrites a pushed integration branch).

2026-10-10, release finalization: the US1 PR (#16) was squash-merged, so the epic branch held the spec files without `6ef1ef1`'s ancestry and `main` had since appended the *Filed* section; merging `main` for the release raised an add/add conflict in this file only. It was resolved by keeping both sides (the *Filed* section before F032-11), no content dropped.
