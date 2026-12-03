# Runner installer implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: use `superpowers:subagent-driven-development`
> (recommended) or `superpowers:executing-plans` to implement this plan
> task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** replace the twelve-step runner install with
`curl -fsSL https://autop.dev/install.sh | sh`, which installs the `autop`
command and hands over to an interactive `autop runner setup` wizard that ends
with the runner online.

**Architecture:** a ~100-line POSIX bootstrapper (a website asset on the
landing site) installs the wheel and `exec`s a Python wizard in
`autop_runner/setup/`; the wizard reads the runner's configured policy from a
new non-consuming plane endpoint (`GET /api/runner/v1/enrollment`, protocol 2),
asks only what it cannot know, renders `runner.json` and a digest-pinned
`compose.yml` from templates shipped in the wheel, enrolls with the token on
stdin, starts the container, and arranges boot persistence.

**Tech stack:** Python 3.13 (stdlib `argparse`/`subprocess`/`string.Template`,
`httpx` for the plane), POSIX `sh`, Docker Compose v2, FastAPI + psycopg on the
plane, Playwright for the console and landing checks.

**Design record:** `specs/001-atc-platform/installer.md`, decisions D67–D70.

---

## Order of work, and why

Phases run in this order so that **everything is testable before anything is
published**:

1. **Plane** (Tasks 1–3): protocol 2 and the enrollment read. Nothing else can
   be tested end to end without it.
2. **Runner client** (Tasks 4–5): protocol bump and `PlaneClient.enrollment()`.
3. **Wizard modules** (Tasks 6–11): pure-ish units with their own tests —
   prompts, preflight, agent login, file rendering, Docker calls, service units.
4. **Image and wiring** (Tasks 12–14): the arbitrary-uid image, the `setup`
   subcommand, `--upgrade`.
5. **Bootstrapper and console** (Tasks 15–17): `install.sh` (installable from a
   **local wheel** via `AUTOP_INSTALL_PACKAGE`, so it works before PyPI
   exists), the landing asset, the console panel.
6. **Docs** (Task 18), then a **live rehearsal with `--build`** (Task 19), and
   only then the **publish workflows** (Task 20, which ends in restricted
   operator actions).

Repository gates, run at the end of every task that touches that repository:

```sh
# atc
cd atc && .venv/bin/ruff format --check . && .venv/bin/ruff check . && .venv/bin/pytest -q
# runner
cd runner && .venv/bin/ruff format --check . && .venv/bin/ruff check . && .venv/bin/pytest -q
for f in $(git ls-files '*.sh'); do bash -n "$f"; done; shellcheck -S warning $(git ls-files '*.sh')
# web
cd web && npm run lint && npm run typecheck && npm test
# landing
cd landing && npm ci && npm run test:site
```

Store-backed `atc` tests need a database:

```sh
cd atc && docker compose -f deploy/compose.yml --env-file deploy/.env --profile dev up -d postgres-dev
export ATC_TEST_DATABASE_URL=postgresql://atc:atc@127.0.0.1:5433/atc
```

## File structure

**`atc`**

| File | Responsibility |
|---|---|
| `atc/protocol.py` (modify) | `PROTOCOL_MAX = 2` |
| `atc/store/runners.py` (modify) | `Offer` dataclass + `RunnerStore.offer()`: the tenant's configured policy resolved to repo full names |
| `atc/api/runner_v1.py` (modify) | `GET /enrollment`: enrollment-token-only read, does not consume |
| `tests/test_runner_protocol.py` (modify) | endpoint tests: shape, token survives, 401s, cross-tenant, protocol 2 |

**`runner`**

| File | Responsibility |
|---|---|
| `autop_runner/protocol.py` (modify) | `PROTOCOL_MAX = 2` |
| `autop_runner/client.py` (modify) | `_get_json()` + `enrollment()` (`None` on 404 = older plane) |
| `autop_runner/setup/__init__.py` (create) | exports `run_setup`, `EXIT_PREREQ` |
| `autop_runner/setup/prompts.py` (create) | every question, always on `/dev/tty`; non-interactive mode |
| `autop_runner/setup/preflight.py` (create) | platform, root, docker/compose, git/gh/python checks |
| `autop_runner/setup/agentenv.py` (create) | inspect / create `~/.config/autop/agent.env`; `claude setup-token` |
| `autop_runner/setup/layout.py` (create) | paths per mode, `runner.json` and `compose.yml` rendering, private writes |
| `autop_runner/setup/templates/compose.yml.tmpl` (create) | digest-pinned compose, arbitrary-uid |
| `autop_runner/setup/templates/dev.autop.runner.plist.tmpl` (create) | launchd unit for direct host |
| `autop_runner/setup/templates/autop-runner.service.tmpl` (create) | systemd user unit for direct host |
| `autop_runner/setup/container.py` (create) | `docker`/`compose` calls: digest, enroll on stdin, up, wait-for-registered, build |
| `autop_runner/setup/service.py` (create) | render + load launchd / systemd units |
| `autop_runner/setup/wizard.py` (create) | the ordered steps and their reporting |
| `autop_runner/cli.py` (modify) | `autop runner setup` subcommand and flags |
| `deploy/Dockerfile` (modify) | all three CLIs by default; arbitrary-uid-safe home |
| `deploy/compose.yml` (modify) | `user:`/`group_add` to match the new image |
| `deploy/INSTALL.md` (modify) | one-liner first, manual path as an appendix |
| `.github/workflows/ci.yml` (modify) | arbitrary-uid image check |
| `.github/workflows/release.yml` (create) | tag → PyPI (trusted publishing) + multi-arch GHCR |
| `tests/test_setup_*.py` (create) | one test module per wizard unit + a token canary |
| `tests/fakeplane.py` (modify) | serve `GET /enrollment`; knob for an older plane |

**`landing`** — `public/install.sh` (create, **canonical copy**),
`public/install.sh.sha256` (create), `firebase.json` (modify: `text/plain` +
`no-cache` for both), `tests/site.spec.mjs` (modify: serve `.sh`, run the
script with a stubbed `PATH`, verify the checksum), `.github/workflows/ci.yml`
(modify: `bash -n` + shellcheck), `public/index.html` (modify: show the
command).

**`web`** — `src/components/Enrollment.tsx` (modify),
`tests/runners-jobs.spec.ts` (modify), `screenshots/` (regenerate).

> **Correction to `installer.md` made in this plan (Task 15 applies it to the
> doc):** `install.sh` has **one** canonical copy, in `landing/public/`, tested
> by the landing repository. The design doc's dual-copy-with-identity-test is
> impossible — `runner` and `landing` are separate repositories and no test can
> see both — and a hand-copied duplicate would drift.

---

### Task 1: Plane protocol 2

**Files:**
- Modify: `atc/atc/protocol.py`
- Test: `atc/tests/test_runner_protocol.py`

- [ ] **Step 1: Write the failing test**

Add to `atc/tests/test_runner_protocol.py`:

```python
def test_protocol_2_is_offered_and_negotiated(world):
    api, alice, _project = world
    _info, runner = _runner(api, alice, "mini2")
    r = runner.register(protocol_min=1, protocol_max=2)
    assert r.status_code == 200, r.text
    assert r.json()["protocol"] == 2


def test_a_protocol_1_runner_still_negotiates_1(world):
    api, alice, _project = world
    _info, runner = _runner(api, alice, "mini1")
    r = runner.register(protocol_min=1, protocol_max=1)
    assert r.status_code == 200, r.text
    assert r.json()["protocol"] == 1
```

- [ ] **Step 2: Run the tests to verify the first one fails**

```sh
cd atc && .venv/bin/pytest -q tests/test_runner_protocol.py -k protocol_2 -x
```

Expected: FAIL — `assert 1 == 2`.

- [ ] **Step 3: Bump the plane's range**

In `atc/atc/protocol.py`, change `PROTOCOL_MAX = 1` to:

```python
# 2 adds GET /api/runner/v1/enrollment: the installer reads the tenant's
# configured policy behind an enrollment token without consuming it (D70).
PROTOCOL_MAX = 2
```

- [ ] **Step 4: Run both tests**

```sh
cd atc && .venv/bin/pytest -q tests/test_runner_protocol.py -k "protocol_2 or protocol_1_runner" -v
```

Expected: 2 passed.

- [ ] **Step 5: Full gate and commit**

```sh
cd atc && .venv/bin/ruff format --check . && .venv/bin/ruff check . && .venv/bin/pytest -q
git add atc/protocol.py tests/test_runner_protocol.py
git commit -m "feat: protocol 2 on the plane (D70)

The installer needs to read a runner's configured policy behind its
enrollment token; adding that message widens the range."
```

---

### Task 2: `RunnerStore.offer()` — the configured policy, resolved

**Files:**
- Modify: `atc/atc/store/runners.py`
- Test: `atc/tests/test_runner_protocol.py`

`policy.repo_ids == None` means "every repo of the workspace's projects";
`policy.runtimes == None` means "any runtime the runner reports", which the
wizard turns into a question, so `offer()` passes `None` through rather than
inventing a list.

- [ ] **Step 1: Write the failing test**

```python
def test_offer_resolves_policy_to_repo_full_names(world):
    api, alice, _project = world
    from atc.store.runners import RunnerStore

    info, _runner = _runner(api, alice, "offered", policy={"repo_ids": [API_REPO["id"]]})
    with api.services() as svc:
        offer = RunnerStore(svc.database(), info["workspace_id"]).offer(info["id"])
    assert offer.name == "offered"
    assert offer.repos == ("acme/api",)
    assert offer.runtimes is None
    assert offer.max_concurrent_jobs == 1


def test_offer_without_a_repo_policy_lists_every_project_repo(world):
    api, alice, _project = world
    from atc.store.runners import RunnerStore

    info, _runner = _runner(api, alice, "wide")
    with api.services() as svc:
        offer = RunnerStore(svc.database(), info["workspace_id"]).offer(info["id"])
    assert offer.repos == ("acme/api", "acme/control")
```

If `_runner()` does not already pass a `policy` kwarg through to the console
route, or the creation response has no `workspace_id`, read the console runner
route in `atc/atc/api/v1_runners.py` and adapt these two lines only — the
assertions stay as written. `api.services()` is the harness's accessor; if it
is named differently in `tests/harness.py`, use that name.

- [ ] **Step 2: Run it to verify it fails**

```sh
cd atc && .venv/bin/pytest -q tests/test_runner_protocol.py -k offer -x
```

Expected: FAIL — `AttributeError: 'RunnerStore' object has no attribute 'offer'`.

- [ ] **Step 3: Implement**

In `atc/atc/store/runners.py`, next to `Capability` add:

```python
@dataclasses.dataclass(frozen=True)
class Offer:
    """What the console configured for a runner, resolved for the installer
    (D70): repo *names* instead of ids, and `runtimes=None` still meaning
    "whatever the runner reports". No readiness, no secret."""

    name: str
    max_concurrent_jobs: int
    repos: tuple[str, ...]
    runtimes: tuple[str, ...] | None
```

and as a `RunnerStore` method, directly after `register()`:

```python
    def offer(self, runner_id: str) -> Offer:
        """Read-only: the installer turns this into `runner.json` (D70)."""
        with self.db.transaction() as conn:
            runner = self._get(conn, runner_id)
            policy_ids = runner.policy.get("repo_ids")
            permitted = (
                set(policy_ids)
                if policy_ids is not None
                else self._workspace_repo_ids(conn)
            )
            rows = conn.execute(
                "SELECT full_name FROM github_repos WHERE id = ANY(%s) "
                "ORDER BY full_name",
                (sorted(permitted),),
            ).fetchall()
        policy_runtimes = runner.policy.get("runtimes")
        return Offer(
            name=runner.name,
            max_concurrent_jobs=runner.max_concurrent_jobs,
            repos=tuple(str(r["full_name"]) for r in rows),
            runtimes=tuple(policy_runtimes) if policy_runtimes is not None else None,
        )
```

- [ ] **Step 4: Run the tests**

```sh
cd atc && .venv/bin/pytest -q tests/test_runner_protocol.py -k offer -v
```

Expected: 2 passed.

- [ ] **Step 5: Gate and commit**

```sh
cd atc && .venv/bin/ruff format --check . && .venv/bin/ruff check . && .venv/bin/pytest -q
git add atc/store/runners.py tests/test_runner_protocol.py
git commit -m "feat: RunnerStore.offer() resolves a runner's policy for the installer"
```

---

### Task 3: `GET /api/runner/v1/enrollment`

**Files:**
- Modify: `atc/atc/api/runner_v1.py`
- Modify: `atc/tests/harness.py` (a `get` on `RunnerClient`)
- Test: `atc/tests/test_runner_protocol.py`

- [ ] **Step 1: Add the harness method**

In `atc/tests/harness.py`, inside `class RunnerClient`, after `post`:

```python
    def get(self, path: str, token: str | None = None):
        return self.http.get(
            f"/api/runner/v1{path}",
            headers={"Authorization": f"Bearer {token or self.token}"},
        )
```

- [ ] **Step 2: Write the failing tests**

```python
def test_enrollment_read_describes_the_runner_without_consuming_the_token(world):
    api, alice, _project = world
    info, runner = _runner(api, alice, "mini", policy={"repo_ids": [API_REPO["id"]]})

    r = runner.get("/enrollment")
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["name"] == "mini"
    assert body["max_concurrent_jobs"] == 1
    assert body["policy"] == {"repos": ["acme/api"], "runtimes": None}
    assert body["protocol_max"] == 2
    assert "credential" not in body and "token" not in body

    # the token is still usable exactly once, for register
    assert runner.register(repos_ready=["acme/api"]).status_code == 200
    assert runner.get("/enrollment", token=info["enrollment_token"]).status_code == 401


def test_enrollment_read_rejects_a_credential_and_an_unknown_token(world):
    api, alice, _project = world
    _info, runner = _enrolled(api, alice)
    # a runner credential is not an enrollment token
    assert runner.get("/enrollment").status_code == 401
    assert runner.get("/enrollment", token="autop_enroll_nope").status_code == 401
    assert runner.get("/enrollment", token="").status_code == 401


def test_enrollment_read_dies_with_the_runner(world):
    api, alice, _project = world
    info, runner = _runner(api, alice, "doomed")
    assert alice.post(alice.ws(f"/runners/{info['id']}/revoke")).status_code in (200, 204)
    assert runner.get("/enrollment").status_code == 401
```

