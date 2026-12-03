# Research: Publish the runner automatically so the installer works

Read-only findings of 2026-10-07 that the plan relies on. Every claim below was observed in the named file, run or response; nothing is assumed from memory.

## R1 — Why the installer fails today

- `landing/public/install.sh` installs `${AUTOP_INSTALL_PACKAGE:-autop-runner}` with `uv tool install --quiet --force`, `pipx install --force` or a venv `pip install --upgrade`, then `exec autop runner setup --url https://api.autop.dev`. `https://pypi.org/pypi/autop-runner/json` answers **404**: the project does not exist.
- `runner/autop_runner/setup/wizard.py:60` `DEFAULT_IMAGE = "ghcr.io/autop-dev/runner"`; `:545–547` resolves `f"{DEFAULT_IMAGE}:{__version__}"` through `container.resolve_digest` (`docker pull` then `docker image inspect --format '{{index .RepoDigests 0}}'`, `setup/container.py:71–84`). `https://ghcr.io/token?scope=repository:autop-dev/runner:pull` answers `DENIED`: the package is absent or private.
- Conclusion: the installer script and the wizard need no change; the artifacts are missing. Decision: runner-only scope.

## R2 — The current release workflow has never released

- `runner/.github/workflows/release.yml`: `on: push: tags: ["v*"]` plus `pull_request` on three paths; jobs `wheel` (environment `release`, `id-token: write`, `python -m build`, template check, `pypa/gh-action-pypi-publish@release/v1` gated on a tag ref) and `image` (`permissions: packages: write`, QEMU + buildx, `platforms: linux/amd64,linux/arm64`, tags `ghcr.io/autop-dev/runner:${{ github.ref_name }}` and `:latest`, push gated on a tag ref). `gh api repos/autop-dev/runner/tags` → `[]`; `gh release list` → empty.
- Three runs exist, all `pull_request` dry runs (2026-10-05, run ids 37365518928, 37366457411, 37368870739):
  - Run 37366457411 `image` job: 8 steps, **failed in 31 s** at `actions/checkout@v5` with `remote: Repository not found` (three retries). Its "Set up job" shows `GITHUB_TOKEN Permissions: Metadata: read, Packages: write` — the job-level `permissions: packages: write` removed `contents: read`, and a private repository cannot be fetched without it. The `wheel` job of run 37368870739 shows `Contents: read, Metadata: read` and checked out fine.
  - Runs 37365518928 and 37368870739 `image` (and 37365518928 `wheel`, 37366457411 `wheel`): `conclusion: cancelled` after ~15 min with **zero steps** and the annotation "The job was not acquired by Runner of type hosted even after multiple attempts" — a hosted-runner acquisition outage, not a build timeout. The multi-architecture build has therefore never executed anywhere.
- Tag mismatch: `github.ref_name` would be `v0.0.1`; the wizard pulls `:0.0.1`.
- Decision: rewrite `release.yml`; every job declares `contents: read` explicitly; the image is labelled with the declared version, not the ref name.

## R3 — Native arm64 runners instead of emulation

