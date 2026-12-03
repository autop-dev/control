# Feature Specification: Mobile runner — a direct-host macOS profile for Flutter Android and iOS work

**Feature Branch**: `087-mobile-runner` (spec identifier; authoring on control main)
**Created**: 2026-11-27
**Status**: Ready for backlog. Direction decisions taken by the operator on 2026-11-27 (deploy, toolchain, routing, host); authoring defaults recorded in `DECISIONS.md`.
**Repositories**: `autop-dev/runner` (US1–US5), `autop-dev/atc` (US6–US7), `autop-dev/web` (US8, US9)
**Amended**: 2026-11-27, operator: "The dashboard should display the configuration with all versions installed on runner" → full inventory (FR-043), check states on the wire, a Mobile toolchain section in the console (US5, US6, US8; US1–US4 and US7 unchanged).
**Amended (2)**: 2026-11-27, operator: "add the Mobile (macOS) choice to the add-runner page" → US9 (FR-044–FR-047), a follow-up web issue outside the epic, started after the epic releases. US1–US8 are unchanged, so their pins stay valid.
**Input**: Operator request (2026-11-27): "Make special runner for mobile applications development, should contain everything needed for mobile apps development. Most probably it will be running on plain machine, not docker. Must have flutter (android, ios). When use this runner, it can run tests, UI tests, deploy, everything for mobile apps e2e." Survey: feature · P2 · not backwards-incompatible.

## Context

### What exists today (runner `49b5f5d`, atc `ff7a71d`, web `a6e874f`)

- **Direct-host mode** is a bare opt-in (`AUTOP_EXECUTION=direct-host`, `autop runner setup --execution direct-host`, launchd/systemd units). It installs nothing and checks only the agent CLIs.
- **Per-job toolchains** (`executor/toolchain.py`, R033) pin Node, Python and Go through `mise`. Nothing knows Flutter, Dart, Java, the Android SDK, Xcode, CocoaPods, simulators or emulators.
- **Routing** is by repository allowlist and agent runtime (`store/leases.py` `claim_next`). Tool capability probing and routing were deferred in spec 059 (P1, P4). A container runner whose policy covers a mobile repository claims its jobs and fails on a missing `flutter`.
- **Concurrent jobs** share the machine. Two jobs running UI tests would drive the same simulator or emulator. Spec 080's slot contract is not built.
- **No flow deploys.** The runner holds its runner credential and the provider CLI's own login, nothing else (constitution II).

### Operator decisions (2026-11-27)

1. **Deploy: build only, CI deploys.** Jobs build, test and run UI tests with debug or unsigned builds. Signed release builds and store uploads stay in the repository's CI. No signing or store credential is placed on, asked for or read by the runner.
2. **Toolchain: install what is scriptable, check the rest.** Setup installs Java, the Android command-line tools and SDK packages, CocoaPods and a default Flutter, with consent. Xcode, its licence and simulator runtimes need a person and are only checked. A doctor command reports every gap.
3. **Routing: capability routing on the plane.** The runner reports which mobile capabilities are ready; a repository is marked as requiring some; the claim hands that repository's jobs only to a runner that has them; the console shows why a job waits.
4. **Host: macOS only.** Linux and container mode are refused with a clear message.

## Glossary

- **Mobile profile**: a `mobile` block in `runner.json`, written by `autop runner setup --profile mobile`. A runner without it behaves exactly as today.
- **Check**: one read-only probe of the machine (`host`, `flutter`, `java`, `android-sdk`, `android-licences`, `android-emulator-image`, `xcode`, `xcode-first-launch`, `ios-runtime`, `cocoapods`), with a state `ok` or `missing`, what was found, and a remedy.
- **Capability**: a name the plane routes on. Exactly two exist: `mobile-android` (ready when `host`, `flutter`, `java`, `android-sdk`, `android-licences`, `android-emulator-image` are `ok`) and `mobile-ios` (ready when `host`, `flutter`, `xcode`, `xcode-first-launch`, `ios-runtime`, `cocoapods` are `ok`).
- **Flutter store**: `<state>/toolchains/flutter/<version>/`, one official Flutter SDK checkout per version.
- **Device slot**: a number `1..N`, `N` = the runner's `max_concurrent_jobs`, leased to one job at a time; it names one iOS simulator and one Android virtual device that belong to Autop.
- **Requirement**: the list of capabilities a repository needs, stored in the project configuration key `runner_requires`.

