<!-- Prepared 2026-10-11 for `autop issue add --repo autop-dev/runner --priority P1 --title 'autop runner setup --upgrade upgrades the installed command first' --body-file <this file> --parent <epic> --spec autop-dev/control@<SHA>:specs/028-runner-console-upgrade/spec.md#user-story-5`. The Spec: line is appended by the CLI. -->
## Problem
`autop runner setup --upgrade` (`autop_runner/setup/wizard.py` `_steps`, `_image_ref`) drains, pulls `ghcr.io/autop-dev/runner:<installed command's version>`, re-pins and restarts — it never upgrades the Python package, although `deploy/INSTALL.md` §2 says it does. Operators ran the installer by hand six times on 2026-10-10 (`curl … install.sh | AUTOP_INSTALL_PACKAGE='autop-runner==X' sh -s -- --upgrade`), and uv's cached index once reinstalled the old version. This story makes `--upgrade` detect the installer that owns the package (`uv tool list`, `pipx list --short`, the `~/.autop/venv` prefix), run its upgrade command with a cache bypass (`uv tool install --force --refresh`, `pipx install --force`, `pip install --upgrade --no-cache-dir`), optionally pinned with `--to-version X`, re-execute the new `autop` with the same arguments plus `--no-self-update`, and refuse to continue when the running version is not the requested one. The host helper (US7) runs this same command with `--yes`.

## Type / Priority
feature/infra · P1

## Affected repo(s)
autop-dev/runner

## Size budget
- Changed production code: 108–158 lines; upper bound <=300.
- runner/autop_runner/setup/selfupdate.py (new) 70–100 (detect ≈30, argv ≈18, version read ≈8, reexec ≈8, manual text); runner/autop_runner/setup/wizard.py 28–42 (two `Answers` fields, `_self_update` incl. the already-current line, the `_steps` version guard); runner/autop_runner/cli.py 10–16 (two flags + pass-through).
- Excluded test work (still required): runner/tests/test_setup_selfupdate.py (new), runner/tests/test_setup_wizard.py (six new tests), runner/tests/test_cli.py. Docs: deploy/INSTALL.md §1, §2, §A.2.4, §A.3.
- Verification: runner: `.venv/bin/pytest -v`, `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `bash -n` + `shellcheck -S warning` on `*.sh`, `plutil -lint deploy/dev.autop.runner.plist` (macOS); observed local suite 6 min 50 s (1436 tests), CI ≈ 3 min per OS. The default 60 min job deadline leaves headroom for implementation, gates, review and publication; no gate is skipped and no timeout raised.
- Count added + deleted code; exclude comments, blank lines, docs and tests.

## Spec
User Story 5 — autop runner setup --upgrade upgrades the installed command first (control `specs/028-runner-console-upgrade/spec.md#user-story-5`; plan.md §US5; tasks.md Phase 5). Acceptance scenarios, verbatim:

1. **Given** the command was installed with `uv` (listed by `uv tool list`), **When** `autop runner setup --upgrade` runs, **Then** before preflight it runs `uv tool install --force --refresh autop-runner` (or `autop-runner==X` with `--to-version X`; `--refresh` is what makes uv re-read the index instead of its cache), prints the step with progress, and re-executes the `autop` on `PATH` with the original arguments plus `--no-self-update`; the same with `pipx install --force …` for a pipx install and `<venv>/bin/pip install --upgrade --no-cache-dir …` for the private venv. [FR-020, FR-021]
2. **Given** `--to-version 0.2.3` and the re-executed command reports a different version, **When** it starts, **Then** it stops with exit 1 naming the installed and requested versions before any drain or write. [FR-021]
3. **Given** the installed version already equals the target, **When** `--upgrade` runs, **Then** it says so in one line and continues with the drain, re-pin and restart as today. [FR-020]
4. **Given** no installer recognises the package (a developer checkout, an unknown tool), **When** `--upgrade` runs, **Then** it prints the three manual upgrade commands, continues without self-update, and exits as today. [FR-022]
5. **Given** the installer command fails, **When** `--upgrade` runs, **Then** the step's failure line, the installer's last meaningful output line and the manual command are printed and the wizard exits 3 without draining the runner. [FR-022]
6. **Given** `--no-self-update`, `--yes`, `AUTOP_URL`/`--url`, `--home` and every other flag, **When** the command re-executes itself, **Then** they are passed through unchanged, the enrollment token is never involved, and `deploy/INSTALL.md` describes the new behaviour. [FR-021, FR-023]

