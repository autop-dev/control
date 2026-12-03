# Feature Specification: Project onboarding interview: a public skill that fills the control repository

**Feature Branch**: `034-onboarding-interview` (feature identifier; author on control main)
**Created**: 2026-10-10
**Status**: Ready
**Input**: Operator notes of 2026-10-10, epic 3 of the onboarding split (`output/onboarding-epics/03-onboarding-interview-skill.md`): "A public skill in `autop-dev/skills` that discovers what it can from the checkout, asks only what it cannot infer, and commits a project profile to the control repository in a documented format. The profile is the contract Epic 4 consumes." Survey (from the prompt, stated for veto): feature, P2 (epic; stories P1/P2/P2/P3), backwards compatible, no human-only story, repository `autop-dev/skills` only (the public skills own the onboarding experience; no plane, runner, console or landing change).

## Context

After an organisation is connected (spec 032) and its board exists (spec
033), Autop knows the project's repositories, board and control repository
but nothing about how the project is actually delivered: which branch is
released and which one feature work integrates into, whether CI exists and
where it is configured, where the code is deployed, which environments
exist, and which third-party services and data stores the code depends on.
What the checkout shows today:

1. **`autop-setup-project` records build facts only.** Its Step 2 drafts an
   `AGENTS.md` per product repository from the package manifests, CI
   workflow, Makefile and README: build, test and lint commands, layout,
   conventions, a code-review focus (`skills/skills/autop-setup-project/SKILL.md`
   Step 2 "Product repos"). Nothing records branches, CI/CD, deploy targets,
   environments or services, and nothing lands in the control repository
   beyond `AGENTS.md`, `specs/` and `.specify/`.
2. **The control repository is the only home for project-level documents**
   (workspace rules; control `AGENTS.md`: the control repository owns
   cross-repo planning). Spec 032 has the console create it as
   `<slug>-autopilot` with a default branch (F032-7) and its US6
   (`skills#2`) rewrites the setup skill's Step 2 to *fill* an existing
   control repository and Step 3's person-only hand-over list. The interview
   is the step after that filling.