## User Scenarios & Testing *(mandatory)*

<a id="user-story-1"></a>
### User Story 1 — The owner sees what the machine can do for mobile work (Priority: P1, runner)

As a runner owner, I run `autop runner doctor` on my Mac and get one line per check with what was found or how to fix it, and which mobile capabilities are ready, so I know what is missing before any job fails on it.

**Why this priority**: every other runner story (setup, devices, capability report) decides from these checks; it is the foundation.

**Independent Test**: with a fake `run` and `which`, feed the probe a machine with everything, one with no Xcode, and a Linux host; assert the checks, the capabilities, the printed lines and the exit code.

**Acceptance Scenarios**:

1. **S1.1** **Given** macOS with Flutter, JDK 17, an Android SDK holding platform-tools, the emulator, one platform, one build-tools version, an accepted licence and one system image for the host architecture, **When** the probe runs, **Then** `mobile-android` is ready and each check's `found` names the version or path seen. [FR-001, FR-002]
2. **S1.2** **Given** the same machine with `xcode-select -p` inside an Xcode app, `xcodebuild -checkFirstLaunchStatus` exiting 0, at least one available iOS simulator runtime and CocoaPods, **Then** `mobile-ios` is ready too. [FR-001, FR-002]
3. **S1.3** **Given** `xcode-select -p` pointing at the Command Line Tools, or no accepted Xcode licence, or no iOS runtime, **Then** `mobile-ios` is not ready, `mobile-android` is unaffected, and the failing check's remedy names the exact step a person takes. [FR-002, FR-003]
4. **S1.4** **Given** a Linux host, **Then** the `host` check is `missing` with "the mobile profile supports macOS only", no capability is ready, and no other command is run. [FR-004]
5. **S1.5** **Given** a probe command that hangs past its timeout or exits non-zero, **Then** that check is `missing` with a one-line redacted reason and the remaining checks still run. [FR-005]
6. **S1.6** **When** `autop runner doctor` runs, **Then** it prints one line per check (`ok` or `missing`, name, found or remedy) and a final `Capabilities:` line; exits 0 when every check is `ok` and 1 otherwise; `--json` prints the same facts as one JSON object and nothing else. [FR-006]
7. **S1.7** **Given** a `runner.json` with a `mobile` block (`android_home`, `java_home`, `flutter`), **When** it is loaded, **Then** the paths and version are available to the probe and the job environment; an absent block means no mobile profile; a malformed block is refused at load with the offending key named. [FR-007]
8. **S1.8** **Given** any probe run, **Then** it reads no keychain, signing identity, provisioning profile or environment secret, and its output contains only tool names, versions and paths. [FR-008]

<a id="user-story-2"></a>
### User Story 2 — A mobile job gets the Flutter its repository pins and a working Android and Java environment (Priority: P2, runner)

As a repository maintainer, I pin the Flutter version in my repository, and every job on a mobile runner runs with exactly that SDK first on PATH and with `ANDROID_HOME` and `JAVA_HOME` set, so the job builds the way CI does.

**Independent Test**: with a fake `run`, call the toolchain step for worktrees carrying `.fvmrc`, `.tool-versions` and `mise.toml`; assert the clone argv, the store path, PATH order and the exported variables.

**Acceptance Scenarios**:

1. **S2.1** **Given** a mobile runner and a worktree whose `.fvmrc` says `{"flutter": "3.24.3"}`, **When** a job's environment is prepared, **Then** the SDK is cloned once from `https://github.com/flutter/flutter.git` at tag `3.24.3` into the Flutter store and its `bin` directory is first on the job's PATH. [FR-009, FR-010]
2. **S2.2** **Given** the version is already in the store, **Then** nothing is cloned and PATH is set the same way. [FR-010]
3. **S2.3** **Given** `.tool-versions` or `mise.toml` naming `flutter`, and no `.fvmrc`, **Then** that version is used; precedence is `.fvmrc`, `mise.toml`, `.tool-versions`. [FR-009]
4. **S2.4** **Given** a declaration that is not a plain `N.N.N` version (a channel name, a range, a URL, a path), **Then** it is ignored with a log line and the runner's default Flutter is used. [FR-011]
5. **S2.5** **Given** no declaration, **Then** the profile's default Flutter (`mobile.flutter`) is first on PATH. [FR-009]
6. **S2.6** **Given** the clone fails, **Then** the failure is logged, the partial directory is removed, and the job runs on the default Flutter rather than failing here. [FR-012]
7. **S2.7** **Given** two jobs needing the same new version at once, **Then** one clone runs and the other waits for it (the existing toolchain install lock). [FR-010]
8. **S2.8** **Given** a mobile runner, **Then** every job's environment carries `ANDROID_HOME`, `ANDROID_SDK_ROOT` and `JAVA_HOME` from the profile and the SDK's `platform-tools`, `emulator` and `cmdline-tools/latest/bin` on PATH. [FR-013]
9. **S2.9** **Given** a runner without the mobile profile, **Then** the job environment is byte-identical to today's, whatever the worktree declares. [FR-014]

