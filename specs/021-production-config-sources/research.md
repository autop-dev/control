# Research: Render production configuration from GitHub variables and Secret Manager

All unknowns of the Technical Context were resolved on 2026-10-08 from `autop-dev/atc` `origin/main` 3ef6778, the reference branch `infra/secret-manager-config` (254c672), `deploy/RUNBOOK.md`, `deploy/CI.md`, and GitHub's and Google's documentation of Actions variables and Secret Manager access.

## Where non-secret settings live

- Decision: GitHub Actions **repository variables** named `ATC_*`, serialised by CI with `toJSON(vars)` filtered to the prefix.
- Rationale: variables are reviewable in the repository settings and with `gh variable list`, editable with `gh variable set`, and need no VM access; the filter keeps unrelated variables out of the plane's env and the renderer refuses secret-shaped names so a variable can never smuggle a secret.
- Alternatives considered: a GitHub `environment:` with its own variables (changes the OIDC `sub` claim the Workload Identity provider condition and binding depend on; the operator ruled it out); a committed `deploy/production.env` (a configuration change would need a commit and review for a setting that is operational, not code; still fine for defaults, which `compose.yml` already carries); keeping the VM file (the problem being solved).

## Where secrets live and who reads them

- Decision: Google Secret Manager in `autopilot-88d34`, read on the VM by its own identity `atc-vm` through the metadata server (`/instance/service-accounts/default/token`), `versions/latest:access`, per-secret `roles/secretmanager.secretAccessor`.
- Rationale: the VM already has `--scopes=cloud-platform` (RUNBOOK §5), so IAM alone decides what the token may read; a secret never leaves Google's side until the VM fetches it, so no GitHub principal, Actions log, SSH session or archive carries it; rotation is a new version plus a redeploy.
- Alternatives considered: Actions secrets (readable by anyone who can change a workflow on `main`; copied to the VM on every deploy); CI fetching secrets with the deploy identity and piping them over SSH (the secret transits the Actions runner and the deploy identity gains read on every secret); baking secrets into the image (secrets in an image layer on the VM's Docker store).
- Known boundary, unchanged by this feature: the deploy identity holds no Secret Manager role, but its OS Login path runs `release.sh` as root on the VM, where the metadata token (and today the `.env` file) is readable. The feature removes secrets from GitHub and from the Actions runner; it does not and cannot remove them from the machine that runs the plane.

## Rendering on the VM in `release.sh`

- Decision: a stdlib-only `deploy/render_env.py` run by `release.sh` after extraction and before the Compose build; it writes `shared/.env` and `shared/keys/*.pem` atomically after fetching and validating everything.
- Rationale: the VM has Debian 12's `python3` (3.11) and no venv; `release.sh` already runs as root under a transient systemd unit with the deploy lock, so the render inherits serialisation and survives an SSH disconnect; rendering before the build means a configuration error costs nothing but the job.
- Alternatives considered: a shell renderer (quoting and JSON handling in bash are error-prone exactly where a secret is involved); rendering inside the `atc` container at start (secrets would have to be fetched by the container, giving the application process a Secret Manager client and widening the runtime boundary); a sidecar or `gcloud` on the VM (`gcloud` is not installed on the VM and would add a large dependency for one HTTP call).

## Failing before downtime

- Decision: after `compose build`, `compose run --rm --no-deps -T atc python -c 'from atc.settings import Settings; Settings.from_env()'` with the rendered env, before `stop atc`.
- Rationale: `Settings.from_env()` is the plane's own validation (half-configured App, malformed allowlist login, bad integers, boundary check); running it in the new image with the new env catches a bad variable while the old API still serves, so recovery is editing the variable and rerunning the workflow instead of a manual VM rollback after a migration.
- Alternatives considered: validating in the renderer (duplicates the plane's rules and drifts); relying on the health wait after start (the old API is already stopped and the database migrated by then).

## Dotenv quoting

- Decision: single-quoted values, and refusal of a single quote, newline, CR or NUL in any value.
- Rationale: Compose's dotenv parser leaves single-quoted values literal, so `$` in a generated secret is never interpolated; refusing the four characters keeps the file unambiguous without an escaping scheme.
- Alternatives considered: double quotes with escaping (Compose interpolates `$` inside double quotes); unquoted values (a `#` or space would need special handling).

## Startup summary line

- Decision: `log.info("settings: %r", settings)` in `create_app` right after the settings are resolved, using the existing value-free `Settings.__repr__`.
- Rationale: `__repr__` already reports `signup=open|allowlist`, `database=set|unset`, `session_secret=set|unset`, the App names and `oauth=set|unset`, and `tests/test_settings.py::test_repr_never_contains_secrets` already guards it; `atc.serve` hands uvicorn `atc.logconfig.LOGGING` before the app module is imported, so the `atc` logger's INFO line reaches the JSON log in production (and `atc.logconfig` redacts as a last line of defence). atc#47's check "the startup line reports `signup=allowlist`" referred to a line that did not exist; this makes it true.
- Alternatives considered: logging in the lifespan hook (not reached by `TestClient(create_app(...))` without a context manager, and the information is about construction, not serving); a `/readyz` field (would expose configuration on a public endpoint).

## Sequencing the migration

- Decision: a `human-task` story (US1) plus a `Blocked-by:` line on the epic naming it; the code story (US2) targets the epic branch and is not blocked.
- Rationale: the deploy gate (spec 300 / D94, `atc/flows/deploy_gate.py`) opens the final epic PR early when every open blocker is a `human-task` and holds its merge until they close; so the code can be implemented, reviewed and merged into the integration branch while the operator performs the migration, and `main` never renders before the sources exist.
- Alternatives considered: blocking US2 on US1 (stalls reviewable code on an operator step); merging the reference branch straight to `main` first (a red deploy until the migration, or a manual ordering nobody enforces).

## Reference branch versus rewrite

- Decision: cherry-pick `254c672` from `infra/secret-manager-config` onto the story branch, then add the startup line and two tests.
- Rationale: the commit is already gated (ruff, shellcheck, Compose config, 1782 tests) and none of its nine files changed on `main` since its parent `435918a` (`git diff --stat 435918a origin/main -- <files>` is empty), so the pick is conflict-free; reimplementing would spend the story's budget on identical code.
- Alternatives considered: pointing the issue at the branch and asking the agent to "merge it" (the integration branch and the review flow expect a PR from a story branch).

## Facts checked

- `gh variable list -R autop-dev/atc` lists nothing today (no `ATC_*` variable exists yet).
- Actions variable limits: 48 KB per value, values cannot be empty, 1,000 variables per repository; organisation variables are included in `vars` with repository precedence.
- Secret Manager: `gcloud secrets create <id> --data-file=-` reads the value from stdin; `--replication-policy=automatic` is the default; `versions add` rotates; access is `GET https://secretmanager.googleapis.com/v1/projects/<project>/secrets/<id>/versions/latest:access`, payload base64 in `payload.data`.
- The `atc` image runs as `USER atc` with uid/gid 10001; `compose.yml` mounts `${ATC_KEYS_DIR}` at `/srv/atc/keys:ro` and reads `--env-file ${ATC_ENV_FILE}`.
