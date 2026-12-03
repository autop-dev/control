# Feature Specification: Publish the runner automatically so the installer works

**Feature Branch**: `019-runner-release-publishing` (feature identifier; author on control main)
**Created**: 2026-10-07
**Status**: Ready
**Input**: User description: "Now `curl -fsSL https://autop.dev/install.sh | sh` script does not work, please setup auto deploy for images necessary to make it work."

## Context

The public installer at `https://autop.dev/install.sh` (served from `autop-dev/landing`, checksum-verified by its CI) does two things: it installs the `autop-runner` package with `uv tool install`, `pipx install` or a private venv, and then hands over to `autop runner setup`, whose default install pulls the published runner image `ghcr.io/autop-dev/runner:<installed version>` and pins its digest into the customer's compose file. Today neither artifact exists: the package has never been published (the index answers 404 for `autop-runner`) and the image is absent or private (an anonymous pull token is denied). Every customer who follows the landing page's one-line install therefore fails at the first step, and a customer who installs the package by hand fails at the second.

The runner repository already carries a release workflow, but it has never produced a release: it only runs on a hand-pushed `v*` tag and none exists; its image job cannot even read the repository (the job's narrowed permissions drop repository read access, so checkout fails on the private repository); it labels the image with the git tag `v0.0.1` while the wizard asks for `0.0.1`; and its multi-architecture build was never exercised (the only runs that reached a runner failed at checkout; the others were never acquired by a hosted runner during an outage). Separately, the package metadata still carries the "do not upload" classifier that was deliberately kept until the first intentional publish, and the package version is declared in two places that nothing keeps in step.

The operator decided on 2026-10-07 that the wheel is published to the public index, that the image is published publicly for both `linux/amd64` and `linux/arm64`, and that a release happens automatically from `main` whenever the gates have passed and the version the code declares has not been released yet. Two steps can only be done by a person and are filed as separate human tasks: registering the package's trusted publisher before the first release, and making the image package public (and confirming the installer end to end) after the first release.

## Clarifications

### Session 2026-10-07

- Operator decision (recorded in `DECISIONS.md`): public index for the wheel and a public image, accepting that the proprietary runner source becomes downloadable; a self-hosted wheel on `autop.dev` was rejected.
- Operator decision: an automatic release from `main`, triggered by the version the code declares having no release yet, after the repository's CI gates pass; "every push" releases and "manual tag only" were rejected. This extends the workspace's CI deployment exception (D84/D90) to the runner's release; recorded in control's root `DECISIONS.md`.
- Inferred, stated for veto: scope is `autop-dev/runner` only. The installer script needs no change: it already installs `autop-runner` from the public index and the wizard already asks for `ghcr.io/autop-dev/runner:<version>`. No change to `landing`, `atc` or `web`.
- Inferred: "the version has not been released yet" means "no git tag `v<version>` exists for the version the code declares"; this is what makes a re-run after a partial failure safe, and it equals "the version changed on `main`" in the steady state.
- Inferred: the image is labelled with the bare version (`ghcr.io/autop-dev/runner:0.0.1`, what the wizard pulls) and `latest`; the git tag keeps the `v` prefix (`v0.0.1`). The story bumps the declared version from `0.0.1` to `0.1.0` (operator decision, F019-8), so the first merged release is tag `v0.1.0` and image `:0.1.0`; `0.0.1` is never published.
- Inferred: the package version has one source of truth in the code; the package metadata reads it, so the wizard's image request and the published version cannot drift.
- Inferred: the image is published before the wheel, and the tag last, so a half-finished release never leaves an installable package without its image; a re-run resumes with nothing to undo.
- Inferred: the human steps are filed as two `human-task` issues: one before the first release (register the trusted publisher; confirm the `release` environment has no blocking rule), one after it (make the image package public, re-run the release's verification, confirm the installer end to end).

No `[NEEDS CLARIFICATION]` markers remain.

## User Scenarios & Testing

<a id="user-story-1"></a>

### User Story 1 - A version on `main` releases itself as a wheel and a public image (Priority: P1)

As the operator of Autop, I want every commit on the runner's `main` whose declared version has not been released yet to publish, after the CI gates pass, the `autop-runner` wheel to the public index and the `ghcr.io/autop-dev/runner` image for both `linux/amd64` and `linux/arm64` under that version and `latest`, then record the release as git tag `v<version>` with release notes, so that `curl -fsSL https://autop.dev/install.sh | sh` installs the current runner and its wizard finds the matching image without any manual publishing step.

**Why this priority**: The installer is the product's front door and it is broken for every customer; nothing else in the runner can be exercised by a customer until this works.
**Independent Test**: Open a PR that touches the release workflow or the package metadata and observe its dry run build the wheel and both image architectures without publishing; merge it; observe the release run on `main` publish the image, then the wheel, then the tag and release notes for the declared version, and its verification job download the published wheel and inspect the published manifest for both architectures; push an unrelated commit and observe the release skip because the version is already tagged.

**Acceptance Scenarios**:

1. **Given** the runner's `main` declares version `X.Y.Z` and no tag `vX.Y.Z` exists, **When** the CI workflow completes successfully for a push to `main`, **Then** a release run publishes `ghcr.io/autop-dev/runner:X.Y.Z` and `ghcr.io/autop-dev/runner:latest` as one manifest list containing `linux/amd64` and `linux/arm64`, publishes `autop_runner-X.Y.Z-py3-none-any.whl` to the public index under the project `autop-runner`, then creates tag `vX.Y.Z` on the tested commit and a GitHub release with generated notes and the wheel attached. [FR-001, FR-002, FR-003, FR-004, FR-005]
2. **Given** `main` declares version `X.Y.Z` and tag `vX.Y.Z` already exists, **When** the CI workflow completes successfully for a push to `main`, **Then** the release run ends successfully without building, publishing or tagging anything, and its summary says the version is already released. [FR-006]
3. **Given** the CI workflow for a push to `main` fails or is cancelled, **When** it completes, **Then** no release run publishes or tags anything. [FR-001]
4. **Given** a release run published the image but failed before the wheel reached the index, **When** the run is re-run, **Then** it republishes the image labels, publishes the wheel, creates the tag and finishes; **and given** the wheel had already reached the index, the re-run treats the existing file as published, never fails on the duplicate and never moves an existing tag. [FR-006, FR-007]
5. **Given** a pull request changes the release workflow, the package metadata or the image definition, **When** its checks run, **Then** the wheel is built and checked, both image architectures are built natively, and nothing is published, tagged or signed in to a registry. [FR-008]
6. **Given** the package is installed in editable mode (as CI does), **When** the package metadata and the code are compared, **Then** the code declares version `0.1.0`, the installed distribution's version equals it, the metadata declares no "do not upload" classifier, and the release workflow labels the image with the same `ghcr.io/autop-dev/runner:<version>` form the wizard pulls. [FR-003, FR-009, FR-010, FR-014]
7. **Given** a release run has published, **When** its verification job runs, **Then** it downloads `autop-runner==X.Y.Z` from the public index, inspects `ghcr.io/autop-dev/runner:X.Y.Z` and finds both `linux/amd64` and `linux/arm64`, and requests the manifest anonymously; an anonymous denial fails the verification job with a message naming the human task that makes the package public, while the published artifacts and tag remain. [FR-011]
8. **Given** the image job's narrowed token, **When** the release workflow checks out the private repository, **Then** every job keeps repository read access and the checkout succeeds (the failure observed on 2026-10-05 cannot recur). [FR-012]
9. **Given** the full runner suite and gates, **When** they run after the change, **Then** every existing test passes, the new metadata and workflow tests pass, and the image still builds and carries all three agent CLIs in CI. [FR-013]

### Edge Cases

- Two pushes land on `main` in quick succession: CI cancels the first run; only the second commit's successful CI triggers a release, and it releases whatever version that commit declares. Two successful CI runs trigger two release runs that execute one after another, the second skipping once the first has tagged.
- A pull request's dry run on the arm64 runner shows the cost of the native build before any release depends on it.
- The declared version on the first merge is `0.1.0` (bumped by the story); `0.0.1` has no tag but is never released because `main` no longer declares it.
- The declared version is a pre-release or development version: it is released like any other (the index accepts it; `latest` moves). Pre-release handling is out of scope; the version is bumped only to final versions.
- The index has already seen the version but no tag exists (a partial earlier run): the release continues with the image and the tag, treating the index upload as done.
- The first push of the image creates a private package in the organisation: the verification job's anonymous check fails until the human task makes it public; the operator then re-runs the verification job only.
- The git tag is created by the workflow's own token, so no other workflow starts from it; nothing in the repository depends on a tag-push trigger any more.
- A hosted-runner outage (jobs never acquired) fails the release run; re-running it is safe because nothing was published.

## Requirements

### Functional Requirements

- **FR-001**: A release MUST start only after the repository's CI workflow has completed successfully for a push to `main`, and MUST build and publish the exact commit that CI tested. [S1, S3]
- **FR-002**: The release MUST publish the image for `linux/amd64` and `linux/arm64` as one manifest list under `ghcr.io/autop-dev/runner:<version>` and `ghcr.io/autop-dev/runner:latest`, each architecture built natively (no emulation). [S1]
- **FR-003**: The image label `<version>` MUST be the version the code declares, in the exact form the setup wizard pulls (`ghcr.io/autop-dev/runner:<version>`, no `v` prefix). [S1, S6]
- **FR-004**: The release MUST publish the wheel built from the tested commit to the public index under the project `autop-runner`, using trusted publishing (no stored index token), from the `release` environment. [S1]
- **FR-005**: After both artifacts are published, the release MUST create tag `v<version>` on the tested commit and a GitHub release with generated notes and the wheel attached; the tag MUST never be moved or recreated. [S1, S4]
- **FR-006**: When tag `v<version>` already exists, the release run MUST end successfully without building, publishing or tagging, and say so in its summary. [S2, S4]
- **FR-007**: A re-run after a partial failure MUST be safe: the image is published before the wheel and the tag last; an already-published wheel is treated as done rather than as a failure. [S4]
- **FR-008**: A pull request that changes the release workflow, the package metadata or the image definition MUST exercise the wheel build and both native image builds without signing in to a registry, publishing or tagging. [S5]
- **FR-009**: The package version MUST have a single source in the code; the package metadata MUST read it, and a test MUST assert the installed distribution's version equals it. [S6]
- **FR-010**: The package metadata MUST no longer carry the "do not upload" classifier, and a test MUST assert it. [S6]
- **FR-011**: A verification job MUST, after publishing, download the released version from the public index, inspect the published manifest list for both architectures, and request the manifest anonymously; an anonymous denial MUST fail that job with a message naming the human task, without undoing anything. [S7]
- **FR-012**: Every job of the release workflow MUST keep read access to the repository contents alongside any narrowed permission it needs, and a test MUST assert it. [S8]
- **FR-013**: No change to the runner protocol, the wire contract, the plane, the console, the landing site or the installer script; existing tests pass; the CI image build and its CLI checks are unchanged. [S9]
- **FR-014**: The story MUST set the declared version to `0.1.0` so that the first release publishes `v0.1.0` / `:0.1.0`; `0.0.1` MUST never be published. [S1, S6]

### Key Entities

- **Declared version**: the version string in the runner code; the single source for the package metadata, the image label, the tag and the release name.
- **Release run**: the automatic run that, for a tested `main` commit, publishes the image, the wheel, the tag and the release, or skips when the tag exists.
- **Published image**: the manifest list at `ghcr.io/autop-dev/runner:<version>` (and `latest`) with one entry per architecture; the wizard pins its digest.
- **Human tasks**: the trusted-publisher registration before the first release and the package visibility change plus end-to-end installer check after it.

## Success Criteria

- **SC-001**: After the first release and the post-release human task, a clean macOS or Linux machine with `uv` or `pipx` reaches the `autop runner setup` wizard from `curl -fsSL https://autop.dev/install.sh | sh` and the wizard resolves a digest for `ghcr.io/autop-dev/runner:<installed version>` without `--image` or `--build`.
- **SC-002**: A version bump merged to `main` is published and tagged by its own CI chain with no operator action; a merge without a new version publishes nothing.
- **SC-003**: Re-running a failed release run never produces a second tag, a moved tag, or a failure caused only by an artifact that already exists.
- **SC-004**: The change touches the runner repository only, its production diff stays within the story budget, and every scenario above has a named test or an observed workflow run.

## Assumptions

- The organisation is on a plan where `linux/arm64` hosted runners are available to private repositories and billed from the included minutes; releases are rare (a version bump), so the cost is negligible.
- The `release` environment exists with no protection rules; the pre-release human task confirms it stays that way so automatic runs are never held for approval.
- The trusted publisher is registered as a pending publisher for the project `autop-runner` (owner `autop-dev`, repository `runner`, workflow `release.yml`, environment `release`) by the operator's index account before the first release; the index does not accept a reusable workflow as a publisher, which is why the release stays a top-level workflow of that name.
- The image package is created private by the first push and made public by a person afterwards; the organisation's package settings allow public packages.
- Versions are final PEP 440 versions bumped by hand on `main`; nothing derives versions from commits. The first public version is `0.1.0`.

## Out of Scope

- Changing the installer script, the landing site, the wizard's image convention or the compose template.
- Signing or attesting artifacts, SBOMs, a changelog file, or publishing to any other registry or index.
- Pre-release channels, nightly builds, or releasing from branches other than `main`.
- Automating the two human steps, or any Autop-side (`atc`) change.