<a id="user-story-3"></a>
### User Story 3 — Setup prepares a plain Mac for mobile jobs (Priority: P2, runner)

As a runner owner, I run `autop runner setup --profile mobile` on a Mac; it shows what it will install, installs it after I agree, tells me the steps only I can take, and leaves a runner that knows it is a mobile runner.

**Independent Test**: drive the wizard with a fake prompter, `run` and `which`; assert the printed plan, the argv run after consent, that nothing runs without it, and the written `runner.json`.

**Acceptance Scenarios**:

1. **S3.1** **Given** a Mac with Homebrew and none of the tools, **When** setup runs with `--profile mobile`, **Then** it prints the complete argv list (JDK 17, Android command-line tools, CocoaPods, the `sdkmanager` packages, the default Flutter clone) and runs it only after one consent; `--yes` consents without asking. [FR-015, FR-016]
2. **S3.2** **Given** consent is refused, **Then** nothing is installed or written and the commands are left printed for the owner. [FR-016]
3. **S3.3** **Given** no Homebrew, **Then** setup installs nothing, prints the commands, and exits with the prerequisite exit code. [FR-016]
4. **S3.4** **Given** the Android SDK licences are not accepted, **Then** setup runs `sdkmanager --licenses` attached to the owner's terminal and never answers it; with `--yes` or no terminal it skips the step and prints the command. [FR-017]
5. **S3.5** **Given** Xcode is absent, unlicensed or has no iOS runtime, **Then** setup prints the person-only steps, runs no `sudo` and no Xcode installer, and finishes with `mobile-android` only. [FR-018]
6. **S3.6** **Given** `--execution container`, or a host that is not macOS, with `--profile mobile`, **Then** setup stops before writing anything and says the mobile profile needs direct-host on macOS. [FR-019]
7. **S3.7** **When** setup finishes, **Then** `runner.json` carries the `mobile` block (`android_home`, `java_home`, `flutter`), the direct-host warning was shown, and the doctor's lines and ready capabilities are printed. [FR-020]
8. **S3.8** **Given** an existing mobile runner, **When** `setup --upgrade` (interactive or the helper's unattended one) rewrites `runner.json`, **Then** the `mobile` block is preserved unchanged. [FR-021]
9. **S3.9** **Given** `--flutter 3.24.3`, **Then** that version is the default; without the flag the default is the current stable named by Flutter's official macOS release index. [FR-020]

<a id="user-story-4"></a>
### User Story 4 — Each job gets its own simulator and emulator for UI tests (Priority: P2, runner)

As a repository maintainer, my UI tests read a simulator id and an emulator serial from the job environment, so two jobs on one Mac never drive the same device, and a job never finds another job's app or data on its device.

**Independent Test**: with a fake `run`, lease slots for two concurrent jobs; assert distinct slots and variables, the create argv on first use, the release argv after each outcome, and the prompt paragraph.

**Acceptance Scenarios**:

1. **S4.1** **Given** a mobile runner with both capabilities and `max_concurrent_jobs = 2`, **When** two gate-running jobs run at once, **Then** each holds a different device slot and its environment has `AUTOP_DEVICE_SLOT`, `AUTOP_IOS_SIMULATOR_UDID`, `AUTOP_ANDROID_AVD`, `AUTOP_ANDROID_EMULATOR_PORT` (`5554 + 2 × (slot − 1)`) and `ANDROID_SERIAL` (`emulator-<port>`). [FR-022, FR-023]
2. **S4.2** **Given** the slot's simulator `autop-ios-<slot>` or virtual device `autop-android-<slot>` does not exist, **Then** the runner creates it before the agent starts (newest available iPhone device type and iOS runtime; the installed system image), and reuses it afterwards. [FR-024]
3. **S4.3** **Given** only `mobile-android` is ready, **Then** the iOS variables are absent and no `simctl` command runs; the reverse holds for `mobile-ios` only. [FR-023]
4. **S4.4** **When** the job ends in any outcome (success, failure, timeout, cancel), **Then** the runner shuts down and erases the slot's simulator, kills the slot's emulator, and releases the slot; a failed cleanup command is logged and never changes the job's outcome. [FR-025]
5. **S4.5** **Given** device creation fails, **Then** the job still runs, without the variables of the platform that failed, and the failure is logged and reported as job activity. [FR-024]
6. **S4.6** **Given** a leased slot, **Then** the job's prompt gains one paragraph naming the variables, telling the agent to boot devices in the background and headless, to use only its own devices, to build debug or unsigned artefacts only, and never to sign or upload to a store. A job without a slot gets no such paragraph. [FR-026]
7. **S4.7** **Given** a review-only flow or a runner without the mobile profile, **Then** no slot is leased, no device command runs and the prompt is unchanged. [FR-022]
8. **S4.8** **Given** a runner process that died holding a slot, **When** it restarts, **Then** the slot is free again (the lease is an OS file lock, not a state file). [FR-022]

<a id="user-story-5"></a>
### User Story 5 — The runner tells the plane which mobile capabilities are ready (Priority: P2, runner)

As the operator, I want a mobile runner to report its ready capabilities when it registers and whenever they change, so the plane routes on what the machine can really do now.

**Independent Test**: with a fake client and probe, start the worker; assert the register body, the re-registration when a capability is lost, and that a runner without the profile sends nothing new.

**Acceptance Scenarios**:

1. **S5.1** **Given** a mobile runner, **When** it registers, **Then** the body carries `tools_ready` (the ready capability names), `tool_checks` (every check's name → `ok` or `missing`) and `tool_versions` (the full inventory of FR-043), and the runner's protocol range ends at 34. [FR-027, FR-028]
2. **S5.2** **Given** a capability becomes ready or stops being ready between probes, **Then** the worker registers again once with the new list; an unchanged probe registers nothing. [FR-029]
3. **S5.3** **Given** a runner without the mobile profile, **Then** its register body has neither key and the probe never runs. [FR-027]
4. **S5.4** **Given** the registration is refused by an unreachable plane, **Then** the change is owed and retried the way a login-state change is today. [FR-029]
5. **S5.5** **Given** a Mac with two Flutter versions in the store, three Android platforms, two build-tools versions and two iOS runtimes, **Then** `tool_versions` lists every one of them (lists comma-separated, newest first), with the Xcode version and build, Dart, Java, CocoaPods, each Android SDK component's revision, macOS version, architecture and the two configured paths; a value that cannot be read is omitted, never guessed. [FR-043]
6. **S5.6** **Given** only an installed version changed between probes (a new Flutter in the store, an Xcode update) while the ready set did not, **Then** the worker still registers again once. [FR-029]

<a id="user-story-6"></a>
### User Story 6 — The plane records a runner's reported capabilities (Priority: P1, atc)

As the operator, I want the plane to keep what each runner reports, bounded and validated, and return it with the runner, so routing and the console read one stored fact.

**Independent Test**: register through the runner API at protocol 34 and 33 with and without the keys; read the runner through the console API.

**Acceptance Scenarios**:

1. **S6.1** **Given** a register negotiated at 34 with `tools_ready: ["mobile-android", "mobile-ios"]`, `tool_checks` and `tool_versions`, **Then** the stored inventory holds them and the console's runner response returns `tools`, `tool_checks` and `tool_versions`, and the project-runner response returns `tools`. [FR-030, FR-032]
2. **S6.2** **Given** a capability name outside the known set, more than 10 names, more than 40 version keys, a key longer than 40 characters, a version value longer than 200 characters, more than 20 checks or a check state other than `ok` / `missing`, **Then** the offending entries are dropped, the rest is stored, and nothing is rejected. [FR-031]
3. **S6.3** **Given** a register negotiated below 34, or without the keys, **Then** the stored tools are empty, whatever the body says. [FR-030]
4. **S6.4** **Given** a runner that registered tools, **When** its policy is edited in the console, **Then** the recomputed inventory keeps the last reported tools. [FR-030]
5. **S6.5** **Given** a runner in another workspace, **Then** its tools are never returned; the route answers 404 as today. [FR-032]
6. **S6.6** **Given** the plane at protocol 16..34 and a runner at 16..33, **Then** they negotiate 33 and everything works as before. [FR-033]

<a id="user-story-7"></a>
### User Story 7 — A repository's jobs go only to a runner with the capabilities it requires (Priority: P2, atc)

As a project Owner, I mark a repository as requiring `mobile-ios` and `mobile-android`; its jobs then wait for a runner that reports both, instead of failing on a runner that cannot build them, and the queue says what they wait for.

**Independent Test**: with the store fixtures, queue jobs for a requiring repository and a plain one, claim from runners with and without the tools; read the queue view.

**Acceptance Scenarios**:

1. **S7.1** **Given** project config `runner_requires: {"org/app": ["mobile-ios", "mobile-android"]}`, **When** it is saved, **Then** it is accepted; an unknown capability name, a non-list value or a repository outside the project is a validation error naming the entry. [FR-034]
2. **S7.2** **Given** a queued job for `org/app` and a runner covering the repository with no tools, **When** that runner claims, **Then** it does not get the job; a runner reporting both capabilities does. [FR-035]
3. **S7.3** **Given** a runner reporting only `mobile-android` and a repository requiring both, **Then** the job is not claimed. [FR-035]
4. **S7.4** **Given** a repository with no requirement, **Then** claims behave exactly as today on every runner, mobile or not. [FR-036]
5. **S7.5** **Given** a `prepare_repo` or `reap_worktrees` job, a job without a repository, or an interactive turn, **Then** the requirement is not applied. [FR-037]
6. **S7.6** **Given** a job whose route has a runtime fallback, **Then** another online runner counts as "able to take it at the primary route" only when it also has the required capabilities. [FR-038]
7. **S7.7** **Given** a queued job that no online runner can take for lack of a capability, **Then** the project's queue shows `a runner with mobile-ios ready` (the missing names, comma-separated), ordered after the repository reason and before the runtime reason. [FR-039]
8. **S7.8** **Given** a runner that loses a capability and re-registers while a job is leased, **Then** the lease is untouched; only new claims see the change. [FR-035]
9. **S7.9** **Given** a requirement in another workspace's project, **Then** it never affects this workspace's claims. [FR-035]

<a id="user-story-8"></a>
### User Story 8 — The console shows a runner's mobile toolchain and accepts the requirement (Priority: P3, web)

As a workspace member, I see on a runner's page its whole mobile configuration: which capabilities are ready, the state of every check, and every installed version the runner reports; as an Owner I can save `runner_requires` in the project's advanced configuration.

**Independent Test**: Playwright against the production build with the mock API: a runner with tools, one without the fields, and a config save carrying `runner_requires`.

**Acceptance Scenarios**:

1. **S8.1** **Given** a runner whose capabilities carry `tools: ["mobile-android", "mobile-ios"]`, `tool_checks` and `tool_versions`, **Then** its page shows a "Mobile toolchain" section with the ready capabilities, one line per check with an `ok` or `missing` badge, and a table with one row per reported version under a readable label (plan §US8); every reported key is shown, an unknown key under its raw name, and comma-separated lists as separate values. [FR-040]
2. **S8.2** **Given** `tools: []`, **Then** the capabilities line reads "none reported" and the checks and versions still show, so the owner sees what is missing. [FR-040]
3. **S8.3** **Given** a response without the `tools` field (an older plane, or a runner that is not a mobile runner and reports nothing), **Then** the section does not render and the page is unchanged. [FR-042]
4. **S8.4** **Given** the project Runners panel and a serving runner with tools, **Then** its line lists them after the runtimes; without the field the line is unchanged. [FR-040, FR-042]
5. **S8.5** **Given** an Owner saving advanced configuration containing `runner_requires`, **Then** the key is accepted by the editor and sent in the PATCH body; a server validation error is shown as for any other key. [FR-041]
6. **S8.6** **Given** the section at 390 px width, **Then** the versions table wraps without horizontal page scroll. [FR-040]

<a id="user-story-9"></a>
### User Story 9 — The add-runner page offers the Mobile (macOS) setup (Priority: P3, web, follow-up outside the epic)

As a workspace Owner who has just created a runner, I choose "Mobile (macOS)" on the enrollment step and get the command and the person-only steps for a mobile runner, instead of finding the flags in the documentation.

**Independent Test**: Playwright against the production build with the mock API: create a runner, switch the choice, read the panel; re-enroll a runner that reports a mobile capability.

**Acceptance Scenarios**:

1. **S9.1** **Given** the enrollment panel after creating a runner, **Then** it shows a "Machine" choice with "Standard" (selected) and "Mobile (macOS)", and with "Standard" selected the rest of the panel is exactly what it is today (same command, same manual steps). [FR-044]
2. **S9.2** **Given** "Mobile (macOS)" is selected, **Then** the command is `curl -fsSL https://autop.dev/install.sh | sh -s -- --profile mobile --execution direct-host`, its copy button copies that text, and the standard manual-install steps (which describe a `runner.json` without the mobile block) are replaced by one line for a machine that already has `autop`: `autop runner setup --url <API URL> --profile mobile --execution direct-host`. [FR-045]
3. **S9.3** **Given** "Mobile (macOS)" is selected, **Then** the panel lists, before the command, what only a person can do on the Mac (Xcode installed and opened once; `sudo xcodebuild -license accept` and `xcodebuild -runFirstLaunch`; an iOS simulator runtime; Homebrew; the runner's user stays logged in) and, after it, what follows (`autop runner doctor` shows what is ready; add the repository under `runner_requires` in the project's advanced configuration last), and states that jobs run on the Mac itself without the container sandbox and that builds are unsigned, store uploads staying in the repository's CI. [FR-046]
4. **S9.4** **Given** either selection, **Then** no command or copy button contains the enrollment token, the choice sends no request, and it is not written to storage or the URL. [FR-047]
5. **S9.5** **Given** a re-enrollment of a runner whose capabilities carry a `tools` entry starting with `mobile-`, **Then** "Mobile (macOS)" is preselected; for any other runner, and for a new one, "Standard" is. [FR-044]
6. **S9.6** **Given** the mobile selection at 390 px width, **Then** the command wraps or scrolls inside its own block and the page has no horizontal scroll. [FR-045]

### Edge Cases

- The Mac is logged out: simulators need a logged-in user session. The launchd unit is a per-user LaunchAgent; INSTALL.md says the runner user must stay logged in (automatic login). The probe does not detect this; a simulator boot fails inside the job with Apple's own message.
- An Intel Mac: the emulator image architecture follows the host (`x86_64`); Flutter still supports it. The checks use the host architecture, never a constant.
- Xcode is updated and its licence resets: the next probe drops `mobile-ios`, the worker re-registers, and iOS-requiring jobs wait with the queue reason until a person accepts the licence.
- A repository requires a capability no runner has: its jobs wait indefinitely with the queue reason; nothing escalates (the existing behaviour for a missing repository or runtime).
- The owner raises `max_concurrent_jobs`: the next job on a new slot creates that slot's devices on first use.
- Disk: one Flutter SDK is about 2 GB with its caches, one emulator image about 1.5 GB; INSTALL.md states it. Store pruning is out of scope.

## Requirements *(mandatory)*

### Functional Requirements

**Probe and doctor (runner, US1)**

- **FR-001**: The runner MUST provide a read-only mobile probe returning the ten checks of the Glossary, each with `ok` or `missing`, `found` and `remedy`.
- **FR-002**: The probe MUST derive `mobile-android` and `mobile-ios` exactly as the Glossary defines; the two are independent.
- **FR-003**: Every `missing` check MUST carry a remedy naming the concrete command or person-only step.
- **FR-004**: On a host that is not macOS the probe MUST fail the `host` check and run no other command.
- **FR-005**: Every probe command MUST run with a timeout (20 s); a timeout, a non-zero exit or a missing binary makes that check `missing` and never raises.
- **FR-006**: `autop runner doctor` MUST print the checks and capabilities, support `--json`, and exit 0 only when every check is `ok`.
- **FR-007**: `runner.json` MAY carry a `mobile` object with `android_home` (absolute path), `java_home` (absolute path) and `flutter` (`N.N.N`); the loader MUST validate it and refuse a malformed one.
- **FR-008**: The probe MUST NOT read or print credentials, signing identities, provisioning profiles or environment values.

**Flutter and job environment (runner, US2)**

- **FR-009**: On a mobile runner the job's Flutter version MUST be the first valid declaration among `.fvmrc` (`flutter`), `mise.toml` (`tools.flutter`), `.tool-versions` (`flutter`), else `mobile.flutter`.
- **FR-010**: A missing version MUST be fetched with `git clone --depth 1 --branch <version> https://github.com/flutter/flutter.git` into the Flutter store under the existing toolchain install lock, then initialised once with `flutter --version` (analytics suppressed). No other source is ever used.
- **FR-011**: A declaration that does not match `^\d+\.\d+\.\d+$` MUST be ignored.
- **FR-012**: A failed fetch MUST remove the partial directory and leave the job on the default Flutter.
- **FR-013**: On a mobile runner every job MUST get `ANDROID_HOME`, `ANDROID_SDK_ROOT`, `JAVA_HOME` and the three SDK tool directories on PATH.
- **FR-014**: Without the mobile profile the job environment MUST be unchanged.

**Setup (runner, US3)**

- **FR-015**: `autop runner setup --profile mobile` MUST run the probe and plan an install for each scriptable missing check: JDK 17, Android command-line tools, CocoaPods (Homebrew), the SDK packages `platform-tools`, `emulator`, one platform, one build-tools version and one `google_apis` system image for the host architecture (`sdkmanager`), and the default Flutter (FR-010).
- **FR-016**: Setup MUST print the full plan and run it only after consent (`--yes` consents); without Homebrew it MUST print and exit with the prerequisite code; no planned argv starts with `sudo`.
- **FR-017**: Setup MUST NOT accept a licence for the owner: `sdkmanager --licenses` runs attached to the terminal or is skipped and printed.
- **FR-018**: Xcode, its licence, first-launch components and iOS runtimes MUST only be checked; their person-only steps are printed.
- **FR-019**: `--profile mobile` MUST be refused with container execution or off macOS, before any write.
- **FR-020**: Setup MUST write the `mobile` block, default the Flutter version to `--flutter` or the current stable of Flutter's official macOS release index, and end with the doctor's output.
- **FR-021**: Every rewrite of `runner.json` by setup or upgrade MUST preserve an existing `mobile` block.

**Devices (runner, US4)**

- **FR-022**: On a mobile runner each gate-running flow (the runner's publishing flows) MUST lease one device slot for the run through an OS file lock under `<state>/devices/`; other flows and runners lease nothing.
- **FR-023**: The leased job's environment MUST carry the variables of S4.1, each platform's only when its capability is ready.
- **FR-024**: The slot's simulator and virtual device MUST be created on first use and reused; a creation failure removes that platform's variables and never fails the job.
- **FR-025**: After the run, in every outcome, the runner MUST shut down and erase the slot's simulator, kill the slot's emulator and release the lock; cleanup failures are logged only.
- **FR-026**: A leased job's prompt MUST gain the paragraph of S4.6 (text in plan.md); no other prompt text changes.

**Capability report (runner, US5)**

- **FR-027**: A mobile runner's register body MUST carry `tools_ready`, `tool_checks` and `tool_versions`; other runners MUST NOT send them.
- **FR-028**: The runner's `PROTOCOL_MAX` MUST become 34 with a history line naming this spec.
- **FR-029**: The worker MUST re-probe on an interval (600 s) and re-register only when the ready set, a check state or a reported version changed, with the existing owed-registration retry.
- **FR-043**: `tool_versions` MUST be the full inventory of what is installed, read from the machine and never from configuration alone: `macos`, `arch`, `flutter`, `flutter_installed`, `dart`, `java`, `android_home`, `java_home`, `android_cmdline_tools`, `android_platform_tools`, `android_emulator`, `android_platforms`, `android_build_tools`, `android_system_images`, `xcode`, `ios_runtimes`, `cocoapods`. Lists are comma-separated, newest first; an unreadable value is omitted. It carries tool names, versions and the two configured paths only (FR-008 applies).

**Plane storage (atc, US6)**

- **FR-030**: At a negotiated protocol of 34 or more, register MUST store the reported tools and versions in the runner's capability inventory and its last report; below 34 they are empty. A policy edit keeps them.
- **FR-031**: The plane MUST keep only capability names in the known set (`mobile-android`, `mobile-ios`), at most 10; at most 40 version entries with keys of at most 40 and values of at most 200 characters; at most 20 checks whose state is `ok` or `missing`; dropping the rest without rejecting the registration.
- **FR-032**: The console's runner response (`capabilities.tools`, `capabilities.tool_checks`, `capabilities.tool_versions`) and project-runner response (`tools`) MUST return them, workspace-scoped as today.
- **FR-033**: The plane's `PROTOCOL_MAX` MUST become 34 with `RUNNER_TOOLS = 34`; no job gains a `min_protocol` from this feature.

**Routing (atc, US7)**

- **FR-034**: Project config MUST accept `runner_requires`, a repository-keyed map to a list of known capability names, validated like the other repository-keyed keys.
- **FR-035**: The claim MUST offer a job with a repository only to a runner whose stored tools contain every capability the job's project requires for that repository, read inside the claim transaction, workspace- and project-scoped.
- **FR-036**: A repository without a requirement MUST route exactly as today.
- **FR-037**: `prepare_repo`, `reap_worktrees`, jobs without a repository and interactive turns MUST be exempt.
- **FR-038**: The fallback-ordering check for other online runners MUST apply the same requirement.
- **FR-039**: The queue view MUST give the waiting reason of S7.7.

**Console (web, US8)**

- **FR-040**: The runner page MUST show the complete reported mobile configuration (capabilities, every check, every version) and the project Runners panel the capabilities, as S8.1, S8.2, S8.4 and S8.6 say.
- **FR-041**: The advanced configuration editor MUST accept the `runner_requires` key.
- **FR-042**: Everything new MUST render only when the response carries the field.

**Console add-runner page (web, US9)**

- **FR-044**: The enrollment panel MUST offer the "Standard" / "Mobile (macOS)" choice, default as S9.1 and S9.5 say, and leave the standard content unchanged.
- **FR-045**: The mobile selection MUST show and copy the commands of S9.2 and stay within the page width.
- **FR-046**: The mobile selection MUST show the person-only steps, the follow-up steps and the two statements of S9.3.
- **FR-047**: The choice MUST be display-only: no request, no storage, and the token in no command.

### Key Entities

- **Mobile profile** (`runner.json` → `mobile`): `android_home`, `java_home`, `flutter`.
- **Check**: `name`, `ok`, `found`, `remedy`.
- **Runner tools** (plane, in `runner_capabilities.inventory`): `tools` (list), `tool_checks` (map), `tool_versions` (map), mirrored under `reported`.
- **Requirement** (plane, `projects.config.runner_requires`): repository full name → capability list.
- **Device slot** (runner, `<state>/devices/slot-<n>.lock`): simulator `autop-ios-<n>`, virtual device `autop-android-<n>`, port `5554 + 2(n−1)`.

## Success Criteria *(mandatory)*

- **SC-001**: On a prepared Mac, a job for a Flutter repository runs `flutter test`, a debug Android build and a simulator iOS build with no tool installed by the agent.
- **SC-002**: Two concurrent jobs' UI tests never address the same simulator or emulator.
- **SC-003**: A repository marked as requiring a mobile capability has zero jobs claimed by a runner that does not report it.
- **SC-004**: An owner learns every missing prerequisite from one doctor run, each with its fix, and sees the same check states and every installed version on the runner's console page without opening the machine.
- **SC-005**: Runners and projects that do not use the feature behave exactly as before: same job environment, same claims, same console pages.
- **SC-006**: No signing or store credential is requested, read, stored or transmitted anywhere in the feature.

## Out of Scope

- Signed release builds, TestFlight or Play uploads, fastlane lanes, any deploy flow, any signing or store credential on the runner (operator decision 1; CI deploys).
- Installing Xcode, accepting its licence or downloading simulator runtimes.
- Linux hosts, container execution, physical devices, device farms.
- React Native, native-only or Kotlin Multiplatform toolchains beyond what the same machine tools already allow; only Flutter is provisioned per repository.
- Detecting a mobile repository automatically; the requirement is declared by the Owner.
- A typed console form for the requirement; it is a key in advanced configuration, like the other repository-keyed keys.
- Pruning the Flutter store or emulator images; a general per-slot port contract (spec 080).

## Assumptions

- Homebrew is the supported installer on macOS, as it is for the container engine today (`setup/engine_install.py`).
- The runner user stays logged in on the Mac so simulators can boot.
- Every job kind for a requiring repository, reviews included, routes to a capable runner, so that runner must offer the runtimes the project's routes use.
- UI-test gates fit the existing job deadline; this feature raises no timeout.
- US9 starts only after the epic has closed, so the flags its command names exist in the published runner and `Runner.capabilities.tools` is typed in the console.
- The runner's release of spec 079 (protocol 33) lands before US5; US5 is blocked by that epic (atc#392).
