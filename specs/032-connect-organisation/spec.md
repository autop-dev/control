# Feature Specification: Connecting an organisation: the three Apps and the control repository

**Feature Branch**: `032-connect-organisation` (spec identifier; authoring on control main)
**Created**: 2026-10-10
**Status**: Ready
**Input**: Operator notes of 2026-10-10 on new-project onboarding, split into four epics (`output/onboarding-epics/README.md`); this is epic 2, prompt `02-app-install-control-repo.md`. Survey (from the prompt, stated for veto): feature, P1 (epic; stories P1/P1/P2/P2/P2/P3), backwards compatible, one human-only story (a GitHub App permission change), repositories `autop-dev/atc` (primary; the plane owns coverage and project state), `autop-dev/web`, `autop-dev/skills`, `autop-dev/control` (operator documentation).

## Context

A customer who connects a GitHub organisation to Autop today installs three GitHub Apps (Autop ATC, Autop Coder, Autop Reviewer) on it, creates a control repository named `<slug>-autopilot` by hand, shares that repository with all three Apps, and only then can create a project. The console (`web/src/pages/Orgs.tsx`, `web/src/pages/ProjectNew.tsx`) lists which Apps are missing and whether each repository is covered, but gives no order, no explanation of what GitHub's "All repositories" versus "Only select repositories" choice means for Autop, and no way back when the control repository ends up uncovered. Concretely:

1. **Three bounces with no guidance.** Each App's install link opens GitHub's installation page; only Autop ATC has a Setup URL that returns the customer to the console (`/setup` → `/orgs`, `web/src/App.tsx`). After Coder and Reviewer the customer is left on GitHub. Nothing says which to install first or what to select.
2. **The control repository is created after the Apps were installed.** With "Only select repositories" (the default GitHub offers), a repository created later is covered by none of the three installations. The project form (`ProjectNew.tsx` step 3) shows the prefilled "create it on GitHub" link, then tells the customer to add the repository to each App by hand, and the plane refuses the project until all three cover it (`WorkspaceStore._check_binding`, "install all three Autop Apps on these repositories first"). The customer bounces three more times.
3. **Coverage is already tracked precisely.** `app_installations` stores each installation's `repository_selection`, `permissions` and `events` (written from the signed `installation` delivery, updated on `new_permissions_accepted`); `installation_repos` is kept exact from `installation_repositories` deliveries and the API sync on install (`atc/atc/api/webhooks.py`, `atc/atc/store/intake.py`); `WorkspaceStore._repos` computes per-App coverage; `/api/v1/workspaces/{ws}/orgs` serves every installation's id, status and selection, and `/orgs/{id}/repos` the per-repo coverage. The console already draws the coverage grid from these. What is missing is the plane *acting* on coverage changes for a project, and the console turning the facts into a guided flow.
4. **Ownership already has the shape this feature needs.** A lost ownership pauses the organisation's projects with `paused_reason = ownership_lost` and a regained one resumes exactly those (`_apply_ownership`); the sweep re-verifies ownership before every run (`atc/atc/scheduler.py` `sweep_due`); a manual resume while ownership is lost is refused (`update_project`). Coverage gets the same treatment.
5. **What GitHub allows (docs read 2026-10-10, to be proved by the spike).** Creating an organisation repository with a GitHub App installation token requires the repository permission *Administration: write* on the App; that is the permission the platform baseline's D41 refused to ask customers for, so this feature reopens D41 on the operator's instruction. A GitHub App's *user* access token carries no OAuth scopes (it holds the intersection of the App's permissions and the user's), so the "one-shot `repo`-scope consent" the operator notes suggested as a fallback cannot be built on Autop ATC's sign-in; it would need a fourth, classic OAuth App and is rejected. Adding a repository to an installation (`PUT /user/installations/{id}/repositories/{repo}`) is a user-token operation that only an organisation admin can perform; whether Autop ATC's user token can do it for the Coder and Reviewer installations is a spike question. Whether a repository an App creates is added automatically to that App's "selected" installation is undocumented; the design relies on it nowhere.
6. **Permission changes are not instant.** After the operator adds a permission to an App, every existing installation shows a pending request until an organisation owner accepts it; until then the installation's tokens carry the old set (`docs/platform-baseline/github-apps.md`). The plane therefore decides "can Autop create the repository for you" from the installation's *stored* permissions, never from the App's registration.