If the console's revoke route differs, check `atc/atc/api/v1_runners.py` and fix
that one call; the assertion stays.

- [ ] **Step 3: Run them to verify they fail**

```sh
cd atc && .venv/bin/pytest -q tests/test_runner_protocol.py -k enrollment_read -x
```

Expected: FAIL with 405 or 404 — the route does not exist.

- [ ] **Step 4: Implement the route**

In `atc/atc/api/runner_v1.py`, import `Offer`'s owner (`RunnerStore` is already
imported) and add immediately before the `# ── register` banner:

```python
# ── enrollment read (protocol 2, D70) ────────────────────────────────────────


@router.get("/enrollment")
def enrollment(request: Request) -> dict[str, Any]:
    """What the console configured for this runner, so `autop runner setup` can
    write `runner.json` without a paste. A *read*: the one-time token stays
    usable for the single `register` that follows, and the body carries nothing
    the tenant cannot already see in the console."""
    svc = _svc(request)
    db = svc.database()
    token = _bearer(request)
    if not token.startswith(ENROLLMENT_PREFIX):
        raise _unauthorized()
    identity = lookup_enrollment(db, token_hash(token))
    if identity is None:
        raise _unauthorized()
    offer = RunnerStore(db, identity.workspace_id).offer(identity.runner_id)
    return {
        "name": offer.name,
        "max_concurrent_jobs": offer.max_concurrent_jobs,
        "policy": {
            "repos": list(offer.repos),
            "runtimes": list(offer.runtimes) if offer.runtimes is not None else None,
        },
        "protocol_min": PROTOCOL_MIN,
        "protocol_max": PROTOCOL_MAX,
    }
```

- [ ] **Step 5: Run the tests**

```sh
cd atc && .venv/bin/pytest -q tests/test_runner_protocol.py -k enrollment_read -v
```

Expected: 3 passed.

- [ ] **Step 6: Check the canary suite still holds and commit**

```sh
cd atc && .venv/bin/pytest -q tests/test_canaries.py && .venv/bin/ruff format --check . \
  && .venv/bin/ruff check . && .venv/bin/pytest -q
git add atc/api/runner_v1.py tests/test_runner_protocol.py tests/harness.py
git commit -m "feat: GET /api/runner/v1/enrollment, a non-consuming policy read (D70)

The installer generates runner.json from what the tenant already configured
instead of asking for a paste. Reads only: issue_credential still owns the
single consumption of the token."
```

---

### Task 4: Runner protocol 2 and the client call

**Files:**
- Modify: `runner/autop_runner/protocol.py`, `runner/autop_runner/client.py`
- Modify: `runner/tests/fakeplane.py`
- Test: `runner/tests/test_setup_client.py` (create)

- [ ] **Step 1: Teach the fake plane the new route**

In `runner/tests/fakeplane.py`, extend `__init__` with:

```python
        self.offer: dict[str, Any] | None = {
            "name": "macmini-1",
            "max_concurrent_jobs": 2,
            "policy": {"repos": ["autop-dev/example"], "runtimes": ["claude"]},
            "protocol_min": 1,
            "protocol_max": 2,
        }
```

and at the top of `_handle`, right after `self.auth_headers.append(...)`:

```python
        if request.method == "GET":
            if path != "/enrollment":
                return httpx.Response(404, json={"detail": "not found"})
            if self.offer is None:  # a plane older than protocol 2
                return httpx.Response(404, json={"detail": "not found"})
            if token != ENROLL or self.enrollment_used:
                return httpx.Response(401, json={"detail": "invalid runner credential"})
            return httpx.Response(200, json=self.offer)
```

`body = json.loads(request.content or b"{}")` above it already tolerates an
empty GET body; leave it as is.

- [ ] **Step 2: Write the failing test**

Create `runner/tests/test_setup_client.py`:

```python
import pytest

from autop_runner.client import PlaneClient, Unauthorized
from autop_runner.protocol import PROTOCOL_MAX
from tests.fakeplane import CREDENTIAL, ENROLL, FakePlane


def client(fake: FakePlane, token: str = ENROLL) -> PlaneClient:
    return PlaneClient("https://api.autop.test", token, transport=fake.transport())


def test_protocol_max_is_2():
    assert PROTOCOL_MAX == 2


def test_enrollment_returns_the_offer_and_leaves_the_token_usable():
    fake = FakePlane(plane_range=(1, 2))
    plane = client(fake)
    offer = plane.enrollment()
    assert offer["name"] == "macmini-1"
    assert offer["policy"]["repos"] == ["autop-dev/example"]
    assert plane.register({"name": "macmini-1"})["enrolled"] is True


def test_enrollment_is_none_against_a_plane_without_the_route():
    fake = FakePlane(plane_range=(1, 1))
    fake.offer = None
    assert client(fake).enrollment() is None


def test_enrollment_rejects_a_credential():
    fake = FakePlane(plane_range=(1, 2))
    with pytest.raises(Unauthorized):
        client(fake, CREDENTIAL).enrollment()
```

- [ ] **Step 3: Run it to verify it fails**

```sh
cd runner && .venv/bin/pytest -q tests/test_setup_client.py -x
```

Expected: FAIL — `assert 1 == 2`, then `AttributeError: … 'enrollment'`.

- [ ] **Step 4: Implement**

In `runner/autop_runner/protocol.py`:

```python
PROTOCOL_MIN = 1
# 2 adds GET /api/runner/v1/enrollment (D70), used by `autop runner setup`;
# atc/atc/protocol.py carries the same value.
PROTOCOL_MAX = 2
```

In `runner/autop_runner/client.py`, after `_post`:

```python
    def _get_json(self, path: str) -> dict[str, Any] | None:
        """GET for the installer's reads. `None` means the plane does not have
        the route (a plane older than protocol 2), which is a fallback, not an
        error."""
        try:
            r = self._http.get(
                f"{self.url}/api/runner/v1{path}",
                headers={"Authorization": f"Bearer {self._token}"},
            )
        except httpx.HTTPError as exc:
            raise PlaneUnavailable(f"cannot reach Autop: {type(exc).__name__}") from exc
        if r.status_code == 200:
            return r.json()
        if r.status_code == 404:
            return None
        if r.status_code == 401:
            raise Unauthorized("the token was rejected (used, expired or revoked)")
        if r.status_code >= 500 or r.status_code == 429:
            raise PlaneUnavailable(f"Autop answered {r.status_code} for {path}")
        raise PlaneError(f"Autop answered {r.status_code} for {path}")
```

and in the calls section, before `register`:

```python
    def enrollment(self) -> dict[str, Any] | None:
        """The runner's configured policy behind an enrollment token, without
        consuming it (D70). `None` when the plane predates protocol 2."""
        return self._get_json("/enrollment")
```

- [ ] **Step 5: Run the tests**

```sh
cd runner && .venv/bin/pytest -q tests/test_setup_client.py -v
```

Expected: 4 passed.

- [ ] **Step 6: Gate and commit**

```sh
cd runner && .venv/bin/ruff format --check . && .venv/bin/ruff check . && .venv/bin/pytest -q
git add autop_runner/protocol.py autop_runner/client.py tests/fakeplane.py tests/test_setup_client.py
git commit -m "feat: protocol 2 and PlaneClient.enrollment() (D70)

A 404 means an older plane, so the installer falls back to asking instead of
failing."
```

---

### Task 5: `prompts.py` — questions on the controlling terminal

**Files:**
- Create: `runner/autop_runner/setup/__init__.py`, `runner/autop_runner/setup/prompts.py`
- Test: `runner/tests/test_setup_prompts.py`

`curl … | sh` leaves stdin pointing at the script, so prompts must read
`/dev/tty`. With `--yes` (or no tty at all) answers come from defaults and a
required answer that has no default is an error, never a hang.

- [ ] **Step 1: Write the failing test**

Create `runner/tests/test_setup_prompts.py`:

```python
import io

import pytest

from autop_runner.setup.prompts import Abort, Prompter


def scripted(*answers: str, interactive: bool = True) -> Prompter:
    return Prompter(
        interactive=interactive,
        reader=io.StringIO("".join(a + "\n" for a in answers)),
        writer=io.StringIO(),
    )


def test_ask_returns_the_answer_and_falls_back_to_the_default():
    p = scripted("~/work/repos", "")
    assert p.ask("Clones directory", default="~/autop/repos") == "~/work/repos"
    assert p.ask("Clones directory", default="~/autop/repos") == "~/autop/repos"


@pytest.mark.parametrize(
    ("typed", "default", "expected"),
    [("y", False, True), ("n", True, False), ("", True, True), ("", False, False)],
)
def test_confirm(typed, default, expected):
    assert scripted(typed).confirm("Clone it?", default=default) is expected


def test_choose_accepts_a_number_or_a_name_and_repeats_on_nonsense():
    p = scripted("nonsense", "2")
    assert p.choose("Variable", ["ANTHROPIC_API_KEY", "OPENAI_API_KEY"], default="ANTHROPIC_API_KEY") == "OPENAI_API_KEY"
    assert scripted("ANTHROPIC_API_KEY").choose(
        "Variable", ["ANTHROPIC_API_KEY", "OPENAI_API_KEY"], default="OPENAI_API_KEY"
    ) == "ANTHROPIC_API_KEY"


def test_non_interactive_takes_defaults_and_refuses_to_invent_an_answer():
    p = scripted(interactive=False)
    assert p.ask("Clones directory", default="~/autop/repos") == "~/autop/repos"
    assert p.confirm("Clone it?", default=False) is False
    with pytest.raises(Abort, match="needs an answer"):
        p.ask("Runner name", default=None)


def test_secret_reads_without_echo_and_is_not_written_to_the_transcript():
    written = io.StringIO()
    p = Prompter(interactive=True, reader=io.StringIO("autop_enroll_secret\n"), writer=written)
    assert p.secret("Enrollment token") == "autop_enroll_secret"
    assert "autop_enroll_secret" not in written.getvalue()
```

- [ ] **Step 2: Run it to verify it fails**

```sh
cd runner && .venv/bin/pytest -q tests/test_setup_prompts.py -x
```

Expected: FAIL — `ModuleNotFoundError: autop_runner.setup`.

- [ ] **Step 3: Implement**

Create `runner/autop_runner/setup/__init__.py`:

```python
"""`autop runner setup`: the interactive install the one-liner hands over to.

`install.sh` only puts this package on the machine; every question, file,
Docker call and service unit lives here, where the test suite can reach it
(design: specs/001-atc-platform/installer.md, D67).
"""

from __future__ import annotations

EXIT_OK = 0
EXIT_CONFIG = 1
EXIT_PREREQ = 3  # something the machine is missing; fix it and run again
```

Create `runner/autop_runner/setup/prompts.py`:

```python
"""Every question the installer asks.

Piped installs (`curl … | sh`) leave stdin pointing at the script, so prompts
read the controlling terminal instead. Without a terminal — `--yes`, CI, a
service — answers come from defaults and a question with no default is an
error, because a hang in an installer is worse than a refusal.

Secrets go through `secret()`, which never echoes and never reaches the
transcript the installer prints.
"""

from __future__ import annotations

import dataclasses
import getpass
from typing import TextIO


class Abort(RuntimeError):
    """The installer cannot continue without an answer it has no way to get."""


@dataclasses.dataclass
class Prompter:
    interactive: bool
    reader: TextIO | None = None
    writer: TextIO | None = None

    @classmethod
    def open(cls, *, assume_yes: bool) -> Prompter:
        """A prompter bound to /dev/tty, or a non-interactive one."""
        if assume_yes:
            return cls(interactive=False)
        try:
            reader = open("/dev/tty")  # noqa: SIM115 — closed with the process
            writer = open("/dev/tty", "w")  # noqa: SIM115
        except OSError:
            return cls(interactive=False)
        return cls(interactive=True, reader=reader, writer=writer)

    def say(self, text: str = "") -> None:
        stream = self.writer
        print(text, file=stream if stream is not None else None, flush=True)

    def ask(self, question: str, *, default: str | None) -> str:
        if not self.interactive:
            if default is None:
                raise Abort(f"{question} needs an answer; pass it as a flag")
            return default
        suffix = f" [{default}]" if default else ""
        self.say(f"{question}{suffix}: ")
        answer = (self._readline() or "").strip()
        if answer:
            return answer
        if default is None:
            raise Abort(f"{question} needs an answer")
        return default

    def confirm(self, question: str, *, default: bool) -> bool:
        if not self.interactive:
            return default
        self.say(f"{question} [{'Y/n' if default else 'y/N'}]: ")
        answer = (self._readline() or "").strip().lower()
        if answer in {"y", "yes"}:
            return True
        if answer in {"n", "no"}:
            return False
        return default

    def choose(self, question: str, options: list[str], *, default: str) -> str:
        if not self.interactive:
            return default
        while True:
            self.say(question)
            for index, option in enumerate(options, start=1):
                self.say(f"  {index}) {option}")
            answer = self.ask("Choice", default=default).strip()
            if answer in options:
                return answer
            if answer.isdigit() and 1 <= int(answer) <= len(options):
                return options[int(answer) - 1]
            self.say(f"'{answer}' is not one of them.")

    def secret(self, question: str) -> str:
        """Hidden input. Tests inject a reader; a real run uses getpass, which
        opens the terminal itself and never echoes."""
        if self.reader is not None:
            return (self._readline() or "").strip()
        if not self.interactive:
            raise Abort(f"{question} cannot be read without a terminal")
        return getpass.getpass(f"{question}: ").strip()

    def _readline(self) -> str | None:
        return None if self.reader is None else self.reader.readline()
```

- [ ] **Step 4: Run the tests**

```sh
cd runner && .venv/bin/pytest -q tests/test_setup_prompts.py -v
```

Expected: 8 passed (the `confirm` parametrisation counts as four).

- [ ] **Step 5: Gate and commit**

```sh
cd runner && .venv/bin/ruff format --check . && .venv/bin/ruff check . && .venv/bin/pytest -q
git add autop_runner/setup/__init__.py autop_runner/setup/prompts.py tests/test_setup_prompts.py
git commit -m "feat: installer prompts, bound to /dev/tty (D67)

A piped install has no usable stdin, and a non-interactive run must refuse
rather than hang."
```

---

### Task 6: `preflight.py` — what the machine must already have

**Files:**
- Create: `runner/autop_runner/setup/preflight.py`
- Test: `runner/tests/test_setup_preflight.py`

- [ ] **Step 1: Write the failing test**

