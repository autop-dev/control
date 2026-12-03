# Decisions: setup wizard prompts, progress, engine-visible root, probe, Colima, engine install

## F022-1 — Hidden input via `termios` on the prompter's own terminal, not `getpass`

2026-10-08, inferred from research R1. `Prompter.secret()` clears `ECHO` on the
`/dev/tty` reader it already holds, prints the question first, restores the
attributes in `finally` and writes the newline the terminal no longer echoes.
A reader that is not a terminal stays the scripted test path. A pseudo-terminal
(`pty.openpty()`) proves the real path on both CI operating systems.

Rejected: `getpass.getpass` (opens `/dev/tty` itself, so a test cannot point
it at a pseudo-terminal, and it falls back to `sys.stdin` with a warning when
there is no controlling terminal — the very branch whose shadowing caused the
echo); a separate injected `hidden` callable next to the `reader` seam (keeps
the production path untested, which is how the defect survived).

## F022-2 — Docker draws the pull; everything else gets a wizard-side indicator

2026-10-08, inferred from research R2. On a terminal the pull's stdout is
handed to the terminal (Docker renders its own layer progress) and stderr is
still captured for the failure line, since Docker writes progress to stdout
and daemon errors to stderr (measured). Compose up, enrollment, the
registration wait, a drain and `--build` keep their captured output (compose
mixes progress with the diagnostics the failure path needs) and show an
in-place elapsed-time indicator instead, ending in a ✓/✗ line. Stdlib only.

Rejected: parsing Docker's JSON progress (a second protocol to maintain for a
cosmetic gain); a spinner library (a runtime dependency on a customer machine
for a few dozen lines); streaming compose's stderr (its progress lines are the
noise `_last_meaningful` exists to skip).

## F022-3 — `--yes` and non-terminal output are plain lines

2026-10-08, inferred. One start and one finish line per step, no carriage
return or escape sequence, whenever the prompter is non-interactive (`--yes`,
CI, a service) or its writer is not a terminal — so logs stay readable and the
token pin can assert the absence of control characters.

Rejected: spinning whenever `stdout` is a terminal (a `--yes` run in a
terminal is the scripted mode; a scripted transcript should read like a log).

## F022-4 — The prompt-formatting fix rides with the hidden prompt

2026-10-08, operator observation. Questions printed with a trailing newline put
every answer on the next line; the fix is `say(..., end="")` at three call
sites and is in US1's budget.

Rejected: a separate story (two lines of code, same file, same tests).

## F022-5 — The resume hint carries `--url`; a re-run reuses the credential's URL

2026-10-08, operator observation (research R3). `RESUME` becomes a complete
command with the URL (and mode, and a non-default `--home`) of the failing
run. `autop runner setup` with neither `--url` nor `AUTOP_URL` reads the URL
from an existing runner credential (container layout, then legacy, then
direct-host) and says so; without one it fails as today.

Rejected: recording the URL in `runner.json` (a schema change for a value the
credential already holds and the wizard already loads); keeping the hint
without the URL (the operator pasted it and it failed).

## F022-6 — One engine-visible root; the home directory is never required to be mounted

2026-10-08, operator decision ("I don't want expose User's dir"). The
container install lives under `--home` (default `~/autop`, where the default
clones directory already was): `<home>/runner` holds the runner state
(config, credential, compose file, agent home, rendered identity) and
`<home>/repos` the clones. Every bind source in the compose file is under
that root or the explicit `--repos-dir`. `agent.env` stays at
`~/.config/autop/agent.env` because Compose reads `env_file` on the host.

Rejected: adding `~` to Colima's mounts (Colima's own default; exposes the
whole home directory to the VM, which the operator refused); per-path
relocation flags for the state and the identity (several flags where one root
suffices); keeping `~/.autop/container` and asking Colima users to mount
`~/.autop` (a hidden directory — invisible to snap Docker — and still a second
mount beside the clones).

## F022-7 — The commit identity is rendered, re-rendered on every run, and nothing else of `~/.gitconfig` reaches the container

2026-10-08, operator decision with inferred details (research R5). The wizard
reads `user.name`/`user.email` from `~/.gitconfig` and the XDG file with a
line-based parser (no `git` execution: a fresh macOS account pops a GUI
dialog on the first `git` call, and container mode never required host git),
asks for them when missing (aborts under `--yes` naming the `git config`
commands), and writes `<state>/gitconfig` with those two keys only, on every
`setup` run so a changed host identity is picked up on the next run or
`--upgrade`. Credential helpers, `includeIf` and `insteadOf` rewrites never
reach the container (`INSTALL.md` already warned that SSH rewrites break
pushes there).

Rejected: a read-only bind of the whole `~/.gitconfig` (the failed bind; a
single-file bind needs its directory mounted under Lima; leaks helper and
rewrite settings); executing `git config --get` (GUI prompt on a fresh Mac;
host dependency); syncing by watching the file (a daemon for two strings).

## F022-8 — Existing installs migrate automatically on the next setup run

2026-10-08, inferred. When `~/.autop/container/runner.json` exists and
`<home>/runner` does not, the wizard drains with the old compose file, moves
the directory (credential and agent home included), re-renders the compose
file at the new path and continues without a token; this also runs under
`--yes` because it is the documented upgrade path and nothing is lost (the
drain finishes the current job). When both exist, the new one is used and the
old is named as left over.

Rejected: supporting both layouts indefinitely (every later story — probe,
Colima proposals, remedies — would carry two paths, and the old one needs
`~/.autop` mounted, contradicting F022-6); requiring a new enrollment (the
credential is per machine and moves with the directory).

## F022-9 — The root is proven by a marker round trip with the runner image, before the token

