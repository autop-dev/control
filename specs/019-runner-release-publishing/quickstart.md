# Quickstart: validating the runner release

Read-only checks and observable runs that prove the feature end to end. Commands run from a checkout of `autop-dev/runner` unless stated.

## Before implementation (state on 2026-10-07)

```sh
curl -s -o /dev/null -w '%{http_code}\n' https://pypi.org/pypi/autop-runner/json   # 404
curl -s 'https://ghcr.io/token?scope=repository:autop-dev/runner:pull'            # {"errors":[{"code":"DENIED",...}]}
gh api repos/autop-dev/runner/tags --jq '.[].name'                                # (empty)
```

## Unit-level checks (after the change)

```sh
python3.13 -m venv .venv && .venv/bin/pip install -q -e ".[dev]"
.venv/bin/pytest -v tests/test_release_config.py   # version single-source, classifier gone, label/trigger/permissions facts
.venv/bin/pytest -v                                 # whole suite still green
.venv/bin/ruff format --check . && .venv/bin/ruff check .
.venv/bin/python -m build && ls dist/               # autop_runner-<__version__>-py3-none-any.whl
```

## Pull-request dry run (S5)

Open the PR. Its `Release` workflow run must show `prepare`, `image (linux/amd64)` and `image (linux/arm64)` and `wheel` green, with no registry login, no push, no `manifest`, `tag` or `verify` job executed.

## First release (S1, S7) — requires the pre-release human task to be done

1. Merge to `main`. Wait for `CI` to finish green.
2. `gh run list --workflow release.yml --limit 1` shows a `workflow_run`-triggered run. Expected job order: `prepare` → `image` (both) → `manifest` → `wheel` → `tag` → `verify`.
3. Check the outputs:

```sh
V=$(python3 -c "import autop_runner; print(autop_runner.__version__)")   # 0.1.0 for the first release
docker buildx imagetools inspect "ghcr.io/autop-dev/runner:$V"      # lists linux/amd64 and linux/arm64 (authenticated)
pip download "autop-runner==$V" --no-deps -d /tmp/w && ls /tmp/w    # autop_runner-$V-py3-none-any.whl
gh release view "v$V"                                                 # notes + the wheel asset
gh api repos/autop-dev/runner/git/ref/tags/v$V --jq .object.sha       # the merged commit
```

4. `verify` fails on the anonymous manifest request until the post-release human task makes the package public; then re-run the failed job only and it must pass.

## Idempotency (S2, S4)

Push a commit that does not bump the version: the next `Release` run ends green at `prepare` with "already released" in its summary, and nothing new appears on the index, the registry or the tags list. To exercise the partial-failure path by hand: re-run a completed release run; the image labels are re-pushed, the index upload is skipped as existing, and `gh release create` reuses the existing tag.

## Customer path (SC-001) — after both human tasks

On a clean macOS or Linux machine with `uv` or `pipx` and Docker:

```sh
AUTOP_INSTALL_DRY_RUN=1 sh -c "$(curl -fsSL https://autop.dev/install.sh)"   # installs autop-runner, prints "would exec: … runner setup --url https://api.autop.dev"
autop --version                                                              # autop <released version>
docker pull "ghcr.io/autop-dev/runner:$(autop --version | cut -d' ' -f2)"    # succeeds anonymously
```