## Tasks
- [ ] T031 [P] [US5] Create runner/autop_runner/setup/selfupdate.py with `Installer(kind, label)`, `VENV = ROOT / "venv"`, `MANUAL` (the three commands incl. `--refresh` and `--no-cache-dir`), `detect(*, run, prefix=sys.prefix, which=shutil.which) -> Installer | None` (venv by prefix; else a `uv tool list` line starting `autop-runner `; else a `pipx list --short` line starting `autop-runner `; else `None`), `upgrade_argv(installer, version) -> list[str]` (uv `["uv", "tool", "install", "--force", "--refresh", "--quiet", spec]`, pipx `["pipx", "install", "--force", spec]`, venv `[<venv>/bin/pip, "install", "--quiet", "--upgrade", "--no-cache-dir", spec]`, `spec` = `autop-runner==<v>` or `autop-runner`), `installed_version(run, autop) -> str | None` (`autop --version`), `reexec(argv, *, autop=None, execv=os.execv) -> NoReturn` (`shutil.which("autop")` → `autop` → `sys.argv[0]`) (S5.1, S5.4; plan §US5.1).
- [ ] T032 [US5] In runner/autop_runner/setup/wizard.py add `Answers.to_version: str | None = None` and `Answers.no_self_update: bool = False`; in `run_setup` before `_steps` call `_self_update(answers, ask, run=run)` when `answers.upgrade and not answers.no_self_update` (returning its exit code when it returns one); implement `_self_update`: no installer → say the three manual commands and return `None`; `to_version == __version__` → say `autop <v> is already installed` and return `None`; else `Step(f"Upgrade the autop command with {installer.label}")` around `container.check(run, selfupdate.upgrade_argv(installer, answers.to_version), what=…)`, a `DockerFailed` → say its cause and the manual command, return `EXIT_PREREQ`; then `selfupdate.reexec([*sys.argv[1:], "--no-self-update"])`; at the top of `_steps` raise `Abort(f"autop {__version__} is running but version {answers.to_version} was requested; the upgrade did not install it")` when `answers.to_version` is set and differs (S5.1–S5.5; plan §US5.2).
- [ ] T033 [US5] In runner/autop_runner/cli.py add the `setup` flags `--to-version VERSION` ("with --upgrade: install exactly this autop-runner version") and `--no-self-update` ("with --upgrade: keep the installed autop command; re-pin and restart only") and pass them to `Answers` in `cmd_setup` (S5.2, S5.6; plan §US5.3).
- [ ] T034 [P] [US5] Create runner/tests/test_setup_selfupdate.py: `test_detect_finds_uv_pipx_venv_or_nothing` (S5.1, S5.4: scripted `run` outputs and prefixes), `test_upgrade_argv_per_installer_with_and_without_a_version` (S5.1: `--refresh` on uv, `--no-cache-dir` on pip), `test_reexec_uses_the_autop_on_path_then_the_recorded_one` (S5.1: fake `execv` records path and argv).
- [ ] T035 [US5] In runner/tests/test_setup_wizard.py add `test_upgrade_runs_the_installer_then_reexecs_with_no_self_update` (S5.1: argv order, the fake `execv` raising `SystemExit`, `--no-self-update` appended, every original flag kept), `test_a_version_mismatch_after_reexec_exits_1_before_preflight` (S5.2: no `docker` argv recorded), `test_an_already_current_install_says_so_and_continues` (S5.3), `test_an_unknown_installer_prints_the_manual_commands_and_continues` (S5.4), `test_an_installer_failure_exits_3_without_draining` (S5.5: no `compose stop` recorded), `test_no_self_update_skips_the_step` (S5.6); in runner/tests/test_cli.py add `test_setup_passes_to_version_and_no_self_update` (S5.6).
- [ ] T036 [US5] Update runner/deploy/INSTALL.md §1 (flags), §2 (Upgrade: the command now upgrades the package and the image; `--to-version`, `--no-self-update`; uv's cache), §A.2.4 and §A.3 (docs, excluded from the budget) (S5.6).
- [ ] T037 [US5] Self-review the complete diff: the token is never involved, every flag passes through the re-exec, the installer step never runs under `--no-self-update`, no argv starts with `sudo`; remeasure against the 158 upper bound.
- [ ] T038 [US5] Run the runner gates as in T011 with progress output; open the runner PR against `epic/028-runner-console-upgrade`.

## Backwards compatibility
Backwards compatible: `--no-self-update` restores today's behaviour; an unrecognised installer prints the manual commands and continues as today; no wire change.

## Depends on
- US1 (autop-dev/atc; foundational rule only — no code dependency)

<!-- Blocked-by lines for sibling stories are added by `autop issue add --blocked-by` once their numbers exist: US1 -->

Integration branch: epic/028-runner-console-upgrade

## Links
- Spec: control `specs/028-runner-console-upgrade/` (spec.md, plan.md, tasks.md, research.md, DECISIONS.md F028-1…F028-30)
- Epic: autop-dev/atc#<epic> (spec 028)
- Constitution: control `.specify/memory/constitution.md` v1.1.2

## Out of scope / notes
- Rollback (US7) and the helper (US6) are separate; this command stays forward-only and interactive-friendly.
- The enrollment token is never involved; no argv starts with `sudo`.
- `install.sh` and the release workflow are unchanged.
