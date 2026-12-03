# Decisions — 087 mobile runner

## 2026-11-27 — Build only; CI deploys (operator)

Jobs build, test and run UI tests with debug or unsigned artefacts. Signed
builds and store uploads stay in each repository's CI; the runner gets no
signing or store credential. Rejected: a signed build as a job gate with the
owner's keychain (a new credential on the runner, against constitution II),
and a post-merge deploy flow (new flow, protocol and console surface).

## 2026-11-27 — Install what is scriptable, check the rest (operator)

Setup installs JDK 17, the Android command-line tools and SDK packages,
CocoaPods and a default Flutter after consent; Xcode, its licence and iOS
runtimes are only checked. Rejected: check-only (every owner repeats the same
manual list) and driving the Xcode installation (fragile, touches the owner's
Apple ID).

## 2026-11-27 — Capability routing on the plane (operator)

The runner reports `mobile-android` / `mobile-ios`, a repository declares what
it requires, the claim enforces it. Rejected: routing by hand with the
Allowed-projects policy, which leaves any all-repositories runner free to claim
a mobile job and fail it. This builds the narrow part of spec 059's deferred
P1/P4 for two named capabilities; it is not a general capability framework.

## 2026-11-27 — macOS only (operator)

One Mac serves Android and iOS. Rejected for now: Linux for Android only.

## 2026-11-27 — Priority P2, simulators and emulators only (operator default, stated at intake)

## 2026-11-27 — The requirement is a project config key, not a repository file (authoring default)

`runner_requires` sits with the other repository-keyed keys in
`projects.config`, so the claim reads it from the project row it already
joins, with no migration. Rejected: `.github/autop-gates.toml` (the plane
would have to fetch and cache a repository file before every claim; the plane
never clones) and a new table (no need for per-row audit beyond the existing
project-config audit).

## 2026-11-27 — Every job kind of a requiring repository routes to a capable runner (authoring default)

Reviews check out the head and may run the same tools, and "implement goes to
the Mac, its fixes go elsewhere" would fail in the same way as today.
Maintenance kinds and interactive turns are exempt. Rejected: implement-only
routing.

## 2026-11-27 — Flutter comes from the official git repository, not a version manager (authoring default)

`git clone --branch <version>` of `flutter/flutter` is an official install
path and needs no third-party plugin. The toolchain step passes only core
tools to `mise` by design (R033), and Flutter is not a core tool. Rejected:
a `mise`/asdf plugin or `fvm` (third-party code run with the job's rights);
their declaration files (`.fvmrc`, `.tool-versions`, `mise.toml`) are still
read. Only plain `N.N.N` versions are honoured.

## 2026-11-27 — Autop never accepts a licence for the owner (authoring default)

`sdkmanager --licenses` runs attached to the owner's terminal; Xcode's licence
is a printed step. Rejected: piping `yes`, which accepts legal terms on a
person's behalf.

## 2026-11-27 — Devices are leased per job by an OS file lock; the agent boots them (authoring default)

Spec 080's slot contract is not built, so this feature leases its own device
slot. The runner creates and cleans devices; booting stays with the job, so
jobs that run no UI test pay nothing. The lock is not a state authority
(constitution III): it dies with the process. Rejected: booting both devices
for every job (minutes and gigabytes per job), and one shared device with
serialised jobs (halves a two-slot runner).

## 2026-11-27 — One prompt paragraph for leased jobs (authoring default; constitution V)

Gate-running flows on a mobile runner get one appended paragraph naming the
device variables and the no-signing rule. Without it the agent cannot know the
devices exist and improvises (the class spec 059 describes). No other prompt
text changes; jobs elsewhere are byte-identical.

## 2026-11-27 — Protocol 34, plane first (authoring default)

Register gains two optional keys, a wire change, so both ranges move to 34
(constitution V). The plane reads the keys only at a negotiated 34; nothing is
gated by `min_protocol`. The runner story waits for spec 079's runner release
so that a runner claiming 34 also implements 33.

## 2026-11-27 — Console requirement editing stays in advanced configuration (authoring default)

Every repository-keyed setting is edited there today; `ProjectSettings.tsx`
is 988 lines. Rejected: a typed per-repository form in this feature.

## 2026-11-27 — The console shows the whole mobile configuration (operator, amendment)

Operator: "The dashboard should display the configuration with all versions
installed on runner." The runner reports a full inventory read from the
machine (every Flutter in the store, Dart, Java, each Android SDK component,
platforms, build-tools, system images, Xcode and build, iOS runtimes,
CocoaPods, macOS, architecture, the two configured paths) and every check's
state; the runner page shows all of it in a Mobile toolchain section.
Rejected: the first draft's five summary versions (not what is installed),
and sending remedies to the plane (the doctor on the machine has them; the
console shows the state). The plane stores the values as bounded opaque
strings and interprets only the capability names. The inventory lives in the
capability-report story so the probe story, already in progress when this was
amended, keeps its scope.

## 2026-11-27 — Xcode stays a checked, person-installed prerequisite (operator, confirmed)

Asked whether Xcode and the tools are installed under Autop's control: the
scriptable tools are, after consent; Xcode is not (Apple ID, licence). Its
version and state are reported and shown instead.

## 2026-11-27 — The add-runner page gets a Mobile (macOS) choice, as a follow-up outside the epic (operator, amendment 2)

Operator: "add the Mobile (macOS) choice to the add-runner page". The choice
lives in the enrollment panel, so the add-runner page and Re-enroll both get
it; it only changes the instructions shown (the installer already forwards
`--profile mobile --execution direct-host` to setup). It is display-only:
nothing is stored on the plane, and the token stays out of every command
(D27). Filed as a standalone web issue blocked by the epic. Rejected: a ninth
epic story (a second web story would turn web into an integration repository
and hold US8's console section until the epic releases); folding it into US8
(US8 ships to `main` before the runner release, and would then show a command
the published runner refuses); a `kind` field on the runner record (a plane
and wire change for a value the runner already reports as capabilities).
US1–US8 text is unchanged, so the existing issues keep their pin.
