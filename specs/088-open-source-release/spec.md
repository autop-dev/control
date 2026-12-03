# Feature Specification: Open-source release of Autop

**Feature Branch**: `088-open-source-release` (spec identifier; authoring on control main)
**Created**: 2026-11-29
**Status**: Ready for backlog. Direction decisions taken by the operator on 2026-11-29; authoring defaults recorded in `DECISIONS.md`.
**Repositories**: `autop-dev/autop` (new; US1–US3, US9, US11), `autop-dev/atc` (US4, US18), `autop-dev/runner` (US5, US19), `autop-dev/web` (US6), `autop-dev/landing` (US7, US10), `autop-dev/skills` (US8), `autop-dev/control` (US17, US20). Human tasks US12–US16 are filed in `autop-dev/control`.
**Input**: Operator request (2026-11-29): "Prepare the entire Autop project for an open-source release on GitHub, including the code, licensing, documentation, repository presentation, and launch copy … leave me with a release I can review and publish", plus "Scan and harden the running ATC and Autop runner before publication". Survey: docs/infra · P2 · not backwards-incompatible.

## Context

### What exists today (2026-11-29)

- **Visibility**: `atc`, `runner`, `web`, `landing`, `control` are private; `skills` is public (Apache-2.0, `LICENSE` + `NOTICE`). `autop-dev/autop` and `autop-dev/.github` do not exist.
- **Licensing**: `runner/LICENSE` is a proprietary licence and `runner/pyproject.toml` declares `License :: Other/Proprietary License`. `atc`, `web`, `landing`, `control` have no `LICENSE`. The `autop-runner` wheel (PyPI) and the `ghcr.io/autop-dev/runner` image are already distributed publicly under the proprietary terms.
- **Third-party material**: Geist and JetBrains Mono fonts with their OFL texts in `web/public/fonts/` and `landing/public/fonts/`; spec-kit-derived skills under MIT, attributed in `skills/NOTICE`. No other vendored code was found. `atc` and `runner` contain code ported from the operator's own Autopilot core.
- **Presentation**: GitHub About texts are stale ("ATC (Autopilot Task Control): autopilot-atc"). Component READMEs point at local paths (`specs/…`) and internal hosting details. There is no contribution guide, no `SECURITY.md`, no issue form, no organisation profile. Discussions are disabled on every repository. Private vulnerability reporting is off on `skills` and cannot be enabled on a private repository.
- **Versions**: only `runner` has tags (latest `v0.2.48`). `atc`, `web`, `landing` deploy from `main` without versions.
- **Never checked for publication**: reachable Git history (atc 252 commits, runner 237, web 90, landing 18, skills 20, control 292), tracked images (landing 13, control 27, web 2), internal operational documents (`atc/deploy/RUNBOOK.md`, `runner/docs/issue-*-feature-design.md`), and the deployed ATC instance and runner.

### Operator decisions (2026-11-29)

1. **Canonical entry point**: a new repository `autop-dev/autop`. It holds the product README, architecture, getting-started documentation, contribution guide, the feature-request home and the launch kit. Every component links to it.
2. **Private audits are human tasks that block the release**: the security assessment of the running ATC and runner, and the publication audit of tracked files and Git history. The operator runs them in an interactive session; detailed findings stay outside every repository intended for publication.
3. **Priority** P2.
4. **Licence**: Apache-2.0 is evaluated and prepared for first-party code; the operator approves the change before it reaches any default branch.
5. **Operator-only actions**: repository visibility, package and release publication, GitHub settings (Discussions, private vulnerability reporting, pins, social preview, About), history rewrites, credential rotation, deployments and announcements.

### Release scope (recommendation, recorded publicly by US1)

| Repository | Public at launch | Reason |
|---|---|---|
| `autop` | yes | canonical entry point |
| `runner` | yes | the part every user installs; already distributed |
| `atc` | yes | control plane; needed to see how scheduling, leases and review posting work and to host independently |
| `web` | yes | console; needed for an independent installation |
| `landing` | yes | public site source; low risk, already served publicly |
| `skills` | yes (already) | authoring skills |
| `control` | yes | development playbook and specifications; shows how Autop develops itself. References to the operator's other projects are removed first (US20) |
| `skills_old` | no | superseded copy of `skills`; to be archived |

Every repository to be published has references to the operator's other projects removed from its tracked files (US6–US8 for the few in `web`, `landing`, `skills`; US18–US20 for `atc`, `runner`, `control`). Tracked-file removal does not clean Git history, issues, pull requests or workflow logs; that is decided per repository in US14.

## Clarifications

### Session 2026-11-29

- Q: Should the `control` repository stay private at launch? → A: Publish it too, after wiping information about the operator's other projects. Applied to every repository to be published (US6–US8, US17–US20; history and issue text in US14).
- Q: Which copyright holder name do LICENSE and NOTICE files carry? → A: "The Autop Authors" (the existing `skills/NOTICE` changes to match).
- Q: How is the launch release on the canonical repository tagged? → A: date tag `2026.12`; components keep their own versions.

## Glossary

- **Canonical repository**: `autop-dev/autop`, URL `https://github.com/autop-dev/autop`.
- **Component**: `atc`, `runner`, `web`, `landing`, `skills`, `control`.
- **Private reference**: a name of another project, product, organisation or account of the operator, listed in `contracts/private-references.md` with its replacement. The list is itself removed by US20.
- **Reference guard**: a test that tokenises tracked text files in lowercase and fails when the SHA-256 of a token is in a fixed set of digests, so the guard names nothing.
- **Feedback home**: the issue forms of the canonical repository, chooser URL `https://github.com/autop-dev/autop/issues/new/choose`.
- **Private security channel**: GitHub private vulnerability reporting of the repository concerned, `https://github.com/autop-dev/<repo>/security/advisories/new`.
- **Copy contract**: `contracts/copy.md` and `contracts/launch-copy.md` in this feature directory. They hold the exact public wording. Stories place that wording; they change it only where a claim fails verification against the code, and then say so in the PR.
- **Launch kit**: the `launch/` directory of the canonical repository.
- **Verification marker**: a line under a documented step saying either `Verified: <how>, <date>` or `Not verified here: <what it needs>`.
- **Repository check**: `scripts/check_repo.py` in the canonical repository, the gate every canonical-repository story extends.

