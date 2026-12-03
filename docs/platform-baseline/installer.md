# Runner installer: one command, then questions

Design record for the customer-facing runner install. Decided interactively
with the operator on 2026-09-28; decisions D67–D70 in `DECISIONS.md` carry the
same content in short form. Supersedes nothing: it *replaces the procedure*
documented in `runner/deploy/INSTALL.md` §1–2 and `atc/deploy/RUNBOOK.md` §15,
both of which shrink to it.

## Why

Installing a runner today is roughly twelve manual steps spread over three
documents: create the clones directory and clone each repository, hand-copy
`runner.json` out of the console, create `~/.config/autop/agent.env` and run
`claude setup-token`, clone the **private** `autop-dev/runner` repository,
export three `AUTOP_*` variables, `mkdir ~/.autop/container`, `compose build`
(minutes), `status`, `enroll`, `up -d`, `logs`, and then arrange boot
persistence differently for Colima, Docker Desktop and systemd. Every step is
a place to stop. The install is the first thing a customer touches, and the
last thing that should feel like operations work.

Target: one command, the questions that genuinely need a human, and a runner
that is online — with the manual path kept for audit and air-gapped hosts.

```sh
curl -fsSL https://autop.dev/install.sh | sh
```

## Scope

The installer owns everything up to "online": prerequisites, fetching the
runner, the questions it cannot answer for itself, `runner.json`, the agent
login, enrollment, start, boot persistence, and a closing summary. The
operator's only prior step is creating the runner in the console and copying
the one-time enrollment token (D27: shown once, never recoverable).

Out of scope, deliberately:

- **Windows and WSL.** Darwin and Linux only; the installer refuses other
  platforms with a message rather than trying.
- **An auto-update daemon.** Upgrades are an explicit
  `autop runner setup --upgrade`; nothing on the machine updates itself.
- **Installing Docker, Docker Desktop or Colima.** The installer checks for a
  working Docker with Compose ≥ 2.24 and stops with instructions if it is
  absent. Installing a container runtime is a decision about the machine, not
  about Autop, and on macOS it needs a GUI or Homebrew either way.
- **Arranging GitHub access for the clones.** Cloning uses the operator's own
  git credentials; the installer never mints or borrows a plane token for it
  (the plane's tokens are per-job, per-repo, under a lease — D-A — and cloning
  is neither).
- **A `--remove` flag / uninstall command.** Removal stays the two documented
  commands: `docker compose … down`, then revoke the runner in the console.
- **`autop doctor`.** A standalone diagnostic command is a later, separate
  nicety; `autop runner status` and the installer's own preflight cover the
  alpha.
- **Migrating an existing hand-made install.** A machine that already has
  `~/.autop/container/runner.json` is treated as a reconfigure by the same
  wizard; there is no importer for other layouts.
- **Multiple runners on one machine.** One runner per host for the alpha;
  `~/.autop/container` is a single location.

## Components

### 1. `install.sh` — the bootstrapper (~100 lines POSIX `sh`)

One canonical copy, and only one: `landing/public/install.sh`, served at
`https://autop.dev/install.sh` with `install.sh.sha256` next to it. The script
is a website asset, so it lives in the site's repository and is tested there:
`landing/.github/workflows/ci.yml` runs `sh -n` and `shellcheck -s sh`, and
`tests/site.spec.mjs` serves it, checks the digest against the published
checksum, runs it against a stubbed `PATH` to assert which installer it picks
and the exact `exec` line, and asserts it refuses to run as root.
`landing/firebase.json` serves both files as `text/plain; charset=utf-8` (so a
curious operator can read the script in a browser) and `no-cache`.
`runner/deploy/INSTALL.md` links to it and keeps no copy.

**Why not a copy in `runner` with an identity test** (the first shape of this
design): `runner` and `landing` are separate repositories and no test can see
both, so the "identical bytes" rule would be unenforced and a hand-copied
duplicate would drift. The trade-off accepted: the script is not covered by the
runner's shellcheck gate, so the landing repository gained one.

What it does, and nothing more:

1. Refuse anything but `darwin`/`linux` × `arm64`/`x86_64`; refuse to run as
   root (the runner runs as the invoking user, and root-owned clones would be
   wrong).
2. Require `curl`. Container prerequisites are *not* decided here — the script
   cannot know the execution mode yet — so it only warns when `docker` is
   absent; the authoritative check belongs to the wizard's preflight, which
   knows the mode.
3. Install `autop-runner` from PyPI by the first available of
   `uv tool install` → `pipx install` → a private
   `python3.13 -m venv ~/.autop/venv` with a shim at `~/.local/bin/autop`,
   warning when that directory is not on `PATH`.
4. `exec autop runner setup --url https://api.autop.dev "$@"`, with prompts
   bound to `/dev/tty` so the `curl … | sh` form stays interactive.

It encodes no version, no port, no config shape and no question, so it changes
almost never. Its only trust root is TLS plus PyPI; it pipes nothing else into
a shell, and the docs show the read-then-run form for anyone who wants to
inspect it first.

### 2. `autop_runner/setup/` — the wizard

