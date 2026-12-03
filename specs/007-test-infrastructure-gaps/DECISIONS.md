# Test infrastructure gaps decisions

## D007-01 — Coverage is a CI ratchet with hazard floors, not a global bar (2026-10-03)

Measure line and branch coverage in atc and runner CI with pytest-cov, print the full report unhidden, upload the JSON as an Actions artifact, fail when the total drops more than 0.5 points below a committed baseline, and hold a small table of hazard modules (tenancy, redaction, protocol, webhook verification, sessions, console dependencies; runner protocol, redaction and credential modules) at 100% lines and branches or 95% lines where the module is larger. Measured 2026-10-03: atc 89.0%, runner 85.3%. Rejected: a single global threshold (either too low to matter or an invitation to game it); Codecov or another hosted service (private repos, a new data processor without an operator decision); running coverage in the local gates (adds 20–30% to a run the operator asked to execute once, verbose, unhidden). Each repo owns its copy of the ~100-line gate script because the repos never import across checkouts.

## D007-02 — Invariants are enumerated from the live route table and the store AST (2026-10-03)

Replace reliance on hand-picked probes (13 today for 46 routes) with tests that walk `app.routes` and `atc/store/*.py`: every workspace route answers 404 to a foreign tenant, every mutating console route answers 403 without Origin or CSRF with zero row-count change, every store function taking a database first takes a workspace or carries an allowlisted reason, and every runner-protocol route is registered against its credential test. Rejected: a lint rule or decorator convention (would not prove behaviour); extending the hand-written probe list (bounded by memory, the failure mode this fixes).

## D007-03 — The OpenAPI snapshot pins paths and parameters only, for now (2026-10-03)

No atc route declares a response model, so `app.openapi()` carries no response schemas. The committed snapshot therefore pins methods, paths, parameters and status codes; web matches every mocked request against it and reports console operations no test exercised. Rejected for this epic: adding response models to 46 routes to validate body shapes (production change well beyond 300 lines, deserves its own spec); validating the mock against hand-written TypeScript types (two hand-written copies cannot check each other). Follow-up candidate: response models plus schema validation of the mock.

## D007-04 — The nightly lives in control and authenticates as an App (2026-10-03)

The cross-repo run (atc seam tests, web local end-to-end, snapshot hash comparison) is a scheduled workflow in `autop-dev/control`, which owns cross-repo planning, using an installation token from `actions/create-github-app-token` with secrets the operator stores (human-task US8). Rejected: running the seam in atc CI by checking out runner (needs the same secret in every product repo and couples PR latency to a second repo); pinning runner by its published wheel (tests main against a release, not main against main); a personal access token (the workspace forbids pasted PATs). Which App supplies the key is the operator's call: the Autop Reviewer App already has `Contents: read` org-wide; a dedicated read-only App is cleaner but is a restricted registration.

## D007-05 — Control gets its own CI (2026-10-03)

Control's unittest and shellcheck gates run on every PR and push to `main`. Rejected: continuing to rely on authors running them (the gates guard the vendored tooling every implement job fetches).

### D007-05 implementation notes (US7, control#3, 2026-10-06)

