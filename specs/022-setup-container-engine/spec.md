# Feature Specification: A setup wizard that shows what it asks, keeps the engine to one visible root, proves it, and installs an engine when there is none

**Feature Branch**: `022-setup-container-engine` (feature identifier; author on control main)
**Created**: 2026-10-08
**Status**: Ready
**Input**: Operator report of 2026-10-08 from a fresh macOS account (`alice`, a Mac mini) running `curl -fsSL https://autop.dev/install.sh | sh` (runner 0.1.0): the wizard appeared to hang after `Checked: platform darwin/arm64, not root, docker 29.5.2, compose 5.2.0.`, then echoed the pasted enrollment token in clear, typed every answer on the line after its question, showed nothing during the image pull, failed at enrollment with `invalid mount config for type "bind": bind source path does not exist: /Users/alice/.gitconfig`, printed a resume hint whose command (`autop runner setup`) then failed with `setup: pass --url or set AUTOP_URL`, and on the second attempt failed with `config /home/autop/.autop/runner.json: config file not found` from inside the container. Operator requests: "We should add Colima and docker installation in the script … They should match. If Colima is already installed we should propose the right folder in the some of the mount. Check all corner cases." and, after diagnosis: "I don't want expose User's dir" — never require the home directory to be mounted into the engine.

## Context

`autop runner setup` (`runner/autop_runner/setup/wizard.py`) is the interactive install the public one-liner hands over to (D67). Its questions go through `setup/prompts.py`, bound to `/dev/tty` so the piped form stays interactive; its `docker` calls go through `setup/container.py`; its preflight (`setup/preflight.py`) reads only; its file shapes come from `setup/layout.py` and `setup/templates/compose.yml.tmpl`. The design record (`docs/platform-baseline/installer.md`) says the token is read at a hidden prompt, the image "is pulled here, with progress", and every failure names what failed, where the manual equivalent is, and how to resume.

The operator's first run, transcribed with the token redacted:

```
Installing the autop command with uv…
Checked: platform darwin/arm64, not root, docker 29.5.2, compose 5.2.0.
autop_enroll_<REDACTED — echoed in clear, no prompt shown before it>
Installing runner macmini-1: repos autop-dev/atc, autop-dev/control, autop-dev/landing, autop-dev/runner, autop-dev/web, runtimes claude, codex, 5 job(s) at a time.
Directory holding your clones [~/autop/repos]:
<empty line typed — answer on the line after the question>
5 repositories not cloned yet (...); Autop clones them into /Users/alice/autop/repos after the runner registers.
Run `claude setup-token` now to create the agent login? [Y/n]:
Y
Wrote /Users/alice/.config/autop/agent.env (0600). ...
Wrote /Users/alice/.autop/container/runner.json (0600).
Wrote /Users/alice/.autop/container/compose.yml, pinned to ghcr.io/autop-dev/runner@sha256:a99f6151...
setup: enrollment failed: Error response from daemon: invalid mount config for type "bind": bind source path does not exist: /Users/alice/.gitconfig
```

What the code and the machine show (research.md R1–R6):

1. **The secret prompt is invisible and echoes.** `Prompter.secret()` takes its "tests inject a reader" branch whenever `self.reader` is set — and `Prompter.open()` sets `reader=open("/dev/tty")` on every real interactive run. The production path never reaches `getpass`, so the question is never printed and the token is read with terminal echo on. The existing tests inject a reader too, so they never exercise the real path. The operator reused the echoed token on the second run, which is exactly the exposure the hidden prompt exists to prevent.
2. **Questions end with a newline.** `ask()`/`confirm()` print through `say()`, which appends a newline, so the answer lands on the next line.
3. **Long steps are silent.** `container._run` captures everything (`capture_output=True`) so that a failure can report the child's last meaningful line; the first pull of the ~1 GB image, compose up, enrollment, the 90 s registration wait and a drain (up to 65 min) therefore show nothing.
4. **The resume hint is not runnable.** `RESUME` says "run `autop runner setup` again", but `install.sh` always passes `--url https://api.autop.dev` and a direct re-run has none; `runner.json` does not record the plane URL, the credential file does (`credstore.Credential.url`), and the wizard reads neither for it.
5. **The engine could not see the bound host paths, and the wizard found out last.** The Mac mini's engine is Colima (`docker context ls` → `colima *` at `unix:///Users/alice/.colima/default/docker.sock`; `docker info` → "Ubuntu 24.04.4 LTS | colima"), `vmType: vz`, `mountType: virtiofs`, mounts `/Users/alice/Projects` and `~/autop` only — not `~`. The rendered compose file binds `~/.autop/container` (state: config, credential, `agent-home/`), the clones directory, and `~/.gitconfig` as a single-file bind with `create_host_path: false`; `agent.env` is a compose `env_file`, read on the host, and needs no engine visibility. Preflight checks only that `docker` and Compose answer; the host-side `gitconfig.exists()` passed; the failure surfaced at enrollment after `runner.json` and `compose.yml` were written.
6. **Failed binds leave phantom paths in the VM.** When a bind source is outside the VM's mounts, dockerd creates it inside the VM: `/Users/alice/.autop/container` now exists there as a root-owned directory holding only an empty `agent-home`, and an ad-hoc `docker run -v $HOME/.gitconfig:/x` created a *directory* `/Users/alice/.gitconfig` in the VM. The second run therefore got past the gitconfig bind (it bound the phantom directory) and failed with `config file not found: /home/autop/.autop/runner.json` — a message from inside the container, far from the cause. Existence is not evidence; only a round trip is.

The operator's decisions turn the fix into an epic in `autop-dev/runner`: the container install gets **one engine-visible root** (default `~/autop`, where the default clones directory already lives) holding the runner state and a wizard-rendered identity-only gitconfig, so the home directory is never mounted; the wizard proves that root with a marker round trip as the compose user before it asks for the token; an installed Colima is aligned with consent (only the root is proposed as a mount, or the root is offered inside an existing writable mount); and a machine with no engine gets Colima installed on macOS with consent, or the exact commands on Linux. The operator's current workaround (`HOME=~/autop autop runner setup --url … --repos-dir ~/autop/repos` with a hand-written identity-only `~/autop/.gitconfig`) becomes unnecessary.

