# Implementation Plan: Mobile runner

**Feature**: `087-mobile-runner` · **Spec**: [spec.md](spec.md) · **Date**: 2026-11-27
**Baselines**: runner `49b5f5d` (0.2.41, protocol 16..32), atc `ff7a71d` (protocol 16..33), web `a6e874f`.

## Summary

A runner with a `mobile` block in `runner.json` is a mobile runner. It probes the Mac for the Flutter, Android and iOS toolchains, provisions the Flutter a repository pins, leases each gate-running job its own simulator and emulator, and reports the ready capabilities (`mobile-android`, `mobile-ios`) at registration (protocol 34). The plane stores them, and a project's `runner_requires` config key makes the claim offer a repository's jobs only to runners that report every required capability; the queue names the missing one. The console shows the capabilities and accepts the key. Nothing deploys and no credential is added.

## Technical context

- runner: Python 3.13, stdlib only for the new code (`subprocess`, `fcntl`, `json`, `tomllib`, `plistlib` not needed). Tests assert argv and decisions with injected `run` / `which`; no live tool is ever called.
- atc: FastAPI, psycopg 3, PostgreSQL 17. No migration: tools live in `runner_capabilities.inventory` (JSON), the requirement in `projects.config` (JSON).
- web: React + TypeScript, Playwright against the production build with `tests/support/mockApi.ts`.

## Constitution check

| Principle | Result |
|---|---|
| I Tenancy | Pass. Tools are stored per runner row (workspace-scoped); the requirement is read from the job's own project row inside the claim's existing `JOIN projects p` on `workspace_id`. No new unscoped path. |
| II Credentials | Pass. No signing, store or provider credential is read, stored or sent. The probe prints tool names, versions and paths only (FR-008). Deploy is out of scope. |
| III Durable state | Pass. Routing state is PostgreSQL. The device lease is a per-process OS file lock, not an authority: it guards a local resource and vanishes with the process (S4.8). |
| IV Bounded execution | Pass. Runner reports cannot widen policy: tools are filtered to a known set and bounded (FR-031); a report can only make a runner eligible for a repository its policy already covers. |
| V Versioned contracts | Pass with a decision. Register gains two keys → protocol 34 in both repositories (FR-028, FR-033), plane first. One prompt paragraph is added for leased jobs only (FR-026), recorded in `DECISIONS.md`. |
| VI Release boundaries | Pass. Tests use fakes; nothing touches a live runner. `main` merges of atc/web deploy and a runner version bump publishes (D84/D90, C40); each PR says so. |

## Design

### Runner

**Package layout.** New package `autop_runner/mobile/` (`__init__.py` empty): `probe.py` (US1), `flutter_sdk.py` (US2), `devices.py` (US4). Setup code goes to `autop_runner/setup/mobile.py` (US3).

**US1 — config, probe, doctor.**

- `config.py`: `MobileProfile(android_home: Path, java_home: Path, flutter: str)` frozen dataclass; `RunnerConfig.mobile: MobileProfile | None = None`; the loader reads `raw.get("mobile")`, requires an object with absolute `android_home` and `java_home` and a `flutter` matching `^\d+\.\d+\.\d+$`, else `ConfigError("mobile.<key>: …")`.
- `mobile/probe.py`: `Check(name, ok, found, remedy)`; `probe(profile, *, run, which, system, machine, env) -> Report` where `Report.checks: list[Check]`, `Report.capabilities() -> list[str]`, `Report.versions() -> dict[str, str]`. `profile` may be `None` (doctor before setup): Android home then falls back to `$ANDROID_HOME`, then `$(brew --prefix)/share/android-commandlinetools`; Java to `/usr/libexec/java_home -v 17`; Flutter to `flutter` on PATH. Commands, each through one `_out(run, argv)` helper with `timeout=20`, `capture_output`, never raising:
  - `host`: `system == "darwin"`; when false return that single check.
  - `flutter`: `<store or PATH>/flutter --version --machine` → JSON `frameworkVersion`.
  - `java`: `<java_home>/bin/java -version` → major ≥ 17 (parse the first quoted version on stderr).
  - `android-sdk`: files exist — `cmdline-tools/latest/bin/sdkmanager`, `platform-tools/adb`, `emulator/emulator`, a directory in `platforms/`, a directory in `build-tools/`.
  - `android-licences`: `licenses/android-sdk-license` exists.
  - `android-emulator-image`: a `system-images/android-*/*/<abi>` directory, `<abi>` = `arm64-v8a` for arm64 hosts else `x86_64`.
  - `xcode`: `xcode-select -p` output contains `.app/Contents/Developer`; `xcodebuild -version` first line.
  - `xcode-first-launch`: `xcodebuild -checkFirstLaunchStatus` exits 0.
  - `ios-runtime`: `xcrun simctl list runtimes -j` → a runtime with `isAvailable` and `platform == "iOS"` (or identifier containing `.iOS-`).
  - `cocoapods`: `pod --version`.
  Remedies are constants in the module (for example `xcode-first-launch`: "run `sudo xcodebuild -license accept` and `xcodebuild -runFirstLaunch` yourself"). Versions map: `flutter`, `java`, `android_api` (highest `platforms/android-N`), `xcode`, `ios_runtime`.