Create `runner/tests/test_setup_preflight.py`:

```python
import subprocess

from autop_runner.setup import preflight


class FakeRun:
    """Records argv and answers from a scripted table."""

    def __init__(self, table: dict[str, tuple[int, str]]):
        self.table = table
        self.calls: list[list[str]] = []

    def __call__(self, argv, **kwargs):
        self.calls.append(list(argv))
        code, out = self.table.get(" ".join(argv), (127, ""))
        return subprocess.CompletedProcess(argv, code, stdout=out, stderr="")


DOCKER_OK = {
    "docker version --format {{.Server.Version}}": (0, "27.3.1\n"),
    "docker compose version --short": (0, "2.29.1\n"),
}


def test_container_mode_is_satisfied_by_docker_and_compose():
    checks = preflight.checks("container", run=FakeRun(DOCKER_OK), system="Darwin", machine="arm64", euid=501)
    assert [c.name for c in checks if not c.ok] == []


def test_old_compose_is_named_as_the_unmet_requirement():
    table = dict(DOCKER_OK, **{"docker compose version --short": (0, "2.20.0\n")})
    failed = [c for c in preflight.checks("container", run=FakeRun(table), system="Linux", machine="x86_64", euid=1000) if not c.ok]
    assert [c.name for c in failed] == ["compose"]
    assert "2.24" in failed[0].detail


def test_root_and_unsupported_platforms_fail_before_anything_else():
    as_root = preflight.checks("container", run=FakeRun(DOCKER_OK), system="Linux", machine="x86_64", euid=0)
    assert [c.name for c in as_root if not c.ok] == ["user"]
    windows = preflight.checks("container", run=FakeRun(DOCKER_OK), system="Windows", machine="x86_64", euid=1000)
    assert [c.name for c in windows if not c.ok] == ["platform"]


def test_direct_host_wants_git_and_gh_not_docker(monkeypatch):
    monkeypatch.setattr(preflight.shutil, "which", lambda name: None if name == "gh" else f"/usr/bin/{name}")
    run = FakeRun({})
    failed = [c for c in preflight.checks("direct-host", run=run, system="Darwin", machine="arm64", euid=501) if not c.ok]
    assert [c.name for c in failed] == ["gh"]
    assert run.calls == []


def test_unmet_message_lists_every_failure_once():
    table = dict(DOCKER_OK, **{"docker version --format {{.Server.Version}}": (1, "")})
    checks = preflight.checks("container", run=FakeRun(table), system="Linux", machine="x86_64", euid=1000)
    message = preflight.unmet_message(checks)
    assert "docker" in message
    assert message.count("docker") == 1
```

- [ ] **Step 2: Run it to verify it fails**

```sh
cd runner && .venv/bin/pytest -q tests/test_setup_preflight.py -x
```

Expected: FAIL — `ModuleNotFoundError: autop_runner.setup.preflight`.

- [ ] **Step 3: Implement**

Create `runner/autop_runner/setup/preflight.py`:

```python
"""What the machine must already have before the installer touches anything.

Everything here is a *read*: no file is written and no container is started
until every check passes, so a machine that is missing Docker looks exactly as
it did before the install attempt. Installing a container runtime is out of
scope (installer.md): the message names the missing thing and stops with
EXIT_PREREQ.
"""

from __future__ import annotations

import dataclasses
import os
import platform
import shutil
import subprocess
from collections.abc import Callable, Sequence

SUPPORTED_SYSTEMS = {"darwin", "linux"}
SUPPORTED_MACHINES = {"arm64", "aarch64", "x86_64", "amd64"}
MIN_COMPOSE = (2, 24)


@dataclasses.dataclass(frozen=True)
class Check:
    name: str
    ok: bool
    detail: str


def _version(text: str) -> tuple[int, ...]:
    parts: list[int] = []
    for chunk in text.strip().lstrip("v").split("."):
        digits = "".join(c for c in chunk if c.isdigit())
        if not digits:
            break
        parts.append(int(digits))
    return tuple(parts)


def checks(
    mode: str,
    *,
    run: Callable[..., subprocess.CompletedProcess] = subprocess.run,
    system: str | None = None,
    machine: str | None = None,
    euid: int | None = None,
) -> list[Check]:
    """Ordered, cheap, and all of them reported — an operator fixing two
    missing tools should learn both in one run."""
    system = (system or platform.system()).lower()
    machine = (machine or platform.machine()).lower()
    euid = os.geteuid() if euid is None else euid
    result = [
        Check(
            "platform",
            system in SUPPORTED_SYSTEMS and machine in SUPPORTED_MACHINES,
            f"{system}/{machine}; Autop supports macOS and Linux on arm64 or x86_64",
        ),
        Check(
            "user",
            euid != 0,
            "run the installer as the user that will own the clones, not as root",
        ),
    ]
    if any(not c.ok for c in result):
        return result  # nothing below can be trusted on a wrong platform
    if mode == "container":
        server = _command(run, ["docker", "version", "--format", "{{.Server.Version}}"])
        result.append(
            Check(
                "docker",
                server is not None,
                "Docker is not installed or its daemon is not running "
                "(Docker Desktop, Colima or Docker Engine)",
            )
        )
        compose = _command(run, ["docker", "compose", "version", "--short"])
        result.append(
            Check(
                "compose",
                compose is not None and _version(compose) >= MIN_COMPOSE,
                f"Docker Compose {MIN_COMPOSE[0]}.{MIN_COMPOSE[1]} or newer is "
                f"required (found {compose.strip() if compose else 'nothing'})",
            )
        )
    else:
        for tool in ("git", "gh"):
            result.append(
                Check(tool, shutil.which(tool) is not None, f"{tool} is not on PATH")
            )
    return result


def _command(run: Callable[..., subprocess.CompletedProcess], argv: Sequence[str]) -> str | None:
    try:
        done = run(list(argv), capture_output=True, text=True, timeout=30, check=False)
    except (OSError, subprocess.SubprocessError):
        return None
    return done.stdout if done.returncode == 0 else None


def unmet_message(result: Sequence[Check]) -> str:
    failed = [c for c in result if not c.ok]
    if not failed:
        return ""
    lines = ["This machine is not ready yet:"]
    lines += [f"  - {c.name}: {c.detail}" for c in failed]
    lines.append("Fix those and run the installer again.")
    return "\n".join(lines)
```

- [ ] **Step 4: Run the tests**

```sh
cd runner && .venv/bin/pytest -q tests/test_setup_preflight.py -v
```

Expected: 5 passed.

- [ ] **Step 5: Gate and commit**

```sh
cd runner && .venv/bin/ruff format --check . && .venv/bin/ruff check . && .venv/bin/pytest -q
git add autop_runner/setup/preflight.py tests/test_setup_preflight.py
git commit -m "feat: installer preflight, read-only and exhaustive

Nothing is written until the machine passes, so a failed attempt leaves no
trace; every failure is reported in one run."
```

---

### Task 7: `agentenv.py` — the customer's agent login

**Files:**
- Create: `runner/autop_runner/setup/agentenv.py`
- Test: `runner/tests/test_setup_agentenv.py`

The runner must never read, copy or proxy the provider credential (D34). The
installer may *create* the file the customer's Docker reads, and may run
`claude setup-token` on their behalf, but never logs a value and never inspects
an existing file's values.

- [ ] **Step 1: Write the failing test**

Create `runner/tests/test_setup_agentenv.py`:

```python
import stat
import subprocess

import pytest

from autop_runner.setup import agentenv


def test_write_creates_a_0600_file_with_only_that_variable(tmp_path):
    path = tmp_path / "config" / "autop" / "agent.env"
    agentenv.write(path, "CLAUDE_CODE_OAUTH_TOKEN", "sk-ant-secret")
    assert path.read_text() == "CLAUDE_CODE_OAUTH_TOKEN=sk-ant-secret\n"
    assert stat.S_IMODE(path.stat().st_mode) == 0o600
    assert stat.S_IMODE(path.parent.stat().st_mode) == 0o700


def test_inspect_reports_variable_names_and_never_values(tmp_path):
    path = tmp_path / "agent.env"
    path.write_text("# mine\nCLAUDE_CODE_OAUTH_TOKEN=sk-ant-secret\nOPENAI_API_KEY=sk-oai\n")
    path.chmod(0o600)
    found = agentenv.inspect(path)
    assert found is not None
    assert found.variables == ("CLAUDE_CODE_OAUTH_TOKEN", "OPENAI_API_KEY")
    assert found.usable is True
    assert "secret" not in repr(found)


def test_inspect_refuses_a_group_or_world_readable_file(tmp_path):
    path = tmp_path / "agent.env"
    path.write_text("ANTHROPIC_API_KEY=x\n")
    path.chmod(0o644)
    found = agentenv.inspect(path)
    assert found is not None and found.usable is False
    assert "600" in found.problem


def test_inspect_is_none_when_there_is_no_file(tmp_path):
    assert agentenv.inspect(tmp_path / "nope.env") is None


def test_setup_token_returns_the_last_line_and_does_not_log_it(caplog, monkeypatch):
    def fake_run(argv, **kwargs):
        assert argv == ["claude", "setup-token"]
        return subprocess.CompletedProcess(argv, 0, stdout="Logging in…\nsk-ant-oat-TOKEN\n", stderr="")

    with caplog.at_level("INFO"):
        token = agentenv.setup_token(run=fake_run)
    assert token == "sk-ant-oat-TOKEN"
    assert "sk-ant-oat-TOKEN" not in caplog.text


def test_setup_token_raises_when_the_cli_fails(monkeypatch):
    def fake_run(argv, **kwargs):
        return subprocess.CompletedProcess(argv, 1, stdout="", stderr="not logged in")

    with pytest.raises(agentenv.LoginFailed, match="claude setup-token"):
        agentenv.setup_token(run=fake_run)
```

- [ ] **Step 2: Run it to verify it fails**

```sh
cd runner && .venv/bin/pytest -q tests/test_setup_agentenv.py -x
```

Expected: FAIL — `ModuleNotFoundError: autop_runner.setup.agentenv`.

- [ ] **Step 3: Implement**

Create `runner/autop_runner/setup/agentenv.py`:

```python
"""The customer's agent login — the one file Autop must not look inside.

Docker reads `~/.config/autop/agent.env` and sets its variables in the
container; the agent CLI inherits them. The runner process never reads them
(D34), and neither does this module: `inspect` reports modes and variable
*names*, `write` puts one value in a 0600 file it creates itself, and
`setup_token` hands `claude setup-token`'s output straight to `write` without
logging it.
"""

from __future__ import annotations

import dataclasses
import logging
import os
import pathlib
import shutil
import subprocess
from collections.abc import Callable

DEFAULT_PATH = pathlib.Path("~/.config/autop/agent.env").expanduser()
# What the runtimes read; `claude setup-token` fills the first one.
KNOWN_VARIABLES = (
    "CLAUDE_CODE_OAUTH_TOKEN",
    "ANTHROPIC_API_KEY",
    "OPENAI_API_KEY",
    "GEMINI_API_KEY",
)
log = logging.getLogger("autop.setup")


class LoginFailed(RuntimeError):
    pass


@dataclasses.dataclass(frozen=True)
class Existing:
    path: pathlib.Path
    variables: tuple[str, ...]
    usable: bool
    problem: str = ""

    def __repr__(self) -> str:  # never let a value reach a log or a traceback
        return f"Existing(path={self.path!r}, variables={self.variables!r}, usable={self.usable!r})"


def inspect(path: pathlib.Path) -> Existing | None:
    """Mode and variable names only. `None` when there is no file."""
    try:
        mode = path.stat().st_mode & 0o777
    except FileNotFoundError:
        return None
    names: list[str] = []
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        names.append(line.split("=", 1)[0].strip())
    if mode & 0o077:
        return Existing(path, tuple(names), False, f"{path} must be chmod 600")
    if not names:
        return Existing(path, (), False, f"{path} names no variables")
    return Existing(path, tuple(names), True)


def write(path: pathlib.Path, variable: str, value: str) -> None:
    """Create the file with one variable, 0600 from the first byte."""
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    tmp = path.with_suffix(".tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as fh:
        fh.write(f"{variable}={value}\n")
    os.chmod(tmp, 0o600)
    os.replace(tmp, path)


def claude_available(which: Callable[[str], str | None] = shutil.which) -> bool:
    return which("claude") is not None


def setup_token(*, run: Callable[..., subprocess.CompletedProcess] = subprocess.run) -> str:
    """Run the customer's own `claude setup-token` and return its token.

    The value is returned, never logged: the only place it lands is the 0600
    file `write` creates.
    """
    log.info("running `claude setup-token` (its output is not logged)")
    try:
        done = run(
            ["claude", "setup-token"], capture_output=True, text=True, check=False
        )
    except OSError as exc:
        raise LoginFailed(f"could not run `claude setup-token`: {exc}") from exc
    lines = [line.strip() for line in (done.stdout or "").splitlines() if line.strip()]
    if done.returncode != 0 or not lines:
        raise LoginFailed(
            "`claude setup-token` did not produce a token; run it yourself and "
            "paste the result instead"
        )
    return lines[-1]
```

- [ ] **Step 4: Run the tests**

```sh
cd runner && .venv/bin/pytest -q tests/test_setup_agentenv.py -v
```

Expected: 6 passed.

- [ ] **Step 5: Gate and commit**

```sh
cd runner && .venv/bin/ruff format --check . && .venv/bin/ruff check . && .venv/bin/pytest -q
git add autop_runner/setup/agentenv.py tests/test_setup_agentenv.py
git commit -m "feat: installer handling of the agent login (D34 boundary kept)

inspect() reads modes and variable names, never values; setup-token's output
goes straight into a 0600 file and never into a log."
```

---

### Task 8: `layout.py` and the templates — the files the wizard writes

**Files:**
- Create: `runner/autop_runner/setup/layout.py`
- Create: `runner/autop_runner/setup/templates/compose.yml.tmpl`
- Modify: `runner/pyproject.toml` (package data)
- Test: `runner/tests/test_setup_layout.py`

- [ ] **Step 1: Write the failing test**

Create `runner/tests/test_setup_layout.py`:

```python
import json
import stat

import pytest

from autop_runner.config import RunnerConfig
from autop_runner.setup import layout as L


def test_layout_keeps_container_and_host_state_apart(tmp_path):
    container = L.layout("container", root=tmp_path / ".autop")
    host = L.layout("direct-host", root=tmp_path / ".autop")
    assert container.state == tmp_path / ".autop" / "container"
    assert container.config == container.state / "runner.json"
    assert container.compose == container.state / "compose.yml"
    assert container.agent_home == container.state / "agent-home"
    assert host.state == tmp_path / ".autop"
    assert host.config == tmp_path / ".autop" / "runner.json"
    assert host.compose is None


def test_runner_json_round_trips_through_the_real_config_loader(tmp_path):
    workspace = tmp_path / "repos" / "atc-alpha"
    workspace.mkdir(parents=True)
    text = L.runner_json(
        name="macmini-1",
        max_concurrent_jobs=2,
        repos={"autop-dev/atc-alpha": workspace},
        runtimes=["claude"],
    )
    assert json.loads(text)["schema_version"] == 1
    path = tmp_path / "runner.json"
    path.write_text(text)
    cfg = RunnerConfig.load(path)
    assert cfg.name == "macmini-1"
    assert cfg.repos[0].full_name == "autop-dev/atc-alpha"
    assert cfg.repos[0].workspace == workspace
    assert cfg.runtimes == ("claude",)


def test_write_private_is_0600_in_a_0700_directory(tmp_path):
    target = tmp_path / "state" / "runner.json"
    L.write_private(target, "{}\n")
    assert stat.S_IMODE(target.stat().st_mode) == 0o600
    assert stat.S_IMODE(target.parent.stat().st_mode) == 0o700
    L.write_private(target, '{"again": true}\n')  # idempotent
    assert target.read_text() == '{"again": true}\n'


def test_compose_yaml_pins_the_digest_and_runs_as_the_invoking_user(tmp_path):
    spot = L.layout("container", root=tmp_path / ".autop")
    text = L.compose_yaml(
        spot,
        image_ref="ghcr.io/autop-dev/runner@sha256:" + "a" * 64,
        repos_dir=tmp_path / "repos",
        uid=501,
        gid=20,
        agent_env=tmp_path / "agent.env",
        gitconfig=tmp_path / ".gitconfig",
    )
    assert "sha256:" + "a" * 64 in text
    assert ':latest' not in text
    assert 'user: "501:20"' in text
    assert 'group_add: ["0"]' in text          # writable HOME under any uid
    assert f"{tmp_path / 'repos'}:{tmp_path / 'repos'}" in text
    assert "AUTOP_EXECUTION: container" in text
    assert "stop_grace_period: 65m" in text
    assert str(spot.agent_home) in text        # bind mount, not a named volume
    assert "volumes:\n  agent-home" not in text


def test_compose_yaml_refuses_a_floating_tag(tmp_path):
    spot = L.layout("container", root=tmp_path / ".autop")
    with pytest.raises(ValueError, match="digest"):
        L.compose_yaml(
            spot,
            image_ref="ghcr.io/autop-dev/runner:0.1.0",
            repos_dir=tmp_path / "repos",
            uid=501,
            gid=20,
            agent_env=tmp_path / "agent.env",
            gitconfig=tmp_path / ".gitconfig",
        )
```

- [ ] **Step 2: Run it to verify it fails**

```sh
cd runner && .venv/bin/pytest -q tests/test_setup_layout.py -x
```

Expected: FAIL — `ModuleNotFoundError: autop_runner.setup.layout`.

- [ ] **Step 3: Write the template**

Create `runner/autop_runner/setup/templates/compose.yml.tmpl`:

```yaml
# Written by `autop runner setup` — re-run it rather than editing this file.
#
# The image is pinned by digest, so what starts is what the installer resolved.
# It runs as the invoking user (clones and worktrees keep their owner) with
# supplementary group 0, which is what makes the image's HOME writable under an
# arbitrary uid. Mounts, and nothing else of the host: the runner's own state,
# the agent CLI's writable state, the clones at their identical host path, and
# the git identity read-only. The agent login is read by Docker from the env
# file; the runner never reads it (D34).
name: autop-runner

services:
  runner:
    image: $image_ref
    restart: unless-stopped
    init: true
    user: "$uid:$gid"
    group_add: ["0"]
    stop_signal: SIGTERM
    stop_grace_period: 65m
    env_file:
      - path: $agent_env
        required: true
    environment:
      AUTOP_EXECUTION: container
    volumes:
      - $state:/home/autop/.autop
      - $agent_home:/home/autop/.claude
      - $repos_dir:$repos_dir
      - type: bind
        source: $gitconfig
        target: /home/autop/.gitconfig
        read_only: true
        bind:
          create_host_path: false
    network_mode: bridge
    cap_drop: [ALL]
    security_opt: ["no-new-privileges:true"]
    logging:
      driver: json-file
      options:
        max-size: "10m"
        max-file: "5"
```

- [ ] **Step 4: Implement `layout.py`**

Create `runner/autop_runner/setup/layout.py`:

```python
"""Where the installer puts things, and what it writes.

Pure rendering plus private writes: no subprocess, no network, so the shape of
every generated file is asserted in tests. The container and direct-host
layouts stay separate (D64) — a host `autop runner drain` must never signal a
pid recorded inside a container.
"""

from __future__ import annotations

import dataclasses
import json
import os
import pathlib
import string
from collections.abc import Mapping, Sequence

from autop_runner.config import SCHEMA_VERSION

ROOT = pathlib.Path("~/.autop").expanduser()
TEMPLATES = pathlib.Path(__file__).parent / "templates"


@dataclasses.dataclass(frozen=True)
class Spot:
    mode: str
    state: pathlib.Path
    config: pathlib.Path
    credential: pathlib.Path
    compose: pathlib.Path | None
    agent_home: pathlib.Path | None


def layout(mode: str, *, root: pathlib.Path = ROOT) -> Spot:
    state = root / "container" if mode == "container" else root
    return Spot(
        mode=mode,
        state=state,
        config=state / "runner.json",
        credential=state / "runner-credential.json",
        compose=state / "compose.yml" if mode == "container" else None,
        agent_home=state / "agent-home" if mode == "container" else None,
    )


def runner_json(
    *,
    name: str,
    max_concurrent_jobs: int,
    repos: Mapping[str, pathlib.Path],
    runtimes: Sequence[str],
) -> str:
    """The non-secret config, in the schema `RunnerConfig` validates."""
    return (
        json.dumps(
            {
                "schema_version": SCHEMA_VERSION,
                "name": name,
                "labels": [],
                "max_concurrent_jobs": max_concurrent_jobs,
                "repos": {
                    full_name: {"workspace": str(path)}
                    for full_name, path in sorted(repos.items())
                },
                "runtimes": list(runtimes),
            },
            indent=2,
        )
        + "\n"
    )


def compose_yaml(
    spot: Spot,
    *,
    image_ref: str,
    repos_dir: pathlib.Path,
    uid: int,
    gid: int,
    agent_env: pathlib.Path,
    gitconfig: pathlib.Path,
) -> str:
    if "@sha256:" not in image_ref:
        raise ValueError("the compose file pins the image by digest, not by tag")
    template = string.Template((TEMPLATES / "compose.yml.tmpl").read_text())
    return template.substitute(
        image_ref=image_ref,
        uid=uid,
        gid=gid,
        agent_env=agent_env,
        state=spot.state,
        agent_home=spot.agent_home,
        repos_dir=repos_dir,
        gitconfig=gitconfig,
    )


def write_private(path: pathlib.Path, text: str) -> None:
    """0700 directory, 0600 file, atomic: never world-readable, not even
    briefly, and a failed write never truncates the previous file."""
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    os.chmod(path.parent, 0o700)
    tmp = path.with_suffix(path.suffix + ".tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as fh:
        fh.write(text)
    os.chmod(tmp, 0o600)
    os.replace(tmp, path)
```

- [ ] **Step 5: Ship the template in the wheel**

In `runner/pyproject.toml`, replace the `package-data` line with:

```toml
[tool.setuptools.package-data]
autop_runner = ["hooks/*.sh", "setup/templates/*.tmpl"]
```

- [ ] **Step 6: Run the tests**

```sh
cd runner && .venv/bin/pytest -q tests/test_setup_layout.py -v
```

Expected: 5 passed.

- [ ] **Step 7: Gate and commit**

```sh
cd runner && .venv/bin/ruff format --check . && .venv/bin/ruff check . && .venv/bin/pytest -q
git add autop_runner/setup/layout.py autop_runner/setup/templates/compose.yml.tmpl \
        pyproject.toml tests/test_setup_layout.py
git commit -m "feat: installer file layout and the digest-pinned compose template

The template ships in the wheel, so no customer clones the runner repo; the
render refuses a floating tag and runs the container as the invoking uid."
```

---

### Task 9: `container.py` — the Docker calls

**Files:**
- Create: `runner/autop_runner/setup/container.py`
- Test: `runner/tests/test_setup_container.py`

- [ ] **Step 1: Write the failing test**

Create `runner/tests/test_setup_container.py`:

```python
import subprocess

import pytest

from autop_runner.setup import container
from autop_runner.setup.layout import layout

DIGEST = "sha256:" + "b" * 64


class Recorder:
    def __init__(self, *results):
        self.results = list(results)
        self.calls: list[dict] = []

    def __call__(self, argv, **kwargs):
        self.calls.append({"argv": list(argv), **kwargs})
        code, out = self.results.pop(0) if self.results else (0, "")
        return subprocess.CompletedProcess(argv, code, stdout=out, stderr="")

    @property
    def argvs(self):
        return [c["argv"] for c in self.calls]


def test_resolve_digest_pulls_then_reads_the_repo_digest(tmp_path):
    run = Recorder((0, ""), (0, f"ghcr.io/autop-dev/runner@{DIGEST}\n"))
    ref = container.resolve_digest("ghcr.io/autop-dev/runner:0.1.0", run=run)
    assert ref == f"ghcr.io/autop-dev/runner@{DIGEST}"
    assert run.argvs[0] == ["docker", "pull", "ghcr.io/autop-dev/runner:0.1.0"]
    assert run.argvs[1][:3] == ["docker", "image", "inspect"]


def test_resolve_digest_explains_a_failed_pull(tmp_path):
    run = Recorder((1, ""))
    with pytest.raises(container.DockerFailed, match="docker pull"):
        container.resolve_digest("ghcr.io/autop-dev/runner:0.1.0", run=run)


def test_enroll_passes_the_token_on_stdin_and_never_in_argv(tmp_path):
    spot = layout("container", root=tmp_path / ".autop")
    run = Recorder((0, "enrolled runner r-1\n"))
    container.enroll(spot, "autop_enroll_SECRET", url="https://api.autop.test", run=run)
    call = run.calls[0]
    assert call["argv"] == [
        "docker", "compose", "-f", str(spot.compose),
        "run", "--rm", "-T", "runner",
        "runner", "enroll", "--url", "https://api.autop.test", "--token-stdin",
    ]
    assert call["input"] == "autop_enroll_SECRET\n"
    assert "autop_enroll_SECRET" not in " ".join(call["argv"])
    assert "AUTOP_ENROLL_TOKEN" not in (call.get("env") or {})


def test_up_starts_detached(tmp_path):
    spot = layout("container", root=tmp_path / ".autop")
    run = Recorder((0, ""))
    container.up(spot, run=run)
    assert run.argvs[0][-2:] == ["up", "-d"]


def test_wait_registered_returns_the_line_and_gives_up_politely(tmp_path):
    spot = layout("container", root=tmp_path / ".autop")
    late = Recorder(
        (0, "starting\n"),
        (0, "starting\nregistered: repos=['autop-dev/atc-alpha'] runtimes=['claude']\n"),
    )
    slept: list[float] = []
    line = container.wait_registered(spot, run=late, sleep=slept.append, timeout=10, clock=iter([0, 1, 2]).__next__)
    assert "repos=['autop-dev/atc-alpha']" in line
    assert slept == [2.0]

    never = Recorder(*[(0, "starting\n")] * 5)
    with pytest.raises(container.NotRegistered):
        container.wait_registered(spot, run=never, sleep=lambda _s: None, timeout=4, clock=iter([0, 1, 2, 3, 4, 5]).__next__)


def test_build_tags_a_local_image(tmp_path):
    run = Recorder((0, ""))
    container.build("autop/runner:local", context=tmp_path, run=run)
    assert run.argvs[0][:2] == ["docker", "build"]
    assert "autop/runner:local" in run.argvs[0]
```

- [ ] **Step 2: Run it to verify it fails**

```sh
cd runner && .venv/bin/pytest -q tests/test_setup_container.py -x
```

Expected: FAIL — `ModuleNotFoundError: autop_runner.setup.container`.

- [ ] **Step 3: Implement**

Create `runner/autop_runner/setup/container.py`:

```python
"""The installer's `docker` calls, each one a seam the tests can record.

Two rules shape this module. The enrollment token is passed on **stdin** — not
argv, not the environment — so it never reaches a process list or a shell
history. And the image is always resolved to a digest before it is written into
the compose file, so a later `up` cannot silently start something else.
"""

from __future__ import annotations

import logging
import pathlib
import subprocess
import time
from collections.abc import Callable, Sequence

from autop_runner.setup.layout import Spot

log = logging.getLogger("autop.setup")
REGISTERED = "registered:"


class DockerFailed(RuntimeError):
    pass


class NotRegistered(RuntimeError):
    pass


def _run(
    run: Callable[..., subprocess.CompletedProcess],
    argv: Sequence[str],
    *,
    what: str,
    **kwargs,
) -> str:
    done = run(list(argv), capture_output=True, text=True, check=False, **kwargs)
    if done.returncode != 0:
        detail = (done.stderr or done.stdout or "").strip().splitlines()[-1:] or [""]
        raise DockerFailed(f"{what} failed: {detail[0]}")
    return done.stdout or ""


def compose_argv(spot: Spot, *args: str) -> list[str]:
    return ["docker", "compose", "-f", str(spot.compose), *args]


def resolve_digest(
    image: str, *, run: Callable[..., subprocess.CompletedProcess] = subprocess.run
) -> str:
    """Pull the tag once, then pin what arrived."""
    _run(run, ["docker", "pull", image], what="docker pull")
    out = _run(
        run,
        ["docker", "image", "inspect", image, "--format", "{{index .RepoDigests 0}}"],
        what="docker image inspect",
    )
    ref = out.strip()
    if "@sha256:" not in ref:
        raise DockerFailed(f"{image} has no digest to pin (is it a local build?)")
    return ref


def build(
    tag: str,
    *,
    context: pathlib.Path,
    run: Callable[..., subprocess.CompletedProcess] = subprocess.run,
) -> str:
    """`--build`: an image from a local checkout, for hosts the published one
    does not fit."""
    _run(
        run,
        [
            "docker", "build", "-f", str(context / "deploy" / "Dockerfile"),
            "-t", tag, str(context),
        ],
        what="docker build",
    )
    return tag


def enroll(
    spot: Spot,
    token: str,
    *,
    url: str,
    run: Callable[..., subprocess.CompletedProcess] = subprocess.run,
) -> str:
    """Exchange the one-time token for the credential, inside the container so
    the credential lands in the state directory the runner will read."""
    return _run(
        run,
        compose_argv(
            spot, "run", "--rm", "-T", "runner",
            "runner", "enroll", "--url", url, "--token-stdin",
        ),
        what="enrollment",
        input=f"{token}\n",
    )


def up(spot: Spot, *, run: Callable[..., subprocess.CompletedProcess] = subprocess.run) -> None:
    _run(run, compose_argv(spot, "up", "-d"), what="docker compose up")


def stop(spot: Spot, *, run: Callable[..., subprocess.CompletedProcess] = subprocess.run) -> None:
    """A drain: SIGTERM, finish the current job, exit 0 (up to 65 minutes)."""
    _run(run, compose_argv(spot, "stop"), what="docker compose stop")


def wait_registered(
    spot: Spot,
    *,
    run: Callable[..., subprocess.CompletedProcess] = subprocess.run,
    sleep: Callable[[float], None] = time.sleep,
    clock: Callable[[], float] = time.monotonic,
    timeout: float = 90,
) -> str:
    """Wait for the runner's own proof that the plane accepted it."""
    started = clock()
    while True:
        logs = _run(run, compose_argv(spot, "logs", "--no-color"), what="docker compose logs")
        for line in logs.splitlines():
            if REGISTERED in line:
                return line.strip()
        if clock() - started >= timeout:
            raise NotRegistered(
                f"the runner did not register within {timeout:.0f}s; "
                f"`{' '.join(compose_argv(spot, 'logs'))}` shows why"
            )
        sleep(2.0)
```

- [ ] **Step 4: Run the tests**

```sh
cd runner && .venv/bin/pytest -q tests/test_setup_container.py -v
```

Expected: 6 passed.

- [ ] **Step 5: Gate and commit**

```sh
cd runner && .venv/bin/ruff format --check . && .venv/bin/ruff check . && .venv/bin/pytest -q
git add autop_runner/setup/container.py tests/test_setup_container.py
git commit -m "feat: the installer's docker calls, token on stdin only

Every call is a recorded seam; the image is pinned to a digest before it
reaches the compose file."
```

---

### Task 10: `service.py` — the direct-host units

**Files:**
- Create: `runner/autop_runner/setup/service.py`
- Create: `runner/autop_runner/setup/templates/dev.autop.runner.plist.tmpl`
- Create: `runner/autop_runner/setup/templates/autop-runner.service.tmpl`
- Test: `runner/tests/test_setup_service.py`

Base both templates on the committed `deploy/dev.autop.runner.plist` and
`deploy/autop-runner.service` — same variables, same `AUTOP_EXECUTION=direct-host`
declaration and warning — with the binary path, config path and log path
substituted.

- [ ] **Step 1: Write the failing test**

Create `runner/tests/test_setup_service.py`:

```python
import plistlib
import subprocess
import sys

import pytest

from autop_runner.setup import service
from autop_runner.setup.layout import layout


def test_launchd_plist_is_valid_and_declares_direct_host(tmp_path):
    spot = layout("direct-host", root=tmp_path / ".autop")
    text = service.launchd_plist(spot, autop=tmp_path / "bin" / "autop", url="https://api.autop.test")
    parsed = plistlib.loads(text.encode())
    assert parsed["Label"] == service.LAUNCHD_LABEL
    assert parsed["ProgramArguments"][:3] == [str(tmp_path / "bin" / "autop"), "runner", "run"]
    assert parsed["EnvironmentVariables"]["AUTOP_EXECUTION"] == "direct-host"
    assert parsed["EnvironmentVariables"]["AUTOP_URL"] == "https://api.autop.test"
    assert parsed["RunAtLoad"] is True


def test_systemd_unit_names_the_binary_and_the_config(tmp_path):
    spot = layout("direct-host", root=tmp_path / ".autop")
    text = service.systemd_unit(spot, autop=tmp_path / "bin" / "autop", url="https://api.autop.test")
    assert f"ExecStart={tmp_path / 'bin' / 'autop'} runner run" in text
    assert 'Environment="AUTOP_EXECUTION=direct-host"' in text
    assert "KillSignal=SIGTERM" in text
    assert "TimeoutStopSec=3900" in text  # 65 minutes, as the container's grace period


@pytest.mark.parametrize("system", ["Darwin", "Linux"])
def test_install_writes_the_unit_and_loads_it(tmp_path, system):
    spot = layout("direct-host", root=tmp_path / ".autop")
    calls: list[list[str]] = []

    def run(argv, **kwargs):
        calls.append(list(argv))
        return subprocess.CompletedProcess(argv, 0, stdout="", stderr="")

    path = service.install(
        spot,
        autop=tmp_path / "bin" / "autop",
        url="https://api.autop.test",
        system=system,
        home=tmp_path,
        run=run,
    )
    assert path.exists()
    loader = "launchctl" if system == "Darwin" else "systemctl"
    assert any(loader in argv[0] for argv in calls)
```

- [ ] **Step 2: Run it to verify it fails**

```sh
cd runner && .venv/bin/pytest -q tests/test_setup_service.py -x
```

Expected: FAIL — `ModuleNotFoundError: autop_runner.setup.service`.

- [ ] **Step 3: Implement the templates and the module**

`runner/autop_runner/setup/templates/dev.autop.runner.plist.tmpl` — copy
`deploy/dev.autop.runner.plist`, replacing the hard-coded program path,
`AUTOP_URL`, config path and log paths with `$autop`, `$url`, `$config`,
`$log`; keep `RunAtLoad`, `KeepAlive`, the `direct-host` declaration and the
comment explaining that the LaunchAgent runs in the login session where the
Keychain login lives.

`runner/autop_runner/setup/templates/autop-runner.service.tmpl` — copy
`deploy/autop-runner.service` the same way (`$autop`, `$url`, `$config`), keep
`KillSignal=SIGTERM`, `TimeoutStopSec=3900`, and the `direct-host` environment
line.

Create `runner/autop_runner/setup/service.py`:

```python
"""Boot persistence for the direct-host opt-in (FR-045).

macOS gets a LaunchAgent, because the login session is where the agent CLI's
Keychain login lives; Linux gets a systemd *user* unit for the same reason.
Anything needing root (`systemctl enable docker`, `loginctl enable-linger`) is
printed for the operator instead of attempted (installer.md).
"""

from __future__ import annotations

import pathlib
import string
import subprocess
from collections.abc import Callable

from autop_runner.setup.layout import TEMPLATES, Spot

LAUNCHD_LABEL = "dev.autop.runner"
SYSTEMD_UNIT = "autop-runner.service"


def _render(name: str, **values: object) -> str:
    return string.Template((TEMPLATES / name).read_text()).substitute(**values)


def launchd_plist(spot: Spot, *, autop: pathlib.Path, url: str) -> str:
    return _render(
        "dev.autop.runner.plist.tmpl",
        autop=autop,
        url=url,
        config=spot.config,
        log=pathlib.Path("~/Library/Logs/autop-runner.log").expanduser(),
    )


def systemd_unit(spot: Spot, *, autop: pathlib.Path, url: str) -> str:
    return _render("autop-runner.service.tmpl", autop=autop, url=url, config=spot.config)


def install(
    spot: Spot,
    *,
    autop: pathlib.Path,
    url: str,
    system: str,
    home: pathlib.Path,
    run: Callable[..., subprocess.CompletedProcess] = subprocess.run,
) -> pathlib.Path:
    """Write the unit and ask the supervisor to take it."""
    if system == "Darwin":
        path = home / "Library" / "LaunchAgents" / f"{LAUNCHD_LABEL}.plist"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(launchd_plist(spot, autop=autop, url=url))
        uid = _uid(run)
        run(["launchctl", "bootout", f"gui/{uid}/{LAUNCHD_LABEL}"], capture_output=True, text=True, check=False)
        run(["launchctl", "bootstrap", f"gui/{uid}", str(path)], capture_output=True, text=True, check=False)
        return path
    path = home / ".config" / "systemd" / "user" / SYSTEMD_UNIT
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(systemd_unit(spot, autop=autop, url=url))
    for argv in (
        ["systemctl", "--user", "daemon-reload"],
        ["systemctl", "--user", "enable", "--now", SYSTEMD_UNIT],
    ):
        run(argv, capture_output=True, text=True, check=False)
    return path


def _uid(run: Callable[..., subprocess.CompletedProcess]) -> str:
    done = run(["id", "-u"], capture_output=True, text=True, check=False)
    return (done.stdout or "0").strip()


def boot_notes(system: str, *, mode: str) -> list[str]:
    """What the installer cannot do without sudo or a GUI."""
    notes: list[str] = []
    if mode == "container":
        if system == "Darwin":
            notes += [
                "Docker Desktop: enable 'Start when you sign in' in its settings,",
                "or with Colima: `brew services start colima`.",
                "A headless Mac mini also needs automatic login for that user.",
            ]
        else:
            notes.append("`sudo systemctl enable docker` so Docker starts at boot.")
    elif system == "Linux":
        notes.append(
            "`sudo loginctl enable-linger $USER` so the user unit starts without a login."
        )
    return notes
```

- [ ] **Step 4: Run the tests**

```sh
cd runner && .venv/bin/pytest -q tests/test_setup_service.py -v
```

Expected: 4 passed.

- [ ] **Step 5: Gate and commit**

```sh
cd runner && .venv/bin/ruff format --check . && .venv/bin/ruff check . && .venv/bin/pytest -q
plutil -lint deploy/dev.autop.runner.plist   # macOS only; the committed unit is unchanged
git add autop_runner/setup/service.py autop_runner/setup/templates/ tests/test_setup_service.py
git commit -m "feat: direct-host service units rendered from the wheel

The installer writes and loads the LaunchAgent or user unit; anything needing
root is printed, not attempted."
```

---

### Task 11: The arbitrary-uid image

**Files:**
- Modify: `runner/deploy/Dockerfile`, `runner/deploy/compose.yml`
- Modify: `runner/.github/workflows/ci.yml`

A published image cannot bake the customer's uid, so the image must work for
any uid with supplementary group 0 (D69).

- [ ] **Step 1: Change the Dockerfile**

In `runner/deploy/Dockerfile`:

```dockerfile
# Which agent CLIs to install (space-separated). The published image carries
# all three: a prebuilt artifact cannot take a per-customer build arg, and the
# runtime set is a runner.json/policy choice anyway (D69).
ARG AGENT_CLIS="claude codex gemini"
```

and replace the user-creation stanza with:

```dockerfile
# One fixed uid in the image, and a home the *invoking* uid can still write:
# group 0 with g=u is the portable "arbitrary uid" convention, and the rendered
# compose file adds group 0 to the container user (D69). Nothing here depends
# on the host's uid any more.
RUN useradd -m -u 1000 -s /bin/bash autop \
 && mkdir -p /home/autop/.autop /home/autop/.claude \
 && chown -R 1000:0 /home/autop \
 && chmod -R g=u /home/autop \
 && chmod 0770 /home/autop/.autop
```

Delete the `ARG AUTOP_UID` / `ARG AUTOP_GID` lines and the `getent group`
branch. Keep everything else, including `USER autop` (a default the compose
file overrides) and the `ENV` block.

- [ ] **Step 2: Update the repo's compose file to match**

In `runner/deploy/compose.yml`, drop the `AUTOP_UID`/`AUTOP_GID` build args and
add to the `runner` service, right after `init: true`:

```yaml
    # The image is uid-agnostic (D69): run as the host user so clones and
    # worktrees keep their owner, with group 0 for a writable HOME.
    user: "${AUTOP_UID:-1000}:${AUTOP_GID:-1000}"
    group_add: ["0"]
```

- [ ] **Step 3: Add the CI check**

In `runner/.github/workflows/ci.yml`, in the `deploy` job, replace the
"Image builds and reports status" step's body with:

```yaml
      - name: Image builds, carries all three CLIs, and runs as any uid
        run: |
          docker build -f deploy/Dockerfile -t autop/runner:ci .
          docker run --rm autop/runner:ci --version
          docker run --rm --entrypoint sh autop/runner:ci -c 'claude --version && codex --version && gemini --version && gh --version && git --version'
          docker run --rm --user 4242:4242 --group-add 0 --entrypoint sh autop/runner:ci \
            -c 'touch "$HOME/writable" && autop runner status || true'
```

- [ ] **Step 4: Verify locally**

```sh
cd runner && docker build -f deploy/Dockerfile -t autop/runner:local .
docker run --rm --user 4242:4242 --group-add 0 --entrypoint sh autop/runner:local -c 'touch "$HOME/w" && echo writable'
docker run --rm --entrypoint sh autop/runner:local -c 'claude --version && codex --version && gemini --version'
AUTOP_REPOS_DIR=/tmp/repos docker compose -f deploy/compose.yml config -q
```

Expected: `writable`, three version lines, and a silent `config -q`.

- [ ] **Step 5: Commit**

```sh
git add deploy/Dockerfile deploy/compose.yml .github/workflows/ci.yml
git commit -m "feat: uid-agnostic image with all three agent CLIs (D69)

A published image cannot take per-customer build args; group-0 permissions plus
a compose-level user keep clone ownership right on Linux."
```

---

### Task 12: `wizard.py` and `autop runner setup`

**Files:**
- Create: `runner/autop_runner/setup/wizard.py`
- Modify: `runner/autop_runner/cli.py`
- Test: `runner/tests/test_setup_wizard.py`

- [ ] **Step 1: Write the failing test**

Create `runner/tests/test_setup_wizard.py`:

```python
import json
import stat
import subprocess

import pytest

from autop_runner import cli
from autop_runner.client import PlaneClient
from autop_runner.setup import wizard
from tests.fakeplane import ENROLL, FakePlane

DIGEST_REF = "ghcr.io/autop-dev/runner@sha256:" + "c" * 64


@pytest.fixture
def machine(tmp_path, monkeypatch):
    """A whole fake machine: a plane, a docker, a tty, and an empty HOME."""
    fake = FakePlane(plane_range=(1, 2))
    fake.offer = {
        "name": "macmini-1",
        "max_concurrent_jobs": 1,
        "policy": {"repos": ["autop-dev/atc-alpha"], "runtimes": ["claude"]},
        "protocol_min": 1,
        "protocol_max": 2,
    }
    monkeypatch.setattr(
        wizard, "_client", lambda url, token: PlaneClient(url, token, transport=fake.transport())
    )
    calls: list[dict] = []

    def run(argv, **kwargs):
        calls.append({"argv": list(argv), **kwargs})
        text = " ".join(argv)
        if "RepoDigests" in text:
            return subprocess.CompletedProcess(argv, 0, stdout=DIGEST_REF + "\n", stderr="")
        if "logs" in argv:
            return subprocess.CompletedProcess(
                argv, 0,
                stdout="registered: repos=['autop-dev/atc-alpha'] runtimes=['claude']\n",
                stderr="",
            )
        return subprocess.CompletedProcess(argv, 0, stdout="", stderr="")

    clones = tmp_path / "repos"
    (clones / "atc-alpha").mkdir(parents=True)
    (tmp_path / ".gitconfig").write_text("[user]\n  name = Alice\n")
    agent_env = tmp_path / "config" / "autop" / "agent.env"
    agent_env.parent.mkdir(parents=True)
    agent_env.write_text("CLAUDE_CODE_OAUTH_TOKEN=sk-ant-existing\n")
    agent_env.chmod(0o600)
    return {"plane": fake, "run": run, "calls": calls, "home": tmp_path, "clones": clones, "agent_env": agent_env}


def _answers(machine, **over):
    return wizard.Answers(
        url="https://api.autop.test",
        mode="container",
        token=ENROLL,
        repos_dir=machine["clones"],
        agent_env=machine["agent_env"],
        gitconfig=machine["home"] / ".gitconfig",
        root=machine["home"] / ".autop",
        image="ghcr.io/autop-dev/runner:0.1.0",
        assume_yes=True,
        **over,
    )


def test_setup_writes_config_and_compose_then_enrolls_and_starts(machine, capsys):
    code = wizard.run_setup(_answers(machine), run=machine["run"], sleep=lambda _s: None)
    assert code == 0
    spot = wizard.layout("container", root=machine["home"] / ".autop")
    config = json.loads(spot.config.read_text())
    assert config["name"] == "macmini-1"
    assert config["repos"] == {"autop-dev/atc-alpha": {"workspace": str(machine["clones"] / "atc-alpha")}}
    assert config["runtimes"] == ["claude"]
    assert stat.S_IMODE(spot.config.stat().st_mode) == 0o600
    assert "sha256:" + "c" * 64 in spot.compose.read_text()
    order = [" ".join(c["argv"]) for c in machine["calls"]]
    assert any("docker pull" in c for c in order)
    assert any("enroll" in c for c in order)
    assert any(c.endswith("up -d") for c in order)
    out = capsys.readouterr().out
    assert "registered" in out
    assert "macmini-1" in out


def test_the_enrollment_token_never_reaches_argv_env_or_output(machine, capsys, caplog):
    with caplog.at_level("DEBUG"):
        assert wizard.run_setup(_answers(machine), run=machine["run"], sleep=lambda _s: None) == 0
    seen = capsys.readouterr()
    for call in machine["calls"]:
        assert ENROLL not in " ".join(call["argv"])
        assert ENROLL not in json.dumps({k: str(v) for k, v in (call.get("env") or {}).items()})
    assert ENROLL not in seen.out + seen.err + caplog.text
    spot = wizard.layout("container", root=machine["home"] / ".autop")
    assert ENROLL not in spot.config.read_text() + spot.compose.read_text()


def test_a_second_run_skips_enrollment_when_a_credential_exists(machine):
    answers = _answers(machine)
    assert wizard.run_setup(answers, run=machine["run"], sleep=lambda _s: None) == 0
    spot = wizard.layout("container", root=machine["home"] / ".autop")
    spot.credential.write_text('{"url": "https://api.autop.test", "runner_id": "r-1", "token": "autop_runner_x"}')
    spot.credential.chmod(0o600)
    machine["calls"].clear()
    assert wizard.run_setup(wizard.dataclasses.replace(answers, token=None), run=machine["run"], sleep=lambda _s: None) == 0
    assert not any("enroll" in " ".join(c["argv"]) for c in machine["calls"])


def test_an_older_plane_falls_back_to_asking(machine, monkeypatch):
    machine["plane"].offer = None
    answers = _answers(machine, name="hand-named", repos=["autop-dev/atc-alpha"], runtimes=["claude"])
    assert wizard.run_setup(answers, run=machine["run"], sleep=lambda _s: None) == 0
    spot = wizard.layout("container", root=machine["home"] / ".autop")
    assert json.loads(spot.config.read_text())["name"] == "hand-named"


def test_unmet_prerequisites_exit_3_and_write_nothing(machine, monkeypatch):
    monkeypatch.setattr(
        wizard.preflight, "checks",
        lambda mode, **kw: [wizard.preflight.Check("docker", False, "Docker is not installed")],
    )
    assert wizard.run_setup(_answers(machine), run=machine["run"], sleep=lambda _s: None) == 3
    spot = wizard.layout("container", root=machine["home"] / ".autop")
    assert not spot.config.exists()


def test_cli_exposes_setup(monkeypatch, tmp_path):
    seen = {}
    monkeypatch.setattr(cli, "run_setup", lambda answers, **kw: seen.setdefault("answers", answers) and 0 or 0)
    assert cli.main(["runner", "setup", "--url", "https://api.autop.test", "--yes"]) == 0
    assert seen["answers"].url == "https://api.autop.test"
    assert seen["answers"].assume_yes is True
```

- [ ] **Step 2: Run it to verify it fails**

```sh
cd runner && .venv/bin/pytest -q tests/test_setup_wizard.py -x
```

Expected: FAIL — `ModuleNotFoundError: autop_runner.setup.wizard`.

- [ ] **Step 3: Implement the wizard**

Create `runner/autop_runner/setup/wizard.py`:

```python
"""The ordered install.

Each step is skipped when it is already satisfied, and state is read from
artifacts — the config file, the compose file, the credential file — never from
a progress file that could drift. Because the enrollment token is single-use,
a failure after `enroll` must never send the operator back to the console: the
credential is written before anything that can fail, and a re-run notices it.
"""

from __future__ import annotations

import dataclasses
import logging
import os
import pathlib
import platform
import subprocess
import time
from collections.abc import Callable, Sequence

from autop_runner import credstore
from autop_runner.client import PlaneClient, PlaneError
from autop_runner.setup import EXIT_CONFIG, EXIT_OK, EXIT_PREREQ, agentenv, container, preflight, service
from autop_runner.setup.layout import ROOT, Spot, layout, runner_json, write_private
from autop_runner.setup.prompts import Abort, Prompter

log = logging.getLogger("autop.setup")
DEFAULT_IMAGE = "ghcr.io/autop-dev/runner"
DEFAULT_REPOS_DIR = pathlib.Path("~/autop/repos").expanduser()
CONSOLE_URL = "https://app.autop.dev/runners"


@dataclasses.dataclass(frozen=True)
class Answers:
    """Everything the wizard needs; flags and prompts both fill this in."""

    url: str
    mode: str = "container"
    token: str | None = None
    repos_dir: pathlib.Path | None = None
    agent_env: pathlib.Path | None = None
    gitconfig: pathlib.Path | None = None
    root: pathlib.Path = ROOT
    image: str | None = None
    build: bool = False
    upgrade: bool = False
    assume_yes: bool = False
    name: str | None = None
    repos: Sequence[str] | None = None
    runtimes: Sequence[str] | None = None


def _client(url: str, token: str) -> PlaneClient:  # test seam
    return PlaneClient(url, token)


def run_setup(
    answers: Answers,
    *,
    run: Callable[..., subprocess.CompletedProcess] = subprocess.run,
    sleep: Callable[[float], None] = time.sleep,
) -> int:
    ask = Prompter.open(assume_yes=answers.assume_yes)
    spot = layout(answers.mode, root=answers.root)
    try:
        return _steps(answers, spot, ask, run=run, sleep=sleep)
    except Abort as exc:
        print(f"setup: {exc}")
        return EXIT_CONFIG
    except (agentenv.LoginFailed, container.DockerFailed, container.NotRegistered) as exc:
        print(f"setup: {exc}")
        print(_manual_hint(spot))
        return EXIT_CONFIG
    except PlaneError as exc:
        print(f"setup: {exc}")
        return EXIT_CONFIG


def _steps(
    answers: Answers,
    spot: Spot,
    ask: Prompter,
    *,
    run: Callable[..., subprocess.CompletedProcess],
    sleep: Callable[[float], None],
) -> int:
    # 1 — preflight: nothing is written until the machine is ready
    checks = preflight.checks(answers.mode, run=run)
    if any(not c.ok for c in checks):
        print(preflight.unmet_message(checks))
        return EXIT_PREREQ
    if answers.mode == "direct-host":
        print(_DIRECT_HOST_NOTE)

    # 2 — the credential decides whether this is an install or a reconfigure
    enrolled = _has_credential(spot)
    token = None if enrolled else (answers.token or ask.secret("Enrollment token"))
    if token is not None and not token.startswith("autop_enroll_"):
        raise Abort("that is not an Autop enrollment token (autop_enroll_…)")

    # 3 — what the console says this runner is
    offer = None
    if token is not None:
        client = _client(answers.url, token)
        try:
            offer = client.enrollment()
        finally:
            client.close()
    name = (offer or {}).get("name") or answers.name
    max_jobs = int((offer or {}).get("max_concurrent_jobs") or 1)
    policy = (offer or {}).get("policy") or {}
    repos = list(policy.get("repos") or answers.repos or [])
    if not name:
        name = ask.ask("Runner name (as created in the console)", default=None)
    if not repos:
        repos = [
            r.strip()
            for r in ask.ask("Repositories (owner/name, comma separated)", default=None).split(",")
            if r.strip()
        ]
    runtimes = list(policy.get("runtimes") or answers.runtimes or ["claude"])
    print(f"Runner {name}: repos {', '.join(repos)}; runtimes {', '.join(runtimes)}; "
          f"{max_jobs} job(s) at a time")

    # 4 — the clones
    repos_dir = answers.repos_dir or pathlib.Path(
        ask.ask("Directory holding your clones", default=str(DEFAULT_REPOS_DIR))
    ).expanduser()
    mapping: dict[str, pathlib.Path] = {}
    for full_name in repos:
        path = repos_dir / full_name.split("/")[-1]
        mapping[full_name] = path
        if path.is_dir():
            continue
        url = f"https://github.com/{full_name}"
        print(f"{path} does not exist yet: git clone {url}")
        if ask.confirm(f"Clone {full_name} now (with your own git credentials)?", default=False):
            path.parent.mkdir(parents=True, exist_ok=True)
            run(["git", "clone", url, str(path)], check=False)
        if not path.is_dir():
            print(f"  note: {full_name} will report not-ready, so it gets no jobs until it is cloned")

    # 5 — the agent login (never read, only created; D34)
    agent_env = answers.agent_env or agentenv.DEFAULT_PATH
    existing = agentenv.inspect(agent_env)
    if existing is not None and existing.usable:
        print(f"Using your existing {agent_env} ({', '.join(existing.variables)})")
    else:
        if existing is not None:
            raise Abort(existing.problem)
        if agentenv.claude_available() and ask.confirm(
            "Run `claude setup-token` now to create the agent login?", default=True
        ):
            agentenv.write(agent_env, "CLAUDE_CODE_OAUTH_TOKEN", agentenv.setup_token(run=run))
        else:
            variable = ask.choose(
                "Which variable does your runtime need?",
                list(agentenv.KNOWN_VARIABLES),
                default=agentenv.KNOWN_VARIABLES[0],
            )
            agentenv.write(agent_env, variable, ask.secret(f"{variable} (hidden)"))
        print(f"Wrote {agent_env} (0600). Autop never reads it: Docker passes it to your agent CLI.")

    # 6 — files
    write_private(spot.config, runner_json(
        name=name, max_concurrent_jobs=max_jobs, repos=mapping, runtimes=runtimes
    ))
    gitconfig = answers.gitconfig or pathlib.Path("~/.gitconfig").expanduser()
    if answers.mode == "container":
        if not gitconfig.exists():
            raise Abort(f"{gitconfig} does not exist; the container mounts it for your commit identity")
        image_ref = (
            container.build("autop/runner:local", context=pathlib.Path.cwd(), run=run)
            if answers.build
            else container.resolve_digest(answers.image or f"{DEFAULT_IMAGE}:{_version()}", run=run)
        )
        spot.agent_home.mkdir(parents=True, exist_ok=True)
        from autop_runner.setup.layout import compose_yaml

        write_private(spot.compose, compose_yaml(
            spot,
            image_ref=image_ref,
            repos_dir=repos_dir,
            uid=os.getuid(),
            gid=os.getgid(),
            agent_env=agent_env,
            gitconfig=gitconfig,
        ))

    # 7 — enroll (token on stdin only), then start
    if token is not None and not enrolled:
        if answers.mode == "container":
            container.enroll(spot, token, url=answers.url, run=run)
        else:
            _enroll_here(answers.url, token, spot)
    if answers.mode == "container":
        container.up(spot, run=run)
        line = container.wait_registered(spot, run=run, sleep=sleep)
    else:
        unit = service.install(
            spot,
            autop=pathlib.Path(_autop_path()),
            url=answers.url,
            system=platform.system(),
            home=pathlib.Path("~").expanduser(),
            run=run,
        )
        line = f"service installed: {unit}"

    # 8 — what the operator should know
    print(line)
    for note in service.boot_notes(platform.system(), mode=answers.mode):
        print(f"  {note}")
    print(_summary(spot, name, CONSOLE_URL))
    return EXIT_OK


def _has_credential(spot: Spot) -> bool:
    try:
        credstore.load(spot.credential, env={})
    except credstore.CredentialError:
        return False
    return True


def _enroll_here(url: str, token: str, spot: Spot) -> None:
    """Direct host: the same exchange, in this process."""
    from autop_runner.cli import report
    from autop_runner.config import RunnerConfig

    client = _client(url, token)
    try:
        reg = client.register(report(RunnerConfig.load(spot.config)))
    finally:
        client.close()
    if not reg.get("enrolled"):
        raise Abort("Autop did not issue a credential; create a new token in the console")
    credstore.save(
        spot.credential,
        credstore.Credential(url=url, runner_id=reg["runner_id"], token=client.token),
    )


def _version() -> str:
    from autop_runner import __version__

    return __version__


def _autop_path() -> str:
    import shutil
    import sys

    return shutil.which("autop") or sys.argv[0]


def _manual_hint(spot: Spot) -> str:
    return (
        "The manual equivalent of every step is in deploy/INSTALL.md "
        "(appendix). Run `autop runner setup` again to resume: it keeps what "
        f"already exists under {spot.state}."
    )


def _summary(spot: Spot, name: str, console: str) -> str:
    lines = [
        "",
        f"{name} is online.",
        f"  config      {spot.config}",
        f"  credential  {spot.credential} (0600, never printed)",
    ]
    if spot.compose is not None:
        lines += [
            f"  compose     {spot.compose}",
            f"  drain       docker compose -f {spot.compose} stop",
            f"  upgrade     autop runner setup --upgrade",
            f"  remove      docker compose -f {spot.compose} down, then revoke it in the console",
        ]
    lines.append(f"  console     {console}")
    return "\n".join(lines)


_DIRECT_HOST_NOTE = (
    "direct-host: agent CLIs will run on this machine with permission prompts "
    "skipped, confined only by Autop's hooks and command guards. The container "
    "install is the supported default."
)
```