## Clarifications

### Session 2026-10-08

- Operator decision: **never require exposing the user's home directory to the container engine.** Rejected: adding `~` to Colima's mounts (Colima's default when `mounts:` is empty). Consequence: one engine-visible root (`--home`, default `~/autop`) holds `runner/` (state: config, credential, compose file, `agent-home/`, rendered `gitconfig`) and `repos/` (default clones); the identity is rendered from the user's effective git configuration (`user.name`, `user.email`), which also fixes XDG-only configurations and stops credential helpers and includes from reaching the container; `agent.env` stays at `~/.config/autop/agent.env` (host-side `env_file`).
- Operator decision: the installer installs Colima (plus the Docker CLI and the Compose plugin, via Homebrew) on macOS when no engine is present; `install.sh` stays engine-agnostic (D67), so the install logic lives in the wizard. Rejected: shell logic in `install.sh`.
- Operator decision: when Colima is already installed, the wizard reads its profile's mounts and *proposes* — only the root as a writable mount, or the root inside an existing writable mount — and never edits or restarts an engine without consent.
- Operator observations accepted as scope: the question-then-newline formatting (two lines), the non-runnable resume hint, and the translation of the in-container "config file not found" into its cause.
- Inferred, stated for veto (recorded in `DECISIONS.md` F022-1…F022-14): hidden input is read with `termios` on the prompter's own terminal (testable with a pseudo-terminal), not `getpass`; `--yes` output is plain lines even on a terminal; `docker pull` streams its own progress on a terminal while every other long step shows an elapsed-time indicator; a re-run without `--url` reuses the URL recorded in an existing credential file and the resume hint carries `--url`; existing installs at `~/.autop/container` are migrated to `<home>/runner` on the next setup run after a drain, automatically and with a printed line; the identity file is re-rendered on every setup run; the mount probe runs the runner image itself (already pulled; Docker Hub's anonymous pull limit is 100 per 6 h per address) as the compose user, reading a random 0600 marker and writing a file back; the clones-directory question and the image pull move before the token so a probe failure costs no token; preflight's "nothing is written" narrows to "no configuration file is written" (the root's directories are created for the probe, exactly as the write step creates them today); Podman's Docker emulation is refused with a named reason; on Linux the wizard never runs `sudo` — it prints the exact commands and exits 3; `--yes` never installs software unless `--install-engine` is passed; a new Colima is started with `--vm-type vz --mount-type virtiofs` on macOS 13+ and the root (not `~`) writable; recommended VM resources derive from the plan's jobs-at-a-time by a documented rule and are only ever applied with consent.
- Inferred: scope is `autop-dev/runner` only; no protocol, plane, console, landing or `install.sh` change; `install.sh` already binds prompts to `/dev/tty` and `exec`s `autop runner setup --url …` with stdout on the terminal.
- Inferred: customer-facing text names Colima as "open source, installed with Homebrew" and uses Docker Desktop, OrbStack or Rancher Desktop whenever one is already running; it makes no statement about any vendor's licence terms (the operator's framing is recorded in `DECISIONS.md` for confirmation, not in product text).

No `[NEEDS CLARIFICATION]` markers remain.

## User Scenarios & Testing

<a id="user-story-1"></a>

### User Story 1 - Every question is visible, the token is hidden, long steps show progress, and the resume hint runs (Priority: P1)

As an operator installing a runner from a terminal, I want to see each question before I answer it on the same line, to have the enrollment token (and any pasted agent credential) hidden while I type it, to see live progress during the image pull, the drain, enrollment, start and registration wait — with a clear ✓/✗ line when each finishes — and, when something fails, a resume command I can paste as is, so that the installer never looks hung, never exposes a secret in my terminal or scrollback, and never sends me to a command that fails for lack of `--url`.

**Why this priority**: The observed run exposed a single-use credential on screen (and the operator reused it from the screen), looked frozen for over a minute, and ended with a hint whose command failed. Nothing else in the epic can be verified by hand until the wizard's own output is trustworthy; the elapsed-time step indicator is reused by every later story.
**Independent Test**: On a terminal, run `autop runner setup --url https://api.autop.dev` with no engine state: the `Enrollment token:` question appears, typed characters do not, the answer line is followed by a newline, and the pull shows Docker's own progress ending in a ✓ line with elapsed seconds. Run the same with `--yes` piped through `cat`: plain start/finish lines, no control characters. Make enrollment fail: the last line is a complete `autop runner setup --url https://api.autop.dev` command. Unit tests prove the terminal behaviour with a pseudo-terminal and the step lines with scripted fakes.

**Acceptance Scenarios**:

1. **Given** the wizard runs on a terminal and needs the enrollment token, **When** it asks, **Then** `Enrollment token: ` is shown before any input is read, the characters typed are not shown, a newline follows the operator's Enter, terminal echo is restored afterwards (also when the read is interrupted), and the token appears nowhere in what the wizard prints. [FR-001, FR-002]
2. **Given** a question with a default (for example the clones directory) on a terminal, **When** it is asked, **Then** the question and `[default]: ` are printed without a trailing newline so the answer is typed on the same line; `confirm` and `choose` behave the same. [FR-001]
3. **Given** no terminal (`--yes`, CI, a service) and no `AUTOP_ENROLL_TOKEN`, **When** the token is needed, **Then** the wizard aborts with the existing "cannot be read without a terminal" message and exit code 1, unchanged. [FR-003]
4. **Given** a terminal and an image not yet present locally, **When** the wizard pulls it, **Then** it prints a start line naming the image, shows Docker's own live pull progress, and ends with a ✓ line carrying the elapsed time. [FR-004, FR-005]
5. **Given** a terminal, **When** the wizard builds (`--build`), drains (`--upgrade`), enrolls, starts the container or waits for the `registered:` line, **Then** each step shows an in-place activity indicator with elapsed time that is replaced by a ✓ line with the elapsed time when the step succeeds. [FR-004, FR-006]
6. **Given** `--yes` or no terminal, **When** the same steps run, **Then** each prints exactly one start line and one finish line, and the output contains no carriage return or escape sequence. [FR-007]
7. **Given** a step fails (for example enrollment, or a pull of an image that does not exist), **When** it fails, **Then** the step's ✗ line is followed by today's `setup: <what> failed: <last meaningful line>` message and the same exit code; for a streamed pull the diagnostic comes from the child's stderr. [FR-008]
8. **Given** any failure that prints the resume hint, **When** it is printed, **Then** the hint contains a complete command with `--url <the URL of this run>` (and `--execution direct-host` when that mode was used). [FR-009]
9. **Given** a machine with an existing runner credential (container or direct-host layout) and a run with neither `--url` nor `AUTOP_URL`, **When** `autop runner setup` starts, **Then** it reuses that credential's URL, says so, and continues; with no credential it fails with today's `pass --url or set AUTOP_URL` message. [FR-009]
10. **Given** a complete run, **When** its argv, environment, log records, printed output and written files are inspected, **Then** the token appears in none of them (the existing pin), and a `--yes` transcript contains no control characters. [FR-010]
11. **Given** the runner's full suite and gates, **When** they run after the change, **Then** every existing test still passes with the new ones. [FR-011]

---

<a id="user-story-2"></a>

### User Story 2 - One engine-visible root holds the runner state, the clones and a rendered identity (Priority: P2)

As an operator, I want the container install to put everything the engine must see under one directory I choose (`--home`, default `~/autop`): the runner's state (`runner/`: config, credential, compose file, agent home) and the clones (`repos/` by default), plus a small gitconfig the wizard renders from my git configuration's `user.name` and `user.email`, so that my home directory never has to be mounted into the engine, my identity works when it lives only in `~/.config/git/config` or behind a symlink, nothing but a name and an email reaches the container, and an install made before this change keeps working through an automatic migration.

**Why this priority**: It is the operator's structural decision, it removes the exact bind that failed, and it is what keeps US3's probe and US4's proposals to a single path. Users whose identity is XDG-only are aborted today.
**Independent Test**: With `user.name`/`user.email` only in `~/.config/git/config`, run the wizard: it writes `~/autop/runner/runner.json`, `~/autop/runner/compose.yml`, `~/autop/runner/gitconfig` (0600, exactly two keys) and `~/autop/runner/agent-home/`; the compose file binds only `~/autop/runner`, `~/autop/repos` and `~/autop/runner/gitconfig` (read-only); a machine with `~/.autop/container/runner.json` from 0.1.0 is drained, its directory moved to `~/autop/runner`, and the runner restarted without a new token.

**Acceptance Scenarios**:

1. **Given** a fresh container install with default flags, **When** the wizard writes, **Then** the state directory is `~/autop/runner` (0700), the default clones directory is `~/autop/repos`, and the direct-host layout (`~/.autop`) is unchanged. [FR-012]
2. **Given** `--home /Volumes/work/autop`, **When** the wizard writes, **Then** the state is `/Volumes/work/autop/runner`, the clones default to `/Volumes/work/autop/repos` (a `--repos-dir` elsewhere is still honoured), and the summary and the resume hint name `--home`. [FR-012]
3. **Given** `~/.gitconfig` sets `user.name` and `user.email`, **When** the wizard writes, **Then** `<state>/gitconfig` exists (0600) containing a `[user]` section with exactly those two values, the rendered compose file mounts it read-only at `/home/autop/.gitconfig` with `create_host_path: false`, and no host path outside the state directory and the clones directory appears as a bind source. [FR-013, FR-014]
4. **Given** the identity is set only in `$XDG_CONFIG_HOME/git/config` (default `~/.config/git/config`) and `~/.gitconfig` is absent, or `~/.gitconfig` is a symbolic link, **When** the identity is read, **Then** the host's effective values are rendered (symlinks followed, `~/.gitconfig` winning over the XDG file for a key set in both, as git resolves them) and the run continues. [FR-013]
5. **Given** neither file sets both keys, **When** the wizard is interactive, **Then** it asks for the commit name and email and renders them; **and given** `--yes`, **Then** it aborts with exit code 1 naming `git config --global user.name` and `user.email`, before any configuration file is written. [FR-015]
6. **Given** a re-run (`--upgrade` or a repeated setup) after the host identity changed, **When** the wizard writes, **Then** the rendered file carries the new values. [FR-014]
7. **Given** `~/.autop/container/runner.json` exists and `<home>/runner` does not, **When** the wizard runs (interactive or `--yes`), **Then** it says it is moving the install, drains the running container with the *old* compose file, moves `~/.autop/container` to `<home>/runner`, renders the new compose file there, and continues without asking for a token (the credential moved with it); the old path no longer exists afterwards. [FR-016]
8. **Given** both the old and the new state directories exist, **When** the wizard runs, **Then** it uses the new one and prints one line naming the old path as left over. [FR-016]
9. **Given** the existing wizard tests that supply `gitconfig=<path>` and `root=<path>`, **When** they run, **Then** `gitconfig` is still honoured as the identity *source* and `root` still selects the direct-host state, and the suite passes. [FR-011]

---

<a id="user-story-3"></a>

### User Story 3 - The wizard identifies the engine and proves the root before asking for the token (Priority: P2)

As an operator, I want preflight to tell me which engine `docker` is talking to (Docker Desktop, Colima with its profile, OrbStack, Rancher Desktop, Docker Engine — rootless or snap — or something unsupported), to settle the clones directory and pull the image first, and then to prove — by starting a throwaway container as the user the runner will run as — that the engine sees the real state and clones directories (not a phantom the VM created earlier), can read a private file in each, can write a file back that I own, and sees the rendered gitconfig as a regular file with the host's content, so that an engine that cannot see or write the root is reported with the exact remedy before I spend an enrollment token or anything is configured, and so that an in-container "config file not found" can never again be the first symptom.

