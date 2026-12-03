# Quickstart: validating the setup wizard stories

Read-only checks and hand runs that prove each story end to end. Commands run from a checkout of `autop-dev/runner` unless stated. Nothing here touches a live engine from the test suite; the hand runs are on the operator's machines.

## Before implementation (state on 2026-10-08, runner 0.1.0)

```sh
.venv/bin/python - <<'EOF'
import inspect; from autop_runner.setup import prompts
print(inspect.getsource(prompts.Prompter.secret))      # the "if self.reader is not None" branch shadows getpass
EOF
docker pull ghcr.io/autop-dev/runner:does-not-exist 2>err.txt >out.txt; cat err.txt   # "Error response from daemon: manifest unknown" on stderr, nothing on stdout
```

On the Mac mini (Colima, mounts `/Users/alice/Projects` and `~/autop` only): `docker run --rm -v "$HOME/.gitconfig:/x:ro" alpine cat /x` → `cat: read error: Is a directory`; `colima ssh -- ls -ld /Users/$USER/.autop/container` → a root-owned directory.

## Unit-level checks (per story, after the change)

```sh
python3.13 -m venv .venv && .venv/bin/pip install -q -e ".[dev]"
.venv/bin/pytest -v tests/test_setup_prompts.py tests/test_setup_progress.py tests/test_setup_container.py tests/test_setup_wizard.py tests/test_cli.py   # US1
.venv/bin/pytest -v tests/test_setup_layout.py tests/test_setup_wizard.py tests/test_cli.py                                                                 # US2
.venv/bin/pytest -v tests/test_setup_engine.py tests/test_setup_container.py tests/test_setup_preflight.py tests/test_setup_wizard.py                     # US3
.venv/bin/pytest -v tests/test_setup_colima.py tests/test_setup_wizard.py                                                                                   # US4
.venv/bin/pytest -v tests/test_setup_engine_install.py tests/test_setup_wizard.py tests/test_cli.py                                                        # US5
.venv/bin/pytest -v && .venv/bin/ruff format --check . && .venv/bin/ruff check .
for f in $(git ls-files '*.sh'); do bash -n "$f"; done; shellcheck -S warning $(git ls-files '*.sh'); plutil -lint deploy/dev.autop.runner.plist
```

## US1 — prompts and progress, by hand

1. Terminal: `autop runner setup --url https://api.autop.dev` on a machine with a working engine and no runner state. Expect `Enrollment token: ` printed, nothing echoed while pasting, the cursor on the next line after Enter; `Directory holding your clones [~/autop/repos]: ` with the answer on the same line; `Pull ghcr.io/autop-dev/runner:<version>...` followed by Docker's own progress and `✓ Pull … (NNs)`; then `- Enroll this machine (3s)` style frames replaced by `✓ Enroll this machine (3s)`, `✓ Start the runner (…)`, `✓ Wait for the runner to register (up to 90s) (…)`.
2. Scripted: `AUTOP_ENROLL_TOKEN=… autop runner setup --url … --yes | cat -A` — every step is `<label>...` then `<label>: done in NNs`; no `^M` or `^[` anywhere.
3. Failure: point `--url` at an unreachable plane; the last lines are `✗ Enroll this machine (…)`, `setup: enrollment failed: …`, the manual pointer, and `run \`autop runner setup --url <that url>\` again` — paste it: it runs.
4. `autop runner setup` with no `--url` on an enrolled machine prints `setup: using the Autop URL from <credential path>`.

## US2 — root and identity, by hand

```sh
git config --global --unset user.name; mkdir -p ~/.config/git && printf '[user]\n\tname = Alice\n\temail = alice@example.com\n' > ~/.config/git/config
autop runner setup --url https://api.autop.dev          # no abort; renders ~/autop/runner/gitconfig
cat ~/autop/runner/gitconfig                             # exactly [user] name/email
grep -n 'source:' ~/autop/runner/compose.yml             # ~/autop/runner/gitconfig only; volumes: ~/autop/runner, ~/autop/runner/agent-home, ~/autop/repos
ls -ld ~/autop ~/autop/runner                            # 0700 state; nothing under ~/.autop for container mode
```