3. **`autop-add-issue` cuts every epic integration branch from the
   repository's default branch** (`skills/skills/autop-add-issue/SKILL.md`
   Step 5 item 2) and the control plane's epic release pull requests target
   the default branch (spec 012; the skill's "What Autop needs from an
   issue"). A project with a `develop` branch has no place to say so.
4. **Skills are Markdown, public, Apache-2.0, with Python CI validation
   only** (`skills/.github/check.py`: frontmatter `name` equals the
   directory, non-empty `description`, a credential-format scan over every
   file; no runtime code; D16 applies to the checkout). `autop skills
   install` copies every `skills/*/SKILL.md` directory to the person's
   machine (`runner/autop_runner/skills.py`), so a new skill directory on
   `main` is installed by the next `autop skills install` with no runner
   change.
5. **Epic 4 (the project audit job) will read the profile** from the control
   commit its job pins, when present (`04-project-audit-job.md` US1 packet:
   "the profile from Epic 3 when present"); this feature's
   `contracts/project-profile.md` is that contract.
6. **The public landing site has no documentation pages**
   (`landing/public/index.html` is a single marketing page; the skills'
   public documentation is `skills/README.md` and each `SKILL.md`).

## Clarifications

### Session 2026-10-10

- Q: A new skill or a new step of `autop-setup-project`? → A: a separate
  skill, `autop-onboard-project`, that `autop-setup-project` hands over to
  as its last repository-side step; it is also useful on a project set up
  long ago (F034-1).
- Q: Does the control plane consume the profile (for example a per-repository
  release branch in project configuration)? → A: not in this feature. The
  format is machine-readable (YAML front matter, versioned) so a later plane
  feature can read it from the pinned control commit; `autop-add-issue` keeps
  cutting integration branches from the default branch and tells the person
  what the profile says (F034-3, F034-8).
- Q: Does the console collect the same answers in a form? → A: no; one
  source of truth in the control repository (F034-4).
- Q: Where does the third-party service inventory stop? → A: names and
  purposes, from package manifests and environment key *names*; the skill
  never opens a dashboard, a secret store, or an environment file other than
  the example files, and never reads a value (F034-5).
- Q: Does the landing site mention the step? → A: no change to `landing`;
  it has no documentation page. `skills/README.md` and the setup skill's
  hand-over are the public mentions (F034-7).
- Q: Where is the profile example validated? → A: in US1 with the contract,
  by extending the skills repository's existing CI check; US4 is the
  cross-links only (F034-6).
- Q: How does the skill write? → A: every write is listed and confirmed
  once; the control repository gets a branch and a pull request by default
  (direct push on request); each product repository's `AGENTS.md` gets a
  short "Branches and delivery" section the same way; a later run keeps the
  person's prose (F034-9).

## User Scenarios & Testing *(mandatory)*

<a id="user-story-1"></a>

### User Story 1 - The profile contract exists and is validated (Priority: P1)

As a person onboarding a project, I want a documented, versioned profile
format in the public skill's references, an example profile, and the text
the skill writes as `profile/README.md`, so that I can write or edit a
profile by hand and so that the discovery, the interview and the audit all
work from one contract.

**Why this priority**: every other story writes or reads this format; the
audit epic consumes it.

**Independent Test**: read `skills/autop-onboard-project/SKILL.md`,
`references/profile-format.md`, `references/profile-README.md` and
`references/example-profile.md`; run the skills repository's CI check: it
parses the example's front matter and rejects an example missing a required
key.

**Acceptance Scenarios**:

1. **Given** the skills repository after the change, **When** `skills/autop-onboard-project/SKILL.md` is read, **Then** its frontmatter `name` is `autop-onboard-project`, its `description` lists the triggers ("onboard my project", "record how we release", "fill the project profile", "autop onboarding interview", "which branch does autop use"), and the file states the skill's purpose, the three steps (discover, interview, write) by name, the guardrails (never a console, App, enrollment or provider-login action; every write listed and confirmed; never `autop issue add`; nothing from an environment file beyond key names) and links to the references. [FR-001, FR-002]
2. **Given** `references/profile-format.md`, **When** it is compared with `specs/034-onboarding-interview/contracts/project-profile.md`, **Then** the required keys, the enumerations (`branches.model`, `ci.system`, `deploy[].kind`, `deploy[].trigger`), the prose section order and the "what must never appear" list are the same. [FR-003]
3. **Given** `references/example-profile.md`, **When** its front matter is parsed, **Then** it carries `profile: 1` and every required key with values a person can copy from, and no value matches the credential scan or carries user information or a query string in a URL. [FR-004]
4. **Given** `references/profile-README.md`, **When** it is read, **Then** it explains in under 60 lines what `profile/<repo>.md` is, who writes it, how to edit it by hand, the prose sections, and the "never a credential" rule, and names `profile-format.md` for the full key list. [FR-005]
5. **Given** the skills repository's CI check, **When** it runs on the change, **Then** it passes; and when it runs on a copy of the example with `branches.release` removed, **Then** it fails naming the file and the missing key. [FR-006]
6. **Given** `skills/README.md`, **When** it is read, **Then** the skills table has an `autop-onboard-project` row describing when to use it. [FR-007]

---

<a id="user-story-2"></a>

### User Story 2 - The skill discovers the evidence read-only and shows defaults (Priority: P2)

As a person running the skill in a product repository's checkout, I want it
to gather what the checkout already tells (branches, CI files, deploy
manifests, environments, package manifests, environment key names, data
stores) without changing anything, and to show that evidence as the default
answer before each question, so that I only answer what the repository
cannot say.

**Why this priority**: the interview is only short because discovery does
the work; it is testable alone by its evidence table.

**Independent Test**: run the skill's Step 1 against the `autop-dev/atc`
checkout: the evidence table names `main` as the only long-lived branch,
`.github/workflows/ci.yml` as GitHub Actions, `Dockerfile` and
`deploy/compose.yml` as deploy manifests, PostgreSQL from the compose
services, and "no environment example file"; nothing in the checkout
changes and no `.env` value appears in the transcript.

**Acceptance Scenarios**:

1. **Given** a product repository checkout, **When** Step 1 runs, **Then** it resolves the control repository the way `autop-add-issue` does (the "Control repository" named in the workspace's `AGENTS.md` or `README.md`, else a `*-autopilot` sibling, else ask), reads an existing `profile/<repo>.md` there if any, and treats its values as the defaults. [FR-008]
2. **Given** the checkout, **When** Step 1 inspects branches, **Then** it lists the default branch, the long-lived remote branches among `main`, `master`, `develop`, `development`, `staging`, `production`, `release/*`, `hotfix/*`, and whether tags matching `v*` exist, and proposes a branching model from that evidence (trunk when only the default exists; git-flow when `develop` exists; release-branches when `release/*` exists). [FR-009]
3. **Given** the checkout, **When** Step 1 inspects CI and deploy, **Then** it lists each present CI configuration (`.github/workflows/*.yml`, `.gitlab-ci.yml`, `Jenkinsfile`, `cloudbuild.yaml`, `.circleci/config.yml`) and each deploy manifest (`Dockerfile`, `compose*.yml`/`docker-compose*.yml`, `serverless.yml`, `firebase.json`, `*.tf`, `app.yaml`, `fly.toml`, `render.yaml`, `vercel.json`, `netlify.toml`, `Procfile`, `k8s/`, `helm/`), the environment names found in CI workflow `environment:` keys and Firebase hosting targets, and proposes a deploy kind and trigger per manifest. [FR-010]
4. **Given** the checkout, **When** Step 1 inspects dependencies, **Then** it lists service hints from package manifests (`package.json`, `requirements*.txt`, `pyproject.toml`, `go.mod`, `Gemfile`, `Cargo.toml`, `pubspec.yaml`, `composer.json`, `*.csproj`) using the reference's package-to-service table, and data stores from compose service images and well-known driver packages. [FR-011]
5. **Given** a checkout with `.env.example` and `.env`, **When** Step 1 inspects environment keys, **Then** it opens only `.env.example` (and `.env.sample`, `.env.template`, `.env.dist`) with a command that prints key names only, lists the names, marks secret-looking ones (containing `KEY`, `SECRET`, `TOKEN`, `PASSWORD`, `PASSWD`, `DSN`, `CREDENTIAL`, `PRIVATE`, `AUTH`, or ending in `_URL`), maps known prefixes to services, and never opens `.env`, `.env.local`, `.env.production`, `*.pem`, `*.key`, `secrets*` or `credentials*`. [FR-012]
6. **Given** Step 1 finished, **When** the evidence table is shown, **Then** each row names the fact, the evidence (a path or a command) and the proposed default, and the transcript holds no environment value and no credential-looking string. [FR-013]

---

<a id="user-story-3"></a>

### User Story 3 - The skill interviews, confirms and writes the profile (Priority: P2)

As a person running the skill, I want to be asked one question at a time,
multiple choice where the evidence allows, in the order branches → CI/CD →
deploy and environments → third-party services → anything else, then to see
the full list of writes once and confirm it, so that the control repository
and each product repository end up with the profile and a short pointer,
written the way I chose.

**Why this priority**: the write is the outcome; it is testable alone on a
disposable repository pair.

**Independent Test**: rehearse on a disposable local product repository
and control repository with scripted answers: the control repository gains
`profile/README.md` and `profile/<repo>.md` on a branch with a pull request
(or on the default branch when asked), the product repository gains a
"Branches and delivery" section in `AGENTS.md`, the profile validates with
the CI check from US1, and a second run shows the stored values as defaults
and keeps the `## Notes` text.

**Acceptance Scenarios**:

1. **Given** the evidence table, **When** Step 2 runs, **Then** questions come one at a time in the order branches (release branch, develop branch, model), CI/CD (system, gates), deploy and environments (targets with kind and trigger, environments with branch and public URL), third-party services (confirm or correct each hint, add missing ones with a purpose), data stores, then "anything else to record"; each question shows the proposed default and, where the evidence allows, numbered choices; a question whose answer the evidence settles beyond doubt (one branch, one CI file) is stated, not asked. [FR-014]
2. **Given** an answer that would put a credential, an environment value or a URL with user information or a query string into the profile, **When** it is given, **Then** the skill refuses that value, explains the rule in one line and asks again. [FR-015]
3. **Given** the interview finished, **When** Step 3 runs, **Then** it shows the write list once: the control repository branch name (`onboard/profile-<repo>`) or the default branch when the person asked for a direct push, the files (`profile/README.md` only when absent, `profile/<repo>.md`), the product repository's `AGENTS.md` section with its branch and pull request, and the commit messages; nothing is written before an explicit yes. [FR-016, FR-017]
4. **Given** the yes, **When** the writes run, **Then** the control repository receives the profile with front matter exactly as the contract (`profile: 1`, `repository`, `updated` set to today, every required key) and the five prose sections in order, committed on the named branch with a pull request opened with `gh` under the person's login (or pushed to the default branch when asked), and the product repository's `AGENTS.md` gains a "## Branches and delivery" section of at most ten lines naming the release and develop branches, the CI system and a link to `profile/<repo>.md` in the control repository, committed on a branch with a pull request. [FR-017, FR-018]
5. **Given** an existing profile, **When** the skill runs again, **Then** it shows the stored values as the defaults, rewrites the front matter and the four factual prose sections from the new answers, keeps the `## Notes` text verbatim unless the person adds to it, keeps unknown front matter keys, and updates `updated`. [FR-019]
6. **Given** the writes finished, **When** the skill reports, **Then** it prints the pull request links (or the pushed commits) and the next step (`autop-add-issue` for the first story), and never runs `autop issue add` itself. [FR-020]

---

<a id="user-story-4"></a>

### User Story 4 - The other skills hand over to, and read, the profile (Priority: P3)

As a person using the public skills, I want `autop-setup-project` to send me
to the interview as its last repository-side step and `autop-add-issue` to
read the profile's branches and tell me what they mean for an epic, so that
the skills form one flow and the profile is not a dead document.

**Why this priority**: cross-links follow the skill they point to and the
spec 032 rewrite of the setup skill's hand-over (`skills#2`).

**Independent Test**: read the three `SKILL.md` files after the change; the
skills repository's CI check passes.

**Acceptance Scenarios**:

1. **Given** `skills/autop-setup-project/SKILL.md` after `skills#2` has merged, **When** it is read, **Then** Step 3's person-only list carries, before the smoke test, one step that says to run `autop-onboard-project` in each product repository's checkout to record the project profile, and the "What a working project needs" table has a row for the profile (`profile/<repo>.md` in the control repository, written by `autop-onboard-project`); nothing else in the file changes. [FR-021]
2. **Given** `skills/autop-add-issue/SKILL.md`, **When** it is read, **Then** Step 1 gains an item that reads `$AP/profile/<repo>.md` for every in-scope repository when present and notes `branches.default`, `branches.develop` and `branches.release`; Step 4's confirmation names, per repository a story changes, the branch the epic integration branch is cut from (the default branch) and, when the profile's `develop` differs, adds one sentence that the profile's develop branch is recorded for a later plane feature and that Autop integrates and releases on the default branch today; Step 5's branch command is unchanged. [FR-022]
3. **Given** `skills/README.md`, **When** it is read, **Then** the `autop-setup-project` row mentions the hand-over to the interview. [FR-023]
4. **Given** the skills repository's CI check, **When** it runs on the change, **Then** it passes and no runtime code is added. [FR-024]

---

### Edge Cases

- **No control repository can be resolved.** The skill stops after Step 1
  with the evidence table and says which repository to name (the one the
  console shows as the project's control repository) or offers to clone it;
  it never writes the profile into the product repository.
- **The checkout is not in a GitHub organisation** (personal owner). The
  skill says so, points at the setup skill's reference and stops; the
  profile belongs to an organisation project.
- **The checkout is the control repository itself.** The skill asks which
  product repository to profile and where its checkout is; it does not
  profile the control repository.
- **No CI, no deploy manifest, no environment file.** Every list is empty
  and the questions still run with "none" as the default; the profile is
  written with empty lists and `ci.system: none`.
- **`develop` exists but the person says the model is trunk.** The answer
  wins over the evidence; the profile records what the person said and the
  evidence stays in the transcript only.
- **The person names a service the manifests do not show.** It is recorded
  with the purpose given and an `evidence` entry "stated by <person>".
- **A secret-looking key name appears in `.env.example`.** The name is
  listed and marked; its value is never read; the person may map it to a
  service by name.
- **The profile exists with a newer `profile:` version.** The skill treats
  it as unreadable, says so, and refuses to overwrite it.
- **The product repository already has a "Branches and delivery" section.**
  The skill replaces that section only, leaving the rest of `AGENTS.md`
  untouched.
- **`gh` cannot open the pull request** (no permission, repository rule).
  The branch is pushed and the skill prints the compare link; nothing is
  pushed to the default branch without the explicit request.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The public skills repository MUST contain `skills/autop-onboard-project/SKILL.md` with frontmatter `name: autop-onboard-project` and a `description` listing the triggers in S1.1, and the file MUST be at most 160 lines, with long material under `references/`. [S1.1]
- **FR-002**: `SKILL.md` MUST state the skill's purpose, name its three steps, and carry the guardrails: never a console, App-installation, enrollment-token or provider-login action; every write listed and confirmed once; never `autop issue add`; nothing from an environment file beyond key names reaches the profile or the transcript. [S1.1]
- **FR-003**: `references/profile-format.md` MUST restate `contracts/project-profile.md` (required keys, enumerations, prose section order, forbidden content) without divergence. [S1.2]
- **FR-004**: `references/example-profile.md` MUST be a complete `profile: 1` example with every required key, free of credentials, user-information URLs and query strings. [S1.3]
- **FR-005**: `references/profile-README.md` MUST be the text written to the control repository as `profile/README.md`, under 60 lines, explaining the file, its author, hand-editing, the sections and the credential rule. [S1.4]
- **FR-006**: The skills repository's CI check MUST parse the example's front matter and fail, naming the file and the key, when `profile` is not `1` or a required key (`repository`, `updated`, `branches.default`, `branches.release`, `branches.develop`, `branches.model`, `ci.system`, `deploy`, `environments`, `services`, `data_stores`) is missing, or when any front matter string contains `@` inside a URL or a `?`. [S1.5]
- **FR-007**: `skills/README.md` MUST list `autop-onboard-project` in its skills table. [S1.6]
- **FR-008**: Step 1 MUST resolve the control repository as `autop-add-issue` Step 1 does and read an existing `profile/<repo>.md` for defaults. [S2.1]
- **FR-009**: Step 1 MUST list the default branch, the long-lived branches and release tags named in S2.2 and propose a branching model from them. [S2.2]
- **FR-010**: Step 1 MUST list the CI configurations, deploy manifests and environment names named in S2.3 and propose a deploy kind and trigger per manifest. [S2.3]
- **FR-011**: Step 1 MUST derive service and data-store hints from the package manifests and compose service images using the reference's table. [S2.4]
- **FR-012**: Step 1 MUST read key names only, from the example environment files only, with a command that prints names only, and MUST mark secret-looking names by the rule in S2.5; it MUST never open the files listed as forbidden there. [S2.5]
- **FR-013**: Step 1 MUST change nothing in any checkout and MUST produce an evidence table of fact, evidence and proposed default with no environment value or credential-looking string in the transcript. [S2.6]
- **FR-014**: Step 2 MUST ask one question at a time in the order of S3.1, with the default and numbered choices where the evidence allows, and MUST state rather than ask what the evidence settles. [S3.1]
- **FR-015**: Step 2 MUST refuse an answer that would put forbidden content (contract §What must never appear) into the profile and ask again. [S3.2]
- **FR-016**: Step 3 MUST show the complete write list once and write nothing before an explicit yes. [S3.3]
- **FR-017**: The control repository write MUST go to a branch `onboard/profile-<repo>` with a pull request opened under the person's `gh` login, or to the default branch only when the person asked for a direct push; `profile/README.md` MUST be created only when absent. [S3.3, S3.4]
- **FR-018**: The written profile MUST match the contract exactly (front matter keys and prose sections in order), and each product repository's `AGENTS.md` MUST gain or replace a "## Branches and delivery" section of at most ten lines linking to the profile, through a branch and pull request. [S3.4]
- **FR-019**: A later run MUST use the stored profile as defaults, keep `## Notes` verbatim and unknown keys, and refresh `updated`. [S3.5]
- **FR-020**: The skill MUST report the pull request links or commits and point to `autop-add-issue` for filing work; it MUST never run `autop issue add`. [S3.6]
- **FR-021**: `autop-setup-project` MUST hand over to `autop-onboard-project` as a Step 3 item before the smoke test and list the profile in its needs table, changing nothing else. [S4.1]
- **FR-022**: `autop-add-issue` MUST read the profile's branches for in-scope repositories, name the integration base (the default branch) in its confirmation and state the profile's differing develop branch as information only; its branch command MUST stay unchanged. [S4.2]
- **FR-023**: `skills/README.md` MUST mention the hand-over in the setup skill's row. [S4.3]
- **FR-024**: Every story's change MUST pass the skills repository's CI check and add no runtime code. [S1.5, S4.4]

### Key Entities

- **Project profile**: `profile/<repo>.md` in the control repository; YAML front matter version 1 (`contracts/project-profile.md`) plus five prose sections; one per product repository.
- **Evidence table**: the read-only result of Step 1: fact, evidence (path or command), proposed default; lives in the transcript only.
- **Write list**: the set of branches, files, sections and commit messages shown once before any write.
- **Service hint**: a (name, purpose, evidence) triple derived from a package name or an environment key name; never a value.

## Success Criteria

### Measurable Outcomes

- **SC-001**: On a repository with one CI workflow and one deploy manifest, the interview asks at most eight questions and finishes, including the writes, in under ten minutes.
- **SC-002**: 100% of profiles written by the skill pass the CI check of the skills repository without edits.
- **SC-003**: No profile, pull request or transcript produced by the skill contains an environment value or a credential-looking string (checked by the skills repository's scan on the example and by the rehearsal of US3).
- **SC-004**: A person reading `profile/README.md` can add a service by hand and the file still parses (the README's example is the format).
- **SC-005**: `autop-setup-project`, `autop-onboard-project` and `autop-add-issue` describe the same control repository, the same branches and the same hand-over order.

## Assumptions

- Stories are implemented in order on the integration branch
  `epic/034-onboarding-interview` of `autop-dev/skills`; US4 waits for
  `skills#2` (spec 032 US6) because both change Step 3 of the setup skill.
- The CI check extension (US1) is the only code in the epic: a Python
  addition to `.github/check.py` of 15–35 lines, counted as production code;
  everything else is Markdown.
- `autop-dev/skills` is a repository of the Autop project in the console (its
  issues `skills#1` and `skills#2` were filed by specs 033 and 032), so the
  stories can be dispatched; otherwise the operator runs them interactively
  (D16 applies to the public checkout).
- The skill is used by the host that runs the person's coding agent (Claude
  Code, Codex or any Agent Skills host); confirmations use the host's
  question mechanism when it has one and plain text otherwise.
- Scope: `autop-dev/skills` only. No plane, runner, console, landing or
  protocol change; the audit epic consumes the contract later.