New subcommand `autop runner setup`, in small modules: `wizard.py` (the
ordered steps), `prompts.py` (`/dev/tty` I/O, hidden input, defaults),
`preflight.py`, `agentenv.py`, `container.py` (compose render, pull, enroll,
up, log wait), `service.py` (launchd / systemd render and load). Flags:
`--yes` (non-interactive, answers from flags and environment),
`--dry-run`, `--execution direct-host`, `--upgrade`, `--build` (local image
build instead of the published one).

### 3. Release artifacts

Built by `runner` CI on a version tag:

- **PyPI `autop-runner`** via trusted publishing (no long-lived token).
- **`ghcr.io/autop-dev/runner:<version>`**, multi-arch (linux/amd64 and
  linux/arm64), a public package.

`compose.yml` and the service-unit templates ship *inside the wheel* as
package data, so the wizard never clones the private repository and never
builds an image: it renders `~/.autop/container/compose.yml` pinned to the
image **digest** it resolved for its own version.

Before the first publish, `runner` needs a `LICENSE` carrying the proprietary
terms and matching PyPI metadata: the artifact is the first thing a
non-customer reads.

### 4. Console and documentation

The enrollment panel leads with the one-liner and a copy button instead of
four steps. `runner/deploy/INSTALL.md` becomes one-liner-first with the manual
procedure kept as an appendix (audit, air-gapped hosts). `RUNBOOK` §15 reduces
to the one-liner plus the Mac-mini specifics (Colima shares only `/Users/alice/Projects`
with its VM; automatic login for reboots). The runner `README` and the landing
page carry the command.

## A new plane endpoint removes most questions

`GET /api/runner/v1/enrollment`, bearer = the enrollment token, returns

```json
{"name": "macmini-1",
 "max_concurrent_jobs": 1,
 "policy": {"repos": ["autop-dev/atc-alpha"], "runtimes": ["claude"]}}
```

and **does not consume the token** — only `POST /register` does, exactly as
today (`lookup_enrollment` reads; `issue_credential` consumes). So
`runner.json` is generated from what the tenant already configured in the
console instead of being pasted, and the wizard can show the operator what
they are about to install before anything is written.

This adds a wire message, so `PROTOCOL_MAX` goes 1 → 2 in `atc/atc/protocol.py`
and `runner/autop_runner/protocol.py` in the same change set. Against an older
plane the endpoint 404s and the wizard falls back to asking for name, repos
and runtimes. The response carries no secret: names, repository full names,
runtime names and a job count, all of them already visible in the console to
the tenant who created the token. It is workspace-scoped through the
enrollment identity like every other runner route, and a used, expired or
revoked token gets 401.

## The wizard's steps

Each step is skipped when already satisfied, so a re-run is the recovery path.

1. **Preflight.** OS and architecture; not root; `docker` + Compose ≥ 2.24
   with a reachable daemon (container) or `git`, `gh` and Python 3.13 (direct
   host); `GET /healthz` on the plane; detection of an existing install
   (`~/.autop/container/runner.json`, an existing credential), which turns the
   run into a reconfigure.
2. **Token.** Hidden prompt on `/dev/tty`, or `AUTOP_ENROLL_TOKEN`, or
   `--token-stdin`. Rejected at once unless it looks like `autop_enroll_…`.
3. **Identity.** The endpoint above; the wizard prints "Runner `macmini-1`,
   repos `autop-dev/atc-alpha`, runtimes `claude`, 1 job at a time" and asks
   for confirmation.
4. **Clones directory.** Default `~/autop/repos`; for each policy repository a
   workspace path defaulting to `<dir>/<repo>`. For a missing clone the wizard
   prints the exact `git clone https://github.com/<full_name>` and offers to
   run it with the operator's own credentials (default: no). A missing clone
   is not fatal, and the wizard says plainly that such a repository reports
   not-ready and will get no jobs.
5. **Agent login.** An existing `~/.config/autop/agent.env` is reused
   untouched — mode and variable *names* validated, values never read.
   Otherwise, if `claude` is on the host, the wizard offers to run
   `claude setup-token` in front of the operator and writes only its output
   into a fresh 0600 file; otherwise a hidden paste with a short menu
   (`CLAUDE_CODE_OAUTH_TOKEN`, `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`,
   `GEMINI_API_KEY`). The runner still never reads this file at run time
   (D34): Docker passes it to the agent CLI.
6. **Execution mode.** Container unless `--execution direct-host`, which
   prints the existing FR-026 warning and requires typing the mode name to
   continue.