## Clarifications

### Session 2026-10-10

- Operator decision (prompt, do not reopen): **the control repository stays in the customer's organisation.** Vendor hosting was considered and rejected: it breaks the one-organisation invariant, moves customer specs onto Autop infrastructure with new legal and backup obligations, and the Coder and Reviewer Apps could not act on it. Recorded as F032-1.
- Q: Where does repository creation run? → A: With Autop ATC's installation token, once the App holds *Administration: write* and the organisation has accepted it; the console shows the offer only when the stored installation permissions include it. The existing prefilled "create it on GitHub" link stays as the path for every other case. Rejected: a one-shot user consent with the `repo` scope (impossible with a GitHub App's user token, see Context §5) and any stored user token. Recorded as F032-2.
- Q: What should the console recommend during installation? → A: Present "All repositories" as the simple path and "Only select repositories" as the strict path, with the coverage table showing the consequence of each; hide neither. Recorded as F032-3.
- Q: May a project exist while its control repository is uncovered? → A: Yes, paused with the reason `control_repo_uncovered`, so the customer never redoes the form; it activates on the delivery that completes coverage. Recorded as F032-4.
- Q: Does a product repository losing an App's coverage also pause the project? → A: No; the sweep keeps skipping uncovered refs per repository as today (`coder_app_uncovered`), and only the control repository, which every job needs, pauses the whole project. Recorded as F032-5.
- Q: Which story carries the GitHub App permission change, and does it block the code stories? → A: A `human-task` story (US1) that blocks nothing: the plane and console branch on the installation's stored permissions at run time, so every code story is complete and testable with the fake GitHub whether or not the permission has been granted. Recorded as F032-8.
- Clarify pass 2026-10-10: no further ambiguity changes architecture, data, tests or UX; the remaining taxonomy items (scale, observability, localisation) are covered by the existing plane conventions (audit events, no new metrics, English console copy).
- Inferred, stated for veto (F032-5 … F032-8): only the *control* repository may be uncovered at creation (product repositories keep the existing rule, since the console only offers covered ones and the sweep already skips uncovered refs per repository); a later loss of coverage on the control repository pauses the project with the same reason and the sweep re-verifies it before every run; the created repository is private, named `<slug>-autopilot` (D41's name), and initialised with a default branch so branches and pushes work from the first job; the permission-granting spike is a human-task story whose findings are recorded in this feature's `DECISIONS.md` and gate nothing in code, because the code branches on the stored permission at run time.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The operator grants Autop ATC the repository Administration permission and proves what an App can do about coverage (Priority: P1, human-task)

As the operator, I want to change the Autop ATC App's registration so that it may create repositories, accept the change on the `autop-dev` installation, and prove on a disposable installation with "Only select repositories" what happens when the App creates a repository and whether its user token can add that repository to the other two installations, so that the customer-facing stories rest on observed behaviour and the permission trade-off is a recorded decision rather than an assumption.

**Why this priority**: It is the only restricted step in the epic (changing an installed App's permissions) and it decides what the console may promise; nothing in it is code, so it can run in parallel with the plane stories.

**Independent Test**: After the change, `GET /app` as Autop ATC lists `administration: write` among its permissions; after acceptance, the `autop-dev` installation's `new_permissions_accepted` delivery leaves `app_installations.permissions.administration = "write"` for installation 5084999's row; the spike log in `DECISIONS.md` answers (a), (b) and (c) with HTTP statuses and delivery names.

**Acceptance Scenarios**:

1. **Given** the Autop ATC App registration without the repository Administration permission, **When** the operator sets *Repository permissions → Administration: Read and write* and saves (on `Autop ATC Dev` first, then `autop-atc`), **Then** the App's public permission set includes `administration: write`, every other permission is unchanged, and the registration checklist in `docs/platform-baseline/github-apps.md` names the permission, why it exists (control repository creation) and the acceptance step. [FR-001]
2. **Given** the changed registration, **When** an owner accepts the pending request on the `autop-dev` installation, **Then** the plane receives `installation` / `new_permissions_accepted`, stores the new permission set on that installation, and until acceptance the installation's tokens carry the old set. [FR-001]
3. **Given** a disposable organisation where Autop ATC is installed with "Only select repositories", **When** the operator creates a repository there with an installation token narrowed to `administration: write`, `metadata: read`, **Then** the result (status, whether an `installation_repositories` delivery with the new repository follows, whether `GET /installation/repositories` lists it) is recorded as decision F032-9 with the exact responses. [FR-002]
4. **Given** the same organisation with the Coder and Reviewer Apps installed with "Only select repositories", **When** the operator calls `PUT /user/installations/{installation_id}/repositories/{repository_id}` with an Autop ATC user access token for an organisation owner, **Then** the result per installation is recorded as decision F032-10; a success is noted as a candidate follow-up, never as a change to this feature's scope. [FR-002]

---

### User Story 2 - A project may wait for its control repository's coverage, and the plane keeps that state true (Priority: P1)

As a customer creating a project, I want the plane to accept a control repository that not all three Apps cover yet, keep the project paused with a reason that names the gap, activate it by itself the moment the last App covers the repository, and pause it again if an App loses the repository, so that I never redo the project form and never wonder why nothing runs.

**Why this priority**: It removes the hard refusal that causes the worst bounce, and every console story builds on the paused state and its reason.

**Independent Test**: With the plane's API harness and fake GitHub: create a project whose control repository only Autop ATC covers; assert 201 with `status: paused`, `paused_reason: control_repo_uncovered`; replay signed `installation_repositories` *added* deliveries for Coder, then Reviewer; assert the project is `active` after the second with one audit event; replay a *removed* delivery for Reviewer; assert `paused` again; assert a manual resume while uncovered answers a rejection; assert the sweep pauses a project whose control repository lost coverage without a delivery and runs nothing for it.

**Acceptance Scenarios**:

1. **Given** an owned organisation whose control repository is covered by fewer than three active installations and whose product repositories are all covered, **When** the project is created, **Then** it is stored `paused` with `paused_reason = control_repo_uncovered`, its board, repositories and configuration are validated exactly as today, and the response carries the status and reason. [FR-003]
2. **Given** a product repository in the request that is not covered by all three Apps, **When** the project is created, **Then** the request is refused with today's message; the relaxation applies to the control repository only. [FR-003]
3. **Given** a project paused for `control_repo_uncovered`, **When** a verified, deduplicated `installation_repositories` *added* delivery (or an `installation` delivery with "all repositories", a reinstall, an unsuspend, or an accepted permission change) completes the control repository's coverage, **Then** every such project of every workspace linked to that organisation becomes `active` in the same transaction as the delivery's state change, with one audit event per project; a project paused for any other reason is untouched. [FR-004, FR-006]
4. **Given** an active project, **When** a delivery removes its control repository from an installation, suspends or deletes an installation, **Then** the project is paused with `control_repo_uncovered` in that delivery's transaction with an audit event; a manual pause's reason is never overwritten. [FR-005, FR-006]
5. **Given** a project paused for `control_repo_uncovered`, **When** the customer tries to resume it, **Then** the request is refused with a message naming the gap; once covered, the delivery resumes it without a request. [FR-007]
6. **Given** a project whose control repository lost coverage without any delivery reaching the plane, **When** its sweep comes due, **Then** the sweep re-reads coverage after ownership, pauses the project with the reason, records "control repository not covered" in the sweep result, and runs nothing; a covered project sweeps as today. [FR-008]
7. **Given** two tenants who each own the organisation, **When** a delivery completes coverage, **Then** each tenant's projects are updated through their own workspace, and no query path runs without a workspace. [FR-006]

---

### User Story 3 - The plane creates the control repository on the customer's behalf (Priority: P2)

As a customer creating a project, I want Autop to create `<slug>-autopilot` in my organisation for me when it has been allowed to, so that I do not leave the console, and the repository exists before the Apps are asked to cover it.

**Why this priority**: It removes the manual creation step wherever the operator's permission change has been accepted; everywhere else the existing link keeps working, so it is not a blocker for the flow.

**Independent Test**: With the API harness and a fake GitHub that implements organisation repository creation: for an owned organisation whose Autop ATC installation stores `administration: write`, request creation with slug `alpha`; assert 201, a private repository `acme/alpha-autopilot` on GitHub's side, a `github_repos` row for it, an audit event, and that the response reports the repository's current per-App coverage. For an installation without the permission assert a rejection naming the acceptance step; for a tenant who is not an owner assert a rejection; for an existing name assert a conflict that names the repository; for a GitHub failure assert the error reaches the response as a fixed message and nothing is stored.

**Acceptance Scenarios**:

1. **Given** an owned organisation whose active Autop ATC installation stores the repository Administration write permission, **When** the customer asks the plane to create the control repository for slug `<slug>`, **Then** the plane creates `<org>/<slug>-autopilot` as a private repository with a default branch, using an installation token narrowed to the creation permissions, records the repository in the plane's repository facts in one transaction with an audit event, re-reads Autop ATC's installation repository list so coverage is current, and answers with the repository and its per-App coverage. [FR-009, FR-010, FR-011]
2. **Given** an installation whose stored permissions lack Administration write, **When** creation is requested, **Then** it is refused with a message that says the organisation must accept Autop ATC's updated permissions first, and the organisation listing already said that creation is unavailable. [FR-009, FR-012]
3. **Given** a tenant whose live role in the organisation is not owner, **When** creation is requested, **Then** it is refused exactly as project creation is today. [FR-009]
4. **Given** a repository of that name already exists, **When** creation is requested, **Then** the plane answers a conflict naming `<org>/<slug>-autopilot` and creates nothing. [FR-013]
5. **Given** GitHub answers an error to the creation, **When** creation is requested, **Then** the customer gets a fixed non-secret message, nothing is stored, and the log line carries the status and endpoint only. [FR-013, FR-014]
6. **Given** the organisation listing, **When** it is served, **Then** each organisation says whether Autop ATC may create repositories on it, derived from the stored installation permissions alone. [FR-012]

---

### User Story 4 - The console guides the three installations in order and explains repository selection (Priority: P2)

As a customer connecting an organisation, I want one page that shows the three installations as ordered steps with live status, tells me what "All repositories" and "Only select repositories" mean for Autop before I choose, and lets me fix a repository's coverage from the exact installation that lacks it, so that I can finish in one sitting and resume at any step.

**Why this priority**: It is the customer-visible half of the epic for organisations that are not connected yet; it depends on no new plane endpoint.

**Independent Test**: With the console's mock API: an organisation with Autop ATC active, Coder active with selected repositories and Reviewer missing shows steps 1 and 2 done, step 3 with an Install link; the selection guidance names both choices and their consequence; a repository uncovered by Coder shows a link to that installation's settings page on GitHub; a fully connected organisation shows all steps done and "ready". Captured at 1280×900 and 390×844.

**Acceptance Scenarios**:

1. **Given** a linked organisation, **When** the Organisations page renders it, **Then** the three Apps appear as numbered steps in the order Autop ATC, Autop Coder, Autop Reviewer, each with its state (not installed, active, suspended, or rejected with the reason), its selection ("all repositories" or "selected repositories"), and an Install or Configure link to GitHub for that organisation. [FR-015]
2. **Given** the steps, **When** the page renders, **Then** before the install links it explains in plain language that "All repositories" covers every repository including ones created later (the simple path) and "Only select repositories" covers only the chosen ones, so a control repository created later must be added to each App (the strict path), and that both are supported. [FR-016]
3. **Given** a repository that one or more active installations do not cover, **When** the coverage table renders, **Then** each uncovered cell links to that installation's settings page on GitHub (`/organizations/<org>/settings/installations/<installation id>`) and the row says which Apps to add it to; a covered row is unchanged. [FR-017]
4. **Given** a customer who installed one App and returns later (through the Setup URL or by opening the page), **When** the page renders, **Then** the steps reflect the stored installation state with no action required to "continue"; nothing is stored in the browser. [FR-015]
5. **Given** a workspace with no organisation yet, **When** the empty state renders, **Then** it gives the same order and selection guidance before the install links, and the public organisation guide's install step says the same. [FR-016]
6. **Given** the two viewports, **When** the screenshot suite runs, **Then** the Organisations page with a partly connected organisation is captured at 1280×900 and 390×844, with no horizontal scroll at 390 px. [FR-018]

---

### User Story 5 - The project form creates or accepts the control repository, and the project page shows what still lacks it (Priority: P2)

As a customer creating a project, I want the form to create the control repository for me when Autop may, to accept it even before every App covers it, and the project page to show which installation still lacks the repository with a link to fix it, refreshing until the project activates by itself, so that project creation is one visit and the wait is explained.

**Why this priority**: It is the console half of US2 and US3; without it the plane's new behaviour is reachable only through the API.

**Independent Test**: With the mock API: an organisation that may create repositories shows a "Create `<slug>-autopilot` for me" button in step 3 of the project form; clicking it calls the creation endpoint with the slug and preselects the created repository with its coverage; an organisation that may not shows the prefilled GitHub link and, when the installation lacks the permission, the acceptance hint; a control repository covered by one App can be submitted and the form says the project will start paused; a project paused for `control_repo_uncovered` shows per-App coverage with settings links, a Refresh action, and no Resume button. Captured at both viewports.

**Acceptance Scenarios**:

1. **Given** an organisation whose listing says Autop ATC may create repositories, **When** step 3 renders for a valid slug and no repository `<org>/<slug>-autopilot` is known, **Then** a "Create it for me" action is offered beside the existing GitHub link; activating it calls the plane, shows the created repository with its per-App coverage and the per-App settings links for uncovered Apps, and selects it as the control repository. [FR-019]
2. **Given** an organisation whose listing says creation is unavailable, **When** step 3 renders, **Then** only the prefilled GitHub link is offered, with a note that Autop can create it once the organisation accepts Autop ATC's updated permissions, linking to the installation's settings page. [FR-019]
3. **Given** a known repository `<org>/<slug>-autopilot` that not every App covers, **When** step 3 renders, **Then** it is selectable as the control repository, the form says which Apps still need it (with settings links) and that the project will start paused until they do; product repositories remain selectable only when covered. [FR-020]
4. **Given** a project paused for `control_repo_uncovered`, **When** its page renders, **Then** a panel names the control repository, shows each App's coverage with a settings link for each uncovered one, offers Refresh, hides the Resume action, and the projects list reads "waiting for App access to the control repository"; once the plane activates the project, a refresh shows it active. [FR-021]
5. **Given** the two viewports, **When** the screenshot suite runs, **Then** the project form with the creation offer and the paused project page are captured at 1280×900 and 390×844. [FR-022]

---

### User Story 6 - The setup skill describes the guided flow (Priority: P3)

As a person preparing an organisation with the `autop-setup-project` skill, I want it to describe the console's guided order, the meaning of the repository selection, and that the console creates the control repository (or offers the prefilled link), so that the skill no longer creates the control repository by hand as the default and the person-only list matches the product.

**Why this priority**: Documentation of shipped behaviour; it must land after the console stories.

**Independent Test**: Read the changed `SKILL.md`: Step 2 no longer creates the control repository by default (it prepares the playbook, specs and spec-kit in whichever control repository exists, offering `gh repo create` only when the person prefers the manual route); Step 3's hand-over says to install the three Apps in the console's order with the selection guidance, then create the project and let the console create the control repository; the skills repository's CI validation passes.

**Acceptance Scenarios**:

1. **Given** `skills/skills/autop-setup-project/SKILL.md`, **When** it is read after the change, **Then** the "What a working project needs" table says the control repository is created by the console (or by the person from the prefilled link), Step 1 still detects an existing one, Step 2 fills rather than creates it, and Step 3 lists: install the three Apps in the console's order choosing "All repositories" or "Only select repositories" knowingly, create the project, let the console create the control repository, add it to any App that lacks it from the links the console shows. [FR-023]
2. **Given** the skills repository's validation, **When** it runs on the change, **Then** it passes and no runtime code is added. [FR-023]

---

### Edge Cases

- **A customer installs Coder before ATC.** Steps show state, not a lock: the page marks step 1 as pending and still counts Coder as done. Order is guidance.
- **A repository created by Autop ATC is auto-added to its "selected" installation (F032-9 true) or not (false).** Either way the response reports current coverage and the project page shows the settings link when a gap remains.
- **Two tenants own the organisation.** Coverage reconciliation updates each workspace's projects through that workspace; no cross-workspace query.
- **The same delivery is replayed.** The dedup row stops it before any project change.
- **An installation is deleted while a project is active.** The project is paused for `control_repo_uncovered` (the control repository is uncovered by definition); when the App is reinstalled covering it, the project resumes.
- **A project is paused manually and coverage then completes.** The reason is not `control_repo_uncovered`, so nothing resumes it.
- **Ownership is lost and coverage is incomplete.** Ownership wins (it is checked first, both at creation and in the sweep); the reason is `ownership_lost` until an owner verifies again, then coverage is re-checked.
- **The slug changes after the repository was created.** The created repository stays selected; the form shows its name, not a recomputed one.
- **The organisation accepted the permission on a reinstall with a new installation id.** The stored permissions are per installation; the new live row decides.
- **GitHub answers 422 "name already exists" for a repository the plane does not know.** The conflict message tells the customer to share the existing repository with the Apps; the project form then finds it through the coverage refresh.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The Autop ATC App MUST hold the repository *Administration: write* permission, documented in the registration checklist with its purpose and the installation-acceptance step; the plane MUST read each installation's stored permissions, never the App's registration, to decide what it may do on that organisation. (operator action, US1)
- **FR-002**: The spike's observations for repository creation under a "selected" installation and for adding a repository to another App's installation with a user token MUST be recorded as dated decisions with the exact responses. (US1)
- **FR-003**: Project creation MUST accept a control repository that belongs to the organisation but is not covered by all three active installations, storing the project `paused` with `paused_reason = control_repo_uncovered`; every other binding rule (owner role, repositories in the organisation, product repositories covered, owned open board, valid configuration) MUST be unchanged. (US2)
- **FR-004**: When a verified, deduplicated delivery completes the control repository's coverage, the plane MUST set every project paused for `control_repo_uncovered` whose control repository is now covered to `active`, in the delivery's transaction, with one audit event per project. (US2)
- **FR-005**: When a verified, deduplicated delivery removes an active installation's coverage of a project's control repository (repository removed, installation suspended or deleted), the plane MUST pause that project with `control_repo_uncovered` in the delivery's transaction with an audit event, leaving any other paused reason untouched. (US2)
- **FR-006**: Coverage reconciliation MUST run per workspace linked to the organisation, with every statement scoped by workspace; it MUST never move a project whose paused reason is not `control_repo_uncovered`. (US2)
- **FR-007**: A manual resume of a project paused for `control_repo_uncovered` MUST be refused with a message naming the gap. (US2)
- **FR-008**: Before running a sweep the plane MUST re-verify the project's control repository coverage after ownership, pausing an uncovered project with the reason and recording "control repository not covered" as the sweep's note. (US2)
- **FR-009**: The plane MUST offer control repository creation only to a tenant whose live role in the organisation is owner, on an organisation whose active Autop ATC installation stores the repository Administration write permission. (US3)
- **FR-010**: The created repository MUST be private, named `<slug>-autopilot`, initialised with a default branch, and created with an installation token narrowed to the creation permissions; the token MUST never be stored, logged or returned. (US3)
- **FR-011**: After creation the plane MUST record the repository in its repository facts in one transaction with an audit event naming the workspace, organisation and repository, re-read the Autop ATC installation's repository list, and answer with the repository and its per-App coverage. (US3)
- **FR-012**: The organisation listing MUST say per organisation whether Autop ATC may create repositories, derived from the stored installation permissions. (US3)
- **FR-013**: An existing repository name MUST answer a conflict naming the repository; any GitHub error MUST answer a fixed non-secret message; neither stores anything. (US3)
- **FR-014**: No log line, event or response from creation MUST carry a token or an authenticated URL. (US3)
- **FR-015**: The Organisations page MUST show the three installations as ordered steps (ATC, Coder, Reviewer) with state, selection and the per-organisation Install or Configure link, reflecting stored state on every visit with nothing kept in the browser. (US4)
- **FR-016**: The page, its empty state and the public organisation guide MUST explain "All repositories" and "Only select repositories" in Autop's terms before the install links, presenting the first as the simple path and the second as the strict path, hiding neither. (US4)
- **FR-017**: Each uncovered cell of the coverage table MUST link to the lacking installation's settings page on GitHub, built from the organisation login and the installation id the plane serves. (US4)
- **FR-018**: The Organisations page with a partly connected organisation MUST be captured at 1280×900 and 390×844 with no horizontal scroll at 390 px. (US4)
- **FR-019**: The project form MUST offer plane-side creation of the control repository when the organisation listing allows it and the repository is not yet known, keep the prefilled GitHub link otherwise, and explain the acceptance step when the permission is the reason creation is unavailable. (US5)
- **FR-020**: The project form MUST let a known control repository be selected while not every App covers it, say which Apps still need it with settings links, and say the project will start paused; product repositories MUST stay selectable only when covered. (US5)
- **FR-021**: The project page MUST show, for a project paused for `control_repo_uncovered`, the control repository's per-App coverage with settings links for the gaps, a Refresh action, and no Resume action; the projects list MUST describe the reason in plain words. (US5)
- **FR-022**: The project form with the creation offer and the paused project page MUST be captured at both viewports. (US5)
- **FR-023**: The `autop-setup-project` skill MUST describe the console's guided order, the selection guidance and the console-created control repository, fill rather than create the control repository by default, and pass the skills repository's validation. (US6)

### Key Entities

- **Installation**: one App's installation on an organisation; id, App, status, repository selection, stored permissions and events, the set of covered repositories. Platform scope (D20).
- **Coverage**: for a repository, which of the three Apps' active installations reach it; "covered" means all three.
- **Project**: tenant-scoped binding of an organisation, board, control repository and product repositories; status `active` or `paused` with a reason. New reason: `control_repo_uncovered`.
- **Control repository**: the organisation repository `<slug>-autopilot` holding the project's playbook and specs; may be created by the plane (US3) or by the customer.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A customer who starts with an organisation that has no Apps installed reaches an active project with Autop-created control repository in one console session and at most three visits to GitHub (one per App), once the permission is accepted on their organisation.
- **SC-002**: A customer who chose "Only select repositories" for every App and created the control repository afterwards reaches an active project without redoing the project form, by following at most three settings links shown in the console.
- **SC-003**: Every coverage change reaches the project's state within the delivery that carried it; the sweep catches a missed delivery before running anything.
- **SC-004**: No support question of the form "why does Autop refuse my control repository" remains answerable only by reading the plane's logs: the console names the installation that lacks it.
- **SC-005**: The skill, the console and the public guide give the same installation order and the same selection guidance.

## Assumptions

- The three App slugs, the per-organisation install URLs and the installation ids the plane serves today are sufficient to build every link the console needs; no new listing endpoint is required (the prompt's "unless coverage per App is missing" condition is not met: `/orgs/{id}/repos` already carries it).
- The repository `node_id` and `default_branch` GitHub returns on creation are stored like those from installation syncs.
- The fake GitHub used by the plane's tests gains organisation repository creation; no live GitHub call in tests.
- Spec 028's and other in-flight console work does not touch `Orgs.tsx`, `ProjectNew.tsx` or `ProjectDetail.tsx`; if it does, the integration branch is merged forward rather than rebased.
- The control repository created by the plane is filled by later epics (3 and 4); this feature leaves it with GitHub's generated README only.
