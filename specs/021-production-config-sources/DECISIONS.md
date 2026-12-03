# Decisions: Render production configuration from GitHub variables and Secret Manager

The cross-feature record is control `DECISIONS.md` C46 (sources, identity, rejected alternatives). The entries below are this feature's own.

## 2026-10-08 — The render runs on the VM inside `release.sh`, before the build

`release.sh` already runs as root under a transient systemd unit holding the deploy lock, so a stdlib-only `deploy/render_env.py` called right after extraction inherits serialisation and survives an SSH disconnect, and a configuration error costs nothing but the job. The VM has Debian 12's `python3` and no venv; the script imports only the standard library.

Rejected alternatives: a bash renderer (quoting and JSON handling around secrets); rendering inside the `atc` container at start (gives the application process a Secret Manager client and widens the runtime boundary); `gcloud` on the VM (a large dependency for one HTTP call).

## 2026-10-08 — A bad value fails before the old API stops

After `compose build`, the release runs `Settings.from_env()` in the new image with the rendered env and stops at a failure. Without it a malformed `ATC_SIGNUP_ALLOWLIST` (which refuses startup by design, D99) would surface after the migration, where only manual recovery is left. The renderer itself validates only shape (names, quotes, PEM markers); the plane's own rules stay in the plane.

Rejected alternatives: duplicating the plane's validation in the renderer (drift); relying on the health wait after start (too late).

## 2026-10-08 — A variable may never name a secret or a release-managed path

`render_env.py` refuses a GitHub variable whose name is one of the six secret-backed env names, one of the eight release-managed names (`ATC_ENV_FILE`, `ATC_KEYS_DIR`, the three key paths, `ATC_DATABASE_URL`, `ATC_TAG`, `ATC_BUILD`), or not `ATC_[A-Z0-9_]+`, before it reads any secret. Variables are visible to repository collaborators and a wrong key path or env file would only fail after the migration; failing closed keeps both out.

Rejected alternative: letting a variable override everything (the simplest renderer, and the easiest way to "configure" a secret into GitHub by mistake).

## 2026-10-08 — The plane logs one value-free settings line at startup

atc#47's check "the startup line reports `signup=allowlist`" named a line that did not exist: `signup=` lived only in `Settings.__repr__`. `create_app` now logs `settings: %r` once through the `atc` logger, which `atc.serve` configures at INFO before importing the app. The repr is already guarded by `tests/test_settings.py::test_repr_never_contains_secrets`, so the line can never carry a login or a secret, and `atc.logconfig` redacts as a last line of defence.

Rejected alternatives: a lifespan log (not reached by `TestClient(create_app(...))` without a context manager; the fact is about construction); a `/readyz` field (configuration on a public endpoint).

## 2026-10-08 — One human task and one code story; the deploy gate sequences them

The migration is operator-only (Secret Manager, IAM, the VM) and is filed as a `human-task` (US1). The code (US2) lands on `epic/021-production-config-sources` without a blocker, so it can be implemented and reviewed while the operator migrates. The epic names US1 in a `Blocked-by:` line; the deploy gate (spec 300 / D94) opens the final release PR early but holds its merge while a `human-task` blocker is open, so `main` never renders before the sources exist.

Rejected alternatives: blocking US2 on US1 (stalls reviewable code on an operator step); merging the reference branch straight to `main` (a red deploy until the migration, enforced by nobody).

## 2026-10-08 — Cherry-pick the gated reference commit instead of rewriting it

`autop-dev/atc` `infra/secret-manager-config` (254c672) is already gated (ruff, shellcheck, Compose config, 1782 tests) and none of its nine files changed on `main` since its parent, so US2 cherry-picks it onto the story branch and adds only the startup line and two tests. Its code size (183 + 7 + 8 lines) is measured, not estimated, which is why the US2 budget is tight (189–224).

Rejected alternative: a fresh implementation from the spec (spends the budget on identical code and loses the gate evidence).

## Verification record

Authoring checks: two stories with eleven scenarios, twelve FRs each mapped to a scenario, six success criteria, thirteen tasks (4 + 9), per-file ranges with an upper bound of 224 for the code story, both checklists complete, `inputs.json` declaring `contracts/config.md` (C39). Evidence read on `autop-dev/atc` `origin/main` 3ef6778 and branch `infra/secret-manager-config` 254c672: the files and lines listed in plan.md §Verified Source; `git diff --stat 435918a origin/main` over the nine files is empty; `gh variable list -R autop-dev/atc` is empty today; the deploy gate rule in `atc/flows/deploy_gate.py`. Spec number 021: origin/main held 001–020 at authoring. Implementation, the migration and the gates are future assigned work; the full suite ran about 2 minutes locally at the reference commit; `rehearse.sh` was not run there.