- `gh api orgs/autop-dev` → plan `team`. GitHub's hosted-runner reference lists `ubuntu-24.04-arm` / `ubuntu-22.04-arm` (Linux, 2 vCPU, 8 GB, arm64) for private repositories, billed from the account's included minutes at the per-minute rate.
- CI's single-architecture `docker build` of `deploy/Dockerfile` (apt + three `npm install -g` + `pip install`) takes **~78 s** on `ubuntu-latest` (run 37637773634, `deploy` job, 14:34:10 → 14:35:28). An emulated arm64 build of the same npm installs under QEMU has no measurement and no upper bound known here.
- Decision: a two-entry matrix — `linux/amd64` on `ubuntu-latest`, `linux/arm64` on `ubuntu-24.04-arm` — each pushing by digest, then one `docker buildx imagetools create` that writes the manifest list under the version and `latest` tags (Docker's documented "distribute build across multiple runners" pattern). QEMU is removed. Rejected: QEMU with a longer timeout (unmeasured, and the npm installs are CPU-bound under emulation); a build cache alone (does not help the first build or a CLI bump).

## R4 — How the release is triggered and gated on CI

- `runner/.github/workflows/ci.yml` (`name: CI`) runs `python` (ubuntu + macOS matrix: pytest, ruff, plist lint), `shell` and `deploy` (systemd verify, compose config, `docker build` + CLI checks) on `pull_request` and `push: branches: [main]`, with `concurrency: group: ci-${{ github.ref }}, cancel-in-progress: true`.
- PyPI's trusted-publishing troubleshooting page: "Reusable workflows cannot currently be used as the workflow in a Trusted Publisher." So the publish step cannot live in a `workflow_call` job started from `ci.yml`; the registered filename must be the top-level workflow that runs the publish step.
- Decision: `release.yml` stays top-level and is triggered by `on: workflow_run: workflows: [CI], types: [completed], branches: [main]`, with a job-level guard `github.event.workflow_run.conclusion == 'success' && github.event.workflow_run.event == 'push' && github.event.workflow_run.head_branch == 'main'`, and every checkout at `ref: ${{ github.event.workflow_run.head_sha }}`. `workflow_dispatch` is kept for operator re-runs (then `github.sha`). The old `push: tags` trigger is removed: the tag is an output of the release, not its input, and a tag created with `GITHUB_TOKEN` starts no other workflow anyway. Rejected: a `workflow_call` job inside `ci.yml` (PyPI limitation above); releasing from a `push` to `main` directly (would race CI).
- A cancelled `main` CI run (superseded by a later push) yields `conclusion: cancelled` and no release; the later commit releases whatever version it declares.

## R5 — Release trigger condition and idempotency

- Decision: the release proceeds when `git ls-remote --tags origin "refs/tags/v$VERSION"` is empty for the declared version; otherwise the run ends successfully with "already released" in the step summary. This equals "the version changed on `main`" in the steady state and is what makes a re-run after a partial failure safe. Rejected: diffing `pyproject.toml` between commits (misses squash merges that bump and revert, and cannot be re-run).
- Ordering: image (digests, then manifest list) → wheel (`pypa/gh-action-pypi-publish` with `skip-existing: true`) → tag + GitHub release (`gh release create vX.Y.Z --target <sha> --title "autop-runner X.Y.Z" --generate-notes dist/*.whl`, which creates the tag on the target when it is missing and never moves an existing one) → verify. Rationale: image labels can be re-pushed, an index upload cannot be withdrawn, and a tag must mark a complete release. Rejected: tag first (a failed run would leave a tag that blocks every re-run).
- `release` environment: `gh api repos/autop-dev/runner/environments` → `release` exists with `protection_rules: []` and no branch policy; automatic runs are not held.
- Repository Actions settings: `default_workflow_permissions: read`; a job's `permissions:` key may still request `contents: write`, `packages: write` and `id-token: write` (the atc and landing deploy jobs already request `id-token: write` this way).

## R6 — Version source and package metadata

- `runner/pyproject.toml` declares `version = "0.0.1"` and classifiers including `"Private :: Do Not Upload"` with the comment "Removed in the same commit as the first deliberate publish"; `runner/autop_runner/__init__.py` declares `__version__ = "0.0.1"` with no imports. `__version__` is read by `cli.py` (`--version`), `client.py` (`BUILD_TAG`) and `wizard.py` (the image label). No test ties the two declarations together (`tests/test_lint_config.py` only pins ruff; `tests/test_cli.py` asserts `--version` prints `__version__`).
- Decision: `pyproject.toml` declares `dynamic = ["version"]` and `[tool.setuptools.dynamic] version = { attr = "autop_runner.__version__" }`; the classifier is removed. The workflow reads the version with `python -c "import autop_runner; print(autop_runner.__version__)"` (the package root imports nothing). A test asserts `importlib.metadata.version("autop-runner") == __version__` (true for CI's editable install) and that the classifier is gone. Rejected: a test that keeps two literals equal (drift is still possible between the test and the release).

## R7 — Verification after publishing

- Index: `pip download autop-runner==$VERSION --no-deps --no-cache-dir -d "$RUNNER_TEMP/wheel"` with a few retries for index propagation.
- Registry, authenticated: `docker buildx imagetools inspect ghcr.io/autop-dev/runner:$VERSION` must list `linux/amd64` and `linux/arm64`.
- Registry, anonymous (the customer path): `curl -fsS "https://ghcr.io/token?scope=repository:autop-dev/runner:pull"` then `GET https://ghcr.io/v2/autop-dev/runner/manifests/$VERSION` with `Accept: application/vnd.oci.image.index.v1+json`. A private package answers `DENIED` on the token request (observed today). The first push with `GITHUB_TOKEN` creates the package private and linked to the repository; only a person can set it to Public (organisation packages page → `runner` → Package settings → Change visibility).
- Decision: the anonymous check fails the `verify` job with a message naming the post-release human task; the published artifacts and tag stand, and the operator re-runs the failed job after the visibility change. Rejected: a non-failing warning (a later visibility regression would go unnoticed).

## R8 — Tests the runner repository can run without new dependencies

- The dev extra is `pytest` and `ruff` only; no YAML parser. `tests/test_lint_config.py` already asserts workflow facts with regular expressions over the file text; the new workflow assertions follow that precedent: the image label literal `ghcr.io/autop-dev/runner:${{ needs.prepare.outputs.version }}` is present and `github.ref_name` is absent; the trigger is `workflow_run` on `CI` and no `tags:` trigger remains; every `permissions:` block in `release.yml` contains `contents:`.