**Why this priority**: It turns the Mac mini failure from a post-write enrollment error into a pre-token, pre-write diagnosis with a remedy; US4 and US5 both depend on its identification and probe.
**Independent Test**: On a Colima profile whose mounts exclude `~/autop`, run the wizard: after the clones question and the pull, it exits 3 naming `~/autop/runner` as not visible to the Colima profile with the Colima remedy (including the phantom-path cleanup line), without asking for the token and without writing `runner.json` or `compose.yml`. On Docker Desktop with default shares, the probe passes and the `Checked:` line names "Docker Desktop".

**Acceptance Scenarios**:

1. **Given** container mode and a reachable daemon, **When** preflight passes, **Then** the `Checked:` line names the engine derived from the effective endpoint (`DOCKER_HOST`, else the current context's endpoint) and `docker info`: `Docker Desktop <version>`, `Colima (profile <name>)`, `OrbStack`, `Rancher Desktop`, `Docker Engine`, `Docker Engine (rootless)` or `Docker Engine (snap)`, and says when `DOCKER_HOST` overrides the context. [FR-017]
2. **Given** the daemon is Podman's Docker emulation, **When** preflight runs, **Then** it fails with exit code 3 and a message saying Podman is not supported for the container install and naming the supported engines. [FR-018]
3. **Given** Linux with the `docker` CLI installed and the socket refusing the user (`permission denied while trying to connect`), **When** preflight runs, **Then** the `docker` check fails with a message naming the `docker` group remedy, not "Docker is not installed". [FR-019]
4. **Given** container mode, **When** the wizard runs, **Then** the order is: preflight → (migration, US2) → clones directory (flag, previous config, or question) → image resolution (pull or build, with US1's progress) → root probe → enrollment token → plan → agent login → (drain) → write → enroll → start; no configuration file is written before the probe passes, and the root's directories are the only things created for it. [FR-020, FR-021]
5. **Given** the probe runs, **When** it starts the throwaway container, **Then** the argv is `docker run --rm --pull never --user <uid>:<gid> --group-add 0 --entrypoint sh -v <state>:/probe/state -v <repos_dir>:/probe/repos <pinned image> -c <script>` with no token and no environment; the wizard has placed a randomly named 0600 marker file in each directory and a rendered identity file in the state directory beforehand; the container reads both markers, checks that `/probe/state/gitconfig` is a regular file of the host's size, and creates one file in each directory; the wizard then verifies on the host that the created files exist and are owned by the invoking user and removes every marker on every exit path. [FR-022]
6. **Given** a directory the engine cannot see (Colima: the container finds a directory without the marker — possibly a root-owned phantom created by an earlier failed bind; Docker Desktop: `Mounts denied`), **When** the probe runs, **Then** the wizard exits 3 with a message naming the directory, the engine, the engine-specific remedy (Docker Desktop: add the parent under Settings → Resources → File sharing or choose `--home` under `/Users`; Colima: `colima start --mount <home>:w` or `--home` inside a writable mount, and that an earlier failed bind may have left a phantom path to remove with `colima ssh -- sudo rm -rf <path>` — printed, never executed; Rancher Desktop: its shared directories; snap: its home confinement; generic otherwise), the token is never asked, and no configuration file exists afterwards. [FR-023, FR-024]
7. **Given** a directory the engine sees but cannot write, or whose files the container user cannot read (a read-only or badly mapped mount), **When** the probe runs, **Then** the exit-3 message names the directory and whether the failure was reading the private file, the identity file's type or size, or writing, with the engine-specific remedy. [FR-023]
8. **Given** `--build`, **When** the probe runs, **Then** it uses the locally built image id. [FR-022]
9. **Given** direct-host mode, **When** the wizard runs, **Then** no engine identification or probe runs and the behaviour is unchanged. [FR-025]
10. **Given** enrollment or start fails with a line containing `config file not found` (or `runner.json`) from inside the container, **When** the failure is reported, **Then** the wizard adds one line saying the container does not see `<state>` and pointing at the probe's remedy, instead of leaving the in-container path as the only explanation. [FR-026]

---

<a id="user-story-4"></a>

### User Story 4 - An installed Colima is aligned with the root, with consent (Priority: P3)

As an operator whose machine already runs Colima, I want the wizard to read my profile's mounts and resources, propose either adding only the root (`~/autop`) as a writable mount or placing the root inside an existing writable mount (`--home`), offer to stop and restart Colima with that mount (and with CPU/memory sized for the jobs-at-a-time the plane assigned) after warning me about other running containers, offer to start a stopped Colima, and offer `brew services start colima` so the runner comes back after a reboot — doing none of it without my consent and never proposing to mount my home directory.

**Why this priority**: The operator's explicit ask for the Colima case; it builds on US3's identification and probe and is what US5 reuses to start a fresh Colima correctly.
**Independent Test**: With a Colima profile whose `colima.yaml` lists `/Users/alice/Projects` writable only, run the wizard: it proposes `--home /Users/alice/Projects/autop` or the mount `~/autop:w`, and on consent to the mount runs `colima stop -p default` then `colima start -p default --mount /Users/alice/Projects:w --mount ~/autop:w`, re-probes, and continues; with `--yes` it exits 3 with the same proposal text.

**Acceptance Scenarios**:

1. **Given** the engine is Colima and the probe reports the root (or a `--repos-dir` outside it) as not visible, **When** the wizard reports, **Then** it lists the profile's mounts as read from `~/.colima/<profile>/colima.yaml` (an empty or absent `mounts:` list meaning the home directory, writable), proposes (a) `--home <first writable mount>/autop` when a writable mount exists and (b) `colima start --mount <home>:w` (plus `--mount <repos_dir>:w` when the clones directory is elsewhere), never `~`; interactively it offers the choices, under `--yes` it exits 3 with the same text. [FR-027, FR-028]
2. **Given** the operator consents to adding the mount, **When** other containers are running on that engine (`docker ps`), **Then** the wizard names them and asks again before `colima stop -p <profile>`; on confirmation it runs `colima start -p <profile>` with every existing mount plus the new ones (and the resource flags from scenario 3 when accepted), with US1's progress indicator, then re-runs the probe; it never restarts under `--yes`. [FR-029, FR-030]
3. **Given** the plan says N jobs at a time and the profile has fewer CPUs or less memory than the documented recommendation for N, **When** the plan is known, **Then** the wizard prints both numbers and the recommendation and offers to apply `--cpu`/`--memory` at a consented restart; it never resizes silently and never blocks the install on it. [FR-031]
4. **Given** Colima was installed with Homebrew and is not registered as a `brew services` service, **When** the wizard reaches boot persistence, **Then** it offers `brew services start colima` and runs it only on consent; under `--yes` it prints the command as today. [FR-032]
5. **Given** several Colima profiles exist, or `DOCKER_HOST` points at one of them, **When** the wizard identifies the profile, **Then** it derives it from the effective socket path (`~/.colima/<profile>/docker.sock`) and reads that profile's `colima list --json` entry and configuration. [FR-033]
6. **Given** Colima is installed but no profile is running, **When** preflight finds no daemon, **Then** the wizard offers to run `colima start -p <profile>` (default profile unless the context names another) and, on consent, waits for the daemon with the progress indicator and continues preflight. [FR-034]
7. **Given** `colima list --json` output and a `colima.yaml`, **When** parsed, **Then** no YAML library is required: the `mounts:` entries (`location`, `writable`), `mountType`, `vmType`, `cpu` and `memory` are read with a line-based parser that ignores comments, and the probe — not the parse — remains the authority on whether a path is visible. [FR-035]
8. **Given** a proposed or chosen root path contains a space, **When** Colima is the engine, **Then** the wizard says Lima cannot mount it and asks for a path without spaces. [FR-028]

---

<a id="user-story-5"></a>

### User Story 5 - A machine without a running engine gets one installed or started, with consent or `--install-engine` (Priority: P3)

As an operator on a fresh machine, I want the wizard to notice that there is no container engine (or that an installed one is not running) and — on macOS with Homebrew present — install Colima, the Docker CLI and the Compose plugin, start Colima with the root writable and resources sized for the install, wire it to start at login, and then continue; to launch Docker Desktop when it is installed but not running; and on Linux, or when Homebrew is missing, to print the exact commands I must run myself and exit 3 — never running `sudo` and never installing software under `--yes` unless I pass `--install-engine`.

**Why this priority**: The operator's request to "add Colima and docker installation"; it depends on US3 (to verify the result) and US4 (to start Colima correctly).
**Independent Test**: On macOS with Homebrew and no `docker` on `PATH`, run the wizard interactively and accept: it runs `brew install colima docker docker-compose`, links the Compose plugin into `~/.docker/cli-plugins/`, runs `colima start --vm-type vz --mount-type virtiofs --mount ~/autop:w --cpu <n> --memory <m>`, offers `brew services start colima`, and preflight then passes with `Colima (profile default)`. Run with `--yes` and no `--install-engine`: exit 3 naming the flag.

**Acceptance Scenarios**:

1. **Given** macOS, no `docker` CLI, Homebrew present and consent (or `--install-engine`), **When** the wizard installs, **Then** it runs `brew install colima docker docker-compose`, links `$(brew --prefix)/opt/docker-compose/bin/docker-compose` to `~/.docker/cli-plugins/docker-compose`, starts Colima with `--vm-type vz --mount-type virtiofs` on macOS 13 or newer, `--mount <home>:w` and the recommended `--cpu`/`--memory` for the install, each step with US1's progress indicator, then re-runs preflight and continues. [FR-036, FR-037, FR-038]
2. **Given** macOS and no Homebrew, **When** an engine is missing, **Then** the wizard prints the Homebrew install line and the exact `brew` and `colima` commands and exits 3 without installing anything. [FR-039]
3. **Given** macOS with Docker Desktop installed (`/Applications/Docker.app`) but no daemon, **When** the wizard asks and the operator consents, **Then** it runs `open -a Docker`, waits up to 120 s for `docker version` to answer (progress indicator), and continues preflight; on timeout it exits 3 naming Docker Desktop. [FR-040]
4. **Given** Linux with no engine or a stopped daemon, **When** the wizard reports, **Then** it prints the exact commands for the detected family (Debian/Ubuntu: Docker's apt repository; Fedora: `dnf`; then `sudo usermod -aG docker $USER`, `sudo systemctl enable --now docker`, and a re-login) and exits 3; it never runs `sudo`. [FR-041]
5. **Given** `--yes` without `--install-engine`, **When** an engine is missing, **Then** the wizard exits 3 with the existing preflight message plus a line naming `--install-engine`. [FR-042]
6. **Given** a `brew install` or `colima start` fails, **When** it fails, **Then** the ✗ line, the child's last meaningful line and the manual commands are printed and the wizard exits 3. [FR-043]
7. **Given** an Intel Mac or a macOS older than 13, **When** Colima is started, **Then** the Homebrew prefix comes from `brew --prefix` and the `--vm-type`/`--mount-type` flags are omitted on macOS older than 13 (Colima's default VM type applies). [FR-044]
8. **Given** the runner protocol and plane, **When** this story merges, **Then** nothing on the wire changes and the suite passes. [FR-045]

---

### Edge Cases

Each case names the story that handles it or marks it out of scope.

- No `docker` CLI at all → US5 (install on macOS with Homebrew; print commands otherwise).
- `docker` CLI present, no daemon: Docker Desktop installed but stopped → US5 (launch with consent); Colima installed but stopped → US4 (start with consent); Linux daemon stopped → US5 (print `sudo systemctl start docker`); socket permission denied → US3 (docker-group remedy).
- Docker Desktop running, root outside its shared directories (`/Users`, `/Volumes`, `/private`, `/tmp`, `/var/folders` by default) → US3 probe reports `Mounts denied` with the File-sharing remedy or `--home` under `/Users`.
- Colima running with `mounts:` excluding the root, or the root under a read-only mount → US3 reports; US4 proposes the root mount or `--home` inside a writable mount and (with consent) restarts.
- A phantom path in the VM from an earlier failed bind (root-owned directory, or a directory where a file is expected) → US3's marker round trip detects it (existence is never trusted) and the remedy prints the `colima ssh -- sudo rm -rf <path>` line.
- Several Colima profiles, active context not `colima`, or `DOCKER_HOST` set → US3 identifies from the effective socket; US4 reads that profile.
- OrbStack (shares the host filesystem by default) and Rancher Desktop (`/Users/$USER`, `/home/$USER`, `/tmp/rancher-desktop` by default) → US3 identifies and, if the probe fails anyway, prints the engine's own sharing remedy.
- Podman masquerading as `docker` → US3 refuses with a named reason (compose semantics the runner relies on — `group_add`, `cap_drop`, `no-new-privileges`, `create_host_path: false` — are untested there).
- Linux user not in the `docker` group → US3. Rootless Docker → US3 identifies it; the probe decides. Snap Docker → US3 names the snap's home confinement (the root under `~` is visible to it, hidden directories are not) and recommends Docker Engine from Docker's repository when the probe fails.
- `~/.gitconfig` a symlink, or only `~/.config/git/config` → US2 (identity read on the host, rendered into the root); neither configured → US2 asks or aborts with the git command; credential helpers, `includeIf` and `insteadOf` rewrites never reach the container.
- An existing 0.1.0 install at `~/.autop/container` → US2 migrates it (drain, move, re-render) on the next setup run; the credential and agent home move with it.
- `--repos-dir` outside the root → still allowed; US3 probes it as a second directory; US4 proposes a second mount.
- `agent.env` → never probed or mounted (Compose reads `env_file` on the host).
- Mount type (sshfs, 9p, virtiofs) mapping the uid so that a 0600 file is unreadable or a created file is owned by another user → US3 probe (0600 marker read; ownership of the written file checked on the host).
- Colima not autostarting → US4 offers `brew services start colima`; US5 offers it after a fresh install.
- VM too small for the assigned jobs-at-a-time (the plane offered 5 jobs on the Mac mini; Colima's default is 2 CPU / 2 GiB) → US4 warns with numbers and offers the resize at a consented restart; US5 sizes a fresh VM by the same rule.
- Apple Silicon vs Intel → US5 (`brew --prefix`, `platform.machine()`); macOS older than 13 → no `vz`.
- Restarting an engine with other containers running → US4 names them and asks again.
- Mount paths containing spaces (unsupported by Lima) → US4 reports Colima's limitation and asks for a path without spaces.
- `--upgrade` on an installed runner → the drain still precedes the compose rewrite; the pull and the probe now run before the token step, which `--upgrade` skips anyway.
- SELinux-enforcing hosts needing `:z` relabels → out of scope; the probe reports the denial generically.
- Installing Homebrew itself, Docker Desktop, OrbStack or Rancher Desktop → out of scope (printed pointers only).

## Requirements

### Functional Requirements

*US1 — prompts, progress, resume*

- **FR-001**: On a terminal, every question the wizard asks MUST be printed before input is read, without a trailing newline, so the answer is typed on the same line. [S1.1, S1.2]
- **FR-002**: On a terminal, a secret MUST be read with terminal echo disabled on the wizard's own terminal, the question shown, echo restored on every exit path, a newline written after the read, and the value never written to the wizard's output. [S1.1]
- **FR-003**: Without a terminal, a secret with no scripted or environment source MUST abort with the existing message and exit code 1; a scripted (non-terminal) reader MUST keep returning the next line, so existing tests stay valid. [S1.3]
- **FR-004**: Each long-running step (image pull, local build, drain, enrollment, container start, registration wait) MUST announce itself before it starts and report success with its elapsed time or failure, on terminal and non-terminal output alike. [S1.4, S1.5]
- **FR-005**: On a terminal, the image pull MUST show Docker's own progress live (stdout streamed to the terminal) and end with a ✓ line; its failure diagnostic MUST then come from stderr. [S1.4, S1.7]
- **FR-006**: On a terminal, every other long step MUST show an in-place activity indicator with elapsed time, rewritten at least every second, replaced by the final ✓/✗ line; the marks MUST fall back to ASCII when the terminal cannot encode them. [S1.5]
- **FR-007**: Without a terminal or with `--yes`, step output MUST be one start line and one finish line per step with no carriage return or escape sequence. [S1.6, S1.10]
- **FR-008**: Failure reporting MUST stay `setup: <what> failed: <last meaningful line>` with the existing exit codes (1 configuration, 3 prerequisite) after the step's ✗ line. [S1.7]
- **FR-009**: The resume hint MUST be a complete command carrying `--url <this run's URL>` (and `--execution direct-host` when used); a run with neither `--url` nor `AUTOP_URL` MUST reuse the URL recorded in an existing runner credential (container layout first, then direct-host) and say so, and only fail with today's message when no credential exists. [S1.8, S1.9]
- **FR-010**: The enrollment token MUST never reach argv, the environment, log records, printed output or written files (existing pin), and the pin MUST additionally assert the absence of control characters in `--yes` output. [S1.10]
- **FR-011**: Existing wizard semantics — skippable steps, `--yes`, `AUTOP_ENROLL_TOKEN`, `--token-stdin` enrollment, exit codes — MUST be preserved; no new runtime dependency; the existing suite MUST pass in every story. [S1.11, S2.9]

*US2 — one engine-visible root*

- **FR-012**: In container mode every host path the compose file binds MUST live under one root given by `--home` (default `~/autop`): the state directory `<home>/runner` (config, credential, compose file, `agent-home/`, `gitconfig`) and the default clones directory `<home>/repos`; `--repos-dir` MAY still point elsewhere; the direct-host layout (`~/.autop`) MUST be unchanged; the summary and the resume hint MUST name a non-default `--home`. [S2.1, S2.2]
- **FR-013**: The wizard MUST read `user.name` and `user.email` on the host from `~/.gitconfig` and `$XDG_CONFIG_HOME/git/config` (default `~/.config/git/config`) with git's precedence, following symlinks, without executing `git`, and render them into `<state>/gitconfig` (0600) as a `[user]` section and nothing else. [S2.3, S2.4]
- **FR-014**: The rendered compose file MUST bind-mount `<state>/gitconfig` read-only at `/home/autop/.gitconfig` with `create_host_path: false`, and MUST NOT bind-mount any host path outside the state directory and the clones directory; the identity file MUST be re-rendered on every setup run. [S2.3, S2.6]
- **FR-015**: When neither file sets both keys, an interactive run MUST ask for the name and email; `--yes` MUST abort with exit code 1 naming `git config --global user.name` and `user.email`, before any configuration file is written. [S2.5]
- **FR-016**: When `~/.autop/container/runner.json` exists and `<home>/runner` does not, the wizard MUST drain with the old compose file, move the directory to `<home>/runner`, say so, and continue without a token; when both exist it MUST use the new one and name the old as left over. [S2.7, S2.8]

*US3 — engine identification and root probe*

- **FR-017**: Preflight MUST identify the engine from the effective endpoint (`DOCKER_HOST`, else the current context) and `docker info`, name it in the `Checked:` line as one of Docker Desktop, Colima (profile), OrbStack, Rancher Desktop, Docker Engine, Docker Engine (rootless), Docker Engine (snap), and say when `DOCKER_HOST` overrides the context. Identification selects remedy text only; it never gates the install by itself. [S3.1]
- **FR-018**: Preflight MUST refuse Podman's Docker emulation with exit code 3 and a message naming it and the supported engines. [S3.2]
- **FR-019**: Preflight MUST distinguish "CLI present, daemon refuses the user" from "not installed or not running" and name the `docker` group remedy for the former. [S3.3]
- **FR-020**: In container mode the wizard MUST resolve the clones directory and the image, then probe, before asking for the token; the drain for `--upgrade` MUST still precede the compose rewrite. [S3.4]
- **FR-021**: Before the probe passes, the wizard MUST write no configuration file; it MAY create the root, the state directory (0700) and the clones directory, exactly as the write step does today. [S3.4, S3.6]
- **FR-022**: The probe MUST run the pinned image (digest, or the local id for `--build`) with `--pull never`, as `<uid>:<gid>` with group 0, with the state directory and the clones directory bind-mounted and nothing else; it MUST never trust existence: the wizard places a randomly named 0600 marker in each directory and the rendered identity file in the state directory, the container reads both markers, checks the identity file is a regular file of the host's size, and creates one file in each directory, and the wizard verifies the created files on the host (present, owned by the invoking user) and removes every marker on every exit path. [S3.5, S3.8, S3.6]
- **FR-023**: A probe failure MUST exit 3 with a message naming the directory, the failure (not visible / identity file not a regular file or wrong size / not readable as the container user / not writable), the engine and the remedy, and the token MUST not be asked. [S3.6, S3.7]
- **FR-024**: Remedy text MUST exist for Docker Desktop (File sharing, `--home` under `/Users`), Colima (`colima start --mount <home>:w` or `--home` inside a writable mount, plus the phantom-path cleanup line `colima ssh -- sudo rm -rf <path>`, printed and never executed), Rancher Desktop (shared directories), snap Docker (home confinement) and a generic engine. [S3.6]
- **FR-025**: Direct-host mode MUST run no engine identification or probe. [S3.9]
- **FR-026**: When enrollment or start fails with an in-container `config file not found` / `runner.json` line, the wizard MUST add one line saying the container does not see `<state>` and pointing at the probe's remedy. [S3.10]

*US4 — Colima alignment*

- **FR-027**: For a Colima engine the wizard MUST read the profile's mounts from `~/.colima/<profile>/colima.yaml` (empty or absent `mounts:` meaning the home directory, writable) and list them in any mount failure message. [S4.1]
- **FR-028**: When the root (or a `--repos-dir`) is not under a writable mount, the wizard MUST propose `--home <first writable mount>/autop` when a writable mount exists and `colima start --mount <home>:w` (plus the clones directory when elsewhere); it MUST never propose mounting `~`; interactively it MUST offer the choices, under `--yes` exit 3 with the same text; a path with a space MUST be refused for Colima with Lima's limitation named. [S4.1, S4.8]
- **FR-029**: The wizard MUST never stop, start, restart or reconfigure an engine without an explicit interactive confirmation, and never under `--yes`. [S4.2]
- **FR-030**: Before restarting Colima the wizard MUST list other running containers (`docker ps`) and confirm again; the restart MUST pass every existing mount plus the additions (and accepted resource flags), show progress, and be followed by a fresh probe. [S4.2]
- **FR-031**: After the plan is known, the wizard MUST compare the profile's CPUs and memory with the recommendation for the plan's jobs-at-a-time (plan.md names the rule), print both and the recommendation when below it, and offer the resize only at a consented restart. [S4.3]
- **FR-032**: When Colima comes from Homebrew and is not a `brew services` service, the wizard MUST offer `brew services start colima` and run it only on consent; under `--yes` it prints the command. [S4.4]
- **FR-033**: The profile MUST be derived from the effective socket path; `colima list --json` MUST be parsed as newline-delimited JSON objects (`name`, `status`, `cpus`, `memory`, `disk`). [S4.5]
- **FR-034**: When Colima is installed and no daemon answers, the wizard MUST offer to start the profile and wait for the daemon with progress. [S4.6]
- **FR-035**: Colima configuration MUST be read with a line-based parser (no YAML dependency) limited to `mounts` entries, `mountType`, `vmType`, `cpu`, `memory`; the probe remains the authority. [S4.7]

*US5 — engine install or start*

- **FR-036**: On macOS with Homebrew and consent (or `--install-engine`), the wizard MUST run `brew install colima docker docker-compose` and link the Compose plugin into `~/.docker/cli-plugins/docker-compose`. [S5.1]
- **FR-037**: It MUST then start Colima with the root writable (never `~`), the recommended resources, and `--vm-type vz --mount-type virtiofs` on macOS 13 or newer, with progress, then re-run preflight. [S5.1, S5.7]
- **FR-038**: After a fresh install it MUST offer `brew services start colima` (FR-032). [S5.1]
- **FR-039**: Without Homebrew on macOS it MUST print the Homebrew install line and the commands and exit 3. [S5.2]
- **FR-040**: With Docker Desktop installed but not running it MUST offer `open -a Docker` and wait up to 120 s for the daemon. [S5.3]
- **FR-041**: On Linux it MUST print the exact commands for the detected family and exit 3; it MUST never run `sudo`. [S5.4]
- **FR-042**: `--yes` MUST NOT install or start software unless `--install-engine` is passed; without it the preflight failure names the flag. [S5.5]
- **FR-043**: An install or start failure MUST print the ✗ line, the last meaningful line and the manual commands, and exit 3. [S5.6]
- **FR-044**: The Homebrew prefix MUST come from `brew --prefix`; architecture and macOS version come from the platform, never hard-coded. [S5.7]
- **FR-045**: No protocol, plane, console, landing or `install.sh` change in any story; `deploy/INSTALL.md` is updated per story to describe the root, the rendered identity, the new order, the probe and the install path. [S5.8]

### Key Entities

- **Prompter**: the wizard's terminal: questions, confirmations, choices, secrets; bound to `/dev/tty` when interactive.
- **Step**: a long-running wizard action with a label, a start, an end (✓/✗ with elapsed time) and, on a terminal, a live indicator or streamed child output.
- **Root (`--home`)**: the one directory the engine is given; `runner/` (state) and `repos/` (default clones) under it.
- **Rendered identity**: `<state>/gitconfig`, a two-key `[user]` section rendered from the host's git configuration.
- **Engine**: the daemon `docker` talks to: kind, endpoint, whether `DOCKER_HOST` overrides the context, VM CPUs/memory, Colima profile.
- **Root probe**: a throwaway container run of the pinned image that reads random markers and the identity file and writes back into the state and clones directories as the runner's user; its result and remedy.
- **Colima profile**: name, status, resources (`colima list --json`), mounts and VM/mount type (`colima.yaml`).

## Success Criteria

- **SC-001**: In a fresh macOS or Linux account, `curl -fsSL https://autop.dev/install.sh | sh` shows `Enrollment token:` before input is expected, the pasted token is not visible on screen or in scrollback, every answer is typed on its question's line, and any failure ends with a command that runs as pasted.
- **SC-002**: During a first pull and the registration wait on a terminal, the screen changes at least once per second until each step ends with a ✓ line and elapsed time; a `--yes` transcript contains no `\r` or escape sequence.
- **SC-003**: On the Mac mini configuration that failed (Colima with `/Users/alice/Projects` and `~/autop` mounted, not `~`), a default run (`--home ~/autop`) passes the probe and reaches a registered runner with no mount change and no hand-written gitconfig; a run with `--home ~/elsewhere` stops before the token with a message naming the root, the profile's mounts, the `colima start --mount ~/elsewhere:w` or `--home /Users/alice/Projects/autop` remedy and the phantom-path cleanup line.
- **SC-004**: A clean macOS machine with Homebrew and no engine reaches a registered runner through the wizard alone, with one consent for the install and one for autostart, and the home directory is not among the VM's mounts afterwards.
- **SC-005**: No user whose identity lives only in `~/.config/git/config` is aborted; the rendered identity file is the only host file the container sees besides the two directories; a 0.1.0 install is migrated without a new token.
- **SC-006**: Every story merges as one runner PR within its size budget; the runner suite, ruff, shell and plist gates pass for each.

## Assumptions

- The plane's enrollment offer (`max_concurrent_jobs`) is the input for VM sizing; the recommendation rule in plan.md (CPUs `min(host, 2 + jobs)`, memory GiB `min(host/2, max(4, 2 + 2·jobs))`) is an operator-confirmable assumption, applied only with consent.
- Colima's documented defaults hold: 2 CPU, 2 GiB, 100 GiB disk; `mounts: []` means the home directory writable; `vz`/`virtiofs` require macOS 13+; `brew services start colima` runs `colima start -f` at login; mount flags on `colima start` are persisted in the profile (checked on the implementer's side; the manual-edit text is the fallback).
- Docker Desktop's default shares are `/Users`, `/Volumes`, `/private`, `/tmp`, `/var/folders`; Rancher Desktop's are `/Users/$USER` (macOS), `/home/$USER` (Linux), `/tmp/rancher-desktop`; OrbStack shares the host filesystem; snap Docker's `home` interface excludes hidden entries of the home directory. These choose remedy text only; the probe decides.
- Docker Compose reads `env_file` on the client, so `agent.env` needs no engine visibility.
- Docker Hub's anonymous pull limit (100 per 6 h per IPv4) makes a Hub image unsuitable for the probe; the runner image (already pulled from GHCR) is used.
- Lima (under Colima) does not support mount paths with spaces.
- Moving `~/.autop/container` to `<home>/runner` on the same filesystem is a rename; across filesystems it is a copy-and-delete, which is acceptable for a directory of a few files plus the agent home.
- Customer-facing text makes no licence statement about any engine vendor.

## Out of Scope

- Changing `install.sh`, the release workflow, the runner protocol, the plane, the console or the landing site.
- Installing Homebrew, Docker Desktop, OrbStack, Rancher Desktop, or anything on Linux; supporting Podman; SELinux relabelling.
- Streaming `docker build` output (it gets the elapsed indicator only); parsing Docker's JSON progress.
- Editing a Colima profile's `colima.yaml` by hand from the wizard (flags on `colima start` are used), or changing `vmType`/`mountType` of an existing profile.
- Relocating `agent.env` (it is host-side) or the direct-host layout.
