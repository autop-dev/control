# Feature Specification: Render production configuration from GitHub variables and Secret Manager

**Feature Branch**: `021-production-config-sources` (feature identifier; authored on control's main)
**Created**: 2026-10-08
**Status**: Ready
**Input**: User description: "Move production atc configuration out of the hand-edited VM env file: non-secret ATC_* settings as GitHub repository Actions variables uploaded by CI with each release, secrets and App keys in Google Secret Manager read on the VM by its own identity"

## Context

Production `atc` (the `atc-api` VM in Google Cloud project `autopilot-88d34`) reads every runtime setting from `/srv/atc/shared/.env` and the three GitHub App private keys from `/srv/atc/shared/keys/*.pem`. Both were written once by hand over SSH (`atc/deploy/RUNBOOK.md` §7–§8) and are edited the same way. CI's deploy job (`.github/workflows/ci.yml`, OIDC + IAP, `deploy/release.sh`) uploads code only: a `git archive` of the tested commit and the release script. So changing a non-secret setting such as `ATC_SIGNUP_ALLOWLIST` (atc#47, the waitlist switch of spec 013) needs a restricted VM session and a `setv` edit, the value is not reviewable anywhere but on the VM, and nothing but the operator's memory says what production is configured with.

The operator decided on 2026-10-08 (control decision C46):

- **Non-secret settings** become the `autop-dev/atc` repository's GitHub Actions **variables** (repository level; no `environment:`), named `ATC_*`. CI serialises exactly those variables to one JSON file and uploads it next to the archive on every release.
- **Secrets and App keys** become **Google Secret Manager** secrets in `autopilot-88d34`, read **on the VM, at release time, by the VM's own identity `atc-vm`** through the metadata server; each secret grants `roles/secretmanager.secretAccessor` to `atc-vm` alone. Secrets never transit GitHub, the Actions runner, the archive, a command line or a log line. Nine secrets: `atc-db-password`, `atc-session-secret`, `atc-webhook-secret`, `atc-client-secret`, `atc-coder-webhook-secret`, `atc-reviewer-webhook-secret`, `atc-private-key`, `atc-coder-private-key`, `atc-reviewer-private-key`.
- The release renders `shared/.env` and `shared/keys/*.pem` from both sources on every deploy, fetching and validating everything before writing anything, and loads the plane's settings in the new image **before** the old API stops, so a bad value fails the deploy without an outage.
- Because every release renders, a one-time **migration** of today's values into the two sources must be complete before the first such release reaches `main`. It is operator-only (secrets, IAM) and is a `human-task`.

A reference implementation exists on `autop-dev/atc` branch `infra/secret-manager-config` (commit `254c672894ca66b20bbd7f88c043198c59f02249`, gated locally: ruff, shellcheck, Compose config, 1782 tests passed; `deploy/rehearse.sh` not run). This feature lands it through the epic's integration branch rather than directly on `main`, so the migration can be sequenced in front of the release. The configuration contract (which name lives where, what the renderer refuses, the output format, the release arguments) is `contracts/config.md`.

Discovered while authoring: atc#47's check "the startup line reports `signup=allowlist`" cannot be performed today. `signup=` appears only in `Settings.__repr__` (`atc/settings.py`) and nothing logs it at startup (verified in production logs through `atc-diag`). This feature adds that line so an operator can verify the allowlist state from the plane's log after a redeploy.

## Clarifications

### Session 2026-10-08

- Q: Where do non-secret settings live? → A: GitHub Actions repository variables named `ATC_*` on `autop-dev/atc`, not an `environment:` (an environment would change the OIDC subject the deploy provider and binding depend on) and not Actions secrets (visible to anyone who can change a workflow on `main`, and shipped to the VM on every deploy).
- Q: Where do secrets and App keys live, and who reads them? → A: Secret Manager in `autopilot-88d34`; the VM's own identity `atc-vm` reads `latest` at release time through the metadata server (the VM already has `--scopes=cloud-platform`); per-secret `roles/secretmanager.secretAccessor`. The deploy identity never reads them, so no secret transits the Actions runner or an SSH session.
- Q: What if a secret name is set as a GitHub variable? → A: The render refuses it (and any release-managed name, non-`ATC_*` name, missing required name or value with a quote, newline or NUL) before reading a single secret; the deploy fails with the previous release still serving.
- Q: When does a bad value fail? → A: Before the old API stops: the renderer fetches and validates everything before writing, and the release loads `Settings.from_env()` in the new image after the build and before the stop. A failure leaves `current`, the running container and `shared/` as they were.
- Q: How is the migration sequenced? → A: A `human-task` story (secrets created by piping values from the VM, never displayed; IAM bindings; variables loaded with `gh variable set -f`; `.env.pre-c46` rollback copy). The code story lands on the epic's integration branch independently; the epic's release PR to `main` is held by the deploy gate while the human task is open (spec 300 / D94: open `human-task` blockers hold the final PR's merge), so production never renders before the sources exist.
- Q: How does the operator verify the allowlist after a redeploy? → A: The plane logs one value-free settings summary line at startup (the existing `Settings` repr: `signup=open|allowlist`, `database=set`, App names, never a login or a secret); the RUNBOOK's "Signup allowlist" check names it.
- Inferred, stated for veto: type infra; priority P2; an epic in `autop-dev/atc` with `Integration branch: epic/021-production-config-sources` (branch in atc only), two sub-issues (US1 `human-task`, US2 atc code); backwards compatible (the rendered `.env` carries today's names; local runs and `deploy/rehearse.sh` keep using `deploy/.env`); the C46 decision record lives in control, not in a ticket.

No open clarification markers remain.

## User Scenarios & Testing

<a id="user-story-1"></a>

### User Story 1 - Move production values into Secret Manager and repository variables (Priority: P1, human task)

As the operator, I move the nine secrets from the VM's hand-written `.env` and key files into Secret Manager (values piped from the VM, never shown), grant the VM identity read access to each, load every non-secret `ATC_*` line into the repository's Actions variables, and keep a rollback copy, so that the first rendering release finds every value it needs.

**Why this priority**: Without it the first C46 release fails at rendering (safely, before the API stops), so nothing from this feature can reach production until it is done. It is the only step a person must perform.

**Independent Test**: `gcloud secrets list` shows the nine ids; each secret's IAM policy names only `atc-vm` as accessor; `gh variable list -R autop-dev/atc` shows every non-secret name of the production `.env` and no secret name; the set of variable names, secret-backed names and release-managed names equals the names in `.env.pre-c46`.

**Acceptance Scenarios**:

1. **Given** the production VM with its hand-written `/srv/atc/shared/.env` and `shared/keys/{atc,coder,reviewer}.pem`, **When** the operator follows RUNBOOK "Configuration and secrets (C46)" (copy `.env.pre-c46`, enable the Secret Manager API, create the six scalar secrets from the `.env` values and the three key secrets from the PEM files, piping each from the VM), **Then** the nine secrets exist in `autopilot-88d34` with one version each, no value was printed to a terminal or log, and `.env.pre-c46` exists on the VM. [FR-009, FR-012]
2. **Given** the nine secrets, **When** the operator binds `roles/secretmanager.secretAccessor` on each to `serviceAccount:atc-vm@autopilot-88d34.iam.gserviceaccount.com`, **Then** every secret's IAM policy names `atc-vm` as its only accessor and the CI deploy identity holds no role on any of them. [FR-009]
3. **Given** the non-secret lines of the production `.env` (public URLs, App ids and slugs, client id, backup bucket and age recipient, tunables, `ATC_SIGNUP_ALLOWLIST`), **When** the operator reviews them and loads them with `gh variable set -R autop-dev/atc -f`, **Then** `gh variable list -R autop-dev/atc` shows each of them, none of the six secret names, none of the release-managed names (`ATC_ENV_FILE`, `ATC_KEYS_DIR`, the three key paths, `ATC_DATABASE_URL`, `ATC_TAG`, `ATC_BUILD`), and `ATC_SIGNUP_ALLOWLIST` holds the current production value. [FR-010, FR-012]
4. **Given** secrets, bindings and variables in place, **When** the operator compares the names in `.env.pre-c46` with the union of variable names, secret-backed names and release-managed names, **Then** the sets are equal (or every difference is an intended removal) and the operator records the checks on the issue and closes it; only then does the epic's release PR clear its deploy gate. [FR-010, FR-011]

---

<a id="user-story-2"></a>

### User Story 2 - Render the VM's env and keys from the two sources on every release (Priority: P1)

As the operator, I want every production release to write `shared/.env` and `shared/keys/*.pem` from the repository's `ATC_*` variables and Secret Manager, to refuse a wrong configuration before the running API stops, and to log a value-free settings summary at startup, so that a setting changes with `gh variable set` and a redeploy, a secret rotates with a new Secret Manager version and a redeploy, and neither needs an SSH session.

**Why this priority**: It is the whole code change of the feature and ships inert until the epic releases: story PRs target the integration branch, and the release PR waits for User Story 1.

**Independent Test**: `pytest -v tests/test_render_env.py tests/test_release_script.py tests/test_health.py` with a fake secret fetcher and the fake `docker`/`python3` binaries of the release fixture; `deploy/rehearse.sh` for the Compose stack; the full atc gates.

**Acceptance Scenarios**:

1. **Given** a configuration JSON holding every required `ATC_*` variable plus `ATC_SIGNUP_ALLOWLIST`, and a fetcher answering the nine secret ids (scalars with a trailing newline, PEM keys), **When** the renderer runs against a shared directory, **Then** `.env` holds one single-quoted line per variable, per release-managed path and per secret (trailing newline stripped, `$` kept literal), is mode 0600 and keeps its owner; `keys/atc.pem`, `keys/coder.pem`, `keys/reviewer.pem` hold the PEMs at mode 0400 owned by the container user; `keys/` is 0500; and a second render without `ATC_SIGNUP_ALLOWLIST` removes that line. [FR-002, FR-005]
2. **Given** a configuration that names a secret (`ATC_SESSION_SECRET`), a release-managed name (`ATC_KEYS_DIR`), a non-`ATC_*` name (`GH_TOKEN`, `atc_lower`), lacks a required name (`ATC_PUBLIC_URL`), carries a quote or newline in a value, a non-string value, or is not a JSON object, **When** the renderer runs, **Then** it refuses with a message naming the offending variable(s), reads no secret, and writes nothing. [FR-003]
3. **Given** a previous render on disk and a fetcher that fails for one key, returns a non-PEM body for a key, an empty scalar, or a scalar containing a quote, **When** the renderer runs again with a changed configuration, **Then** `.env` and the keys are byte-identical to before and the error names the secret id, never a value; **Given** a configuration JSON that names a secret, **When** the command-line entry point runs, **Then** it exits 1 and its stderr names the variable and not its value. [FR-004, FR-012]
4. **Given** the release script with its four arguments (commit, release id, archive, configuration JSON), **When** it runs, **Then** it extracts the archive, renders `shared/` with the uploaded JSON, validates Compose, builds the images, loads `Settings.from_env()` in the new `atc` image, and only then stops the old API, backs up, migrates and starts; **Given** the render or the settings load fails, **Then** the old API is never stopped, no migration runs, and `current` still points at the previous release. [FR-006]
5. **Given** the CI deploy job on `main`, **When** it packages a release, **Then** a step serialises the repository's Actions variables filtered to names starting with `ATC_` into `atc-config.json`, uploads it through IAP next to the archive and `release.sh`, and passes it as the script's fourth argument; no step reads a Secret Manager secret or an Actions secret. [FR-001]
6. **Given** the plane starts with `ATC_SIGNUP_ALLOWLIST` set and a session secret, **When** the application is built, **Then** exactly one INFO line of the `atc` logger reports the settings summary with `signup=allowlist`, `session_secret=set` and the configured App names, and contains neither a listed login nor a secret value; **Given** the allowlist is unset, **Then** the line says `signup=open`. [FR-007, FR-012]
7. **Given** the repository documentation, **When** read, **Then** `deploy/CI.md` has a "Configuration and secrets (C46)" section naming the variable/secret split, the nine secret ids, the refusal rules and how a change is applied; `deploy/RUNBOOK.md` has the one-time migration, rotation and rollback steps and its "Signup allowlist and waitlist" section uses `gh variable set` plus a redeploy and the startup line as the check; `AGENTS.md` and `deploy/.env.example` say production does not use the example file. [FR-008]

---

### Edge Cases

- A GitHub variable cannot be empty, so "allowlist set but empty" (D99: closed signup) is expressed by listing only the operator's login; the RUNBOOK says so.
- Organisation-level Actions variables named `ATC_*` also reach `toJSON(vars)`; a repository variable of the same name wins. The renderer treats both alike; the RUNBOOK's check lists the variables the plane received by name (the `.env` header says every line is rendered).
- A scalar secret created with `--data-file=-` from a `printf`/`echo` carries a trailing newline; the renderer strips `\r\n` so an HMAC webhook check never fails on it. A key secret keeps its newlines.
- A value that was quoted in the hand-written `.env` must be stored unquoted: the renderer quotes every value itself (single quotes; Compose does not interpolate inside them), and refuses a value containing a single quote.
- A manual edit of `shared/.env` or `shared/keys/` on the VM is overwritten by the next release; the rendered `.env` header says so.
- A release whose render fails leaves `shared/` untouched and the running container unaffected: a container keeps the environment it was created with, so even a half-written file could not reach it, and the renderer never half-writes (fetch everything, then atomic replace per file).
- The first C46 release after the migration: the set of names in the rendered `.env` equals the set in `.env.pre-c46` (plus the header comments); webhooks keep delivering (each App's Recent Deliveries shows 202) and sign-in works because the same values moved, not new ones.
- Rollback of the code: revert the C46 change on `main`; the rendered `.env` stays valid for the previous release script (same names), and `.env.pre-c46` is the hand-written original. `ATC_DB_PASSWORD` rotation still needs `ALTER ROLE` first (RUNBOOK §8).
- Secret Manager or the metadata server unreachable during a release: the render fails with the exception type and secret id, the deploy job is red, production is unchanged; rerun the workflow once the service is back.
- The VM's system `python3` (Debian 12, 3.11) runs the renderer: standard library only, no venv on the VM.

## Requirements

### Functional Requirements

- **FR-001**: The CI deploy job MUST serialise the repository's GitHub Actions variables whose names start with `ATC_` into one JSON object file, upload it with the release archive and `release.sh` through the existing IAP path, and pass it to `release.sh` as its fourth argument; CI MUST NOT read Secret Manager or Actions secrets for configuration. [US2-S5]
- **FR-002**: The renderer MUST read the nine secrets (`contracts/config.md` §Secrets) as `latest` from Secret Manager with the VM's own service-account token from the metadata server, and MUST NOT accept a secret from the configuration file, the command line or the environment. [US2-S1]
- **FR-003**: Before reading any secret, the renderer MUST validate the configuration: a JSON object; every key matching `ATC_[A-Z0-9_]+`; no secret-backed name; no release-managed name; every required name present and non-empty; every value a string without a single quote, newline, carriage return or NUL. A refusal MUST name the offending variables and write nothing. [US2-S2]
- **FR-004**: The renderer MUST fetch and check every secret (non-empty scalars without a quote or newline; PEM private keys) before writing anything, replace each file atomically, and leave the previous files byte-identical on any failure; its messages MUST name variables and secret ids, never values. [US2-S3]
- **FR-005**: The rendered `.env` MUST contain one `NAME='value'` line per configuration variable, per release-managed path (`ATC_ENV_FILE`, `ATC_KEYS_DIR`, the three `*_PRIVATE_KEY_PATH`) and per secret, with scalar secrets stripped of trailing `\r\n`; `.env` MUST be mode 0600 keeping its existing owner; the keys MUST be mode 0400 owned by the container user (uid/gid 10001) in a 0500 directory; a re-render MUST drop variables no longer configured. [US2-S1]
- **FR-006**: `release.sh` MUST require the configuration JSON as its fourth argument, render `shared/` after extracting the archive and before building, and load `Settings.from_env()` in the newly built `atc` image after the build and before stopping the old API; a failure of either step MUST leave the old API running, skip backup and migration, and keep `current` unchanged. [US2-S4]
- **FR-007**: The plane MUST log exactly one INFO line of the `atc` logger when the application is built, carrying the existing value-free `Settings` summary (public URL, web origin, `database=set|unset`, `session_secret=set|unset`, App names, `signup=open|allowlist`, `oauth=set|unset`) and never a login, token, password or key. [US2-S6]
- **FR-008**: `deploy/CI.md`, `deploy/RUNBOOK.md`, `AGENTS.md` and `deploy/.env.example` MUST describe the split, the nine secret ids, the refusal rules, how a change is applied (variable or secret version, then a `main` workflow run), the one-time migration, rotation, rollback, and the startup line as the allowlist check. [US2-S7]
- **FR-009**: The operator MUST create the nine secrets from the VM's current values by piping (never displaying) them, enable the Secret Manager API, and grant `roles/secretmanager.secretAccessor` on each secret to `atc-vm` only; the deploy identity MUST hold no role on them. [US1-S1, US1-S2]
- **FR-010**: The operator MUST load every non-secret `ATC_*` line of the production `.env` as a repository variable (reviewing the file first), MUST NOT load a secret-backed or release-managed name, and MUST confirm name-set equality against `.env.pre-c46` before closing the task. [US1-S3, US1-S4]
- **FR-011**: The epic's release PR to `main` MUST NOT merge before User Story 1 is closed: the epic records the human task as a blocker and the deploy gate holds the final PR while a `human-task` blocker is open. [US1-S4]
- **FR-012**: No secret value or allowlisted login MAY appear in CI output, the release journal, the renderer's output, the plane's log, or any issue or PR text produced by this feature. [US1-S1, US1-S3, US2-S3, US2-S6]

### Key Entities

- **Configuration variable**: a repository Actions variable `ATC_*` (string, non-empty, ≤ 48 KB), visible to repository collaborators; the CI job's JSON is its transport. Required names and known optional names: `contracts/config.md` §Variables.
- **Secret**: a Secret Manager secret in `autopilot-88d34` (`contracts/config.md` §Secrets): six scalars mapped to env names, three PEMs mapped to key files; `latest` is read; rotation adds a version.
- **Release-managed name**: an env name set by the renderer, Compose or `release.sh` (`ATC_ENV_FILE`, `ATC_KEYS_DIR`, `ATC_PRIVATE_KEY_PATH`, `ATC_CODER_PRIVATE_KEY_PATH`, `ATC_REVIEWER_PRIVATE_KEY_PATH`, `ATC_DATABASE_URL`, `ATC_TAG`, `ATC_BUILD`); refused as a variable.
- **Rendered env**: `/srv/atc/shared/.env` and `/srv/atc/shared/keys/*.pem`, rewritten on every release; `.env.pre-c46` is the hand-written original kept for rollback.
- **Settings summary line**: the `atc` logger's INFO record built from `Settings.__repr__`, the only startup statement of configuration.

## Success Criteria

- **SC-001**: Changing a non-secret production setting takes `gh variable set` and a `main` workflow run; no SSH session, no VM edit.
- **SC-002**: Rotating any of the nine secrets takes a new Secret Manager version and a `main` workflow run (plus `ALTER ROLE` for the database password); no SSH session.
- **SC-003**: No secret transits GitHub: the deploy identity holds no role on any of the nine secrets, the Actions repository holds no secret for the plane, and the CI log and release journal contain no secret value.
- **SC-004**: A misconfigured variable or an unreadable secret fails the deploy while the previous release keeps serving (readiness stays 200 throughout), and the failure names the variable or secret id.
- **SC-005**: After a redeploy the allowlist state is readable from the plane's log as `signup=open` or `signup=allowlist` without any value.
- **SC-006**: Every acceptance scenario of User Story 2 has a named test and the full atc gates pass (the reference commit passed 1782 tests); User Story 1 has recorded manual checks.

## Assumptions

- The VM `atc-api` runs with service account `atc-vm@autopilot-88d34.iam.gserviceaccount.com` and `--scopes=cloud-platform` (RUNBOOK §5), so a metadata-server token can reach Secret Manager once IAM allows it; enabling the Secret Manager API is part of the migration and is idempotent if it is already enabled.
- The deploy identity's roles (RUNBOOK/CI.md: OS Admin Login, a project discovery role, Service Account User on `atc-vm`, IAP tunnel) stay as they are; `render_env.py` runs as root on the VM under `release.sh`'s transient systemd unit, and root's metadata token is the VM identity's.
- The reference commit `254c672` applies cleanly on top of `autop-dev/atc` `main` at `3ef6778`: none of its nine files changed on `main` since its parent `435918a` (checked 2026-10-08).
- `deploy/compose.yml` keeps wiring `ATC_DATABASE_URL` from `ATC_DB_USER`/`ATC_DB_PASSWORD`/`ATC_DB_NAME` and `ATC_BUILD` from `ATC_TAG`, and mounts `${ATC_KEYS_DIR}` read-only at `/srv/atc/keys`; the renderer therefore writes the key paths as `/srv/atc/keys/<name>.pem`.
- Local runs, tests and `deploy/rehearse.sh` keep using `deploy/.env` and throwaway material; nothing in this feature changes them.
- The production `ATC_SIGNUP_ALLOWLIST` value (atc#47) moves unchanged into a repository variable; D99 semantics are untouched.

## Out of Scope

- Any change to `Settings` names, defaults or the boundary check; any new configuration key.
- Secrets for other repositories (`web`, `landing`, `runner`) or for runners (`AUTOP_*`).
- A GitHub `environment:` for the deploy job, or any change to the OIDC provider, pool or bindings.
- Automatic rotation, secret versions pinned by number, or reading secrets inside the running container.
- A console or API surface for configuration.