## User Scenarios & Testing *(mandatory)*

<a id="user-story-1"></a>
### User Story 1 — A developer landing on Autop understands what it does and what runs where (Priority: P1, autop)

As a developer who has never seen Autop, I open `autop-dev/autop` and within one screen learn what it does, follow one example of an issue becoming a merged pull request, and see what runs on my machine and what runs in the control plane, so I can decide whether to try it.

**Why this priority**: every other public surface links here; it also creates the repository's licence, gate and working rules.

**Independent Test**: run the repository check on the repository; it passes with every required file and README section present and fails when one is removed.

**Acceptance Scenarios**:

1. **S1.1** **Given** the canonical repository, **When** the README is read from the top, **Then** it opens with the one-sentence description from the copy contract, followed by a section headed "Demo: one issue, from the board to a merged pull request" that is labelled as a demo with fictional names and walks the lifecycle stages in the copy contract in order. [FR-001, FR-002]
2. **S1.2** **Then** the README contains the section "Why I built Autop" carrying the founder text of the copy contract in the first person, unchanged in meaning. [FR-003]
3. **S1.3** **Then** the README contains a text architecture diagram and a three-part explanation: what runs on your machine (the runner, your coding-agent CLI, clones and worktrees), what runs in the control plane (scheduling, leases, board, review-verdict posting, merges, GitHub App keys), and where provider credentials stay (on the machine, never read, copied or proxied by the runner, never sent to the control plane). Each statement agrees with `atc/AGENTS.md` and `runner/AGENTS.md` at the integration branch. [FR-004]
4. **S1.4** **Then** the README has a "Repositories" table linking `runner`, `atc`, `web`, `landing`, `skills` and `control` with the one-line roles of the copy contract, a "Getting started" section naming the two paths (connecting a runner to an existing instance, hosting independently), a "Feedback" section linking the feedback home, and a "Security" section giving the private security channel URL. US2 and US3 add the links to `SECURITY.md`, `CONTRIBUTING.md` and the guides when those files exist. [FR-005]
5. **S1.5** **Then** `LICENSE` is the unmodified Apache License 2.0 text, `NOTICE` names the project and copyright holder from the copy contract, and `docs/release-scope.md` reproduces the release-scope table above with public-suitable reasons and no reference to private project names. [FR-006, FR-007]
6. **S1.6** **Given** a pull request, **When** CI runs, **Then** it runs the repository check; the check exits non-zero and names the item when a required file or README section is missing, when a relative link does not resolve, or when a forbidden string from the copy contract's list appears (for example a machine-specific workspace path, `All rights reserved`, or a public IP address). [FR-008]
7. **S1.7** **Then** `AGENTS.md` states the repository's purpose, that it carries no runtime code, its single gate command, and that public wording comes from the copy contract. [FR-009]

<a id="user-story-2"></a>
### User Story 2 — Someone with an idea or a setup problem knows where to put it (Priority: P2, autop)

As a user with a suggestion, I find one place for product feedback regardless of which component it concerns, and a short description is enough to submit it.

**Independent Test**: the repository check validates the two issue forms' structure and the contribution guide's links.

**Acceptance Scenarios**:

1. **S2.1** **Given** the issue chooser, **Then** a "Feature idea" form asks exactly three questions (what you wanted to do; how you handle it today; what outcome would help), only the first is required, and the form applies the label `idea`. [FR-010]
2. **S2.2** **Then** a "Setup problem" form asks which path was followed (connecting a runner, or hosting independently), the step where it stopped, and what was seen; only the step is required; it warns not to paste tokens, keys or enrollment values. [FR-011]
3. **S2.3** **Then** blank issues are disabled and the chooser shows a contact link "Report a security vulnerability" pointing at the private security channel, never at a public issue. [FR-012]
4. **S2.4** **Then** `CONTRIBUTING.md` says feedback on confusing setup steps, missing workflows and product features is welcome, that code contributions are optional, that the maintainer works on Autop alongside their own projects (so replies can take time), where each kind of feedback goes, and how to propose a code change in a component. [FR-013]
5. **S2.5** **Then** `SECURITY.md` names the private security channel as the only place for vulnerability reports, lists what to include, says not to open public issues for them, and contains no e-mail address or host name. [FR-014]
6. **S2.6** **Given** a form with a fourth required question, a missing label, or `blank_issues_enabled: true`, **When** the repository check runs, **Then** it fails naming the file. [FR-015]

<a id="user-story-3"></a>
### User Story 3 — A developer reaches a first successful run by the shortest verified path (Priority: P2, autop)

As a developer, I follow one of two clearly separated guides (connect a runner to an existing Autop instance, or host the system myself) and always know which steps were verified and where verification stopped.

**Independent Test**: the repository check asserts both guides exist, each numbered step carries a verification marker, and every command in a fenced block of the connect guide that is marked verified appears in the verification log.

**Acceptance Scenarios**:

1. **S3.1** **Then** `docs/connect-a-runner.md` covers, in order: prerequisites (a GitHub organisation you own, a Projects v2 board, one coding-agent CLI already signed in), signing in to the console, installing the three GitHub Apps on the organisation with what each is for, creating the project, installing the runner (`curl -fsSL https://autop.dev/install.sh | sh` and the manual path), enrolment, and filing a first issue. [FR-016]
2. **S3.2** **Then** `docs/self-hosting.md` covers: what must be provided (PostgreSQL 17, a public HTTPS endpoint for webhooks, three GitHub Apps registered by the host with the permissions and events read from `atc/scripts/setup_github_apps.py` and the settings read from `atc/atc/settings.py`), the Compose stack in `atc/deploy/`, serving `web` against that plane, pointing a runner at it with `AUTOP_URL`, and a plain statement of what is not yet packaged for independent hosting. [FR-017]
3. **S3.3** **Then** both guides state which provider CLIs the runner drives, taken from the runner's source, and that their login stays on the machine. [FR-018]
4. **S3.4** **Given** the job's own environment, **When** the story is implemented, **Then** every step that can run headless there (creating a virtual environment, installing `autop-runner`, `autop --version`, `autop runner setup --help`, validating the Compose file when Docker is present) is run once and marked `Verified: …` with the date and observed version; every other step is marked `Not verified here: …` naming what it needs (browser sign-in, App registration, Docker, a public endpoint). [FR-019]
5. **S3.5** **Then** `docs/verification.md` lists, per guide, the last verified step and the first unverified one, so the operator knows exactly where to continue by hand. [FR-019]
6. **S3.6** **Given** a guide step without a verification marker, **When** the repository check runs, **Then** it fails naming the file and step. [FR-020]
7. **S3.7** **Then** no guide contains a host name other than `autop.dev`, `api.autop.dev`, `app.autop.dev`, `github.com`, `ghcr.io`, `pypi.org` and `127.0.0.1`/`localhost`, and no project identifier of the operator's hosting. [FR-021]