7. **Write files and pull.** Container mode: `~/.autop/container/` (0700)
   receives `runner.json` and the rendered `compose.yml`, pinned to the
   resolved image digest, with absolute paths baked in so later `compose`
   commands need no `AUTOP_*` exports; `agent-home/` is created host-owned; the
   image is pulled here, with progress, so step 9 waits only for registration.
   Direct host: `~/.autop/runner.json` (the CLI's default path) and the
   rendered service unit; no image, no compose file. The two locations stay
   separate as D64 requires, so a host runner's pid file and a container's can
   never be confused.
8. **Enroll.** `docker compose run --rm -T runner runner enroll --token-stdin`
   with the token fed on stdin: never in argv, never in the environment, never
   in shell history. The credential lands 0600 in `~/.autop/container`. Direct
   host calls the same code path in-process.
9. **Start and verify.** `compose up -d`, then wait up to 90 s for the
   `registered: repos=[…] runtimes=[…]` line and echo it back. Direct host
   installs and starts the launchd LaunchAgent or systemd user unit and tails
   its log.
10. **Boot persistence (FR-045).** Does what it can without `sudo`
    (`brew services start colima`, `systemctl --user enable`), and prints an
    explicit checklist for what it cannot: Docker Desktop's "Start when you
    sign in", `sudo systemctl enable docker`, `loginctl enable-linger`,
    automatic login on a headless Mac mini.
11. **Summary.** Every path written, the runner's name and ready
    capabilities, the console URL, and the drain / upgrade / remove commands.
    Never the token, never the credential.

## Image changes the published artifact forces

A prebuilt public image cannot take per-customer build arguments, so:

- It ships **all three** agent CLIs (`claude codex gemini`). The runtime set
  stays a `runner.json` and policy choice, not a build choice; `AGENT_CLIS`
  retires from the published path (`--build` still honours it).
- `AUTOP_UID`/`AUTOP_GID` retire too: the container runs as the invoking uid
  through `user:` in the rendered compose file, and the agent home becomes a
  bind mount under `~/.autop/container/agent-home` (host-owned) instead of a
  named volume that root would create. Clones and worktrees keep their owner
  on Linux, which is what the build args existed for.
- A local build stays available as `autop runner setup --build` for hosts the
  published image does not fit.

## Re-runs, upgrade, failure

**State comes from artifacts, never from a progress file**: the config file,
the compose file, the credential file, a running container. Nothing to drift.
Because the enrollment token is single-use, the wizard never asks for a second
one once a credential exists — and `enroll` writes that credential 0600 before
any later step can fail, so a failure at "start" or "boot persistence" costs a
re-run, not a new token from the console. Files are written atomically (temp
file, mode set before content, then rename).

**Upgrade**: `autop runner setup --upgrade` upgrades the wheel
(`uv tool upgrade` / `pipx upgrade`), re-renders `compose.yml` at the new
digest, drains (`compose stop`, up to the 65-minute grace period for the
current job), pulls, `up -d`.

**Every failure prints three things**: what failed, the equivalent manual
command from `INSTALL.md`, and how to resume. Exit codes extend the CLI's
existing set rather than inventing a scheme: 0 ok, 1 local configuration,
2 usage, **3 unmet prerequisite** (new), 4 credential rejected, 5 protocol
incompatible.

## Security properties

- The enrollment token reaches the container only on stdin — not argv, not the
  environment, not logs — and is scrubbed from exception text.
- `agent.env` is created under `umask 077`; `claude setup-token`'s output goes
  straight to the file, never through the logger; an existing file is
  inspected for mode and variable names only. The credential boundary is
  unchanged: the runner does not read, copy or proxy the provider login (D34).
- The installer refuses to run as root and refuses a world-readable
  `~/.autop`.
- The compose file pins the image by **digest**, so what starts is what the
  wizard resolved.
- `install.sh` is served over HTTPS with a published `sha256`; nothing else is
  piped into a shell.
- Plane responses and subprocess output pass through `redact.py` before any
  log line.

## Tests, per repository's existing gate

- **`runner`**: wizard tests against the in-process fake plane with every
  `subprocess` call monkeypatched and argv asserted (compose arguments,
  `git clone`, `claude setup-token`); a scripted fake tty for prompts;
  asserted file modes (0600 / 0700); and a canary test that the enrollment
  token never appears in argv, environment or captured logs. `install.sh`:
  `bash -n`, shellcheck, plus a functional run with a stubbed `PATH` and a
  temporary `HOME` asserting which installer it picks and the exact final
  `exec` argv.
- **`atc`**: the new endpoint — response shape; the token is *not* consumed (a
  following `register` still enrolls); used, expired and revoked tokens give
  401; cross-tenant gives 404; protocol negotiation at max 2.
- **`landing`**: the served `install.sh` is byte-identical to the runner's
  copy, correct content type, checksum matches.
- **`web`**: the one-liner in the enrollment panel with a copy button, plus
  screenshots at 1280×900 and 390×844.
- **CI (new)**: tag → PyPI trusted publishing; tag → multi-arch buildx to
  GHCR; both dry-run on pull requests.

## Restricted operator actions this needs

Creating the PyPI project for `autop-runner`; making the GHCR package public;
adding the publishing workflows and their environment/secrets; the first tag
and publish. All of them are operator hands, not the agent's.

## Decisions recorded

D67 (one-liner installer and the `autop runner setup` wizard), D68 (public
PyPI and GHCR distribution under proprietary licence, with the token-gated
alternatives rejected and the prompt-visibility trade-off stated), D69
(published image ships all three agent CLIs and runs as the invoking uid with
a bind-mounted agent home; `AGENT_CLIS` / `AUTOP_UID` build args retire from
the published path), D70 (protocol 2 adds the non-consuming enrollment read).
