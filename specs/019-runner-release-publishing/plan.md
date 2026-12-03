# Implementation Plan: Publish the runner automatically so the installer works

**Branch**: `019-runner-release-publishing` | **Date**: 2026-10-07 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `specs/019-runner-release-publishing/spec.md` and the findings in `research.md`.

## Summary

Rewrite the runner's release workflow so that a successful CI run for a push to `main` whose declared version has no `v<version>` tag publishes the image (both architectures built natively, merged into one manifest list under `<version>` and `latest`), then the wheel (trusted publishing, duplicates skipped), then the tag and a GitHub release, and finally verifies the published artifacts from the customer's side. Make the package version a single source in the code, drop the "do not upload" classifier, and add text-level tests that pin the facts the installer depends on. Runner repository only; no protocol, plane, console, landing or installer change.

## Technical Context

**Language/Version**: GitHub Actions YAML; Python 3.13 for the version probe and tests.
**Primary Dependencies**: `actions/checkout@v5`, `actions/setup-python@v6`, `docker/setup-buildx-action@v3`, `docker/login-action@v3`, `docker/build-push-action@v6`, `actions/upload-artifact@v4` / `actions/download-artifact@v4`, `pypa/gh-action-pypi-publish@release/v1`, `gh` (preinstalled on hosted runners). No new Python dependency.
**Storage**: None (GHCR package, PyPI project, git tag and GitHub release are the outputs).
**Testing**: pytest in `runner/tests` (text-level workflow and metadata assertions); the workflow's own dry run on pull requests; the first release run and its `verify` job.
**Target Platform**: GitHub-hosted runners `ubuntu-latest` (amd64) and `ubuntu-24.04-arm` (arm64); the Team plan bills arm64 minutes from the included allotment.
**Project Type**: CI/CD for a Python package and a container image.
**Constraints**: One runner PR; upper bound 274 changed production lines; at most 12 tasks; the registered trusted publisher must name `release.yml` and environment `release`; no stored registry or index token.
**Scale/Scope**: One workflow file, one metadata file, one test module, two documentation touches.

## Constitution Check

PASS before and after design. Credential boundaries (II): the workflow uses OIDC for the index and `GITHUB_TOKEN` for the registry and the tag; no secret is stored or printed; nothing in the image changes (`deploy/Dockerfile` untouched). Versioned contracts (V): no protocol or wire change; the image label convention the wizard already uses is preserved, and the dated decisions (public distribution, release-on-main extending D84/D90, trigger and ordering) are in this feature's `DECISIONS.md` and control's root `DECISIONS.md` C40. Self-development and release boundaries (VI): the release runs only after the full CI gates, never from a PR, and the constitution's VI text is amended alongside to name the runner's release as part of the D84/D90 exception. No tenancy, fencing or intake surface is touched (I, III, IV).

## Verified Source and Integration Points

- `runner/.github/workflows/release.yml` (60 code lines today): rewritten in place; see Design.
- `runner/.github/workflows/ci.yml`: unchanged; its `name: CI` is what `workflow_run` references; its `deploy` job keeps building and checking the amd64 image on every PR and push.
- `runner/pyproject.toml` 7, 11–16: `version = "0.0.1"` becomes dynamic; the `Private :: Do Not Upload` classifier and its comment go; the `[tool.setuptools.dynamic]` table is added.
- `runner/autop_runner/__init__.py` 20: `__version__ = "0.0.1"` becomes `"0.1.0"` and stays the single source (F019-8).
- `runner/autop_runner/setup/wizard.py` 60, 545–547: the label the workflow must match; unchanged.
- `runner/tests/test_lint_config.py`: the precedent for text-level workflow assertions; the new module `runner/tests/test_release_config.py` sits beside it.
- `runner/README.md` 25 and `runner/deploy/INSTALL.md` 210–231: install text already names the public index and the published image; add one sentence each on how a release happens (documentation, excluded from the budget).
- `landing/public/install.sh`, `landing/public/install.sh.sha256`: unchanged (R1).

## Design

