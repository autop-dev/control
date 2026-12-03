# Decisions: The runner's own test suite passes inside an Autop job

## 2026-10-20 — Fix the suite, not the shim

The epic-finalize job for runner `epic/044-setup-project-chat` failed its gates because the job's `git` shim refused the test fixtures' pushes to their own local bare remotes (reproduced on a developer machine: 329 passed from a plain shell, errors from the first push under a `job_env()`). The push allowance is specified behaviour (spec 042 S6.2, FR-038) and the nested credential tests would keep failing on the outer shim even with a local-path carve-out. The suite is what depends on the environment, so the suite undoes the job environment. Rejected: letting the shim pass pushes to filesystem remotes (a security-boundary change for a test convenience, with its own spec and tests), and running pytest under `env -i` from the prompt (prompts are not the contract; the suite should be hermetic on its own).

## 2026-10-20 — The undo is test code beside the existing scrub

`tests/conftest.py` already clears `AUTOP_*`, `GIT_CONFIG_*`, the credential keys and the git location and identity variables at import. It missed `PATH` and `GIT_EXEC_PATH` because the shim's directory is not a variable name but a path. The undo keys off `AUTOP_TOKEN_SOCKET`'s parent (`TokenBroker.dir`), the one path the job env guarantees, and lives in conftest so no production line changes for a test-only concern. Rejected: a production helper in `autop_runner/credentials/env.py` (nothing in the runner needs to undo a job env at runtime) and adding `GIT_EXEC_PATH` to `gitenv.GIT_LOCATION_KEYS` (that scrub serves job construction, where the job's own exec path must survive).

## 2026-10-20 — Gates a job cannot run are declared CI-authoritative, not emulated

The finalize agent spent its turns downloading `shellcheck` and systemd packages into the container and still could not satisfy `systemd-analyze --user verify` (it needs the installed `autop` binary). CI's `shell` and `deploy` jobs run those checks on every push and PR. `AGENTS.md` now says so and tells a job to record "CI-checked" instead of stopping or installing tools. Rejected: adding `shellcheck` and systemd to the runner image (image growth for a check CI already owns; may be revisited), and teaching the finalize prompt to skip gates (the repository instructions are the contract the prompt points at).