<a id="user-story-4"></a>
### User Story 4 — The control plane repository is ready to be read by strangers (Priority: P2, atc)

As a reader of `autop-dev/atc`, I see its licence, what the component is, where the product starts, and where feedback and security reports go.

**Independent Test**: `.venv/bin/pytest -v tests/test_open_source_files.py`.

**Acceptance Scenarios**:

1. **S4.1** **Then** `LICENSE` is the unmodified Apache License 2.0 text and `NOTICE` carries the copy contract's notice for `atc`, including the statement that parts are ported from the copyright holder's own Autopilot project. [FR-022]
2. **S4.2** **Then** `README.md` opens with the component description of the copy contract, links the canonical repository as the starting point, the feedback home for ideas and setup problems, and `SECURITY.md`; it contains no home-directory path, no hosting project identifier and no phase-status line. [FR-023]
3. **S4.3** **Then** `SECURITY.md` and `CONTRIBUTING.md` follow the component templates of the copy contract (private security channel for `atc`; contributions and feedback pointing at the canonical repository). [FR-024]
4. **S4.4** **Given** a tracked file under `atc/` or `tests/` or `scripts/` carrying a third-party copyright or licence header, **When** the provenance test runs, **Then** it fails naming the file unless `NOTICE` lists it. [FR-025]
5. **S4.5** **Then** no file under `atc/atc/`, `atc/db/`, `deploy/compose.yml` or `Dockerfile` changes, and `openapi.json` is byte-identical. [FR-026]

<a id="user-story-5"></a>
### User Story 5 — The runner is distributed under Apache-2.0 (Priority: P2, runner)

As someone installing `autop-runner`, I may run, read and modify it under Apache-2.0, and the package metadata says so.

**Independent Test**: `.venv/bin/pytest -v tests/test_open_source_files.py`.

**Acceptance Scenarios**:

1. **S5.1** **Then** `LICENSE` is the unmodified Apache License 2.0 text (the proprietary text is gone), `NOTICE` carries the copy contract's notice for `runner`, and `pyproject.toml` declares `license = "Apache-2.0"`, lists `LICENSE` and `NOTICE` as licence files, carries no `Proprietary` classifier, and its description is the copy contract's runner description. [FR-027]
2. **S5.2** **Then** a built wheel's metadata reports `Apache-2.0` and contains both files (asserted by building the wheel into a temporary directory in the test). [FR-028]
3. **S5.3** **Then** `README.md` opens with the component description, then the canonical-repository, feedback and security links, before the existing lifecycle text; `SECURITY.md` and `CONTRIBUTING.md` follow the component templates. [FR-023, FR-024]
4. **S5.4** **Then** `autop_runner.__version__` is unchanged, no file under `autop_runner/` changes, and no word "proprietary" remains in tracked files outside test assertions. [FR-029]
5. **S5.5** **Given** a tracked source file with a third-party copyright or licence header not listed in `NOTICE`, **Then** the provenance test fails naming it. [FR-025]

<a id="user-story-6"></a>
### User Story 6 — The console repository is ready to be read by strangers (Priority: P2, web)

**Independent Test**: `npm run test:files`.

**Acceptance Scenarios**:

1. **S6.1** **Then** `LICENSE` is the unmodified Apache License 2.0 text; `NOTICE` carries the copy contract's notice for `web`, naming the Geist and JetBrains Mono fonts, their SIL Open Font License 1.1 and the paths of the licence texts; `package.json` declares `"license": "Apache-2.0"`. [FR-030]
2. **S6.2** **Then** `README.md` opens with the component description and the canonical-repository, feedback and security links; it keeps the development commands and removes the home-directory path, the Firebase project and site identifiers and the phase-status line. [FR-023]
3. **S6.3** **Then** `SECURITY.md` and `CONTRIBUTING.md` follow the component templates. [FR-024]
4. **S6.4** **Then** `npm run test:files` (Node's built-in test runner, no browser) asserts S6.1–S6.3 and that each font file under `public/fonts/` has its licence text beside it; pull-request CI runs it. [FR-031]
5. **S6.5** **Then** nothing under `src/` changes except replacing private references in comments or fixture text, and the production build output is unaffected. [FR-026]
6. **S6.6** **Then** every private reference in tracked files is replaced as the contract maps it, and the file test includes the reference guard. [FR-059, FR-060]

<a id="user-story-7"></a>
### User Story 7 — The public site says what Autop is in the words people search for, and links to the source (Priority: P2, landing)

**Independent Test**: `npm run test:site`.

**Acceptance Scenarios**:

1. **S7.1** **Then** the home page's `<title>`, meta description, `og:title`, `og:description` and the matching Twitter fields carry the copy contract's landing title and description. [FR-032]
2. **S7.2** **Then** the home page footer (or its existing link list) has a "Source on GitHub" link to the canonical repository and an "Ideas and feedback" link to the feedback home; `llms.txt` and `llms-full.txt` state that Autop is open source under Apache-2.0 and give the canonical repository URL. [FR-033]
3. **S7.3** **Then** `LICENSE`, `NOTICE` (fonts under OFL, as in S6.1), `package.json` `"license"`, `README.md`, `SECURITY.md` and `CONTRIBUTING.md` meet the same rules as S6.1–S6.3. [FR-030, FR-023, FR-024]
4. **S7.4** **Then** a Node test asserts S7.1–S7.3 from the files, and the existing site test asserts the two links are present and visible at 1280×900 and 390×844. [FR-034]
5. **S7.5** **Then** every private reference in tracked files is replaced as the contract maps it and a Node test includes the reference guard. [FR-059, FR-060]
6. **S7.6** **Then** `install.sh` and `install.sh.sha256` are byte-identical, and no page claims a capability absent from the copy contract's verified claims. [FR-026]

Visual verification (appearance of the footer links at both sizes) is a person's check after the PR opens: `Visual verification: pending human`.

<a id="user-story-8"></a>
### User Story 8 — The skills repository points at the product and its feedback home (Priority: P3, skills)

**Independent Test**: `python3 .github/check.py` and `python3 -m pytest -v .github` (the repository's existing checks).

**Acceptance Scenarios**:

1. **S8.1** **Then** `README.md` links the canonical repository as the starting point, the feedback home for ideas and setup problems, and `SECURITY.md`. [FR-023]
2. **S8.2** **Then** `SECURITY.md` and `CONTRIBUTING.md` follow the component templates; `LICENSE` is unchanged and `NOTICE` names "The Autop Authors" as copyright holder, keeping the spec-kit attribution intact. [FR-024]
3. **S8.3** **Then** the repository's check fails when `SECURITY.md`, `CONTRIBUTING.md` or either README link is missing, and a test covers each failure. [FR-035]
4. **S8.4** **Then** the private references in tracked files (incident citations in skill text) are replaced by a neutral description of the incident, the check includes the reference guard, and no other `SKILL.md` or template wording changes. [FR-059, FR-060, FR-026]

<a id="user-story-9"></a>
### User Story 9 — The operator has every piece of launch copy in one place (Priority: P2, autop)

As the operator, I open `launch/` and copy the About texts, topics, profile README, release notes and announcements straight into GitHub and the posting sites.

**Independent Test**: the repository check validates the launch kit's files, length limits and required endings.

**Acceptance Scenarios**:

1. **S9.1** **Then** `launch/github-about.md` gives, for the canonical repository and each public component, the About description (at most 350 characters), the website URL and the topics from the copy contract; each topic is lowercase, uses only letters, digits and hyphens, is at most 50 characters, and no repository has more than 20. [FR-036]
2. **S9.2** **Then** `launch/discovery.md` records the evaluation of the four phrases from the copy contract (accurate, partly accurate, or misleading, with the reason and the wording to use instead), lists where each accepted term is used, and explains that topics aid discovery while version tags name releases. [FR-037]
3. **S9.3** **Then** `launch/org-profile/README.md` is the organisation profile README from the copy contract (what Autop is, "start here" link to the canonical repository, component list, feedback home), and `launch/pins.md` gives the pin order. [FR-038]
4. **S9.4** **Then** `launch/release.md` records the existing tags found per repository, the recommended tag for the launch release with the reason, and the release title and notes from the copy contract with the component versions filled in from the repositories at the integration branch. [FR-039]
5. **S9.5** **Then** `launch/announcements.md` holds the short first-person post (at most 1,300 characters, with a variant of at most 280) and the Show HN title (at most 80 characters, starting "Show HN:") and text; each says why Autop was built, why it is being opened and what someone can try, and each ends with the feedback question of the copy contract. [FR-040]
6. **S9.6** **Given** every factual product claim in the launch kit, **When** the story is implemented, **Then** each is checked against the component sources at the integration branch and listed in `launch/claims.md` with the file that supports it; a claim that cannot be supported is removed from the copy and reported in the PR. [FR-041]
7. **S9.7** **Given** an About text over 350 characters, a malformed topic, a Show HN title over 80 characters or an announcement not ending with the feedback question, **When** the repository check runs, **Then** it fails naming the file. [FR-042]

<a id="user-story-10"></a>
### User Story 10 — A link to Autop on GitHub shows the workflow at a glance (Priority: P3, landing)

**Independent Test**: `npm run test:site`.

**Acceptance Scenarios**:

1. **S10.1** **Given** the existing card pipeline (`tests/make-images.mjs` rendering `tests/*-card.html`), **Then** a new `tests/social-card.html` renders to `brand/github-social-preview.png` at exactly 1280×640, under 1 MB, using the existing logo, tower mark, fonts and colours. [FR-043]
2. **S10.2** **Then** the card shows the wordmark, the copy contract's social-preview line, and the workflow as five labelled steps in order: Issue on the board → Agent on your machine → Pull request → Review and revision → You merge. [FR-044]
3. **S10.3** **Then** every text element on the card has a computed font size of at least 40 px and all content sits at least 40 px inside every edge (asserted in the site test against the card page). [FR-045]
4. **S10.4** **Then** the pipeline also writes `brand/github-social-preview-thumb.png` at 320×160 for the thumbnail check, and neither file is placed under `public/`. [FR-046]

Legibility at thumbnail size is a person's check: `Visual verification: pending human`, with the two image paths named in the PR.

<a id="user-story-11"></a>
### User Story 11 — The operator publishes in one sitting from a verified handoff (Priority: P2, autop)

As the operator, I read one document that says what changed in each repository, what was verified, what blocks publication, and the ordered GitHub actions left for me.

**Independent Test**: the link check passes on the canonical repository and the six component checkouts; the repository check validates the handoff's sections.

**Acceptance Scenarios**:

1. **S11.1** **Given** the canonical repository and read-only checkouts of the six components at the integration branch, **When** `scripts/check_links.py` runs, **Then** every relative link resolves, every `github.com/autop-dev/<name>` URL names one of the seven public repositories (`autop`, `atc`, `runner`, `web`, `landing`, `skills`, `control`), and every other absolute URL's host is on the allow-list of the copy contract; it exits non-zero listing each offending file and link. [FR-047]
2. **S11.2** **Then** the same run reports, per public repository, that `LICENSE` is Apache-2.0, that `NOTICE`, `SECURITY.md` and `CONTRIBUTING.md` exist, that the README links the canonical repository and the feedback home, and that no tracked text file contains a forbidden string of the copy contract. [FR-048]
3. **S11.3** **Then** `launch/HANDOFF.md` has these sections in order: "What changed" (per repository), "What was verified" (gates run, link and consistency results, guide verification limits from US3), "Publication blockers" (the open human tasks by issue reference, without any finding detail), "Before making anything public" (settings to enable and verify, in order), "Publish" (visibility order, About and topics, pins, social preview, release, announcements) and "After" (checks once public). [FR-049]
4. **S11.4** **Then** "Before making anything public" and "Publish" list, as numbered steps with the exact GitHub location of each setting: enabling private vulnerability reporting on each repository directly after it becomes public and before announcing; creating the labels `idea` and `setup`; deciding whether to enable Discussions; creating `autop-dev/.github` from `launch/org-profile/`; pinning in the recorded order; uploading the social preview; archiving `skills_old`. [FR-050]
5. **S11.5** **Given** an unreachable sibling checkout, **Then** the link check reports that repository as "not checked" and exits non-zero rather than passing. [FR-051]
6. **S11.6** **Then** the handoff contains no finding from the private audits, no host identifier and no credential location. [FR-052]

<a id="user-story-12"></a>
### User Story 12 — Human task: the canonical repository is part of the Autop project (control)

Stories US1–US3, US9 and US11 run in `autop-dev/autop`. Autop schedules work only in repositories covered by the three App installations and listed in the project, and reads sibling repositories only when the operator declares them.

**Human intervention**

- Action: the operator, as owner of `autop-dev`, confirms that the installations of Autop ATC, Autop Coder and Autop Reviewer cover `autop-dev/autop`, adds the repository to the Autop project in the console, and saves `read_repos` for `autop-dev/autop` listing `autop-dev/atc`, `autop-dev/runner`, `autop-dev/web`, `autop-dev/landing`, `autop-dev/skills` and `autop-dev/control`.
- Why automation cannot: App installation scope and the project's repository list and configuration are changed only by an organisation owner in GitHub and the Autop console; jobs hold a repository-scoped token and never change routing or configuration.
- Evidence: workspace `AGENTS.md` §Restricted ("installing an App on an organisation"); control `AGENTS.md` §Development workflow item 3 ("Jobs do not … change routing/automerge"); spec 079 (read sets are operator-declared).
- Resume when: the console lists `autop-dev/autop` among the project's repositories with all three Apps covering it, and its saved configuration shows the six read repositories.

**Acceptance Scenarios**:

1. **S12.1** **Then** the console's project page lists `autop-dev/autop` with App coverage complete. [FR-053]
2. **S12.2** **Then** the project configuration's `read_repos` entry for `autop-dev/autop` names the six components. [FR-053]

<a id="user-story-13"></a>
### User Story 13 — Human task: the running ATC and runner are assessed and hardened before publication (control)

Publishing the source shows attackers exactly what the operator's own instance runs. A clean scan of the latest source is not enough if production runs an older build.

**Human intervention**

- Action: the operator, in an interactive session with existing read-only access, (1) identifies the deployed ATC image digest or commit, the installed runner version or image digest, its execution mode and the host and container versions, and maps each to a source revision; (2) scans those revisions, their resolved dependencies, the container images and OS packages against current advisories with local scanners, recording scan date, scanner and advisory-database versions and coverage gaps; (3) reviews ATC's effective configuration (public exposure, PostgreSQL network access, App key file permissions, webhook signature verification, session and Origin controls, tenant isolation, lease checks before GitHub mutations) and the runner's (service-account privileges, credential-file permissions, container mounts and Docker socket access, worktree isolation, reach of job tokens and provider credentials into logs and child processes); (4) triages each finding with component, version, evidence, impact, fix and verification, separating confirmed exposure from uncertain scanner matches and "fixed locally" from "verified on the running system"; (5) decides whether any finding blocks publication.
- Why automation cannot: a dispatched job holds a per-job, repository-scoped token and has no access to the production VM or the runner host; jobs must never restart the runner or touch the live plane; and a job's pull request, comments and logs live in repositories about to become public, where finding detail must not appear.
- Evidence: operator decision 2 of 2026-11-29; control `AGENTS.md` §Self-development hazards; workspace `AGENTS.md` §Restricted (production, secrets).
- Resume when: the operator has a private report stored outside every repository, every finding marked as blocking is fixed and verified on the running system (deployed version, ATC readiness, runner connectivity and the repaired control confirmed), and the operator closes the issue with the one-line publication decision.

**Acceptance Scenarios**:

1. **S13.1** **Then** each deployed component is mapped to a source revision or marked unverified with the reason. [FR-054]
2. **S13.2** **Then** live systems were inspected passively only; regression tests ran against a disposable local stack with synthetic credentials; no production configuration, service or credential changed during assessment. [FR-054]
3. **S13.3** **Then** any fix needing a deployment, runner restart (after draining active work), credential rotation or infrastructure change had its rollout and rollback written and the operator's approval before it ran. [FR-054]
4. **S13.4** **Then** the issue's closing comment says only: verified, unknown, fixes live, publication blocked or not; no finding detail, host identifier or value. [FR-055]
5. **S13.5** **Then** the Autopilot receiver and its projects were not touched. [FR-054]

<a id="user-story-14"></a>
### User Story 14 — Human task: what would become public has been audited (control)

Reachable history and tracked files of the repositories to be published have never been checked for credentials, private references or real data.

**Human intervention**

- Action: the operator, in an interactive session, audits tracked files and reachable Git history of `atc`, `runner`, `web`, `landing`, `skills` and `control` for credentials, private references, screenshots with real data and internal operational material, also covering what else a visibility change exposes (issues, pull requests, comments, workflow logs, release artefacts, CI workflows); confirms the private-reference list is complete; records findings by location and category without reproducing values; and decides per repository between publishing the existing history and publishing a clean snapshot.
- Why automation cannot: the findings name where sensitive material sits and must not appear in a pull request, comment or job log of a repository about to become public; choosing a history rewrite or a credential rotation is the operator's decision and needs their approval.
- Evidence: operator decision 2 of 2026-11-29; workspace `AGENTS.md` §Interrupt ("secrets/credentials · destructive/irreversible ops").
- Resume when: a per-repository decision (history or clean snapshot) is recorded in the private report, every credential found in history is rotated or confirmed dead, and the operator closes the issue naming only the decision per repository.

**Acceptance Scenarios**:

1. **S14.1** **Then** every repository to be published has a recorded decision: publish history, or publish a clean snapshot. Because history, issues and pull requests of all six repositories contain private references, the decision states how those are handled; for `control` it also states how open issues whose `Spec:` line pins a pre-snapshot commit are finished or re-pinned first. [FR-056]
2. **S14.2** **Then** tracked images in `landing` and `web` were inspected and any with real data replaced or removed through an ordinary pull request. [FR-056]
3. **S14.3** **Then** internal operational documents (`atc/deploy/RUNBOOK.md`, `atc/deploy/vm-*.sh`, `runner/docs/issue-*-feature-design.md`, component `DECISIONS.md` files) each have a decision: keep, redact or remove before publication. [FR-056]
4. **S14.4** **Then** the closing comment contains no location of a secret and no value. [FR-055]

<a id="user-story-15"></a>
### User Story 15 — Human task: the operator approves the Apache-2.0 licence change (control)

The licence change is prepared by US1 and US4–US8 on the integration branches. Once it reaches `runner` `main`, the next version published to PyPI and GHCR is Apache-2.0, which cannot be withdrawn for copies already distributed.

**Human intervention**

- Action: the operator, as copyright holder, reads the prepared `LICENSE`, `NOTICE` and package-metadata changes on `epic/088-open-source-release` in each repository, confirms the copyright holder name and that they hold the rights to the code ported from the Autopilot core, and approves or rejects Apache-2.0.
- Why automation cannot: granting a licence is a legal decision of the copyright holder.
- Evidence: workspace `AGENTS.md` §Interrupt ("legal"); operator request: "prepare the exact licensing changes for my approval".
- Resume when: the operator closes the issue with "approved" (the release pull requests may merge) or "rejected" with the change wanted.

**Acceptance Scenarios**:

1. **S15.1** **Then** the release pull requests stay unmerged while this issue is open. [FR-057]
2. **S15.2** **Then** the closing comment records the decision and the copyright holder name. [FR-057]

<a id="user-story-16"></a>
### User Story 16 — Human task: the operator publishes Autop (control)

Everything prepared by the epic is on the default branches; publication itself is a set of GitHub actions only an organisation owner may take.

**Human intervention**

- Action: the operator follows `launch/HANDOFF.md` in `autop-dev/autop`: applies the audit decisions (history or snapshot), makes the repositories public in the recorded order, enables and verifies private vulnerability reporting on each, creates the labels, sets About texts and topics, creates the organisation profile, pins repositories, uploads the social preview, walks the connect-a-runner guide from its first unverified step, publishes the release and posts the announcements.
- Why automation cannot: repository visibility, organisation settings, releases and announcements are restricted to the organisation owner and are outward-facing and irreversible.
- Evidence: workspace `AGENTS.md` §Restricted; operator request: "Leave repository visibility changes, production pushes, deployments, package publication, public releases, and announcements for my approval".
- Resume when: `gh repo view autop-dev/autop --json visibility` reports `PUBLIC`, a test report through the private security channel form opens, and the release is visible.

**Acceptance Scenarios**:

1. **S16.1** **Then** no repository became public while US13, US14 or US15 was open. [FR-058]
2. **S16.2** **Then** private vulnerability reporting was verified on each public repository before the first announcement. [FR-058]

<a id="user-story-17"></a>
### User Story 17 — The control repository is ready to be read by strangers (Priority: P3, control)

**Independent Test**: `python3 -m unittest -v tests.test_open_source_files`.

**Acceptance Scenarios**:

1. **S17.1** **Then** `LICENSE` is the unmodified Apache License 2.0 text and `NOTICE` carries the contract's notice for `control`, keeping the attribution of the ported, hash-pinned spec-kit scripts and skills. [FR-061]
2. **S17.2** **Then** `README.md` opens with the contract's description of `control`, links the canonical repository as the starting point, the feedback home and `SECURITY.md`; `SECURITY.md` and `CONTRIBUTING.md` follow the component templates. [FR-023, FR-024]
3. **S17.3** **Then** a unit test asserts S17.1–S17.2, and the spec-kit provenance hashes still verify. [FR-061]
4. **S17.4** **Then** no file under `specs/`, `.specify/`, `.claude/`, `.agents/` or `scripts/` changes. [FR-026]

<a id="user-story-18"></a>
### User Story 18 — The control plane source names no other project (Priority: P2, atc)

**Independent Test**: `.venv/bin/pytest -v tests/test_reference_guard.py`, then the full gate.

**Acceptance Scenarios**:

1. **S18.1** **Then** every private reference in tracked files (comments, docstrings, tests, fixtures, documents) is replaced as the contract maps it: another organisation's `owner/repo` becomes the mapped `example-org/<name>`, an incident citation keeps its lesson and loses the project name. [FR-059]
2. **S18.2** **Given** a fixture value and the assertion that reads it, **Then** both change together and the full test suite passes. [FR-059]
3. **S18.3** **Then** the reference guard passes on the repository and fails, naming file and line but not the token, when a listed token is reintroduced. [FR-060]
4. **S18.4** **Then** no executable statement changes: the diff of non-test Python files touches only comments, docstrings and string literals that held a private reference; `openapi.json` and migrations are byte-identical unless they held one, which the PR lists. [FR-026]

<a id="user-story-19"></a>
### User Story 19 — The runner source names no other project (Priority: P2, runner)

**Independent Test**: `.venv/bin/pytest -v tests/test_reference_guard.py`, then the full gate.

**Acceptance Scenarios**:

1. **S19.1** **Then** every private reference in tracked files is replaced as the contract maps it, with fixtures and their assertions changed together. [FR-059]
2. **S19.2** **Then** the reference guard passes and fails on reintroduction without printing the token. [FR-060]
3. **S19.3** **Given** a prompt template or skill-alignment text that cites an incident by project name, **Then** the citation becomes a neutral description, the wording of the instruction itself is unchanged, and the PR lists each such file so the matching public skill text (US8) stays aligned. [FR-059, FR-062]
4. **S19.4** **Then** `autop_runner.__version__` and the protocol range are unchanged. [FR-029]

<a id="user-story-20"></a>
### User Story 20 — The control repository names no other project (Priority: P3, control)

**Independent Test**: `python3 -m unittest -v tests.test_reference_guard`.

**Acceptance Scenarios**:

1. **S20.1** **Then** every private reference in tracked files (specifications, decisions, playbook, baseline documents, examples) is replaced as the contract maps it. [FR-059]
2. **S20.2** **Then** `specs/088-open-source-release/contracts/private-references.md` is deleted and its entry removed from this feature's `inputs.json`. [FR-063]
3. **S20.3** **Then** the reference guard passes on the repository and fails on reintroduction without printing the token. [FR-060]
4. **S20.4** **Then** tracked images are unchanged (their inspection belongs to US14) and the spec-kit provenance hashes still verify. [FR-026]

### Edge Cases

- A claim in the copy contract is not supported by the code (for example a provider CLI that is not driven): the story removes or corrects the claim and reports it in the PR; it never ships an unsupported claim (S9.6).
- Docker or network installation is unavailable in the job: the step is marked `Not verified here` (S3.4); the story does not fail.
- A release pull request to `atc`, `web` or `landing` `main` triggers the existing deploy: the changes are documentation, licence files and landing metadata only; S4.5, S6.5 and S7.5 keep runtime output unchanged.
- The runner's `main` receives the licence change: nothing is published until an unrelated version bump; US15 gates the merge.
- The audit (US14) removes or redacts a document a README links to: the link check (S11.1) fails on the next run and the link is corrected in an ordinary pull request.
- Discussions is enabled later: the feedback home stays the issue forms unless the operator changes the links; the handoff says where they are.

## Requirements *(mandatory)*

### Functional Requirements

**Canonical repository (autop)**

- **FR-001**: The README MUST open with the product description of the copy contract.
- **FR-002**: The README MUST include one demo example, labelled as a demo with fictional names, covering board, implementation, review, revision and merge in the copy contract's stage order.
- **FR-003**: The README MUST include "Why I built Autop" in the first person from the copy contract's founder text.
- **FR-004**: The README MUST include an architecture diagram and state what runs on the operator's machine, what runs in the control plane and where provider credentials stay, consistent with the component sources.
- **FR-005**: The README MUST link every component, the getting-started documentation, the feedback home and the security policy.
- **FR-006**: The repository MUST carry the unmodified Apache-2.0 `LICENSE` and a `NOTICE`.
- **FR-007**: `docs/release-scope.md` MUST record per repository what is public, what is excluded and why, without private project names.
- **FR-008**: A repository check MUST run in pull-request CI and fail on a missing required file or section, a broken relative link or a forbidden string.
- **FR-009**: `AGENTS.md` MUST state purpose, the absence of runtime code, the gate and the role of the copy contract.
- **FR-010**: A "Feature idea" issue form MUST ask what the person wanted to do, how they handle it today and what outcome would help, require only the first, and apply the label `idea`.
- **FR-011**: A "Setup problem" issue form MUST ask the path, the step and what was seen, require only the step, apply the label `setup` and warn against pasting secrets.
- **FR-012**: Blank issues MUST be disabled and security reports routed to the private security channel through a contact link.
- **FR-013**: `CONTRIBUTING.md` MUST invite feedback on setup, workflows and features, state that code contributions are optional and that the maintainer works on Autop alongside their own projects, and route each kind of feedback.
- **FR-014**: `SECURITY.md` MUST name the private security channel as the only route, with no e-mail address or host name.
- **FR-015**: The repository check MUST validate the issue forms and chooser configuration.
- **FR-016**: `docs/connect-a-runner.md` MUST document connecting a runner to an existing Autop instance, covering prerequisites, the three GitHub Apps, the project, installation, enrolment and a first issue.
- **FR-017**: `docs/self-hosting.md` MUST document hosting independently: database, public endpoint, the three Apps with permissions and events from the source, the Compose stack, the console, the runner's `AUTOP_URL`, and what is not yet packaged.
- **FR-018**: Both guides MUST name the provider CLIs supported, from the runner's source, and state that their login stays on the machine.
- **FR-019**: Every guide step MUST carry a verification marker; `docs/verification.md` MUST state per guide where verification stops.
- **FR-020**: The repository check MUST fail on a guide step without a verification marker.
- **FR-021**: Guides MUST contain no host name outside the allow-list and no hosting project identifier.

**Components**

- **FR-022**: `atc` MUST carry the unmodified Apache-2.0 `LICENSE` and the contract's `NOTICE`, including the ported-code statement.
- **FR-023**: Each component README MUST open with its contract description and link the canonical repository, the feedback home and `SECURITY.md`, and MUST contain no home-directory path, hosting project identifier or phase-status line.
- **FR-024**: Each component MUST carry `SECURITY.md` and `CONTRIBUTING.md` following the contract's component templates.
- **FR-025**: `atc` and `runner` MUST have a provenance test that fails on a tracked source file with a third-party copyright or licence header not listed in `NOTICE`.
- **FR-026**: No story may change runtime behaviour: application source, migrations, wire protocol, `openapi.json`, `install.sh`, skills and templates stay byte-identical.
- **FR-027**: `runner` MUST replace the proprietary licence with Apache-2.0 in `LICENSE`, `NOTICE` and `pyproject.toml` (licence expression, licence files, classifiers, description).
- **FR-028**: A built `autop-runner` wheel MUST report Apache-2.0 and contain `LICENSE` and `NOTICE`.
- **FR-029**: The runner version MUST NOT change.
- **FR-030**: `web` and `landing` MUST carry Apache-2.0 `LICENSE`, a `NOTICE` attributing the bundled fonts under OFL 1.1, and `"license": "Apache-2.0"` in `package.json`.
- **FR-031**: `web` MUST have a browserless file test run by pull-request CI.
- **FR-032**: The landing home page title and descriptions MUST be the contract's.
- **FR-033**: The landing home page and `llms*.txt` MUST link the canonical repository and the feedback home and state the licence.
- **FR-034**: `landing` tests MUST assert the metadata, files and links.
- **FR-035**: The `skills` check MUST fail on a missing policy file or README link.

**Launch kit and handoff (autop)**

- **FR-036**: The launch kit MUST give About description, website and topics per public repository within GitHub's limits.
- **FR-037**: The launch kit MUST record the evaluation of "self-hosted coding agent", "GitHub Projects automation", "AI code review" and "coding agent orchestration" and distinguish topics from version tags.
- **FR-038**: The launch kit MUST contain the organisation profile README and the pin order.
- **FR-039**: The launch kit MUST record existing tags, the recommended launch tag and the release title and notes.
- **FR-040**: The launch kit MUST contain a short first-person post and a Show HN submission, each ending with the contract's feedback question.
- **FR-041**: Every factual claim in the launch kit MUST be traced to a supporting source file or removed.
- **FR-042**: The repository check MUST enforce the launch kit's limits and endings.
- **FR-043**: `landing` MUST produce a 1280×640 social-preview image under 1 MB from existing branding through the existing card pipeline.
- **FR-044**: The card MUST show the wordmark, the contract's line and the five workflow steps in order.
- **FR-045**: Card text MUST be at least 40 px with a 40 px safe margin.
- **FR-046**: A 320×160 thumbnail MUST be produced; neither image is served by the site.
- **FR-047**: A link check MUST validate relative links, organisation repository names and the host allow-list across the canonical repository and the six components.
- **FR-048**: The same check MUST report licence, policy-file, README-link and forbidden-string consistency per public repository.
- **FR-049**: `launch/HANDOFF.md` MUST contain the six sections of S11.3 in order.
- **FR-050**: The handoff MUST list every GitHub setting and action the operator takes, in order, with its location.
- **FR-051**: An unreachable sibling checkout MUST fail the link check as "not checked".
- **FR-052**: No public file may contain audit findings, host identifiers or credential locations.

**Private references and control**

- **FR-059**: Every private reference in the tracked files of a repository to be published MUST be replaced as the contract maps it, with fixtures and assertions kept consistent.
- **FR-060**: Each repository to be published MUST carry a reference guard that fails on a listed token without naming it.
- **FR-061**: `control` MUST carry the unmodified Apache-2.0 `LICENSE`, the contract's `NOTICE` and a test of both, with provenance hashes intact.
- **FR-062**: Replacing an incident citation MUST NOT change instruction wording in runner prompts or public skills, and the two MUST stay aligned.
- **FR-063**: The private-reference list MUST be removed from `control` by the story that redacts it.

**Human tasks**

- **FR-053**: The canonical repository MUST be covered by the three Apps, listed in the project and given its read set before its stories run.
- **FR-054**: The running ATC and runner MUST be assessed as deployed, passively, with fixes approved before rollout and the Autopilot receiver untouched.
- **FR-055**: Audit and assessment detail MUST stay outside every repository; closing comments carry decisions only.
- **FR-056**: Every repository to be published MUST have a recorded history decision and decisions for its images and operational documents.
- **FR-057**: The licence change MUST NOT reach a default branch before the operator approves it.
- **FR-058**: Nothing becomes public while US13–US15 are open, and private vulnerability reporting is verified before any announcement.

### Key Entities

- **Copy contract**: the approved public wording (descriptions, founder text, demo stages, topics, phrase evaluation, templates, announcements, forbidden strings, host allow-list).
- **Launch kit**: operator-facing copy and the handoff, in the canonical repository.
- **Verification marker**: the per-step record of what was and was not verified.
- **Private report**: the operator's audit and assessment record, never in a repository.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A developer new to Autop can say what it does, what runs on their machine and where their provider credentials stay after reading the first screen and the architecture section of the canonical README.
- **SC-002**: From any of the six public repositories, the canonical repository and the feedback home are each one click from the README.
- **SC-003**: Submitting a feature idea requires filling one field.
- **SC-004**: Every public repository carries the same licence, and its package metadata agrees; zero occurrences of proprietary terms remain.
- **SC-005**: Every step of both getting-started guides states whether it was verified; the operator can name the first unverified step of each guide from one page.
- **SC-006**: The operator can complete publication from the handoff alone, without searching any repository for copy or settings.
- **SC-007**: Zero links in public material point to a private repository, a local path or an unlisted host.
- **SC-008**: Nothing is public before the security assessment, the publication audit and the licence approval are closed.
- **SC-009**: Runtime behaviour of the plane, runner, console and install script is unchanged by the epic.

## Assumptions

- The copyright holder is "The Autop Authors" (clarified 2026-11-29); the operator confirms it in US15.
- Code ported from the Autopilot core is the operator's own work and may be relicensed by them; US15 confirms.
- The demo example uses fictional names (`acme/shop`); no real issue is cleared for publication.
- Discussions stays disabled at launch; the feedback home is the canonical repository's issue forms.
- The launch release is created on the canonical repository with the date tag `2026.12`; components keep their own versioning (`runner` continues `v0.2.x`).
- The `autop-dev/.github` profile repository is created by the operator at publication from the drafted content; it is not an Autop project repository.
- Jobs in `autop-dev/autop` can read the six components through the declared read set (spec 079) at the integration branch.
- `landing` jobs can run the existing Playwright-based `test:site` and card pipeline, as they do today.

## Out of Scope

- Changing repository visibility, publishing packages or releases, posting announcements, rewriting history, rotating credentials, any deployment or infrastructure change.
- Publishing `skills_old`.
- Cleaning Git history, issue and pull-request text (decided and carried out by the operator, US14 and US16).
- Any change to the Autopilot receiver or its workspace.
- New product features, pricing or hosted-service terms.
- A code of conduct, a contributor licence agreement and a trademark policy (the operator may add them later).
