# Decisions: Publish the runner automatically so the installer works

## F019-1 — Public PyPI wheel and public GHCR image

2026-10-07, operator decision. The `autop-runner` wheel is published to the
public index and `ghcr.io/autop-dev/runner` is a public multi-architecture
image (`linux/amd64`, `linux/arm64`). The operator accepts that the
proprietary runner source becomes downloadable: the published image already
contains it, so hiding the wheel hides nothing.

Rejected: a self-hosted wheel on `autop.dev` (Firebase Hosting). GitHub
release assets of the private repository are not public, so it would need a
cross-repository Firebase deploy identity from `runner` to the landing site,
custom upgrade and index logic in the installer and the wizard, and it would
still leave the source inside the public image.

## F019-2 — A release is triggered by an unreleased declared version on `main`

2026-10-07, operator decision. After the runner's CI workflow completes
successfully for a push to `main`, a release run publishes the image, the
wheel, the tag `v<version>` and a GitHub release whenever the version the code
declares has no such tag yet. Nothing is published from a PR or from a branch.
This extends the workspace's CI deployment exception (D84/D90, atc/web/landing
deploys from `main`) to the runner's release; recorded as control `C40`.

Rejected: releasing every push to `main` with `.devN` versions (floods the
index and the registry, and customers' `latest` would move on every merge);
manual tag pushes (the broken state today, and a step the operator would
forget before the next customer install).

## F019-3 — Tag absence is the trigger; image, then wheel, then tag

2026-10-07, inferred. "Unreleased" means "no `v<version>` tag exists"; the
run skips successfully when the tag exists. Artifacts are published in the
order image labels → wheel (duplicates skipped) → tag and release, so a
partial failure never leaves an installable package without its image and a
re-run resumes with nothing to undo. The index upload cannot be withdrawn,
image labels can be re-pushed, and a tag marks only a complete release.

Rejected: diffing `pyproject.toml` between commits as the trigger (misses
squash merges, cannot be re-run); tag first (a failed run would leave a tag
that blocks every re-run); wheel first (a failed image step would publish a
package whose wizard cannot find its image).

## F019-4 — Top-level `release.yml` on `workflow_run`, not a reusable job in CI

2026-10-07, inferred from PyPI's documented limitation that reusable workflows
cannot be trusted publishers. `release.yml` stays the top-level workflow the
publisher is registered for (environment `release`) and starts from
`workflow_run` of the `CI` workflow on `main` with a success guard, checking
out the tested `head_sha`. The old `push: tags` trigger is removed.

Rejected: a `workflow_call` job inside `ci.yml` (not accepted by the index);
releasing on `push` to `main` directly (would race the gates).

## F019-5 — Native arm64 runners instead of QEMU

2026-10-07, inferred. The multi-architecture build has never run (the only
job that reached a runner failed at checkout for lack of `contents: read`; the
others were never acquired during a hosted-runner outage). The organisation
is on the Team plan, where `ubuntu-24.04-arm` is available to private
repositories, so each architecture builds natively and one manifest list is
assembled from the two digests.

Rejected: QEMU with a longer timeout (an unmeasured, CPU-bound emulated npm
install of three CLIs); a build cache alone (does not bound the first build).

## F019-6 — Bare-version image label; dynamic package version

2026-10-07, inferred. The image is labelled `ghcr.io/autop-dev/runner:<version>`
(what the wizard already pulls) and `latest`; the git tag keeps `v<version>`.
`pyproject.toml` reads the version from `autop_runner.__version__`, so the
label, the wheel and the wizard's request cannot drift, and the
`Private :: Do Not Upload` classifier is removed in the same change, as its
comment required.

Rejected: changing the wizard to ask for `v<version>` (a runner code change
for a workflow bug); a test that keeps two version literals equal (drift
between the test and the release stays possible).

## F019-8 — The first public release is 0.1.0

2026-10-07, operator decision at confirmation. The story bumps
`autop_runner.__version__` from `0.0.1` to `0.1.0` in the same change that
enables publishing, so the first wheel, image label and tag are `0.1.0`.
A first public version should read as a deliberate alpha, not the
placeholder the repository was bootstrapped with.

Rejected: releasing the current `0.0.1` as the first public version (the
bootstrap placeholder would become a customer-visible version, and every
already-installed dev checkout would look identical to the published one).

## F019-7 — Verification fails on anonymous denial; two human tasks

2026-10-07, inferred. The release's `verify` job requests the manifest
anonymously, the way a customer's Docker does; a denial fails that job with a
message naming the post-release human task (make the package public) and the
operator re-runs the failed job only. Two `human-task` issues bracket the
story: register the PyPI pending publisher before the first release (the story
is blocked by it), and make the package public plus confirm the installer end
to end after it (blocked by the story).

Rejected: a non-failing warning (a later visibility regression would go
unnoticed); one human task spanning both phases (cannot be closed before the
story it blocks).