2026-10-08, inferred from the Mac mini findings (research R4, R7). Existence
on the host is never evidence: dockerd creates phantom directories in a VM
for binds outside its mounts, and a later bind "succeeds" against them. The
wizard writes random 0600 markers into the state and clones directories and
the identity file, runs the pinned image as the compose user (`--pull
never`, `--user uid:gid --group-add 0`, `--entrypoint sh`, the two
directories mounted, no environment), has the container read the markers,
check the identity is a regular file of the host's size and write a file
back, verifies ownership on the host, and removes everything in `finally`.
It runs after the clones question and the pull and before the token, so a
failure costs no token and no configuration file. Preflight's "nothing is
written" narrows to "no configuration file is written": the root's
directories are created for the probe, as `_write` created them anyway.

Rejected: a Docker Hub image for the probe (100 anonymous pulls per 6 h per
address; a second registry dependency); probing nearest existing ancestors
only (misses snap-style hidden-directory confinement and uid mapping on the
real directories); probing after the write (the observed failure mode: config
written, enrollment fails, phantom paths left behind); trusting `docker info`
mount knowledge (engines do not report host mounts).

## F022-10 — Engine identification chooses remedy text; it never gates, except Podman

2026-10-08, inferred (research R6). Docker Desktop, Colima (with profile),
OrbStack, Rancher Desktop, Docker Engine (rootless, snap) are recognised from
the effective endpoint and `docker info`; an unknown engine is "Docker
Engine" and gets the generic remedy. Only Podman's Docker emulation is
refused, because the rendered compose file depends on `group_add`,
`cap_drop`, `no-new-privileges`, `init` and `create_host_path: false`, none of
which the runner has tested under Podman.

Rejected: gating on identification (OrbStack and Rancher Desktop differ by
version; the probe is the truth); supporting Podman (an untested compose
surface on a path the operator did not ask for).

## F022-11 — Colima: propose only the root (or the root inside a writable mount); restart only with consent; flags, not YAML edits

2026-10-08, operator decision with inferred details (research R8). The
proposal is `colima start --mount <home>:w` (plus the clones directory when
elsewhere) or `--home <first writable mount>/autop`, never `~`. A restart is
offered only interactively, after listing other running containers and
confirming again, passes every existing mount plus the additions (Colima
replaces the list from flags), shows progress, and is followed by a fresh
probe. Configuration is read with a line-based parser limited to the keys the
wizard needs; the probe stays the authority. A stopped Colima is started on
consent; `brew services start colima` is offered on consent.

Rejected: editing `colima.yaml` from the wizard (a user-owned file, a YAML
writer dependency, and `colima start` flags are the documented way to change
a VM); restarting under `--yes` (stops other containers without a person
present); proposing `~` (F022-6).

## F022-12 — VM resources: a documented recommendation, applied only with consent

2026-10-08, inferred. Recommended CPUs `min(host, 2 + jobs)` and memory GiB
`min(host/2, max(4, 2 + 2·jobs))` for the plan's jobs-at-a-time; the wizard
prints the profile's numbers and the recommendation and offers the resize at
a consented restart; a fresh Colima (US5) is created with the recommendation.
The rule is an assumption for the operator to confirm (one agent CLI plus a
repository's tests per job, headroom for the runner itself).

Rejected: silent resizing (changes a VM the operator may share); no
recommendation (the Mac mini got 5 jobs on a 2 CPU / 2 GiB default VM).

## F022-13 — Engine install lives in the wizard; Colima via Homebrew on macOS; never `sudo`; `--install-engine` for `--yes`

2026-10-08, operator decision with inferred details (research R9, R10).
`install.sh` stays engine-agnostic (D67). On macOS with Homebrew the wizard
installs `colima docker docker-compose`, links the Compose plugin into
`~/.docker/cli-plugins/` (Homebrew's formula otherwise needs a
`cliPluginsExtraDirs` edit of `~/.docker/config.json`), starts Colima with
the root writable and the recommended resources (`--vm-type vz --mount-type
virtiofs` on macOS 13+), offers autostart, and re-runs preflight. Docker
Desktop, when installed but stopped, is launched with consent. Without
Homebrew, and on Linux, the exact commands are printed and the wizard exits
3; no argv the wizard runs starts with `sudo`. `--yes` installs nothing
unless `--install-engine` is passed.

The operator's framing that Colima is preferred over Docker Desktop partly
because of Docker Desktop's commercial licence terms is recorded here for
confirmation; customer-facing text says only "Colima (open source, installed
with Homebrew)" and uses whichever supported engine is already running.

Rejected: shell install logic in `install.sh` (untestable by pytest; D67);
installing Homebrew (needs an interactive `sudo` and the Command Line Tools);
running `sudo` on Linux (an installer that elevates is not what a customer
pasted a one-liner for; `service.py` already prints rather than runs such
commands); installing under plain `--yes` (unattended software installs need
an explicit opt-in); editing `~/.docker/config.json` for the plugin (a
user-owned JSON file).

## F022-14 — An epic of five sequential runner stories

2026-10-08, from the sizing gate. US1 prompts/progress/resume (≤ 202 lines),
US2 root/identity/migration (≤ 146), US3 identification/probe (≤ 263), US4
Colima (≤ 265), US5 install (≤ 197); each ≤ 12 tasks. The chain US1 → US2 →
US3 → US4 → US5 is both the dependency order (each reuses the previous
story's helpers and edits `wizard.py` on top of it) and the merge order on
`epic/022-setup-container-engine`.

Rejected: one story (over 800 lines); splitting US3's identification from
its probe (identification alone changes one output line and ships no remedy;
the probe alone cannot name the engine-specific fix).
