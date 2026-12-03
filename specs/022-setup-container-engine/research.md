# Research: setup wizard prompts, progress, engine-visible root, probe, Colima, engine install

Read-only findings of 2026-10-08 that the plan relies on. Every claim was observed in the named file, command or document; items marked *(documented, not re-verified here)* come from vendor documentation fetched today and choose remedy text only — the probe is the authority at run time. Runner checkout at `bae73b7` (0.1.0 plus the approval-gate merge).

## R1 — Why the token was echoed and the question invisible

- `runner/autop_runner/setup/prompts.py:34–42` `Prompter.open()` opens `/dev/tty` for reading and writing on every interactive run and returns `cls(interactive=True, reader=reader, writer=writer)`.
- `:82–88` `secret()`: `if self.reader is not None: return (self._readline() or "").strip()` — commented "Tests inject a reader; a real run uses getpass". Because `open()` always injects the `/dev/tty` reader, production never reaches `getpass.getpass(f"{question}: ")`: nothing is printed and the line is read with the terminal's echo on.
- `tests/test_setup_prompts.py` `scripted()` and `test_secret_reads_without_echo_and_is_not_written_to_the_transcript` use a `StringIO` reader, so the real path is untested.
- `getpass.unix_getpass` opens `/dev/tty` itself and cannot be pointed at a test pseudo-terminal; it also falls back to `sys.stdin` with a warning when no controlling terminal exists (CI). Decision: read hidden input ourselves with `termios` on the prompter's reader fd when `reader.isatty()`, mirroring what getpass does (clear `ECHO`, `tcsetattr(TCSADRAIN)`, write `\n` after the read, restore in `finally`), and keep the non-tty reader as the scripted path. A pseudo-terminal from `pty.openpty()` makes it testable on macOS and Linux (the CI matrix is `ubuntu-latest` and `macos-latest`, `runner/.github/workflows/ci.yml:26`); `pty`, `termios` and `tty` import fine in the runner venv.
- `ask()`/`confirm()` (`:47–63`) print the question with `self.say(...)`, which is `print(text, file=stream, flush=True)` — a trailing newline. Observed in the operator's transcript: `Directory holding your clones [~/autop/repos]:` followed by the answer on the next line. Fix: `say(text, end="")` for prompts.
- `cli.py:273` `cmd_enroll` uses `getpass.getpass("Enrollment token: ")` directly (the `autop runner enroll` command); it prints its prompt and hides input correctly and is not part of this change.

## R2 — Why long steps are silent