- `cli.py`: `runner doctor [--config PATH] [--json]`; loads the config when present; prints `ok       <name>  <found>` / `missing  <name>  <remedy>` and `Capabilities: <names or none>`; exit 0 or 1.

**US2 — Flutter and environment.**

- `mobile/flutter_sdk.py`: `declared(cwd) -> str | None` (`.fvmrc` JSON `flutter`; `mise.toml`/`.mise.toml` `tools.flutter`; `.tool-versions` line `flutter X`; first that matches `^\d+\.\d+\.\d+$`, others logged and skipped). `ensure(version, root, *, run) -> Path | None`: `root/flutter/<version>`; present (has `bin/flutter`) → return; else `git clone --depth 1 --branch <version> https://github.com/flutter/flutter.git <tmp sibling>`, `<tmp>/bin/flutter --version --suppress-analytics`, `os.replace` into place; on failure `shutil.rmtree(tmp)` and return `None`. Clone timeout 900 s (the toolchain's `INSTALL_TIMEOUT_SECONDS`). `job_env(profile, cwd, env, root, *, run) -> dict`: chooses declared → `ensure` → fallback `ensure(profile.flutter)`; prepends `<sdk>/bin`, `<android_home>/platform-tools`, `<android_home>/emulator`, `<android_home>/cmdline-tools/latest/bin`; sets `ANDROID_HOME`, `ANDROID_SDK_ROOT`, `JAVA_HOME`.
- `executor/toolchain.py` `provision`: after the existing logic, when `settings.mobile` is set call `flutter_sdk.job_env` under the same `_locked(root / ".install.lock")`. The early `return env` paths (no tools, no mise) must still reach the mobile step. `executor/settings.py`: `RuntimeSettings.mobile: MobileProfile | None = None`; `from_env` leaves it unset and the worker start-up, which holds both the loaded `RunnerConfig` and the settings, sets it with `dataclasses.replace`.

**US3 — setup.**

- `setup/mobile.py`: constants `ANDROID_API = "35"`, `BUILD_TOOLS = "35.0.0"`, `FORMULAE = ["cocoapods"]`, `CASKS = ["temurin@17", "android-commandlinetools"]`, `RELEASES = "https://storage.googleapis.com/flutter_infra_release/releases/releases_macos.json"`. `plan(report, *, brew_prefix, abi, flutter) -> list[list[str]]` returns the argv list for missing checks only: `brew install …`, `brew install --cask …`, `sdkmanager --sdk_root=<home> platform-tools emulator "platforms;android-35" "build-tools;35.0.0" "system-images;android-35;google_apis;<abi>"`. `stable(fetch) -> str` reads the release index (`current_release.stable` hash → the release's `version`, must match `N.N.N`); `fetch` is injected (httpx is already a dependency). `run_mobile(answers, ask, *, run, which, fetch) -> MobileProfile`: refuse (FR-019) → probe → print plan → consent (`ask.confirm` or `--yes`) → run argv in order, stop at the first failure with its last line → licences (S3.4: `run(["sdkmanager", "--sdk_root=…", "--licenses"])` with inherited stdio only when `sys.stdin.isatty()` and not `--yes`) → `flutter_sdk.ensure(default)` → print person-only Xcode steps when an iOS check is missing → return the profile.
- `setup/wizard.py`: `Answers.profile`, `Answers.flutter`; call `run_mobile` after preflight in direct-host mode; pass `mobile=` to `runner_json`. On any rewrite (`_write`), when `answers.profile` is unset, carry `_existing_config(spot).mobile` forward (FR-021). `setup/layout.py` `runner_json(..., mobile=None)` emits the block. `cli.py`: `--profile mobile`, `--flutter VERSION` on `setup`. After writing, print the doctor lines.
- `deploy/INSTALL.md`: a "Mobile runner (macOS)" section: prerequisites a person provides (Xcode from the App Store, licence, an iOS runtime, automatic login so simulators can boot), the command, disk needs, what jobs can and cannot do (no signing, no store upload; CI deploys), how to mark a repository (`runner_requires`).

**US4 — devices.**

- `mobile/devices.py`: `lease(state_dir, slots) -> Lease` tries `fcntl.flock(LOCK_EX | LOCK_NB)` on `<state>/devices/slot-<n>.lock` for `n` in `1..slots`, falling back to a blocking lock on slot 1's file if all are busy (cannot happen while `slots` = worker slots; defensive). `prepare(lease, capabilities, profile, *, run) -> dict[str, str]` returns the variables: iOS → find `autop-ios-<n>` in `xcrun simctl list devices -j`, else `xcrun simctl create autop-ios-<n> <newest iPhone devicetype id> <newest iOS runtime id>` (from `simctl list devicetypes -j` / `runtimes -j`), value = UDID; Android → `avdmanager list avd -c` contains `autop-android-<n>`, else `avdmanager create avd -n autop-android-<n> -k "system-images;android-<api>;google_apis;<abi>" -d pixel_7` with `input="no\n"`. `release(lease, env, *, run)`: `xcrun simctl shutdown <udid>`, `xcrun simctl erase <udid>`, `adb -s emulator-<port> emu kill`; each failure logged; then unlock and close. `PROMPT` constant (below).
- `executor/runtime.py` `run_agent`: when `settings.mobile` is set and `flow in PUBLISHING_FLOWS`, lease before the child spawns, merge the variables into the child environment, append `devices.PROMPT` to the prompt, and release in the existing `finally`. Capabilities come from a `probe` result cached on the settings object by the worker (US5 refreshes it); before US5 lands, `run_agent` probes once per process and caches.

Prompt paragraph (FR-026), appended verbatim:

> Mobile devices: this job owns one iOS simulator and one Android virtual device, named in `AUTOP_IOS_SIMULATOR_UDID`, `AUTOP_ANDROID_AVD`, `AUTOP_ANDROID_EMULATOR_PORT` and `ANDROID_SERIAL` (a platform's variables are absent when this runner cannot serve it). Use only these devices. Boot them yourself, in the background and headless (`xcrun simctl boot "$AUTOP_IOS_SIMULATOR_UDID"`; `emulator -avd "$AUTOP_ANDROID_AVD" -port "$AUTOP_ANDROID_EMULATOR_PORT" -no-window -no-audio &`), and wait for them before running UI tests. Build debug or unsigned artefacts only (`flutter build apk --debug`, `flutter build ios --simulator`); never sign, archive for distribution or upload to a store: the repository's CI deploys.

**US5 — report.**

- `mobile/probe.py`: `inventory(report, profile, store, *, run) -> dict[str, str]` (FR-043), added beside US1's `Report.versions()` without changing it: `macos` (`sw_vers -productVersion`), `arch`, `flutter` and `dart` (the default SDK's `flutter --version --machine`: `frameworkVersion`, `dartSdkVersion`), `flutter_installed` (directory names of the Flutter store), `java`, `android_home`, `java_home`, `android_cmdline_tools` / `android_platform_tools` / `android_emulator` (`Pkg.Revision` in each component's `source.properties`), `android_platforms` (`platforms/android-N` → `N`), `android_build_tools` and `android_system_images` (directory names; images as `android-35/google_apis/arm64-v8a`), `xcode` (`xcodebuild -version`: `16.1 (16B40)`), `ios_runtimes` (available iOS runtimes' versions from `simctl list runtimes -j`), `cocoapods`. Lists are sorted newest first by numeric version and joined with `, `; each value is clipped to 200 characters; a failed read omits the key. `checks_map(report) -> dict[str, str]` gives `name → ok|missing`.
- `worker.py`: when `config.mobile` is set, run `probe` and `inventory` before the first register and every `MOBILE_PROBE_SECONDS = 600` inside `probe_due`; add `tools_ready`, `tool_checks` and `tool_versions` to the register body; set the existing "changed" path when any of the three differs from the last sent so `probe_due` re-registers and owes on failure. Store the report on the settings object for US4.
- `protocol.py`: history line `34 — register may carry tools_ready / tool_versions (control spec 087)`, `PROTOCOL_MAX = 34`. The base must already carry 33 (spec 079); US5 is blocked by atc#392 for that reason.

### Plane (atc)

**US6.** `atc/protocol.py`: line for 34, `PROTOCOL_MAX = 34`, `RUNNER_TOOLS = 34`. `atc/api/runner_v1.py` `RegisterBody`: `tools_ready: list[str] = []`, `tool_checks: dict[str, str] = {}`, `tool_versions: dict[str, str] = {}` (no pydantic length limits that would 422; the store bounds them); pass to `register` only when the negotiated version ≥ `RUNNER_TOOLS`, like `runtime_auth`. `atc/store/runners.py`: `TOOLS = ("mobile-android", "mobile-ios")`; `_bounded_tools(names, checks, versions)` keeps known names (order of `TOOLS`), the first 40 version items with `str` keys and values, `len(k) <= 40` and `len(v) <= 200`, and the first 20 checks with `len(k) <= 40` and a value of `ok` or `missing`; `Capability.tools`, `.tool_checks`, `.tool_versions`; the same three on `_Reported`; `_inventory` writes `tools`, `tool_checks`, `tool_versions` and mirrors them under `reported`; `_last_report` reads them; `_capability(...)` passes them through (no tools policy). `atc/store/project_runners.py`: the two recompute call sites keep reported tools; `Serving.tools`. `atc/api/v1_runners.py` `_runner`: `capabilities.tools`, `capabilities.tool_checks`, `capabilities.tool_versions`. The values are stored and returned as opaque bounded strings; the plane interprets only `tools`. `atc/api/v1_project_runners.py` `_serving`: `tools`. Regenerate `openapi.json`.

**US7.** `atc/projectconfig/__init__.py`: `"runner_requires"` in `PROJECT_KEYS`; `ProjectConfig.runner_requires: dict[str, tuple[str, ...]]`; parse through `keyed("runner_requires")` exactly like `read_repos` (list check, unknown names → problem `runner_requires['org/app']: unknown capability 'x'`), write-time `validate()` checks the repository is in the project as it does for `read_repos`. `atc/store/leases.py` `claim_next`: read `tools` from the inventory re-read (lines 231-243) into `runner_tools: list[str]`; add after the repository predicate (line 328):

```sql
AND (j.repo_id IS NULL OR j.kind = ANY(%s::text[])   -- exempt kinds
     OR jsonb_typeof(p.config->'runner_requires') IS DISTINCT FROM 'object'
     OR NOT EXISTS (
          SELECT 1 FROM jsonb_each(p.config->'runner_requires') e
          JOIN github_repos g ON g.id = j.repo_id
          WHERE lower(e.key) = lower(g.full_name)
            AND jsonb_typeof(e.value) = 'array'
            AND NOT (e.value <@ %s::jsonb)))           -- this runner's tools
```

Exempt kinds: `prepare_repo`, `reap_worktrees`, `authoring_turn`, `setup_turn` (a module constant next to the existing kind constants). `repo_keyed` (`projectconfig/schema.py:526`) keeps keys as written, so the match is case-insensitive on both sides; the test for S7.2 uses a key whose case differs from GitHub's name to pin it. A malformed stored value never blocks a claim (validation refuses it at write time). In the fallback-ordering subquery (lines 350-375) add the same containment against `c.inventory->'tools'` (`COALESCE(…, '[]'::jsonb)`). `atc/flows/pending_queue.py`: `_runners` also collects `tools`; `view()` loads the project's parsed `runner_requires`; `_job_waiting_on`, after the repository reason, returns `a runner with <missing, comma-separated> ready` when no online runner covering the repository has every required capability (missing = required minus the best-covering runner's tools; with no covering runner the repository reason already fired).

### Console (web)

**US8.** `src/api/types.ts`: `Runner.capabilities.tools?: string[]`, `tool_checks?: Record<string, 'ok' | 'missing'>`, `tool_versions?: Record<string, string>`; `ServingRunner.tools?: string[]`. New `src/components/RunnerMobileToolchain.tsx`, rendered by `src/pages/RunnerDetails.tsx` below the facts list only when `'tools' in caps`: heading "Mobile toolchain"; a line "Capabilities: mobile-android, mobile-ios" or "none reported"; a list of checks in the runner's order, each with the existing badge component (`ok` / `missing`); a two-column table of versions in this fixed order with these labels, then any other reported key under its raw name: `macos` macOS · `arch` Architecture · `xcode` Xcode · `ios_runtimes` iOS simulator runtimes · `cocoapods` CocoaPods · `flutter` Flutter (default) · `flutter_installed` Flutter versions installed · `dart` Dart · `java` Java · `android_cmdline_tools` Android command-line tools · `android_platform_tools` Android platform-tools · `android_emulator` Android emulator · `android_platforms` Android platforms (API) · `android_build_tools` Android build-tools · `android_system_images` Android system images · `android_home` Android SDK path · `java_home` Java home. A value containing `, ` renders as separate chips or lines. Styles in `src/styles/runners.css` (or the stylesheet the runner page already uses): the table wraps at 390 px. `src/components/ProjectRunners.tsx` line 109: append ` · <tools>` when `runner.tools?.length`. `src/pages/ProjectSettings.tsx`: add `'runner_requires'` to `CONFIG_KEYS`. `tests/support/mockApi.ts`: fixtures gain the fields for one runner; the `ServingRunner` mapping (line 1996) copies `tools`.

**US9 (follow-up, after the epic).** Only `src/components/Enrollment.tsx` and the stylesheet that holds the `/* Enrollment token */` rules (`src/App.css`). `EnrollmentPanel` gains `const [kind, setKind] = useState<'standard' | 'mobile'>(…)`, initial value `mobile` when `enrollment.capabilities?.tools?.some((t) => t.startsWith('mobile-'))`, else `standard`. A radio group labelled "Machine" (native `<fieldset>`/`<input type="radio">`, or the segmented control the console already uses elsewhere; no new dependency) sits under the token row. Constants beside `INSTALL_COMMAND`: `MOBILE_FLAGS = '--profile mobile --execution direct-host'`, `MOBILE_INSTALL_COMMAND` = `INSTALL_COMMAND`, then ` -s -- `, then `MOBILE_FLAGS`; the manual line is `autop runner setup --url `, `API_URL`, a space, `MOBILE_FLAGS`. `install.sh` already forwards its arguments to `autop runner setup` (`exec "$autop" runner setup --url "$API_URL" "$@"`), so no landing change. With `kind === 'standard'` the JSX below the choice is the existing JSX, untouched. With `mobile`:

- heading "On the Mac that will run jobs", then "Before you start (only you can do these)": Install Xcode from the App Store and open it once · Accept its licence: `sudo xcodebuild -license accept`, then `xcodebuild -runFirstLaunch` · Install an iOS simulator runtime (Xcode → Settings → Components) · Install Homebrew · Keep this user logged in (automatic login), so simulators can start.
- "Paste this, then paste the token when it asks. It shows what it will install (Flutter, a JDK, the Android SDK, CocoaPods) and asks once before installing." + the command + its copy button.
- `<details>` "Already have autop on this Mac?" with the manual line and its copy button, in place of the standard manual steps.
- "Afterwards": `autop runner doctor` lists what is ready · In the project's advanced configuration add the repository under `runner_requires`, last.
- a muted note: "Jobs run directly on this Mac, without the container sandbox. Builds are unsigned; signing and store uploads stay in your repository's CI."

The token stays where it is (D27): the choice is component state only. No API, type or route change; `RunnerNew.tsx` and `RunnerDetail.tsx` keep passing the same props, so both the add-runner page and Re-enroll get the choice.

## Contracts and consumers

| Contract | Change | Producer | Consumers |
|---|---|---|---|
| `POST /api/runner/v1/register` body | optional `tools_ready: string[]`, `tool_checks: {string: "ok"\|"missing"}`, `tool_versions: {string: string}` (keys of FR-043); read at negotiated ≥ 34 | runner US5 | atc US6 |
| Protocol range | 16..34 on both sides; nothing gated by `min_protocol` | atc US6, runner US5 | each other |
| `GET …/runners`, `GET …/runners/{id}` | `capabilities.tools`, `capabilities.tool_checks`, `capabilities.tool_versions` (additive) | atc US6 | web US8 |
| `GET …/projects/{id}/runners` | `tools` per serving runner (additive) | atc US6 | web US8 |
| `projects.config.runner_requires` | new repository-keyed key | Owner via console (web US8 allows the key) | atc US7 |
| `GET …/projects/{id}/queue` `waiting_on` | one more server-rendered reason | atc US7 | web (no change) |
| `runner.json` `mobile` | new optional object | runner US3 | runner US1, US2, US4, US5 |
| Job environment | `AUTOP_DEVICE_SLOT`, `AUTOP_IOS_SIMULATOR_UDID`, `AUTOP_ANDROID_AVD`, `AUTOP_ANDROID_EMULATOR_PORT`, `ANDROID_SERIAL`, `ANDROID_HOME`, `ANDROID_SDK_ROOT`, `JAVA_HOME` | runner US2, US4 | repositories' test scripts |

## Rollout

1. atc releases first (US6 then US7 on the integration branch; one release PR). A plane at 34 with runners at ≤ 33 negotiates the lower version and stores no tools; `runner_requires` is unset everywhere, so no claim changes.
2. runner releases next (US1 → US2 → US3 → US4 → US5 on the integration branch). US5 needs protocol 33 on its base (spec 079's runner release, epic atc#392).
3. web ships directly to `main` at any time: it renders nothing new until the plane returns the fields.
4. After the epic closes, US9 (web, standalone, blocked by the epic) adds the Mobile (macOS) choice to the enrollment panel; it ships to `main` on its own.
5. The owner then runs `autop runner setup --profile mobile --execution direct-host` on the Mac and sets `runner_requires` for the mobile repositories.

Setting `runner_requires` before a capable runner is online makes that repository's jobs wait with the queue reason; that is the intended safety, and INSTALL.md says to set it last.

## Quickstart (human verification, after the PRs open; never a job task)

1. On an Apple-silicon Mac with Xcode installed and licensed: `autop runner doctor` → every Android check `missing`, iOS checks `ok`.
2. `autop runner setup --profile mobile --execution direct-host` → review the plan, consent, accept the Android licences in the terminal; the summary lists both capabilities.
3. Console → runner page shows the "Mobile toolchain" section: both capabilities, ten checks `ok`, and every installed version (compare with `flutter --version`, `xcodebuild -version`, `sdkmanager --list_installed`) at 1280×900 and 390×844.
4. Add `"runner_requires": {"<org>/<flutter repo>": ["mobile-android", "mobile-ios"]}` in the project's advanced configuration; stop the mobile runner; queue a job → the queue shows `a runner with mobile-android, mobile-ios ready`; start the runner → it claims.
5. Run a job whose gates include `flutter test integration_test -d "$AUTOP_IOS_SIMULATOR_UDID"`; afterwards `xcrun simctl list devices` shows `autop-ios-1` shut down.
6. (US9) Console → Runners → New runner → create → choose "Mobile (macOS)": read the steps and paste the command on the Mac; check 1280×900 and 390×844.

## Risks

- **Homebrew cask names move** (`temurin@17`, `android-commandlinetools`): constants in one module; setup stops at the first failed argv with its last line and nothing is half-written to `runner.json`.
- **`avdmanager` prompts**: answered with `no` on stdin; a changed prompt fails creation, which S4.5 turns into a job without Android variables, not a failed job.
- **Review jobs route too** (Assumptions): a mobile runner without the review runtime leaves reviews waiting with the runtime reason; INSTALL.md says to log in every runtime the project routes to.
- **Long UI gates** against the job deadline: unchanged budgets; repositories declare heavy lanes `ci` in `.github/autop-gates.toml` (spec 059) when they do not fit.