- `pull_request` carries no branch filter so child PRs targeting `epic/*` integration branches run the gates too; `push` stays limited to `main` as the spec says. Rejected: `pull_request: branches: [main]` as in atc and runner (the US7 PR itself targets `epic/007-test-infrastructure-gaps` and would get no CI).
- Actions are pinned to the same commit SHAs atc uses (`checkout` v5, `setup-python` v6) and checkout drops its token (`persist-credentials: false`); the job only reads. Rejected: floating major tags (a moved tag changes what runs against the repository every job pins).
- One step writes `git ls-files -z '*.sh'` to a temporary list as its own command (so a `git` failure fails the step) and fails when the list is empty, so neither shell gate can pass vacuously. The `bash -n` and `shellcheck -S warning` steps read that list and pass paths after `--`. `bash -n` checks every file before failing. The shell steps run after a unittest failure (`!cancelled()` plus a successful checkout), and `bash -n` does not wait on the ShellCheck download, so one red run reports every gate. Rejected: word-splitting `$(git ls-files '*.sh')` as the runner CI does (breaks on a path containing spaces); finding extensionless scripts by shebang (S7.2 scopes the gate to tracked `*.sh`; none exist today); adding `edited` to the `pull_request` types to catch base retargets (it also fires on every title or body edit).
- **Spec deviation (T033):** CI installs ShellCheck 0.11.0 from the upstream GitHub release, verified against its sha256 (`8c3be12b…7198`, equal to the release asset digest), instead of `sudo apt-get install -y -q shellcheck`. Ubuntu 24.04's apt package is 0.9.0, and run in an `ubuntu:24.04` container it reports `SC2120 (warning)` on `find_specify_root` in the vendored `.specify/scripts/bash/common.sh`, so the spec's step would make the gate fail on every run. 0.11.0, the version the local gate ran (and which reports nothing), is pinned; the step fails unless that exact version is on `PATH`. Rejected: adding `# shellcheck disable=SC2120` to `common.sh` (it is ported spec-kit tooling, already locally modified from `autop-dev/control@9fcb281` and hash-pinned in both manifests; changing it and both hashes widens this CI story into a tooling edit, and an unpinned ShellCheck would still let local and CI results drift); a `.shellcheckrc` or `-e SC2120` exclusion (hides the check for control's own scripts too); the apt package as specified (red on arrival).
- Each push to `main` runs in its own concurrency group (keyed by SHA) and is never cancelled; PR runs share a group per ref and cancel superseded runs. A main push may be pinned as a `Spec:` SHA and must keep its result, and GitHub replaces a queued run in a shared group even with `cancel-in-progress` off. Only the tip of a multi-commit push is run, which is inherent to `push` triggers. Rejected: atc's shared per-ref group (a queued main run can still be dropped); also running on pushes to `epic/**` (the spec limits pushes to `main`; each child PR runs on its merge ref and the epic release PR runs on the combined result); caching the ShellCheck binary (a ~2 MB checksum-verified download; a cache is another network fetch).
- Local gate runtime (2026-10-06, macOS, Python 3.14.6, ShellCheck 0.11.0; CI uses 3.13): `python3 -m unittest discover -s tests -v` 8 tests in 3.0s (3.1s wall); `bash -n` plus `shellcheck -S warning` on the 8 tracked `*.sh` files 0.9s. `timeout-minutes: 10` (as in atc) covers checkout, Python setup and the worst-case ShellCheck download (four 30 s attempts plus backoff).

### D007-04 implementation notes (US6, control#5, 2026-10-06)

- Layout: control is checked out at the workspace root and atc, runner and web into `atc/`, `runner/` and `web/` beneath it, so the three product checkouts are siblings and atc's seam test finds the runner at `parents[2] / "runner"`. Every checkout sets `persist-credentials: false`, so the installation token never lands in a `.git/config` the tests (which spawn `git`) could read; the token is used only by the three `token:` inputs, and `tests/test_nightly.py` asserts that is the only place it and the two secrets appear. Rejected: control in its own `control/` path (adds a `cd` to every step for no isolation gain).
- `actions/create-github-app-token` is pinned to v3.2.0 (`bcd2ba49…3eb1`), with the spec's `app-id` input (deprecated in v3 in favour of `client-id`: a log warning, not an error) and `permission-contents: read`, so the token carries only what checkout needs even when the operator's App holds more. Rejected: `client-id` (a different value than the `AUTOP_CI_APP_ID` secret US8 stores); v2 (superseded line); no permission narrowing (the Reviewer App can write reviews).
- `scripts/junit_no_skips.py` counts `<testcase>` children and fails on any skipped, errored or failed case, on fewer cases than `--min N` (default 1; the seam passes `--min 2`, its two tests, so a renamed or deselected seam test also turns red) and on a missing or unparsable report. The console step runs Playwright with `--reporter=list,junit --retries=0` and passes its report through the same check, so S6.3's "runs (not skip)" is enforced the same way as S6.2's. `--retries=0` overrides web's CI retry, which would report a first-attempt failure that passes on retry as a green "flaky" run (FR-017: fail on any failure). Rejected: reading the `skipped`/`errors` summary attributes only (Playwright and pytest nest them differently, and zero tests would pass).
- `scripts/nightly-e2e.sh` starts migrate, `dev_session.py` and uvicorn under `env -i` with only `PATH`, `HOME` and their `ATC_*` settings, and a per-run random `ATC_SESSION_SECRET` (CSRF tokens are HMACs under it; without it the spec's job POST answers 403). The seed JSON carries a live session cookie for the disposable database and is never printed to the log; `dev_session.py` failures (it reports them on stdout) are printed. The uvicorn log is printed only when the script fails. Accepted: a failed console run's Playwright trace (`trace: retain-on-failure` in web's config) records request headers, so the uploaded artifact contains that run's session cookie, CSRF token and one-time enrollment token. All three belong to a plane and database that exist only for the job, so they are worthless once it ends; none is the installation token or an App key. Rejected: dropping traces from the artifact (S6.5 requires them). It refuses to start when something already answers on `:8000`, and fails fast if uvicorn exits before `/healthz` answers. Rejected: inheriting the job environment (any credential-shaped variable would trip the plane's boundary check or reach it); also pointing `ATC_GITHUB_WEB_URL` at loopback (the spec and web's e2e header loopback only the API URL; the plane uses the web URL server-side only for the OAuth code exchange, which a seeded session never performs, and it builds the install links the console renders only when they start with `https://github.com`).
- The console run gets its own database, `atc_e2e`, created with `docker exec <service id> createdb` (the id comes from `job.services.postgres.id`). Today pytest-xdist (atc's `pytest.ini` runs `-n auto`) gives each seam worker its own `atc_test_<worker>` database, but a serial run uses `atc_test` itself and leaves rows behind. Rejected: sharing `atc_test` (couples the console's clean state to atc's pytest options); a `psql` step on the runner host (depends on the image's client tools).
- Order and independence: the snapshot comparison (`sha256sum` printed for the log, `cmp -s` deciding, so a missing file also fails) runs straight after the checkouts. The install runs when the three checkouts succeeded, even after a snapshot mismatch, and the seam, its skip check and the console step each run when the install succeeded, even after an earlier test step failed, so one red run reports every failure. The pytest output is `tee`d to `atc/seam.log` (visible in the log and uploaded). On failure or cancellation (a `timeout-minutes: 30` expiry cancels the job), `atc/seam.xml`, `atc/seam.log`, `web/test-results/` (Playwright traces and the console's junit report `e2e-local.xml`) are uploaded for 7 days. An `always()` step writes one summary line per step and a **Failed:** line naming the failed or cancelled steps. Its step list is written out by hand. Rejected: deriving it from `toJSON(steps)` (that object includes `steps.token.outputs.token`, which would put the token into an `env:` map). Node is 22 as the spec says, although web's own CI uses 24 (Vite 8 supports both).
- Dispatch evidence (T032) is pending: `workflow_dispatch` needs the workflow on the default branch, and this child PR targets `epic/007-test-infrastructure-gaps`. The first dispatch after the epic release reaches `main` records its run URL and runtime here. Until then the snapshot step fails as designed, because `atc/openapi.json` (US4) and web's copy (US5) are not yet on `main`. **SC-004 is not satisfied by this PR and stays open:** it is met only when a nightly run after US8 records here, by run URL, both seam tests and the console end-to-end spec passing unskipped (the two junit skip checks green). No such run exists yet, and the local rehearsal below is red, so it is not that evidence.
- Local rehearsal (2026-10-06, macOS, Python 3.13.11, Node from the host, disposable `postgres:17` on loopback; atc `0710663`, runner `053fcd9`, web `d174dc2`, each a fresh clone of `main`): the install commands, then `pytest tests/test_seam.py -v -rs --junitxml=seam.xml` gave 2 passed in 11.7 s and `junit_no_skips.py --min 2` passed. `scripts/nightly-e2e.sh` migrated, seeded, started uvicorn, passed `/healthz` (protocol 1–10), ran `npm ci` and Playwright, and stopped uvicorn in every case. The snapshot step failed as designed: neither copy is on `main` yet, so both paths and the refresh command were printed. It passes on identical copies and fails on differing ones.
- **Cross-repo break found by the rehearsal (not fixed here; US6 changes no product repo):** web `main`'s `tests/e2e-local.spec.ts` fails against atc `main`. When the spec's runner registers, the plane queues P0 `prepare_repo` jobs for the project's repos. The spec enrolls the runner with `repos: {}` and starts `autop runner run --once`, so the runner claims a `prepare_repo` job first, fails it ("no repos_dir configured on this runner"), and exits. The P3 noop job stays queued, and `Job finished` times out after 60 s. With `--once` dropped, in a throwaway copy of the spec only, the run is green (1 passed, 12.8 s; `junit_no_skips.py` confirms it ran). Until web's spec is fixed, the nightly's console step is red, and SC-004's green run cannot happen. The fix belongs to a web story.
- Second high review (on the committed branch), fixed: `nightly-e2e.sh` refuses a non-loopback `DATABASE_URL` before `migrate` writes a schema (`dev_session.py`'s own check runs only after the migration); it also refuses to start when something serves `:4173`, because outside CI web's Playwright config reuses an existing server instead of building against this plane; `npm ci` and the Playwright install run before the plane starts; `junit_no_skips.py` parses with `argparse` (bad `--min` is a usage error, exit 2); the token-rule test also rejects `toJSON(steps|secrets)` and index syntax. Rejected: dropping the runner's own venv and pointing `RUNNER_BIN` at atc's (T030 specifies the runner venv, and it installs the runner as the operator does); moving the script into web or atc (T028 places it in control, which owns the cross-repo run; neither product CI runs it); gating the snapshot and console steps while their known failures last (the spec has no gate, the summary names each failing step, and the snapshot copies arrive with the same epic release).
- Third high review, fixed: the loopback check also covers libpq's `?host=` / `?hostaddr=` overrides (which `dev_session.py`'s own netloc check does not; that gap is atc's) and runs before the port checks, so its unit test does not depend on free ports. The test now uses a recording fake atc `python` to prove migrate never ran. The port checks count any HTTP answer, even an error status, as taken. The token test also rejects `steps.*`/`secrets.*` filters and allows only `steps.token.outputs.token` and `steps.token.outcome`. A test keeps the summary list in step with every step `id`. Rejected: npm, pip and Playwright caches (the test steps themselves took seconds locally, seam 11.7 s and the console spec 12.8 s, so cold installs are what remain inside the 30-minute budget; the first dispatch measures them, and a cache restored into the job is another input to trust); and again, gating the known-red steps and dropping traces (reasons above).
- Fourth high review, fixed: the control checkout and the Python and Node setup steps have ids and summary lines, and the install (hence every test step) also requires them, so a failed toolchain step is named and no test runs on the image's default toolchain. The token and secret tests read the whole file, comments included, because Actions interpolates `${{ }}` inside a `#` line of a `run:` block. Any `secrets.` reference other than the two token-action inputs fails. uvicorn stops with `--timeout-graceful-shutdown 5`, so a runner still long-polling cannot hold the trap's `wait`. The port probe counts anything but a refused connection (curl exit 7) as taken. The console's junit report is written under web's ignored `test-results/`. Rejected: fixing `dev_session.py`'s host check here (atc code; this script guards its own callers); moving `ATC_SESSION_SECRET` and the database URL out of `env -i`'s argv (visible only until `env` execs, both disposable, and the URL is already this script's own argument); `-n 2` for the seam (the spec fixes the pytest command, and atc's `pytest.ini` owns its parallelism).
- Fifth high review, fixed: the loopback check reads every host of a libpq multi-host netloc (`127.0.0.1:5433,db.example:5432`, bracketed IPv6), not only the first. A relative `RUNNER_BIN` is made absolute, because Playwright resolves `AUTOP_BIN` from web's directory. Every `curl` uses `--noproxy '*'`, so a proxy cannot answer for loopback. The upload step has an id and a summary line, and a test requires every step but the summary to carry one. The header lists the by-hand side effects (`npm ci`, `--with-deps` system packages, a fresh database per run). Rejected: killing the runner process the web spec spawns (the spec owns it, and CI ends the job's processes); and again, the atc-side loopback fix and dropping the runner venv (reasons above).
- Sixth review (draft pre-review), fixed: the loopback check refuses `?service=` and `?servicefile=`, because libpq would load a host or hostaddr from a service file under `HOME` that the check cannot see. Rejected: parsing the service file (libpq's lookup order across `PGSERVICEFILE`, `~/.pg_service.conf` and `PGSYSCONFDIR` is not this script's to reimplement; a disposable loopback database never needs a service). `tests/test_nightly.py` now runs the snapshot step's own `run:` block on identical, differing and missing copies and checks the single `::error::` line names both paths and the refresh command (S6.4). Declined: recording SC-004's green run in this PR. tasks.md T036 (US8) dispatches the nightly "after US6 merges", and `workflow_dispatch` only runs workflows on the default branch, so that evidence comes after the epic release. T032 stays open until then.
- Seventh review (draft pre-review), fixed: the loopback check refuses a `#` anywhere in `DATABASE_URL` and an `@` in its query. libpq scans for the userinfo `@` up to the first `/` without stopping at `?` or `#`, so `postgresql://127.0.0.1#@db.example.com:5432/atc` connects to `db.example.com` while `urlparse` reports `127.0.0.1`; both forms are now refused before `migrate`, with regression cases. Rejected: reimplementing libpq's URI parser (a disposable loopback URL never needs either character). `tests/test_nightly.py` now checks S6.5's failed-run handling: the upload step's `failure() || cancelled()` condition, its three paths, 7-day retention and position after every test step, that those paths are where pytest's output and the console's junit report (beside the Playwright traces in `test-results/`) are written, and it runs the summary step's own `run:` block to check the **Failed:** line names each failed or cancelled step. The SC-004 wording above no longer reads the red rehearsal as meeting the criterion.
- Eighth review (draft pre-review), fixed: `tests/test_nightly.py` now checks the rest of S6.1: the `on:` block is exactly the daily `17 3 * * *` schedule plus `workflow_dispatch` under `contents: read`; the token step uses a commit-pinned `actions/create-github-app-token` with exactly the two control secrets, `owner: autop-dev`, `repositories: atc,runner,web` and `permission-contents: read`, before any checkout; and each of the three commit-pinned checkouts takes `autop-dev/<repo>` at `ref: main` into its sibling `path`, with the token and `persist-credentials: false`. Declined again: SC-004's green run, which spec SC-004 sets "after US8" and T036 (US8) produces by dispatching the nightly after US6 merges; it cannot exist on this unmerged child PR.
- Ninth review (draft pre-review), fixed: `tests/test_nightly.py` now runs `nightly-e2e.sh` on an accepted invocation (S6.3) with a fake atc venv (a `python` that answers migrate, `dev_session.py` and the secret one-liner, and a `uvicorn` that really serves `/healthz` on `:8000`), fake `npm`/`npx` and a fake runner `autop`. It checks the order (installs, migrate, seed, plane, spec), that migrate and the seed get the loopback database, that the plane sees only its `ATC_*` settings and a session secret (a canary from the caller's environment never arrives), that Playwright gets the seed, an absolute `AUTOP_BIN` and the local `VITE_API_URL` with `--retries=0`, that the seed is never printed, that the plane is stopped afterwards, and that a failing or skipped spec fails the script. The class skips only when `:8000` or `:4173` is already taken, which the script itself refuses. Declined again: SC-004's green run. Spec SC-004 requires it "after US8", and T036 (US8) dispatches the nightly after US6 merges; `workflow_dispatch` needs the workflow on the default branch, so it cannot exist on this child PR to `epic/007-test-infrastructure-gaps`.
- Tenth review (draft pre-review), fixed: `tests/test_nightly.py` now runs S6.2's own `run:` blocks in a fake workspace. The install step must put `requirements.txt`, `requirements-dev.txt` and `-e ../runner` into atc's venv and `-e .[dev]` into the runner's, and export `RUNNER_BIN` as the runner venv's absolute `autop`; a failing pip at any of the three fails the step and exports nothing. The seam step must call atc's `.venv/bin/pytest tests/test_seam.py -v -rs --junitxml=seam.xml` in `atc` against the service's `atc_test` database, write its output to `seam.log`, and fail through `| tee` (Actions' `bash -eo pipefail`, which the test checks the workflow's `shell: bash` default selects). The skip check fails on a failed, skipped, missing or unreadable seam test. Both seam steps run only after a successful install, without `continue-on-error`. Declined again, one line: spec SC-004 requires the green run "after US8", and T036 (US8) dispatches the nightly "after US6 merges", so that evidence cannot exist on this unmerged child PR; T032 stays open until it does.

## D007-06 — Preserve US4 review follow-ups in control (2026-10-05)

Recovered from the interrupted atc#21 run's local documentation-only commit
8c1dea32a893dce402ed84de60f45343485ff30a, preserved locally at
`recovery/issue-21-pre-restart-8c1dea3`. Keep these review notes here under the
workspace decision-record rule rather than adding another decision to the
product repository. This recovery changes no US4 implementation or scope.

The review noted that resolving unpinned FastAPI/pydantic separately during CI
and the later image build can select different releases; the snapshot tests
therefore establish the contract tested by CI, not an immutable dependency
resolution for a later build. It also noted that FR-011/T020 remove
`info.version`, although strict OpenAPI validation requires it; a future
strict-validation consumer needs to account for that normalization. OAuth
start/callback redirect responses are not explicitly declared in the current
route schema, so their documented 200 statuses do not describe their runtime
redirects. Keep response-model/status-declaration changes outside this bounded
test-only story, consistent with D007-03. Rejected during recovery: changing
production dependencies or routes while repairing the runner stall, or losing
the interrupted run's review evidence.

## D007-07 — The atc suite runs on xdist workers with a cheap per-test reset (2026-10-06)

atc#20's implement job was stopped by its 3600 s deadline 233 s into the final
`pytest -v` gate: the serial suite took ~9 min locally, and CI was nearing its
10-min cap. A `--durations=0` profile showed 72% of the wall clock was
per-test fixture setup (~0.49 s each for 794 DB tests), including ~120–160 ms of
`TRUNCATE … RESTART IDENTITY CASCADE` on 35 tables. atc#35 makes `pytest.ini`
run `-n auto --maxprocesses=4`; each worker migrates its own `<dbname>_gwN`
database. It also resets tables with `DELETE` in foreign-key order derived
from `pg_constraint`, plus identity restarts (~3 ms). Measured: 539 s before;
277 s with `-n 0`; 85 s on four workers. Gate commands are unchanged, so CI,
operators and Autop jobs all get the parallel run. Four workers keep CI's
default 100 PostgreSQL connections safe and leave cores for a runner's
concurrent jobs. This adds to plan.md's runtime budget: coverage (US1)
should be measured on top of the parallel run, and pytest-cov supports xdist.
Rejected: raising the Autop implement deadline or CI timeout alone, which only
hides a suite that grows linearly. Also rejected: transaction-rollback
isolation, which the app's multi-connection pool and the concurrency tests
cannot use. A per-worker snapshot of the shared tenant world is deferred until
the suite grows again.

## D007-08 — Coverage percentages come from raw counts (2026-10-05)

With branch coverage on, coverage.py's `percent_covered` blends statements and
branches. The atc#19 gate computes the total and each module's line percentage
as `covered_lines / num_statements` and the branch percentage as
`covered_branches / num_branches` (100 when a module has none), so the
baseline really is the "total line percentage" FR-002 names. A floor module
absent from `coverage.json` fails as "not measured" rather than passing.

## D007-09 — Floor-gap tests are database-free (2026-10-05)

`tests/test_tenancy.py`, `test_redact.py` and `test_sessions.py` are unit tests
with in-memory collaborators (tenancy fakes the store and the one GitHub read,
keeping the real records and `Rejected`). Those three floors then hold whether
or not the store suite runs, and a missed branch names a test of that module.
Rejected: closing the gaps through the API harness, where each edge (a
suspended ATC installation, a GitHub failure on one org at sign-in) needs a
contrived end-to-end setup.

## D007-10 — CI wiring details for the coverage gate (2026-10-05)

`.gitignore` gains `.coverage*` per T004 and `!.coveragerc` so the config is
not ignored with the data files. The `coverage-atc` upload runs unless the job
is cancelled, so a failing gate still leaves its `coverage.json` to inspect.
`actions/upload-artifact` is pinned to v7.0.1 (`043fb46d…`), the current
release. `PYTEST_COV_VERSION` follows the `RUFF_VERSION` pattern: CI installs
from `requirements-dev.txt` and `tests/test_lint_config.py` asserts the two
agree.

## D007-11 — Branch floors need branch data; measured baseline (2026-10-05)

A report without branch data (`meta.branch_coverage` false, e.g. `branch =
true` dropped from `.coveragerc`) reads 0/0 branches, which the percentage
helper treats as 100%. A floor row with a branch floor therefore fails as
"branches were not measured" instead of passing silently. The implement run
measured 89.18 before its lease was lost (atc#30); after rebasing onto main
(including D007-07's xdist run) the baseline is 89.84, the total line
percentage of the full suite with coverage against PostgreSQL 17 (1491 tests,
2m10s on four xdist workers on a local macOS run; 11501 statements, 1168
missed); the PR's own CI run confirms it.

## D007-12 — Red main after the throwaway Coder App: a test regression (2026-10-11)

control#18: CI run 38132105783 on `1a0dc1d` failed only
`test_nightly.NightlyE2eAccepted.test_green_run_migrates_seeds_waits_and_runs_the_spec`.
githubstatus.com listed no incident overlapping the run (the latest, an
Actions incident, was resolved on 2026-10-07T18:04Z), and every other step ran
on an acquired runner. The verdict is a real regression: the commit added a
second `"$python" -c` call (the Coder webhook secret), and the S6.3 test still
expected three venv `python` calls. The test now expects four. It also checks
that the plane receives the Coder App ids, a webhook secret and an owner-only
PEM key, that the trap removes the key, and that Playwright receives
`E2E_PORT=4173`. The key directory is now created after `trap stop EXIT`, so a
failed `openssl genrsa` (now reported by name) or secret one-liner cannot
leave it behind. Rejected:
rerunning the run at the same commit, because the failure is deterministic and
the rerun would only repeat it. Also rejected: generating the webhook secret
with `openssl rand`, which would keep the old call count but hide a real change
in the call sequence from the test.