- [ ] **Step 4: Wire the subcommand**

In `runner/autop_runner/cli.py`, add to the imports:

```python
from autop_runner.setup import wizard
from autop_runner.setup.wizard import Answers, run_setup
```

In `_parser()`, extend the subcommand loop's tuple with
`("setup", "install and configure this machine's runner interactively")` and,
inside the loop, add:

```python
        if name == "setup":
            sp.add_argument("--url", help=f"Autop API URL (or {ENV_URL})")
            sp.add_argument("--execution", choices=EXECUTION_MODES, default="container")
            sp.add_argument("--repos-dir", type=pathlib.Path)
            sp.add_argument("--image")
            sp.add_argument("--build", action="store_true", help="build the image locally")
            sp.add_argument("--upgrade", action="store_true")
            sp.add_argument("--yes", action="store_true", help="take defaults; never prompt")
```

and in `main()`, before the `status` branch:

```python
        if args.command == "setup":
            url = args.url or os.environ.get(ENV_URL)
            if not url:
                print(f"setup: pass --url or set {ENV_URL}")
                return 1
            return run_setup(
                Answers(
                    url=url,
                    mode=args.execution,
                    token=os.environ.get(ENV_ENROLL_TOKEN),
                    repos_dir=args.repos_dir,
                    image=args.image,
                    build=args.build,
                    upgrade=args.upgrade,
                    assume_yes=args.yes,
                )
            )
```

`wizard` is imported so tests can patch `cli.run_setup`; keep both names.

- [ ] **Step 5: Run the tests**

```sh
cd runner && .venv/bin/pytest -q tests/test_setup_wizard.py -v
```

Expected: 7 passed. If `dataclasses` is not reachable as `wizard.dataclasses`
in the re-run test, import it in the test instead — the assertion is what
matters.

- [ ] **Step 6: Full gate and commit**

```sh
cd runner && .venv/bin/ruff format --check . && .venv/bin/ruff check . && .venv/bin/pytest -q
git add autop_runner/setup/wizard.py autop_runner/cli.py tests/test_setup_wizard.py
git commit -m "feat: autop runner setup — the interactive install (D67)

State comes from artifacts, so a re-run resumes without a second enrollment
token; a canary test pins the token out of argv, env, logs and output."
```

---

### Task 13: `--upgrade`

**Files:**
- Modify: `runner/autop_runner/setup/wizard.py`
- Test: `runner/tests/test_setup_wizard.py`

- [ ] **Step 1: Write the failing test**

Append to `runner/tests/test_setup_wizard.py`:

```python
def test_upgrade_drains_repins_and_starts_without_a_token(machine):
    answers = _answers(machine)
    assert wizard.run_setup(answers, run=machine["run"], sleep=lambda _s: None) == 0
    spot = wizard.layout("container", root=machine["home"] / ".autop")
    spot.credential.write_text('{"url": "https://api.autop.test", "runner_id": "r-1", "token": "autop_runner_x"}')
    spot.credential.chmod(0o600)
    machine["calls"].clear()

    import dataclasses as dc

    assert wizard.run_setup(
        dc.replace(answers, token=None, upgrade=True), run=machine["run"], sleep=lambda _s: None
    ) == 0
    order = [" ".join(c["argv"]) for c in machine["calls"]]
    assert any(c.endswith("stop") for c in order)          # drain first
    assert order.index(next(c for c in order if c.endswith("stop"))) < order.index(
        next(c for c in order if "docker pull" in c)
    )
    assert any(c.endswith("up -d") for c in order)
    assert not any("enroll" in c for c in order)
```

- [ ] **Step 2: Run it to verify it fails**

```sh
cd runner && .venv/bin/pytest -q tests/test_setup_wizard.py -k upgrade -x
```

Expected: FAIL — no `stop` was called.

- [ ] **Step 3: Implement**

In `_steps`, immediately before the "6 — files" block:

```python
    # An upgrade drains before it re-pins: the running container finishes its
    # current job (up to 65 minutes) rather than losing it.
    if answers.upgrade and answers.mode == "container" and spot.compose.exists():
        print("draining the running runner (it finishes its current job first)…")
        container.stop(spot, run=run)
```

- [ ] **Step 4: Run the tests**

```sh
cd runner && .venv/bin/pytest -q tests/test_setup_wizard.py -v
```

Expected: 8 passed.

- [ ] **Step 5: Gate and commit**

```sh
cd runner && .venv/bin/ruff format --check . && .venv/bin/ruff check . && .venv/bin/pytest -q
git add autop_runner/setup/wizard.py tests/test_setup_wizard.py
git commit -m "feat: autop runner setup --upgrade drains, re-pins, restarts"
```

---

### Task 14: `install.sh` in the landing repository

**Files:**
- Create: `landing/public/install.sh`, `landing/public/install.sh.sha256`
- Modify: `landing/firebase.json`, `landing/tests/site.spec.mjs`,
  `landing/.github/workflows/ci.yml`, `landing/public/index.html`
- Modify: `specs/001-atc-platform/installer.md`, `DECISIONS.md` (D67) — the
  single-canonical-copy correction

- [ ] **Step 1: Write the failing test**

In `landing/tests/site.spec.mjs`, add `".sh": "text/plain; charset=utf-8"` to
`contentTypes`, and append:

```javascript
import { createHash } from "node:crypto";
import { execFileSync } from "node:child_process";
import os from "node:os";

const installer = path.resolve(websiteRoot, "install.sh");

test("install.sh is served as readable text and matches its published checksum", async ({ request }) => {
  const response = await request.get(`${siteUrl}/install.sh`);
  expect(response.status()).toBe(200);
  expect(response.headers()["content-type"]).toContain("text/plain");
  const body = await response.text();
  const digest = createHash("sha256").update(body).digest("hex");
  const published = (await fs.readFile(`${installer}.sha256`, "utf8")).trim().split(/\s+/)[0];
  expect(digest).toBe(published);
});

test("install.sh installs autop and hands over to the wizard", async () => {
  const home = await fs.mkdtemp(path.join(os.tmpdir(), "autop-install-"));
  const bin = path.join(home, "bin");
  await fs.mkdir(bin);
  // A uv that records its arguments instead of installing anything.
  await fs.writeFile(path.join(bin, "uv"), '#!/bin/sh\necho "$@" >> "$HOME/uv.log"\n', { mode: 0o755 });
  await fs.writeFile(path.join(bin, "autop"), '#!/bin/sh\necho "autop $@"\n', { mode: 0o755 });
  const stdout = execFileSync("sh", [installer], {
    encoding: "utf8",
    env: { ...process.env, HOME: home, PATH: `${bin}:/usr/bin:/bin`, AUTOP_INSTALL_DRY_RUN: "1" },
  });
  expect(await fs.readFile(path.join(home, "uv.log"), "utf8")).toContain("tool install");
  expect(stdout).toContain("runner setup --url https://api.autop.dev");
});

test("install.sh refuses to run as root", async () => {
  expect(() =>
    execFileSync("sh", ["-c", `AUTOP_INSTALL_FAKE_UID=0 sh ${installer}`], { encoding: "utf8", stdio: "pipe" }),
  ).toThrow(/root/);
});
```

- [ ] **Step 2: Run the suite to verify it fails**

```sh
cd landing && npm ci && npm run test:site
```

Expected: FAIL — `install.sh` does not exist.

- [ ] **Step 3: Write the installer**

Create `landing/public/install.sh`:

```sh
#!/bin/sh
# The Autop runner installer: https://autop.dev/install.sh
#
#   curl -fsSL https://autop.dev/install.sh | sh
#
# It does exactly two things — check that this machine is plausible, and put
# the `autop` command on it — then hands over to `autop runner setup`, which
# asks the questions and writes the files (design: D67). Nothing here knows
# about versions, ports, config shape or Docker: that all lives in the wizard,
# where it is tested.
#
# Read it before running it if you prefer:
#   curl -fsSL https://autop.dev/install.sh -o install.sh && less install.sh && sh install.sh
set -eu

API_URL="${AUTOP_URL:-https://api.autop.dev}"
# A local wheel or sdist path works here too, which is how the installer is
# exercised before a release is published.
PACKAGE="${AUTOP_INSTALL_PACKAGE:-autop-runner}"

say() { printf '%s\n' "$*"; }
die() { printf 'install: %s\n' "$*" >&2; exit 3; }
have() { command -v "$1" >/dev/null 2>&1; }

uid="${AUTOP_INSTALL_FAKE_UID:-$(id -u)}"
if [ "$uid" = "0" ]; then
  die "do not install as root: the runner runs as the user that owns your clones"
fi

system=$(uname -s)
machine=$(uname -m)
case "$system" in
  Darwin | Linux) ;;
  *) die "$system is not supported; Autop runners run on macOS and Linux" ;;
esac
case "$machine" in
  arm64 | aarch64 | x86_64 | amd64) ;;
  *) die "$machine is not supported; Autop runners need arm64 or x86_64" ;;
esac
have curl || die "curl is required"
if ! have docker; then
  say "note: Docker was not found. The container install is the default;"
  say "      the wizard will explain your options in a moment."
fi

if have uv; then
  say "Installing the autop command with uv…"
  uv tool install --quiet --force "$PACKAGE"
elif have pipx; then
  say "Installing the autop command with pipx…"
  pipx install --force "$PACKAGE"
else
  python=""
  for candidate in python3.13 python3; do
    have "$candidate" || continue
    if "$candidate" -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 13) else 1)'; then
      python="$candidate"
      break
    fi
  done
  [ -n "$python" ] || die "uv, pipx, or Python 3.13+ is required to install autop"
  say "Installing the autop command into $HOME/.autop/venv…"
  "$python" -m venv "$HOME/.autop/venv"
  "$HOME/.autop/venv/bin/pip" install --quiet --upgrade "$PACKAGE"
  mkdir -p "$HOME/.local/bin"
  ln -sf "$HOME/.autop/venv/bin/autop" "$HOME/.local/bin/autop"
  case ":$PATH:" in
    *":$HOME/.local/bin:"*) ;;
    *) say "note: add $HOME/.local/bin to your PATH to use \`autop\` later" ;;
  esac
fi

autop=$(command -v autop 2>/dev/null || true)
[ -n "$autop" ] || autop="$HOME/.local/bin/autop"
[ -x "$autop" ] || die "the autop command was not installed; see https://autop.dev/docs"

if [ "${AUTOP_INSTALL_DRY_RUN:-}" = "1" ]; then
  say "would exec: $autop runner setup --url $API_URL $*"
  exit 0
fi

exec "$autop" runner setup --url "$API_URL" "$@"
```

- [ ] **Step 4: Publish its checksum**

```sh
cd landing/public && shasum -a 256 install.sh > install.sh.sha256 && cat install.sh.sha256
```

Expected: one line, `<64 hex>  install.sh`.

- [ ] **Step 5: Serve it as text, uncached**

In `landing/firebase.json`, add as the **last** entry of `headers` (later rules
win):

```json
      {
        "source": "/install.sh{,.sha256}",
        "headers": [
          { "key": "Content-Type", "value": "text/plain; charset=utf-8" },
          { "key": "Cache-Control", "value": "no-cache" }
        ]
      }
```

- [ ] **Step 6: Lint it in landing CI**

In `landing/.github/workflows/ci.yml`, add a job:

```yaml
  installer:
    runs-on: ubuntu-latest
    timeout-minutes: 5
    steps:
      - uses: actions/checkout@v5
      - name: install.sh parses and passes shellcheck
        run: |
          set -eu
          sh -n public/install.sh
          sudo apt-get install -y -q shellcheck >/dev/null
          shellcheck -s sh -S warning public/install.sh
      - name: the published checksum matches
        run: |
          cd public && shasum -a 256 -c install.sh.sha256
```

- [ ] **Step 7: Show the command on the page**

In `landing/public/index.html`, inside the section describing how to start, add
(matching the surrounding markup and classes):

```html
<p>Install a runner on your own machine:</p>
<pre><code>curl -fsSL https://autop.dev/install.sh | sh</code></pre>
```

- [ ] **Step 8: Run the suite**

```sh
cd landing && npm run test:site
sh -n public/install.sh && shellcheck -s sh -S warning public/install.sh
```

Expected: all site tests pass (the three new ones included); shellcheck silent.

- [ ] **Step 9: Correct the design record**

In `specs/001-atc-platform/installer.md`, replace the dual-copy paragraph in
"§1 `install.sh`" with: the canonical and only copy is
`landing/public/install.sh`, tested in the landing repository (`sh -n`,
shellcheck, a stubbed-`PATH` functional run, and a served-checksum check);
`runner/deploy/INSTALL.md` links to it. Make the same one-sentence correction
inside D67 in `DECISIONS.md`.

- [ ] **Step 10: Commit (two repositories)**