Migration: on a 0.1.0 install (`~/.autop/container/runner.json`), run `autop runner setup --url …`: expect "Moving the runner state from … to …", a drain with the old compose path, no token question, and the runner registered from `~/autop/runner/compose.yml`; `~/.autop/container` is gone.

## US3 — engine and probe, by hand

- Docker Desktop: `Checked: platform …, docker 29.x, compose 2.x, Docker Desktop 4.x.`; `docker run … --entrypoint sh` appears in `docker events` before the token prompt; `ls -a ~/autop/runner` during the probe shows two `.autop-probe-*` files that vanish afterwards.
- Mac mini (Colima mounts `/Users/alice/Projects`, `~/autop`): default run passes the probe. `autop runner setup --url … --home ~/elsewhere` stops with exit 3: the message names `~/elsewhere/runner`, `Colima (profile default)`, the mounts list, `colima start --mount /Users/<you>/elsewhere:w …`, `--home /Users/<you>/Projects/autop`, and the `colima ssh -- sudo rm -rf /Users/<you>/elsewhere/runner` line; no `runner.json` under `~/elsewhere`; no token was asked.
- Docker Desktop with `--home /opt/autop` (outside the shares): exit 3 with `Mounts denied` explained and the File-sharing / `--home` under `/Users` remedy.
- Podman (`DOCKER_HOST=unix://$XDG_RUNTIME_DIR/podman/podman.sock`): exit 3 naming Podman.
- Linux, user not in `docker`: the `docker` check names `sudo usermod -aG docker $USER`.

## US4 — Colima, by hand

1. Profile with `mounts: [{location: /Users/alice/Projects, writable: true}]`, interactive `autop runner setup --url …`: after the probe fails, a menu offers "Add /Users/<you>/autop to Colima's mounts and restart it", "Use --home /Users/<you>/Projects/autop", "Stop here". Choose the first with another container running: it lists the container and asks again; on yes: `colima stop -p default`, `colima start -p default --mount /Users/<you>/Projects:w --mount /Users/<you>/autop:w [--cpu 7 --memory 12]`, a fresh probe, then the token prompt. `grep -A4 '^mounts' ~/.colima/default/colima.yaml` lists both mounts afterwards (if it does not, the printed manual edit is the fallback).
2. With the plane assigning 5 jobs on a 2 CPU / 2 GiB profile: "Colima profile default has 2 CPUs / 2 GiB; 5 job(s) at a time: recommended 7 CPUs / 12 GiB" and the offer to apply at a restart.
3. `colima stop` then run the wizard: "Colima is installed but not running. Start profile default now?" → `colima start -p default`, preflight continues.
4. At the end: "Start Colima at login with `brew services start colima`?" → `brew services list` shows `colima started` after yes.

## US5 — fresh machine, by hand

- macOS with Homebrew, no Docker: accept the install; observe `✓ brew install colima docker docker-compose (…)`, the plugin link at `~/.docker/cli-plugins/docker-compose`, `✓ colima start … --mount /Users/<you>/autop:w --vm-type vz --mount-type virtiofs --cpu N --memory M (…)`, the autostart offer, `Checked: … Colima (profile default)`, the probe, the token prompt. `colima list` shows the VM; `grep location ~/.colima/default/colima.yaml` shows `/Users/<you>/autop` and not `/Users/<you>` alone.
- `--yes` without `--install-engine`: exit 3, message ends with the `--install-engine` line; `--yes --install-engine`: installs without a question.
- macOS without Homebrew: the Homebrew line and the commands, exit 3, nothing installed.
- Linux without Docker: the apt/dnf commands, `usermod`, `systemctl enable --now docker`, exit 3; `history` shows no `sudo` run by the wizard.
- Docker Desktop installed but quit: "Docker Desktop is installed but not running. Start it?" → the app launches, the wizard waits, preflight continues.

## Epic acceptance (SC-003, SC-004)

On the Mac mini, remove the operator's workaround (`HOME=~/autop …`, hand-written `~/autop/.gitconfig`), run `curl -fsSL https://autop.dev/install.sh | sh` from the released version, and reach `registered: repos=[…]` with no mount change, no hand edit and no visible token.