1. **Triggers and guards** (`release.yml`). `on: workflow_run: {workflows: [CI], types: [completed], branches: [main]}`, `workflow_dispatch`, and `pull_request` on paths `.github/workflows/release.yml`, `pyproject.toml`, `deploy/Dockerfile`. Top-level `permissions: contents: read`; `concurrency: {group: release, cancel-in-progress: false}`. A `prepare` job runs when the event is a PR, a dispatch, or a `workflow_run` with `conclusion == 'success' && event == 'push' && head_branch == 'main'`; it checks out `github.event.workflow_run.head_sha || github.sha`, reads the version with `python -c "import autop_runner; print(autop_runner.__version__)"`, checks `git ls-remote --tags origin "refs/tags/v$VERSION"`, and exports outputs `version`, `sha`, and `release` (`true` only for a non-PR event with no existing tag). When the tag exists it writes "vX.Y.Z already released; nothing to do" to the step summary and every later job is skipped by `if: needs.prepare.outputs.release == 'true'` (PR dry runs use `github.event_name == 'pull_request'` on the build jobs).
2. **Image** (`image` job, matrix `[{platform: linux/amd64, runner: ubuntu-latest}, {platform: linux/arm64, runner: ubuntu-24.04-arm}]`, `permissions: {contents: read, packages: write}`, `timeout-minutes: 30`): checkout at `sha`; buildx; `docker/login-action@v3` to `ghcr.io` with `github.actor` / `GITHUB_TOKEN` only when releasing; `docker/build-push-action@v6` with `context: .`, `file: deploy/Dockerfile`, `platforms: ${{ matrix.platform }}`, `tags: ghcr.io/autop-dev/runner`, `outputs: type=image,push-by-digest=true,name-canonical=true,push=${{ needs.prepare.outputs.release }}`; on release, write the digest to `$RUNNER_TEMP/digests/<digest>` and upload it as artifact `digest-<arch>` (retention 1 day). No QEMU.
3. **Manifest** (`manifest` job, `needs: [prepare, image]`, release only, `permissions: packages: write`): download `digest-*` artifacts merged; `docker buildx imagetools create -t ghcr.io/autop-dev/runner:$VERSION -t ghcr.io/autop-dev/runner:latest $(printf 'ghcr.io/autop-dev/runner@sha256:%s ' *)`; `docker buildx imagetools inspect ghcr.io/autop-dev/runner:$VERSION` and fail unless both `linux/amd64` and `linux/arm64` are listed.
4. **Wheel** (`wheel` job, `needs: [prepare, manifest]` with `if: always() && needs.prepare.outputs.release == 'true' && needs.manifest.result == 'success' || github.event_name == 'pull_request'` — or two small jobs if that condition reads worse; the implementer chooses, keeping the order image → wheel), `environment: release`, `permissions: {contents: read, id-token: write}`): checkout at `sha`; `python -m build`; keep today's template-presence check; assert the wheel filename carries `$VERSION`; upload `dist/` as artifact `wheel`; on release `pypa/gh-action-pypi-publish@release/v1` with `skip-existing: true`.
5. **Tag and release** (`tag` job, `needs: [prepare, wheel]`, release only, `permissions: contents: write`): download `wheel`; `gh release create "v$VERSION" --target "$SHA" --title "autop-runner $VERSION" --generate-notes dist/*.whl` (creates the tag on the target when missing; an existing tag is reused, never moved); write the release URL to the step summary.
6. **Verify** (`verify` job, `needs: [prepare, tag]`, release only, `permissions: {contents: read, packages: read}`): `pip download autop-runner==$VERSION --no-deps --no-cache-dir -d "$RUNNER_TEMP/wheel"` with up to five retries 30 s apart; login and `docker buildx imagetools inspect` listing both platforms; anonymous `curl -fsS "https://ghcr.io/token?scope=repository:autop-dev/runner:pull"` → bearer → `GET https://ghcr.io/v2/autop-dev/runner/manifests/$VERSION` with the OCI index accept header; on denial exit non-zero with "ghcr.io/autop-dev/runner is not public yet — complete the post-release human task (make the package public), then re-run this job".
7. **Metadata and version** (`pyproject.toml`, `autop_runner/__init__.py`): `dynamic = ["version"]`, remove the `version =` line, remove the classifier and its comment, add `[tool.setuptools.dynamic]` with `version = { attr = "autop_runner.__version__" }`; set `__version__ = "0.1.0"`. The editable dev install and the image's `pip install /src` both read the attribute, so the first release is `0.1.0` everywhere (wheel, image label, tag).
8. **Tests** (`tests/test_release_config.py`, excluded from the budget): installed distribution version equals `autop_runner.__version__`; no `Private ::` classifier in `pyproject.toml`; `release.yml` contains `ghcr.io/autop-dev/runner:${{ needs.prepare.outputs.version }}` and not `github.ref_name`; `release.yml` triggers on `workflow_run` of `CI` and has no `tags:` trigger; every `permissions:` block in `release.yml` lists `contents:`; `DEFAULT_IMAGE` equals the label's repository part.
9. **Docs**: one sentence in `README.md` and `deploy/INSTALL.md` that a version bump merged to `main` publishes the wheel and the image automatically and tags `v<version>`.