- `setup/container.py:49–60` `_run()` calls `run(argv, capture_output=True, text=True, check=False)` for every docker call so that a failure can report `_last_meaningful(stdout) or _last_meaningful(stderr)` (compose writes progress lines on stderr; the child's own diagnostic is on stdout — `tests/test_setup_container.py::test_a_failure_reports_the_childs_own_line_not_composes_progress`).
- `resolve_digest()` (`:70–84`) pulls then inspects; `enroll()`, `up()`, `stop()` (a drain, "up to 65 minutes") and `wait_registered()` (polls `compose logs` every 2 s for 90 s) are all captured. `wizard._image_ref()` (`:531–548`) already warns for `--build` that there is "no output until it finishes".
- `docker pull` channels, measured today with Docker 29.8.0: a successful pull writes every progress line to **stdout** (`3.20: Pulling from library/alpine`, `… Pull complete`, `Digest: …`, `Status: …`), nothing to stderr; a failed pull writes `Error response from daemon: manifest unknown` to **stderr**, nothing to stdout. Decision: on a terminal, run the pull with `stdout=<tty writer>` and `stderr=PIPE` so Docker renders its own interactive progress and the failure line is still captured; elsewhere keep `capture_output=True`.
- `docs/platform-baseline/installer.md:195–199` (step 7) already states the image "is pulled here, with progress"; the implementation fell short of the design record.
- No spinner or progress helper exists in the package (`grep -rn "isatty\|termios\|spinner"` over `autop_runner/` finds nothing besides `tools/tool_output.py`'s job-side progress marker, which is unrelated). Decision: a small `setup/progress.py` with a `Step` context manager (thread-driven in-place indicator on a tty, one start and one finish line otherwise), stdlib only.
- The `machine` fixture in `tests/test_setup_wizard.py` runs with `assume_yes=True`, so `Prompter.open` returns a non-interactive prompter whose `writer` is `None` and `say` prints to stdout (captured by `capsys`). Plain step lines will therefore appear in those tests' output unchanged in structure.

## R3 — The resume hint and the plane URL

- `wizard.py:67–71` `RESUME = "Nothing already done is lost: run \`autop runner setup\` again to resume. …"`; `cli.py:386–390` `cmd_setup` requires `--url` or `AUTOP_URL` and fails with `setup: pass --url or set AUTOP_URL`. `landing/public/install.sh:94` always `exec`s `autop runner setup --url "$API_URL" "$@"`. Observed: the operator pasted the hint and got the error.
- `layout.runner_json()` writes `schema_version`, `name`, `labels`, `max_concurrent_jobs`, `repos`, `repos_dir`, `runtimes` — no URL. `credstore.Credential(url=…, runner_id=…, token=…)` is written by `wizard._enroll_here` and by the container's `autop runner enroll`; `wizard._enrolled()` already loads it with `credstore.load(spot.credential, env={})`. Decision: reuse the credential's `url` when no `--url`/`AUTOP_URL` is given (container layout, then direct-host), and make `RESUME` an f-string carrying the URL (and the mode). Rejected: recording the URL in `runner.json` (a schema change for a value the credential already holds).

## R4 — What the compose file binds, and what the Mac mini engine saw

- `setup/templates/compose.yml.tmpl`: binds `$state:/home/autop/.autop` (the state directory, holding `runner.json`, the credential and `agent-home/`), `$agent_home:/home/autop/.claude` (inside the state directory), `$repos_dir:$repos_dir`, and `$gitconfig` as a single-file bind to `/home/autop/.gitconfig` (`read_only: true`, `bind: create_host_path: false`); `env_file: $agent_env` is read by the Compose client on the host — Compose documentation: env files are read by the CLI and passed as environment — so `agent.env` needs no engine visibility.
- `layout.layout()` puts container state at `<root>/container` with `ROOT = ~/.autop`; `wizard.DEFAULT_REPOS_DIR = "~/autop/repos"`; `wizard._write()` checks `gitconfig.exists()` on the host and aborts otherwise ("the container mounts it read-only for the commit identity").
- The Mac mini (operator, 2026-10-08): `docker context ls` → `colima *` at `unix:///Users/alice/.colima/default/docker.sock`; `docker info` → `Ubuntu 24.04.4 LTS | colima`; profile `vmType: vz`, `mountType: virtiofs`, mounts `/Users/alice/Projects` and `~/autop` only. `~/.gitconfig` is a regular 406-byte host file; `docker run --rm -v "$HOME/.gitconfig:/x:ro" alpine cat /x` → `cat: read error: Is a directory`. Inside the VM `/Users/alice/.autop/container` is a root-owned (0:0) directory holding only an empty `agent-home`, created by dockerd on an earlier failed bind; `/Users/alice/.gitconfig` exists in the VM as a directory. The second run's enrollment failed with `config /home/autop/.autop/runner.json: config file not found` from inside the container.
- Conclusion: existence on the host proves nothing about what the engine sees; a phantom path in the VM makes a later bind "succeed" against the wrong object; and a single-file bind needs its *directory* mounted (Lima mounts are directory-granular). Operator decision: never require `~` to be mounted. The design therefore keeps every bind under one root (`--home`, default `~/autop`, which already holds the default clones directory and is one of the two mounts on the Mac mini) and renders the identity into it.

## R5 — Git identity without executing git

- git reads `~/.gitconfig` and `$XDG_CONFIG_HOME/git/config` (default `~/.config/git/config`), the latter *first*, with later files overriding earlier ones for the same key (git-config documentation: XDG file, then `~/.gitconfig`, then the repository file). The format is INI-like with `\t` or space indentation; `configparser` treats indented lines as continuations, so a 15-line line-based parser (section header `[user]`, `key = value`, `#`/`;` comments, double-quoted values) is used instead. `include`/`includeIf` are not followed (out of scope; the operator's own identity is in one of the two files or is asked for).
- Running `git` is avoided: a fresh macOS account without the Command Line Tools pops a GUI dialog on the first `git` invocation, and container mode never required `git` on the host.
- The rendered file contains only `[user]\n\tname = …\n\temail = …\n`, so credential helpers, `url.<base>.insteadOf` rewrites (which `deploy/INSTALL.md:241–245` already warns can break pushes) and includes never reach the container.

## R6 — Engine identification signals

Observed on this machine (Docker Desktop 4.91.0, Docker 29.8.0): `docker context ls` → `desktop-linux *` at `unix:///Users/alice/.docker/run/docker.sock`; `docker info --format '{{.OperatingSystem}} | {{.Name}} | {{.ServerVersion}} | {{.NCPU}} | {{.MemTotal}} | {{.OSType}} | {{.Architecture}}'` → `Docker Desktop | runner-host | 29.8.0 | 10 | 25159561216 | linux | aarch64`; `docker version --format '{{.Server.Platform.Name}}'` → `Docker Desktop 4.91.0 (239619)`.

| Engine | Signal (`docker info` unless stated) | Source |
|---|---|---|
| Docker Desktop | `OperatingSystem == "Docker Desktop"`; `Server.Platform.Name` starts with `Docker Desktop <version>` | observed |
| Colima | `Name == "colima"` or `colima-<profile>` (Colima's default hostname, `embedded/defaults/colima.yaml`); endpoint `~/.colima/<profile>/docker.sock` (FAQ "Docker socket location"; the default profile's socket is `~/.colima/default/docker.sock`, older `~/.colima/docker.sock`) | Mac mini + Colima docs |
| OrbStack | `OperatingSystem == "OrbStack"` *(documented, not re-verified)* | OrbStack docs |
| Rancher Desktop | context `rancher-desktop`; endpoint under `~/.rd/` *(documented, not re-verified)* | Rancher Desktop docs |
| Docker Engine (rootless) | `SecurityOptions` contains `name=rootless` | Docker docs |
| Docker Engine (snap) | `DockerRootDir` starts with `/var/snap/docker` | snap layout |
| Podman emulation | `Server.Platform.Name` contains `Podman` or endpoint contains `podman` | Podman docs |
| Effective endpoint | `DOCKER_HOST` when set (the CLI warns if a non-default context is also current); else `docker context inspect "$(docker context show)" --format '{{.Endpoints.docker.Host}}'` | Docker CLI docs |
| Socket refused | `docker version` client ok, server error containing `permission denied while trying to connect` | Docker docs (Linux post-install) |

Identification picks remedy text; it never gates by itself (FR-017). Podman is refused (FR-018) because the rendered compose file relies on `group_add`, `cap_drop: [ALL]`, `security_opt: no-new-privileges`, `init: true` and `bind.create_host_path: false`, none of which the runner has tested under Podman.

## R7 — Probe design and the image to use

- Docker Hub's unauthenticated pull limit is 100 pulls per 6 hours per IPv4 address (docs.docker.com "Docker Hub usage"), so a `busybox`/`alpine` probe would add a Hub dependency and a rate-limit failure mode. The runner image is pulled from GHCR anyway (`wizard._image_ref` → `container.resolve_digest`), is `python:3.13-slim`-based with `sh`, and is already what the compose file will run. Decision: probe with the pinned image (`--pull never`), `--entrypoint sh`, `--user <uid>:<gid> --group-add 0` as `compose.yml.tmpl` sets `user:`/`group_add`.
- Round trip: the host writes a 0600 marker `.autop-probe-<16 hex>` into the state directory and the clones directory; the container `cat`s each (proves visibility of the *real* directory and 0600 readability as the mapped uid), `test -f /probe/state/gitconfig` and compares its byte size with the host's (proves the single-file bind target is the host file, not a phantom directory), then `touch`es `.autop-probe-<hex>.w` in each (proves writability); the host checks the `.w` files exist and `st_uid == os.getuid()` (proves ownership mapping, which is what makes `prepare_repo` clones writable later), and removes all four files in `finally`.
- Failure classification from the container's output lines (`OK state`, `MISSING state`, `UNREADABLE state`, `IDENTITY-NOT-FILE`, `IDENTITY-SIZE`, `UNWRITABLE repos`) and from `docker run` failing outright (Docker Desktop: stderr `Mounts denied: The path … is not shared from the host`; a missing image: `--pull never` error).
- Directories must exist for the probe. `wizard._write()` already creates the root (0700), the state directory and the clones directory (`make_private`, `repos_dir.mkdir`, the `chown` hint for a root-created directory); moving those creations before the probe narrows "nothing is written until preflight passes" (`preflight.py` docstring; `wizard.py` docstring) to "no configuration file is written"; on failure the machine has empty directories under the root it chose, nothing else.
- Order consequence: `_repos_dir()` depends only on flags, the previous config and a question (not on the plan), so the clones-directory question can move before the token; `_note_uncloned()` needs the plan and stays after it; `_image_ref()` is a read of the engine's store and moves before the token (and before the `--upgrade` drain, which only has to precede the compose rewrite).

## R8 — Colima facts

- `embedded/defaults/colima.yaml` (fetched today): `cpu: 2`, `memory: 2` (GiB), `disk: 100`, `vmType: qemu` by default (`vz` available), `mountType: sshfs` for qemu / `virtiofs` for vz, `mounts: []` with the comment "Colima default behaviour: $HOME is mounted as writable"; `config/config.go` `MountsOrDefault()`: an explicit empty list means `{Location: HomeDir, Writable: true}`, a non-empty list means exactly those mounts; `Mount{Location, MountPoint, Writable}`.
- `cmd/list.go`: `colima list --json` encodes one JSON object per instance with `name`, `status`, `arch`, `cpus`, `memory` (bytes), `disk` (bytes), `runtime`, `address`.
- README: "modify an existing VM to 4CPUs and 8GiB memory: `colima start --cpu 4 --memory 8`"; `--mount <path>:w` adds a writable mount; `--vm-type=vz` on macOS 13+. FAQ: autostart with `brew services start colima` (Homebrew's formula runs `colima start -f`, `keep_alive successful_exit: true`); "Issue with Docker bind mount showing empty": a bind outside the VM's mounts "will start without raising any errors but the mapped mountpoint on the container will be empty" — edit `mounts` and `colima restart`; "Mount path with spaces is not supported" by Lima.
- Phantom cleanup (operator's VM): `colima ssh -- sudo rm -rf <path>` removes a VM-local directory dockerd created; printed as a remedy, never executed.
- Profile from the endpoint: `~/.colima/<profile>/docker.sock` → `<profile>`.

## R9 — Homebrew, Docker CLI and the Compose plugin on macOS

- Homebrew `docker` formula is the CLI only; `docker-compose` is a CLI plugin whose caveat reads: "For Docker to find the plugin, add `cliPluginsExtraDirs` to `~/.docker/config.json`: `["#{HOMEBREW_PREFIX}/lib/docker/cli-plugins"]`". A symlink `~/.docker/cli-plugins/docker-compose → $(brew --prefix)/opt/docker-compose/bin/docker-compose` is the equivalent that needs no JSON editing of a file the user may own. Decision: the symlink. Without it `docker compose version` fails and preflight's compose check would reject a fresh install.
- `brew --prefix` is `/opt/homebrew` on Apple Silicon and `/usr/local` on Intel; never hard-code.
- Docker Desktop: `/Applications/Docker.app`; `open -a Docker` launches it; the daemon answers `docker version` once ready.

## R10 — Linux

- Docker's post-install docs: `sudo usermod -aG docker $USER` then re-login; `sudo systemctl enable --now docker`; install from Docker's apt repository on Debian/Ubuntu, `dnf` on Fedora. The wizard prints these for the family detected from `/etc/os-release` (`ID`/`ID_LIKE`) and exits 3; it never runs `sudo` (operator-approved default; `service.py` already follows the same rule for `systemctl enable docker` and `loginctl enable-linger`).
- Snap Docker's README: "This snap is confined … All files that `docker` needs access to should live within your `$HOME` folder"; the `home` interface excludes hidden top-level entries, so `~/autop` is visible and `~/.autop` is not *(documented, not re-verified)*.

## R11 — Tests and gates

- Runner suite today: `.venv/bin/pytest -q` on this machine (Apple Silicon, Python 3.13.6): 1436 passed in 6 min 50 s (one failure, `test_installed_version_is_the_declared_version`, is a stale editable install in this local venv, unrelated). CI `python` job ≈ 3 min on `ubuntu-latest` (spec 019 research, run 37637773634).
- Fixtures: `tests/test_setup_wizard.py::machine` answers docker calls by matching the joined argv; every story that adds a docker call (`context show`, `context inspect`, `info`, `run` probe, `ps`, `colima …`, `brew …`) extends that table. `tests/test_setup_container.py::Recorder` records kwargs, so the streaming decision (`stdout=<writer>, stderr=PIPE` vs `capture_output=True`) is assertable without I/O.
- Gates: `.venv/bin/pytest -v`, `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `bash -n` + `shellcheck -S warning` on `*.sh`, `plutil -lint deploy/dev.autop.runner.plist` (macOS); `docker build -f deploy/Dockerfile …` only when `deploy/` changes (US2 touches `deploy/compose.yml`'s defaults, not the Dockerfile).