```sh
cd landing && git add public/install.sh public/install.sh.sha256 firebase.json \
  tests/site.spec.mjs .github/workflows/ci.yml public/index.html
git commit -m "feat: the one-liner installer, served from autop.dev (D67)

install.sh only installs the autop command and execs the wizard; CI parses it,
shellchecks it, runs it against a stubbed PATH, and verifies its checksum."

cd ../.. && git add specs/001-atc-platform/installer.md specs/001-atc-platform/DECISIONS.md
git commit -m "docs: install.sh has one canonical copy, in landing

Separate repositories cannot share an identity test, and a hand-copied
duplicate would drift."
```

---

### Task 15: The console shows the one-liner

**Files:**
- Modify: `web/src/components/Enrollment.tsx`
- Modify: `web/tests/runners-jobs.spec.ts`
- Regenerate: `web/screenshots/runner-enrollment-*.png`

- [ ] **Step 1: Write the failing test**

In `web/tests/runners-jobs.spec.ts`, in the enrollment test, replace the
assertion `await expect(panel).toContainText(\`autop runner enroll --url ${API}\`)`
with:

```typescript
    await expect(panel).toContainText('curl -fsSL https://autop.dev/install.sh | sh')
    await expect(panel.getByRole('button', { name: 'Copy command' })).toBeVisible()
    await panel.getByRole('button', { name: 'Manual install' }).click()
    await expect(panel).toContainText(`autop runner enroll --url ${API}`)
```

- [ ] **Step 2: Run it to verify it fails**

```sh
cd web && npm test -- tests/runners-jobs.spec.ts
```

Expected: FAIL — the one-liner is not in the panel.

- [ ] **Step 3: Implement**

In `web/src/components/Enrollment.tsx`, replace the `<h3>` + `<ol>` block with:

```tsx
      <h3>On the machine that will run jobs</h3>
      <p>Paste this, then paste the token when it asks. It installs the runner, asks a few
        questions, and leaves it online.</p>
      <pre className="code">{INSTALL_COMMAND}</pre>
      <CopyButton text={INSTALL_COMMAND} label="Copy command" />
      <details>
        <summary>Manual install</summary>
        <ol className="steps">
          <li>
            Install the Autop runner (package <code>autop-runner</code>, command <code>autop</code>) and
            log in to your coding-agent CLI as you normally do. Autop never reads those credentials.
          </li>
          <li>
            Describe the runner in <code>~/.autop/runner.json</code> (no secrets in it):
            <pre className="code">{config}</pre>
            <CopyButton text={config} label="Copy config" />
          </li>
          <li>
            Enroll, and paste the token at the hidden prompt (it stays out of your shell history):
            <pre className="code">{enroll}</pre>
            <CopyButton text={enroll} label="Copy command" />
          </li>
          <li>
            Start it: <code>autop runner run</code>. It connects out to Autop only; nothing connects in.
          </li>
        </ol>
      </details>
```

and above the component:

```tsx
// The one-liner (D67). The wizard asks for the token at a hidden prompt, so the
// token itself never belongs on a command line.
const INSTALL_COMMAND = 'curl -fsSL https://autop.dev/install.sh | sh'
```

- [ ] **Step 4: Run the suite and regenerate screenshots**

```sh
cd web && npm run lint && npm run typecheck && npm test
SCREENSHOTS=1 npx playwright test tests/screenshots.spec.ts
```

Expected: all tests pass; `screenshots/runner-enrollment-1280x900.png` and
`-390x844.png` updated.

- [ ] **Step 5: Commit**

```sh
cd web && git add src/components/Enrollment.tsx tests/runners-jobs.spec.ts screenshots
git commit -m "feat: the enrollment panel leads with the one-liner (D67)

The four manual steps move behind a disclosure, so the default path is one
command and a token."
```

---

### Task 16: Documentation

**Files:**
- Modify: `runner/deploy/INSTALL.md`, `runner/README.md`,
  `atc/deploy/RUNBOOK.md` (§15)

- [ ] **Step 1: Rewrite `runner/deploy/INSTALL.md`**

New §1 is the one-liner: `curl -fsSL https://autop.dev/install.sh | sh`, what
it asks (token, clones directory, agent login), what it writes
(`~/.autop/container/{runner.json,compose.yml,runner-credential.json}`,
`~/.config/autop/agent.env`), and the flags: `--execution direct-host`,
`--build`, `--upgrade`, `--yes`, plus `AUTOP_ENROLL_TOKEN`. Then the exit codes
table, extended with `3 | a prerequisite is missing | install it, run again`.
Keep §2/§3 (container and direct-host procedures) as **§Appendix: manual
install**, prefixed with: "The one-liner does all of this. Follow it by hand to
audit the steps, on an air-gapped host, or when the wizard fails and names the
step." Update the Colima note to mention `~/.autop` **and** the clones
directory, as it does today.

- [ ] **Step 2: Rewrite `runner/README.md`'s install block**

```markdown
Install: **`curl -fsSL https://autop.dev/install.sh | sh`** — it installs the
`autop` command and runs `autop runner setup`, which asks for your enrollment
token and leaves the runner online. Details and the manual path:
`deploy/INSTALL.md`.
```

- [ ] **Step 3: Shrink `atc/deploy/RUNBOOK.md` §15**

Replace the numbered container procedure with the one-liner, the answers to
give (`/Users/alice/Projects/autop/repos` on the Mac mini, since Colima shares only
`/Users/alice/Projects`; token from console → Runners → *Create runner*), and keep the
Mac-mini specifics: Colima mounts, `brew services start colima`, automatic
login, the **Check** line (`registered … repos=['autop-dev/atc-alpha']
runtimes=['claude']`, console shows `macmini-1` online, reboot once), and the
**Rollback** line.

- [ ] **Step 4: Verify nothing stale is left**

```sh
cd /Users/alice/Work/Autopilot/autopilotv2
grep -rn "git clone https://github.com/autop-dev/runner" runner atc | grep -v Appendix
```

Expected: no hit outside the appendix.

- [ ] **Step 5: Commit (two repositories)**

```sh
cd runner && git add deploy/INSTALL.md README.md
git commit -m "docs: one-liner first; the manual procedure becomes an appendix"
cd ../atc && git add deploy/RUNBOOK.md
git commit -m "docs: RUNBOOK §15 is the one-liner plus Mac-mini specifics"
```

---

### Task 17: Rehearse the whole thing locally, with `--build`

**Files:** none (a verification task; record the result in `DECISIONS.md`)

- [ ] **Step 1: Bring up a local plane**

```sh
cd atc && docker compose -f deploy/compose.yml --env-file deploy/.env --profile dev up -d postgres-dev
ATC_DATABASE_URL=postgresql://atc:atc@127.0.0.1:5433/atc \
ATC_PUBLIC_URL=http://127.0.0.1:8000 ATC_WEB_ORIGIN=http://127.0.0.1:5173 \
  .venv/bin/uvicorn atc.app:app --host 127.0.0.1 --port 8000 &
.venv/bin/python scripts/dev_session.py    # seeds a signed-in tenant
```

- [ ] **Step 2: Create a runner in the console and copy the token**

```sh
cd web && VITE_API_URL=http://127.0.0.1:8000 npm run dev
# browser → Runners → Create runner: name `rehearsal`, repo autop-dev/atc-alpha, runtime claude
```

- [ ] **Step 3: Build a wheel and run the installer exactly as a customer would**

```sh
cd runner && .venv/bin/pip wheel . -w /tmp/autop-wheel --no-deps
AUTOP_INSTALL_PACKAGE=$(ls /tmp/autop-wheel/autop_runner-*.whl) \
AUTOP_URL=http://127.0.0.1:8000 \
  sh ../landing/public/install.sh --build
```

Expected, in order: the preflight passes; the token prompt is hidden; the
wizard prints `Runner rehearsal: repos autop-dev/atc-alpha; runtimes claude`;
it offers to clone the missing repo; it reuses `~/.config/autop/agent.env`;
it builds the image; it enrolls; `registered: repos=['autop-dev/atc-alpha']
runtimes=['claude']`; the summary lists the four paths and the console URL.

- [ ] **Step 4: Verify the properties that matter**

```sh
stat -f '%Sp %N' ~/.autop/container/runner.json ~/.autop/container/runner-credential.json
grep -c sha256 ~/.autop/container/compose.yml || echo "local build: tag, not digest"
history | grep -c autop_enroll_ || true         # expected: 0
autop runner setup --url http://127.0.0.1:8000 --build   # a re-run must not ask for a token
docker compose -f ~/.autop/container/compose.yml stop    # drain exits 0
```

Expected: `-rw-------` on both files; no enrollment token in history; the
re-run reports the existing credential and does not prompt; `stop` exits 0.

- [ ] **Step 5: Record the rehearsal**

Append a short "Runner installer — rehearsed (date)" block to
`specs/001-atc-platform/DECISIONS.md`: what was run, timings (build, first
registration), anything that had to be fixed, and the remaining restricted
steps. Commit it.

---

### Task 18: Publishing (ends in restricted operator actions)

**Files:**
- Create: `runner/.github/workflows/release.yml`
- Create: `runner/LICENSE`
- Modify: `runner/pyproject.toml`

- [ ] **Step 1: Add the licence and metadata**

Create `runner/LICENSE` with the proprietary terms (all rights reserved; use
permitted only as part of the Autop service; no redistribution or derivative
works), then in `runner/pyproject.toml`:

```toml
license = { file = "LICENSE" }
classifiers = ["License :: Other/Proprietary License", "Private :: Do Not Upload"]
```

Remove the `Private :: Do Not Upload` classifier in the same commit as the
first real publish — it exists to make an accidental early upload fail.

- [ ] **Step 2: Write the release workflow**

Create `runner/.github/workflows/release.yml`:

```yaml
# Tag → artifacts. Nothing else publishes; nothing publishes from a branch.
name: Release

on:
  push:
    tags: ["v*"]
  pull_request:
    paths: [".github/workflows/release.yml", "pyproject.toml", "deploy/Dockerfile"]

permissions:
  contents: read

jobs:
  wheel:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    environment: release
    permissions:
      id-token: write          # PyPI trusted publishing: no long-lived token
    steps:
      - uses: actions/checkout@v5
      - uses: actions/setup-python@v6
        with:
          python-version: "3.13"
      - run: pip install build && python -m build
      - name: The wheel carries the installer's templates
        run: |
          python - <<'PY'
          import glob, zipfile
          names = zipfile.ZipFile(glob.glob("dist/*.whl")[0]).namelist()
          need = ["autop_runner/setup/templates/compose.yml.tmpl",
                  "autop_runner/setup/templates/autop-runner.service.tmpl",
                  "autop_runner/setup/templates/dev.autop.runner.plist.tmpl"]
          missing = [n for n in need if n not in names]
          raise SystemExit(f"missing from the wheel: {missing}" if missing else 0)
          PY
      - uses: pypa/gh-action-pypi-publish@release/v1
        if: startsWith(github.ref, 'refs/tags/v')

  image:
    runs-on: ubuntu-latest
    timeout-minutes: 40
    permissions:
      packages: write
    steps:
      - uses: actions/checkout@v5
      - uses: docker/setup-qemu-action@v3
      - uses: docker/setup-buildx-action@v3
      - uses: docker/login-action@v3
        if: startsWith(github.ref, 'refs/tags/v')
        with:
          registry: ghcr.io
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}
      - uses: docker/build-push-action@v6
        with:
          context: .
          file: deploy/Dockerfile
          platforms: linux/amd64,linux/arm64
          push: ${{ startsWith(github.ref, 'refs/tags/v') }}
          tags: |
            ghcr.io/autop-dev/runner:${{ github.ref_name }}
            ghcr.io/autop-dev/runner:latest
```

- [ ] **Step 3: Verify on a pull request**

Open a PR touching only these files; the `wheel` job must build and pass the
template check, and `image` must build both platforms **without** pushing.

- [ ] **Step 4: Commit**

```sh
cd runner && git add LICENSE pyproject.toml .github/workflows/release.yml
git commit -m "infra: tag-driven PyPI and GHCR release (D68)

Trusted publishing for the wheel, buildx for a multi-arch image; PRs build
both without pushing, and a guard asserts the installer templates ship."
```

- [ ] **Step 5: Hand the restricted steps to the operator**

Print this list and stop — every item is the operator's, not the agent's
(workspace rules: *Restricted*):

1. Create the PyPI project `autop-runner` and configure trusted publishing for
   `autop-dev/runner`, workflow `release.yml`, environment `release`.
2. Create the GitHub environment `release` in `autop-dev/runner`.
3. Tag `v0.1.0` and push it; watch both jobs.
4. Make the GHCR package `autop-dev/runner` **public** and link it to the repo.
5. Verify from a clean machine: `curl -fsSL https://autop.dev/install.sh | sh`
   with a fresh console token, container mode, no `--build`. Confirm the
   compose file pins a digest.
6. Deploy `landing` (so `/install.sh` is live) — the installer must exist
   before the console tells anyone to run it.

---

## Self-review

**Spec coverage.** Bootstrapper → Task 14. Wizard modules → Tasks 5–10.
Enrollment endpoint and protocol 2 → Tasks 1–4. Image changes (all three CLIs,
invoking uid, bind-mounted agent home, `--build` escape hatch) → Tasks 8, 11,
12. Re-runs and `--upgrade` → Tasks 12–13. Exit code 3 → Tasks 6, 12, 16.
Security properties (token on stdin, `umask`-safe 0600 writes, digest pinning,
refuse root, published checksum) → Tasks 7, 8, 9, 12, 14. Tests per repository
→ every task, plus Task 14 for landing and Task 15 for web. Docs → Task 16.
Publishing and licence → Task 18. Out-of-scope items stay out: no Windows
branch, no auto-update, no Docker install, no `--remove`, no `autop doctor`,
and cloning uses the operator's own credentials only (Task 12, step 3).

**Two known gaps, deliberately left:** the `--yes` path is exercised by the
wizard tests but not by an end-to-end non-interactive run (add one if Task 17
shows it matters), and `boot_notes` prints rather than verifies Docker's
start-at-boot setting, which no unprivileged check can confirm.

**Placeholders:** none — every step carries its code or its exact command.

**Type consistency:** `Spot` (from `layout.layout`) is the only layout type and
is used with the same field names (`state`, `config`, `credential`, `compose`,
`agent_home`) in `container.py`, `service.py` and `wizard.py`; `Answers` fields
match the CLI flags that fill them; `Check`/`unmet_message` come from
`preflight` in both its own tests and the wizard; `Offer` on the plane maps
field-for-field onto the JSON the runner's `enrollment()` returns
(`name`, `max_concurrent_jobs`, `policy.repos`, `policy.runtimes`).