## Contract Changes and Compatibility

- **Image label contract** (consumer: `autop_runner/setup/wizard.py`): `ghcr.io/autop-dev/runner:<declared version>` and `latest`; unchanged convention, now actually published.
- **Index contract** (consumers: `landing/public/install.sh`, customers' `uv`/`pipx`/`pip`): project `autop-runner`, wheel `autop_runner-<version>-py3-none-any.whl`; `Private :: Do Not Upload` removed.
- **Git contract**: tag `v<version>` on the tested `main` commit plus a GitHub release; created only by the release run.
- **CI contract**: `release.yml` depends on `ci.yml`'s workflow name `CI`; renaming CI must update the `workflows:` list.
- **Trusted publisher contract** (human task, pre-release): PyPI project `autop-runner`, owner `autop-dev`, repository `runner`, workflow `release.yml`, environment `release`.
- **Package visibility contract** (human task, post-release): GHCR package `autop-dev/runner` Public, linked to the repository.
- Backwards compatible: no protocol, schema, API, label or board change; an installed `0.0.1` runner keeps working; the first release publishes `0.1.0` (`0.0.1` is never published, F019-8).

## Size Budget

Added + deleted production code; comments, blank lines, docstrings, documentation and tests excluded. Workflow YAML and `pyproject.toml` count as production configuration.

| Repo/file | Low–high | Evidence / assumptions |
|---|---:|---|
| runner/.github/workflows/release.yml | 160–260 | 60 existing code lines are replaced (counted as deleted). New: triggers, permissions, concurrency (~14); `prepare` (~24); `image` matrix (~34); `manifest` (~18); `wheel` (~26); `tag` (~16); `verify` (~28) ≈ 160–200 added. Upper bound allows reformatting and the two-job split in step 4. |
| runner/pyproject.toml | 4–8 | Remove `version` and the classifier (2 deleted), add `dynamic` and the two-line dynamic table (3 added), plus a possible reflow. |
| runner/.github/workflows/ci.yml | 0–4 | Expected unchanged; headroom for a `concurrency` adjustment if the implementer finds a cancelled-main interaction worth closing. |
| runner/autop_runner/__init__.py | 2–2 | The `__version__` line is replaced (`0.0.1` → `0.1.0`): one deleted, one added. |
| **Combined US1** | **166–274** | Upper bound 274 ≤ 300; 11 tasks ≤ 12. |

Excluded required tests: `runner/tests/test_release_config.py` (six assertions, S6 and S8), the existing suite (S9), and the workflow's own PR dry run and first release run (S1–S5, S7), which are observed rather than unit-tested.

## Verification and Runtime

Gates (runner `AGENTS.md`): `.venv/bin/pytest -v`, `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `bash -n` + `shellcheck -S warning` on every `*.sh`, `plutil -lint deploy/dev.autop.runner.plist` (macOS), `docker build -f deploy/Dockerfile -t autop/runner:local .` only if `deploy/` changes (it does not). Observed runtime: CI's `python (ubuntu-latest)` job 3 min, `deploy` job 1.5 min (run 37637773634); the local suite runtime is unknown. Release-run runtime, estimated from the 78 s amd64 build: image jobs 2–5 min each in parallel, manifest, wheel, tag and verify about 1 min each; the PR dry run adds the two native builds to the PR's checks. No gate is skipped and no timeout is raised; the job deadline has ample headroom for a one-file workflow rewrite.

## Project Structure

Documentation: `spec.md`, `plan.md`, `research.md`, `quickstart.md`, `tasks.md`, `analysis.md`, `DECISIONS.md`, `checklists/requirements.md`, `checklists/autop-readiness.md`. No `data-model.md` or `contracts/`: the feature stores nothing and exposes no interface beyond the artifacts named above.
Production: `runner/.github/workflows/release.yml`, `runner/pyproject.toml`, `runner/autop_runner/__init__.py` (and, only if needed, `runner/.github/workflows/ci.yml`).
Tests: `runner/tests/test_release_config.py`.
Docs: `runner/README.md`, `runner/deploy/INSTALL.md`.
