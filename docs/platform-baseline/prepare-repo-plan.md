# `prepare_repo` Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** The plane queues a `prepare_repo` job for every (runner, repo) pair the runner is allowed to serve but has no clone of; the runner clones under the job's Coder token and the plane records the repo as ready.

**Architecture:** Plane: a planner module (`atc/flows/prepare.py`) builds addressed jobs; the claim query admits a `prepare_repo` job only to the runner it names; a settler adds the repo to the runner's inventory on success. Runner: `repos_dir` in `runner.json`, clone discovery in `RunnerConfig.ready_repos()`, a non-LLM executor (`executor/prepare.py`) that clones through the existing token broker, and per-job clone lookup so a new clone is usable without a restart. Protocol 2 → 3 on both sides.

**Tech Stack:** Python 3.13, FastAPI, psycopg 3, pytest (plane store/API tests need `ATC_TEST_DATABASE_URL=postgresql://atc:atc@127.0.0.1:5434/atc_test`, container `atc-test-pg` is already running); runner: httpx, pytest, real `git` in tests against `file://` bare repos.

Spec: `specs/001-atc-platform/prepare-repo.md`. Both repos are trunk-based on `main`; commit per task, Conventional Commits, trailer `Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>`.

Gates to run before every commit: `atc`: `.venv/bin/ruff format --check . && .venv/bin/ruff check . && ATC_TEST_DATABASE_URL=postgresql://atc:atc@127.0.0.1:5434/atc_test .venv/bin/pytest -q`; `runner`: `.venv/bin/ruff format --check . && .venv/bin/ruff check . && .venv/bin/pytest -q`.

---

## File structure

Plane (`atc/`):
- Create `atc/flows/prepare.py` — `build_job()`, `plan()`; nothing else knows how prepare jobs look.
- Modify `atc/protocol.py` — `PROTOCOL_MAX = 3`.
- Modify `atc/store/leases.py:104-127` — two claim predicates, `runner_id` parameter already present.
- Modify `atc/flows/outcomes.py` — `_prepare_repo` settler + `SETTLERS` entry.
- Modify `atc/api/runner_v1.py` — call `prepare.plan` after `register`.
- Modify `atc/api/v1.py` — call `prepare.plan` after project create and after a patch touching `repo_ids`/`control_repo_id`.
- Tests: `tests/test_prepare.py` (new), `tests/test_runner_protocol.py` (protocol 3 + claim addressing).

Runner (`runner/`):
- Modify `autop_runner/protocol.py` — `PROTOCOL_MAX = 3`.
- Modify `autop_runner/config.py` — `repos_dir`, discovery in `ready_repos()`, `workspace_for()`.
- Modify `autop_runner/executor/flowkit.py` — `clone_for(config, session)` resolves per job.
- Modify the six `clone_for` callers and the two inline lookups (`implement.py`, `pre_review.py`).
- Create `autop_runner/executor/prepare.py` — the executor.
- Modify `autop_runner/executor/registry.py` — register the kind.
- Modify `autop_runner/setup/layout.py`, `setup/wizard.py`, `deploy/INSTALL.md` — write `repos_dir`, stop offering clones.
- Tests: `tests/test_config.py`, `tests/test_prepare.py` (new), `tests/test_setup_layout.py`, `tests/test_setup_wizard.py`, `tests/test_worker.py` or `tests/test_cli.py` for protocol.

Order: plane first (a protocol 3 plane serves protocol 2 runners), then runner.

---

## Part A — plane

### Task A1: Protocol 3 on the plane

**Files:**
- Modify: `atc/atc/protocol.py:18`
- Test: `atc/tests/test_runner_protocol.py:187-201`

- [ ] **Step 1: Update the two protocol tests**

Replace `test_protocol_2_is_offered_and_negotiated` and keep the protocol-1 test; add a protocol-2 runner test:

```python
def test_protocol_3_is_offered_and_negotiated(world):
    api, alice, project = world
    _, runner = _runner(api, alice)
    r = runner.register(protocol_min=1, protocol_max=3)
    assert r.status_code == 200, r.text
    assert r.json()["protocol"] == 3


def test_a_protocol_2_runner_still_negotiates_2(world):
    api, alice, project = world
    _, runner = _runner(api, alice)
    r = runner.register(protocol_min=1, protocol_max=2)
    assert r.status_code == 200, r.text
    assert r.json()["protocol"] == 2
```

Look at the existing `test_protocol_2_is_offered_and_negotiated` body first and keep its assertion shape (it may assert the 426 body's `protocol_max`; if so, change that expectation from 2 to 3).

- [ ] **Step 2: Run, expect failure**

Run: `cd atc && ATC_TEST_DATABASE_URL=postgresql://atc:atc@127.0.0.1:5434/atc_test .venv/bin/pytest -q tests/test_runner_protocol.py -k "protocol_3 or protocol_2"`
Expected: `test_protocol_3_is_offered_and_negotiated` FAILS (negotiated 2).

- [ ] **Step 3: Bump**

`atc/atc/protocol.py`: `PROTOCOL_MAX = 3` and extend the docstring's version list with: `3 — prepare_repo jobs (addressed to one runner; packet.runner_id)`.

- [ ] **Step 4: Run the whole protocol file, expect pass**

Run: same command without `-k`. Expected: all pass. Grep tests for a hard-coded `"protocol_max": 2` expectation and update it (`grep -rn "protocol_max.*2" tests/`).

- [ ] **Step 5: Commit**

```bash
git add atc/protocol.py tests/test_runner_protocol.py
git commit -m "feat: protocol 3 adds the prepare_repo job kind" -m "Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>"
```

### Task A2: `prepare.build_job`

**Files:**
- Create: `atc/atc/flows/prepare.py`
- Test: `atc/tests/test_prepare.py`

- [ ] **Step 1: Write the failing test**

```python
"""prepare_repo: the plane clones project repos onto runners (spec prepare-repo.md)."""

from __future__ import annotations

import pytest

from atc.flows import prepare
from atc.store.workspace import WorkspaceStore
from tests.conftest import requires_db
from tests.factories import repo, workspace_with_project

pytestmark = requires_db

RUNNER = "11111111-1111-4111-8111-111111111111"


def test_build_job_is_addressed_read_only_and_first_in_line(db):
    ws, project, _jobs = workspace_with_project(db, "alice", 7)
    r = repo(70, "alice-org/app")
    job = prepare.build_job(project, RUNNER, r["id"], "alice-org/app", "main")
    assert job.kind == "prepare_repo"
    assert job.target == "alice-org/app"
    assert job.repo_id == 70
    assert job.runtime is None
    assert job.mutating is False
    assert job.priority == "P0"
    assert job.project_id == project.id
    assert job.idempotency_key == f"prepare_repo:{RUNNER}:70"
    assert job.packet == {
        "runner_id": RUNNER,
        "repo": {"id": 70, "full_name": "alice-org/app", "default_branch": "main"},
    }
```

- [ ] **Step 2: Run, expect ImportError**

Run: `ATC_TEST_DATABASE_URL=postgresql://atc:atc@127.0.0.1:5434/atc_test .venv/bin/pytest -q tests/test_prepare.py`
Expected: FAIL, `cannot import name 'prepare'`.

- [ ] **Step 3: Create the module with `build_job`**

```python
"""`prepare_repo`: the plane clones project repositories onto runners.

Design: specs/001-atc-platform/prepare-repo.md (D74). A runner advertises
only the repos it has a clone of, and nothing on a runner can obtain a GitHub
token outside a leased job — so cloning *is* a job. For every (runner, repo)
pair the runner's policy permits but its inventory lacks, the plane queues one
`prepare_repo` job addressed to that runner (`packet.runner_id`); the claim
query admits it to that runner only (`LeaseStore.claim_next`); on success the
settler adds the repo to the runner's inventory (`outcomes._prepare_repo`).

Runs after a runner registers and after a project's repositories change. No
timer: both triggers are the moments a pair can appear.
"""

from __future__ import annotations

import logging
import uuid
from typing import Any

from atc.services import Services
from atc.store.jobs import LeaseStore
from atc.store.records import JobRecord, Project
from atc.store.runners import RunnerStore
from atc.store.workspace import WorkspaceStore

log = logging.getLogger("atc.prepare")

KIND = "prepare_repo"
# Protocol 3 introduced the kind; an older runner would abandon it (D29).
MIN_PROTOCOL = 3


def build_job(
    project: Project, runner_id: str, repo_id: int, full_name: str, default_branch: str
) -> JobRecord:
    """One clone of `full_name` on `runner_id`. P0 so it precedes queued work
    for the same runner; read-only so an expired lease requeues (D4)."""
    return JobRecord(
        id=str(uuid.uuid4()),
        idempotency_key=f"{KIND}:{runner_id}:{repo_id}",
        project_id=project.id,
        kind=KIND,
        target=full_name,
        priority="P0",
        state="queued",
        packet={
            "runner_id": runner_id,
            "repo": {
                "id": int(repo_id),
                "full_name": full_name,
                "default_branch": default_branch,
            },
        },
        repo_id=int(repo_id),
        runtime=None,
        mutating=False,
    )
```

- [ ] **Step 4: Run, expect pass**

Same command. Expected: 1 passed.

- [ ] **Step 5: Commit**

```bash
git add atc/flows/prepare.py tests/test_prepare.py
git commit -m "feat: prepare_repo job record" -m "Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>"
```

### Task A3: Claim admits a prepare job only to the runner it names

**Files:**
- Modify: `atc/atc/store/leases.py:104-127`
- Test: `atc/tests/test_runner_protocol.py`

- [ ] **Step 1: Write the failing tests** (append to `tests/test_runner_protocol.py`, after the claims section)

```python
# ── prepare_repo claims (spec prepare-repo.md) ───────────────────────────────


def _prepare_job(api, alice, project, runner_id, repo):
    from atc.flows import prepare
    from atc.store.jobs import LeaseStore
    from atc.store.workspace import WorkspaceStore

    ws = alice.me["workspaces"][0]["id"] if "workspaces" in alice.me else None
    store = WorkspaceStore(api.db, ws or api.db_workspace(alice))
    p = store.project(project)
    job = prepare.build_job(p, runner_id, repo["id"], repo["full_name"], "main")
    return LeaseStore(api.db, p.workspace_id).create_job(job)


def test_prepare_job_is_claimed_only_by_the_runner_it_names(world):
    api, alice, project = world
    a_info, a = _enrolled(api, alice, name="a", repos=("acme/api",))
    b_info, b = _enrolled(api, alice, name="b", repos=("acme/api",))
    job = _prepare_job(api, alice, project, a_info["id"], CTL_REPO)  # neither has ctl
    assert b.claim().json()["job"] is None
    packet = a.claim().json()["job"]
    assert packet["job_id"] == job.id
    assert packet["kind"] == "prepare_repo"
    assert packet["repo"]["full_name"] == CTL_REPO["full_name"]
    assert packet["packet"]["runner_id"] == a_info["id"]
    assert packet["runtime"] is None
    assert packet["mutating"] is False


def test_work_jobs_still_need_the_repo_capability(world):
    api, alice, project = world
    a_info, a = _enrolled(api, alice, name="a", repos=("acme/api",))
    _prepare_job(api, alice, project, a_info["id"], CTL_REPO)
    ctl_job = _noop(alice, project, repo_id=CTL_REPO["id"])
    first = a.claim().json()["job"]
    assert first["kind"] == "prepare_repo"  # P0 precedes the noop
    assert a.claim().json()["job"] is None  # the noop needs the ctl capability
    assert _job_state(alice, ctl_job["id"]) == "queued"
```

Resolve the workspace id the way other tests in this file do (look at how `_tenant` or `alice.ws("")` exposes it; `SignedIn.ws()` builds `/workspaces/<id>/...`, so `alice.ws("").split("/")[2]` is the id). Replace the first three lines of `_prepare_job` with that; do not invent `api.db_workspace`.

- [ ] **Step 2: Run, expect failure**

Run: `ATC_TEST_DATABASE_URL=... .venv/bin/pytest -q tests/test_runner_protocol.py -k prepare`
Expected: first test FAILS at `packet["job_id"]` (runner `a` gets `None`: the repo capability filter blocks it).

- [ ] **Step 3: Add the predicates**

In `claim_next`, replace the two lines

```sql
                  AND (j.repo_id IS NULL OR j.repo_id = ANY(%s))
                  AND (j.runtime IS NULL OR j.runtime = ANY(%s))
```

with

```sql
                  -- A prepare_repo job is addressed to one runner and is the
                  -- one kind claimable without the repo capability (it creates
                  -- that capability). Every other kind keeps the rule.
                  AND (j.kind <> 'prepare_repo' OR j.packet->>'runner_id' = %s)
                  AND (j.kind = 'prepare_repo' OR j.repo_id IS NULL OR j.repo_id = ANY(%s))
                  AND (j.runtime IS NULL OR j.runtime = ANY(%s))
```

and the parameter tuple `(ws, list(repo_ids), list(runtimes))` becomes `(ws, runner_id, list(repo_ids), list(runtimes))`.

- [ ] **Step 4: Run the protocol file and the store tests, expect pass**

Run: `ATC_TEST_DATABASE_URL=... .venv/bin/pytest -q tests/test_runner_protocol.py tests/test_store_jobs.py`
Expected: all pass.

- [ ] **Step 5: Commit**

```bash
git add atc/store/leases.py tests/test_runner_protocol.py
git commit -m "feat: claim admits a prepare_repo job only to its runner" -m "Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>"
```

### Task A4: The planner

**Files:**
- Modify: `atc/atc/flows/prepare.py`
- Test: `atc/tests/test_prepare.py`

- [ ] **Step 1: Write the failing tests** (append)

```python
from tests.harness import RunnerClient  # noqa: E402
from tests.test_runner_protocol import API_REPO, CTL_REPO, _enrolled, _runner  # noqa: E402


def _svc(api):
    return api.app.state.services


def _ws(alice) -> str:
    return alice.ws("").split("/")[2]


def _jobs(api, ws):
    with api.db.transaction() as conn:
        return conn.execute(
            "SELECT kind, target, state, packet FROM jobs WHERE workspace_id = %s "
            "ORDER BY created_at",
            (ws,),
        ).fetchall()


def test_plan_queues_one_job_per_missing_pair(world):
    api, alice, project = world
    info, runner = _enrolled(api, alice, repos=("acme/api",))  # ctl missing
    created = prepare.plan(_svc(api), _ws(alice))
    assert [(j.target, j.packet["runner_id"]) for j in created] == [
        (CTL_REPO["full_name"], info["id"])
    ]
    assert prepare.plan(_svc(api), _ws(alice)) == []  # idempotent while live
    rows = _jobs(api, _ws(alice))
    assert [(r["kind"], r["target"]) for r in rows] == [
        ("prepare_repo", CTL_REPO["full_name"])
    ]


def test_plan_skips_inventory_draining_unregistered_and_protocol_2(world):
    api, alice, project = world
    _enrolled(api, alice, name="full", repos=("acme/api", "acme/ctl"))
    _runner(api, alice, name="pending")  # never registered
    old_info, old = _runner(api, alice, name="old")
    assert old.register(protocol_min=1, protocol_max=2, repos_ready=[]).status_code == 200
    drained_info, drained = _enrolled(api, alice, name="drained", repos=())
    r = alice.post(alice.ws(f"/runners/{drained_info['id']}/drain"), json={"drain": True})
    assert r.status_code in (200, 204), r.text
    assert prepare.plan(_svc(api), _ws(alice)) == []


def test_plan_honours_a_repo_policy(world):
    api, alice, project = world
    info, runner = _enrolled(api, alice, repos=(), repo_ids=[API_REPO["id"]])
    created = prepare.plan(_svc(api), _ws(alice))
    assert [j.target for j in created] == [API_REPO["full_name"]]


def test_plan_requeues_after_a_terminal_failure(world):
    api, alice, project = world
    info, runner = _enrolled(api, alice, repos=("acme/api",))
    (first,) = prepare.plan(_svc(api), _ws(alice))
    packet = runner.claim().json()["job"]
    assert packet["job_id"] == first.id
    r = runner.lease(packet, "fail", outcome={"error": "disk full"}, retryable=False)
    assert r.status_code == 200, r.text
    (second,) = prepare.plan(_svc(api), _ws(alice))
    assert second.id != first.id and second.state == "queued"
```

Check the drain route's exact path and body in `atc/api/v1_runners.py:60` (`drain_runner`) and adjust the `r = alice.post(...)` line to it. Check `RunnerClient.register` accepts `protocol_min/protocol_max` overrides (it does: `**over`). `CTL_REPO["full_name"]` must be `"acme/ctl"`; confirm at the top of `test_runner_protocol.py`.

- [ ] **Step 2: Run, expect failure**

Run: `ATC_TEST_DATABASE_URL=... .venv/bin/pytest -q tests/test_prepare.py`
Expected: FAIL, `module 'atc.flows.prepare' has no attribute 'plan'`.

- [ ] **Step 3: Implement `plan`**

Append to `atc/atc/flows/prepare.py`:

```python
def _projects_by_repo(store: WorkspaceStore) -> dict[int, Project]:
    """Oldest active project per repo id (a job needs a project; the clone
    itself is per workspace)."""
    out: dict[int, Project] = {}
    for project in sorted(store.projects(), key=lambda p: p.created_at):
        if project.status != "active":
            continue
        for repo_id in (*project.repo_ids, project.control_repo_id):
            out.setdefault(int(repo_id), project)
    return out


def _repo_rows(svc: Services, repo_ids: set[int]) -> dict[int, dict[str, Any]]:
    if not repo_ids:
        return {}
    with svc.database().transaction() as conn:
        rows = conn.execute(
            "SELECT id, full_name, default_branch FROM github_repos WHERE id = ANY(%s)",
            (sorted(repo_ids),),
        ).fetchall()
    return {int(r["id"]): dict(r) for r in rows}


def plan(svc: Services, workspace_id: str) -> list[JobRecord]:
    """Queue a prepare_repo job for every (runner, repo) the runner may serve
    but has not reported a clone of. Idempotent: a live job for the pair is
    left alone; a terminal one is retired and a fresh job queued."""
    db = svc.database()
    runners = RunnerStore(db, workspace_id)
    by_repo = _projects_by_repo(WorkspaceStore(db, workspace_id))
    with db.transaction() as conn:
        workspace_repo_ids = runners._workspace_repo_ids(conn)
    wanted: list[tuple[Any, int]] = []
    for runner in runners.runners():
        if (
            runner.revoked_at is not None
            or runner.registered_at is None
            or runner.drain_requested
            or (runner.protocol or 0) < MIN_PROTOCOL
        ):
            continue
        policy_ids = runner.policy.get("repo_ids")
        permitted = (
            {int(i) for i in policy_ids}
            if policy_ids is not None
            else set(workspace_repo_ids)
        )
        have = {int(i) for i in runner.capabilities.get("repo_ids") or ()}
        for repo_id in sorted(permitted - have):
            if repo_id in by_repo:
                wanted.append((runner, repo_id))
    rows = _repo_rows(svc, {repo_id for _, repo_id in wanted})
    store = LeaseStore(db, workspace_id)
    created: list[JobRecord] = []
    for runner, repo_id in wanted:
        row = rows.get(repo_id)
        if row is None:
            continue
        before = store.get_job_by_idempotency_key  # noqa: F841 — readability only
        job = store.create_job(
            build_job(
                by_repo[repo_id],
                runner.id,
                repo_id,
                str(row["full_name"]),
                str(row["default_branch"] or "main"),
            ),
            replace_terminal=True,
        )
        if job.state == "queued" and job.packet.get("runner_id") == runner.id:
            created.append(job)
    live_only = [j for j in created if j.kind == KIND]
    log.info("prepare: %d job(s) planned for workspace %s", len(live_only), workspace_id)
    return live_only
```

Then delete the `before = ...` line (it is there only to remind you not to pre-check; `create_job` returns the existing live job unchanged, and its `state` is then `leased` or `queued`). The "idempotent while live" assertion needs `plan` to return only jobs it *created*, so compare `created_at` instead: record `now = dt.datetime.now(dt.UTC)` before the loop and append only when `job.created_at >= now`. Use that, remove the `state == "queued"` check, and import `datetime as dt`.

`Runner.capabilities` is the `runner_capabilities.inventory` dict (`_runner()` in `store/runners.py` maps it; confirm the key name there, it is `capabilities=`). `WorkspaceStore.projects()` exists at `store/workspace.py:254`.

- [ ] **Step 4: Run, expect pass**

Same command. Expected: 5 passed. Then `ruff check .` and `ruff format .`.

- [ ] **Step 5: Commit**

```bash
git add atc/flows/prepare.py tests/test_prepare.py
git commit -m "feat: plan prepare_repo jobs for every runner missing a project repo" -m "Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>"
```

### Task A5: Settling a prepare job updates the inventory

**Files:**
- Modify: `atc/atc/flows/outcomes.py` (settler + `SETTLERS`)
- Test: `atc/tests/test_prepare.py`

- [ ] **Step 1: Write the failing test**

```python
def test_success_adds_the_repo_to_the_runners_inventory(world):
    api, alice, project = world
    info, runner = _enrolled(api, alice, repos=("acme/api",))
    (job,) = prepare.plan(_svc(api), _ws(alice))
    packet = runner.claim().json()["job"]
    r = runner.lease(
        packet,
        "complete",
        outcome={"repo": "acme/ctl", "path": "/repos/ctl", "head": "abc"},
    )
    assert r.status_code == 200, r.text
    assert r.json()["job_state"] == "succeeded"
    card = alice.get(alice.ws(f"/runners/{info['id']}")).json()
    assert card["capabilities"]["repos"] == ["acme/api", "acme/ctl"]
    assert prepare.plan(_svc(api), _ws(alice)) == []  # pair no longer missing
    ctl_job = _noop(alice, project, repo_id=CTL_REPO["id"])
    assert runner.claim().json()["job"]["job_id"] == ctl_job["id"]


def test_failure_keeps_the_inventory_and_notes_the_reason(world):
    api, alice, project = world
    info, runner = _enrolled(api, alice, repos=("acme/api",))
    (job,) = prepare.plan(_svc(api), _ws(alice))
    packet = runner.claim().json()["job"]
    r = runner.lease(packet, "fail", outcome={"error": "clone failed: 404"}, retryable=False)
    assert r.status_code == 200, r.text
    card = alice.get(alice.ws(f"/runners/{info['id']}")).json()
    assert card["capabilities"]["repos"] == ["acme/api"]
    state = alice.get(alice.ws(f"/jobs/{job.id}")).json()
    assert state["state"] == "failed"
    assert state["note"] == "clone failed: 404"
```

Import `_noop` from `tests.test_runner_protocol` alongside the others.

- [ ] **Step 2: Run, expect failure**

Expected: first test FAILS at `card["capabilities"]["repos"]` (still `["acme/api"]`).

- [ ] **Step 3: Add the settler**

In `atc/atc/flows/outcomes.py`, before `SETTLERS`:

```python
def _prepare_repo(conn, plan: Plan, job: Job, outcome, detail, charged):
    """A clone landed on the runner the job names: record the repo in that
    runner's inventory now, so work for it can be offered without waiting for
    the runner to re-register (spec prepare-repo.md)."""
    state, note = _reported(outcome, detail, job)
    runner_id = str(job.packet.get("runner_id") or "")
    if state == "succeeded" and runner_id and job.repo_id is not None:
        conn.execute(
            """
            UPDATE runner_capabilities
            SET inventory = jsonb_set(
                    jsonb_set(inventory, '{repo_ids}',
                        (SELECT to_jsonb(array(SELECT DISTINCT e::bigint
                            FROM jsonb_array_elements_text(
                                coalesce(inventory->'repo_ids', '[]'::jsonb) || to_jsonb(ARRAY[%s::bigint])
                            ) AS e ORDER BY e)))),
                    '{repos}',
                    (SELECT to_jsonb(array(SELECT DISTINCT e
                        FROM jsonb_array_elements_text(
                            coalesce(inventory->'repos', '[]'::jsonb) || to_jsonb(ARRAY[%s::text])
                        ) AS e ORDER BY e)))),
                updated_at = CURRENT_TIMESTAMP
            WHERE workspace_id = %s AND runner_id = %s
            """,
            (int(job.repo_id), job.repo, job.workspace_id, runner_id),
        )
    return state, note
```

and add `"prepare_repo": _prepare_repo,` to `SETTLERS`. `job.repo` is the resolved full name (see the `Job` dataclass docstring). If the nested `jsonb_set` reads badly, do it in Python instead: `SELECT inventory ... FOR UPDATE`, merge the two lists in Python (ints sorted, names sorted), `UPDATE ... SET inventory = %s` with `Jsonb(...)`. Either is fine; the Python form is easier to read and is preferred if you have to touch it twice.

- [ ] **Step 4: Run, expect pass**

Run: `ATC_TEST_DATABASE_URL=... .venv/bin/pytest -q tests/test_prepare.py tests/test_outcomes.py`
Expected: all pass.

- [ ] **Step 5: Commit**

```bash
git add atc/flows/outcomes.py tests/test_prepare.py
git commit -m "feat: a finished prepare_repo job adds the repo to the runner inventory" -m "Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>"
```

### Task A6: Triggers — register, project create, project patch

**Files:**
- Modify: `atc/atc/api/runner_v1.py:140-215` (`register`)
- Modify: `atc/atc/api/v1.py:254-300` (`create_project`, `patch_project`)
- Test: `atc/tests/test_prepare.py`

- [ ] **Step 1: Write the failing tests**

```python
def test_registration_queues_the_missing_clones(world):
    api, alice, project = world
    info, runner = _enrolled(api, alice, repos=("acme/api",))
    rows = _jobs(api, _ws(alice))
    assert [(r["kind"], r["target"]) for r in rows] == [
        ("prepare_repo", CTL_REPO["full_name"])
    ]


def test_adding_a_repo_to_a_project_queues_its_clone(world):
    api, alice, project = world
    info, runner = _enrolled(api, alice, repos=("acme/api", "acme/ctl"))
    assert _jobs(api, _ws(alice)) == []
    new = {"id": 4242, "full_name": "acme/new", "default_branch": "main"}
    api.fake.add_repo_to_installations(new)  # see note below
    r = alice.patch(
        alice.ws(f"/projects/{project}"),
        json={"repo_ids": [API_REPO["id"], new["id"]]},
    )
    assert r.status_code == 200, r.text
    rows = _jobs(api, _ws(alice))
    assert [(r["kind"], r["target"], r["packet"]["runner_id"]) for r in rows] == [
        ("prepare_repo", "acme/new", info["id"])
    ]
```

Note: adding a repo to the fake GitHub installations — read `tests/fakegithub.py` and `tests/harness.py:104-140` (`install`, `install_all`) for the call that registers a repo under all three Apps, and use that instead of `add_repo_to_installations` (which does not exist). `patch_project` re-proves ownership via `refresh_linked_org`, so the repo must be visible to the fake before the patch.

- [ ] **Step 2: Run, expect failure**

Expected: both FAIL (`_jobs` empty / `[]`).

- [ ] **Step 3: Wire the triggers**

`runner_v1.register`: after the `runner_scope_expansion` audit block and before building `response`, add

```python
    # A registered runner may now be missing clones of repos its policy
    # permits: queue them (spec prepare-repo.md). Cheap, in-request.
    if protocol >= prepare.MIN_PROTOCOL:
        prepare.plan(svc, identity.workspace_id)
```

with `from atc.flows import prepare` at the top.

`v1.create_project`: after `project = scope.store.create_project(...)`, before `return`: `prepare.plan(scope.ctx.svc, scope.workspace.id)`.

`v1.patch_project`: replace the final `return _project(scope.store.update_project(project_id, **changes))` with

```python
    updated = scope.store.update_project(project_id, **changes)
    if {"repo_ids", "control_repo_id"} & set(changes):
        prepare.plan(scope.ctx.svc, scope.workspace.id)
    return _project(updated)
```

- [ ] **Step 4: Run the full plane suite, expect pass**

Run: `.venv/bin/ruff format --check . && .venv/bin/ruff check . && ATC_TEST_DATABASE_URL=... .venv/bin/pytest -q`
Expected: all pass (567 + the new ones). If `World.__init__` or other fixtures now see an unexpected `prepare_repo` job in a jobs listing, adjust that test's expectation to filter by kind rather than disabling the trigger.

- [ ] **Step 5: Commit and push**

```bash
git add atc/api/runner_v1.py atc/api/v1.py tests/test_prepare.py
git commit -m "feat: queue prepare_repo jobs on registration and project repo changes" -m "Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>"
git push
```

---

## Part B — runner

### Task B1: Protocol 3 on the runner

**Files:**
- Modify: `runner/autop_runner/protocol.py:15`
- Test: whichever of `tests/test_cli.py`, `tests/test_setup_client.py`, `tests/test_worker.py` asserts `protocol_max == 2` (`grep -rn "protocol_max\|PROTOCOL_MAX" tests/`)

- [ ] **Step 1: Update the assertions to 3 and run, expect failure**

Run: `cd runner && .venv/bin/pytest -q -k protocol`. Expected: the updated assertions FAIL.

- [ ] **Step 2: Bump** `PROTOCOL_MAX = 3`; extend the module docstring with `3 — prepare_repo (clone on the plane's request)`. `tests/fakeplane.py` has `plane_range=(1, 1)` and an offer with `protocol_max: 2`; leave the fake's defaults (they describe the plane) unless a test asserts negotiation to 3.

- [ ] **Step 3: Run, expect pass.** Commit: `feat: protocol 3 on the runner`.

### Task B2: `repos_dir` and clone discovery in the config

**Files:**
- Modify: `runner/autop_runner/config.py`
- Test: `runner/tests/test_config.py`

- [ ] **Step 1: Write the failing tests**

```python
import subprocess


def _git(cwd, *args):
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True)


def test_repos_dir_is_optional_and_must_be_absolute(valid_config):
    assert RunnerConfig.from_dict(valid_config).repos_dir is None
    valid_config["repos_dir"] = "relative/dir"
    with pytest.raises(ConfigError, match="repos_dir must be absolute"):
        RunnerConfig.from_dict(valid_config)


def test_discovers_github_clones_under_repos_dir(valid_config, tmp_path):
    repos = tmp_path / "repos"
    good = repos / "app"
    good.mkdir(parents=True)
    _git(good, "init", "-q")
    _git(good, "remote", "add", "origin", "https://github.com/acme/app.git")
    ssh = repos / "ssh"
    ssh.mkdir()
    _git(ssh, "init", "-q")
    _git(ssh, "remote", "add", "origin", "git@github.com:acme/ssh.git")
    (repos / "notes").mkdir()  # not a repo
    valid_config["repos_dir"] = str(repos)
    cfg = RunnerConfig.from_dict(valid_config)
    ready = {r.full_name: r.workspace for r in cfg.ready_repos()}
    assert ready == {
        "autop-dev/example": tmp_path / "ws" / "example",  # explicit mapping
        "acme/app": good,
        "acme/ssh": ssh,
    }
    assert cfg.workspace_for("acme/app") == good
    assert cfg.workspace_for("acme/absent") == repos / "absent"  # where a clone would go
    assert cfg.workspace_for("AUTOP-DEV/example") == tmp_path / "ws" / "example"


def test_explicit_mapping_wins_over_a_discovered_clone(valid_config, tmp_path):
    repos = tmp_path / "repos"
    dup = repos / "example"
    dup.mkdir(parents=True)
    _git(dup, "init", "-q")
    _git(dup, "remote", "add", "origin", "https://github.com/autop-dev/example")
    valid_config["repos_dir"] = str(repos)
    cfg = RunnerConfig.from_dict(valid_config)
    assert [r.workspace for r in cfg.ready_repos() if r.full_name == "autop-dev/example"] == [
        tmp_path / "ws" / "example"
    ]


def test_workspace_for_without_repos_dir_is_none_for_unknown(valid_config):
    assert RunnerConfig.from_dict(valid_config).workspace_for("acme/absent") is None
```

- [ ] **Step 2: Run, expect failure** (`repos_dir` attribute missing).

- [ ] **Step 3: Implement**

In `config.py`: add `import re, subprocess` if missing (`re` is there), a module constant

```python
_ORIGIN_RE = re.compile(
    r"^(?:https://github\.com/|git@github\.com:|ssh://git@github\.com/)"
    r"(?P<name>[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+?)(?:\.git)?/?$"
)
```

the field `repos_dir: pathlib.Path | None = None` on `RunnerConfig`, parsing in `from_dict` after `repos`:

```python
        repos_dir_raw = raw.get("repos_dir")
        repos_dir: pathlib.Path | None = None
        if repos_dir_raw is not None:
            if not isinstance(repos_dir_raw, str) or not repos_dir_raw:
                raise ConfigError("repos_dir must be a non-empty string")
            repos_dir = pathlib.Path(repos_dir_raw).expanduser()
            if not repos_dir.is_absolute():
                raise ConfigError("repos_dir must be absolute")
```

(pass `repos_dir=repos_dir` to `cls(...)`), and the methods:

```python
    def ready_repos(self) -> tuple[RepoMapping, ...]:
        """Explicit mappings whose workspace exists, plus every GitHub clone
        found directly under `repos_dir` (identified by its `origin` URL, so a
        repo the plane prepared is reported without editing this file)."""
        explicit = [r for r in self.repos if r.workspace.is_dir()]
        seen = {r.full_name.lower() for r in explicit}
        found: list[RepoMapping] = []
        for path, full_name in _discover(self.repos_dir):
            if full_name.lower() not in seen:
                found.append(RepoMapping(full_name, path))
                seen.add(full_name.lower())
        return tuple(explicit + sorted(found, key=lambda r: r.full_name))

    def workspace_for(self, full_name: str) -> pathlib.Path | None:
        """Where `full_name` lives, or would live: the explicit mapping, a
        discovered clone, else `<repos_dir>/<name>`; None without a
        `repos_dir` and no mapping."""
        wanted = full_name.lower()
        for r in self.repos:
            if r.full_name.lower() == wanted:
                return r.workspace
        for path, name in _discover(self.repos_dir):
            if name.lower() == wanted:
                return path
        if self.repos_dir is None:
            return None
        return self.repos_dir / full_name.split("/")[-1]


def _discover(repos_dir: pathlib.Path | None) -> list[tuple[pathlib.Path, str]]:
    """(path, owner/name) for each direct child of `repos_dir` that is a git
    repository whose `origin` is on github.com. Read-only; failures are
    'not a clone'."""
    if repos_dir is None or not repos_dir.is_dir():
        return []
    out: list[tuple[pathlib.Path, str]] = []
    for child in sorted(p for p in repos_dir.iterdir() if p.is_dir()):
        if not (child / ".git").exists():
            continue
        try:
            r = subprocess.run(
                ["git", "-C", str(child), "remote", "get-url", "origin"],
                capture_output=True,
                text=True,
                timeout=10,
                check=False,
            )
        except (OSError, subprocess.SubprocessError):
            continue
        m = _ORIGIN_RE.match(r.stdout.strip()) if r.returncode == 0 else None
        if m:
            out.append((child, m["name"]))
    return out
```

- [ ] **Step 4: Run `tests/test_config.py`, expect pass.** Then the whole suite.

- [ ] **Step 5: Commit** `feat: repos_dir with clone discovery in the runner config`.

### Task B3: Per-job clone lookup

**Files:**
- Modify: `runner/autop_runner/executor/flowkit.py:32-53`
- Modify: `executor/fixes.py:50,54,135,139`, `executor/suggestion.py:99,103`, `executor/epic.py:115,119`, `executor/address_review.py:166,170`, `executor/issue_comment.py:81,84`, `executor/implement.py:251-262`, `executor/pre_review.py:595-606`
- Test: `runner/tests/test_prepare.py` (new file, first test)

- [ ] **Step 1: Write the failing test**

```python
"""prepare_repo on the runner (spec prepare-repo.md)."""

from __future__ import annotations

import pathlib
import subprocess

from autop_runner.config import RunnerConfig
from autop_runner.executor import flowkit


def git(cwd, *args):
    return subprocess.run(
        ["git", *args], cwd=cwd, check=True, capture_output=True, text=True
    ).stdout.strip()


class _Session:
    def __init__(self, repo: str):
        self.job = {"repo": {"id": 1, "full_name": repo}}


def test_clone_for_sees_a_clone_made_after_startup(tmp_path):
    repos = tmp_path / "repos"
    repos.mkdir()
    config = RunnerConfig.from_dict(
        {"schema_version": 1, "name": "mini", "repos": {}, "repos_dir": str(repos)}
    )
    repo, path, refused = flowkit.clone_for(config, _Session("acme/app"))
    assert path is None and refused.state == "abandoned"
    clone = repos / "app"
    clone.mkdir()
    git(clone, "init", "-q")
    git(clone, "remote", "add", "origin", "https://github.com/acme/app.git")
    repo, path, refused = flowkit.clone_for(config, _Session("acme/app"))
    assert (repo, path, refused) == ("acme/app", clone, None)
```

- [ ] **Step 2: Run, expect failure** (`clone_for` takes a dict today: `AttributeError` on `.get`).

- [ ] **Step 3: Change `flowkit`**

```python
def clone_for(
    config: RunnerConfig, session: LeaseSession
) -> tuple[str, pathlib.Path | None, Outcome | None]:
    """(repo, clone, None) or (repo, None, abandon-outcome). Resolved per job
    so a clone the plane prepared after startup is found without a restart."""
    repo = (session.job.get("repo") or {}).get("full_name") or ""
    repo_dir = config.workspace_for(repo) if repo else None
    if repo_dir is None or not (repo_dir / ".git").exists():
        return (
            repo,
            None,
            Outcome(
                "abandoned",
                {"reason": f"no clone of {repo} on this runner"},
                effect_free=True,
            ),
        )
    return repo, repo_dir, None
```

Delete `clones()`. In each caller delete the `repos = clones(config)` line and call `clone_for(config, session)`; fix the imports. In `implement.py` and `pre_review.py` replace the four-line inline lookup (`repos = {...}` / `repo_dir = repos.get(...)` / the `is_dir` check / the abandon `Outcome`) with `repo, repo_dir, refused = clone_for(config, session)` + `if refused is not None: return refused`, importing `clone_for` from `flowkit`. Keep `repo` as the variable the rest of each function uses.

- [ ] **Step 4: Run the whole runner suite, expect pass.** `ruff check .` catches unused imports.

- [ ] **Step 5: Commit** `refactor: resolve the job's clone per job, not per executor`.

### Task B4: The `prepare_repo` executor

**Files:**
- Create: `runner/autop_runner/executor/prepare.py`
- Modify: `runner/autop_runner/executor/registry.py`
- Test: `runner/tests/test_prepare.py`

- [ ] **Step 1: Write the failing tests** (append). They use a `file://` bare repo as the "remote" through a `remote_base` factory argument; the production default is `https://github.com/`.

```python
import json

from autop_runner.client import PlaneClient
from autop_runner.executor.prepare import make_prepare_repo_executor
from autop_runner.executor.registry import build_executors
from autop_runner.executor.settings import RuntimeSettings
from autop_runner.worker import Worker
from tests.fakeplane import CREDENTIAL, FakePlane


def _origin(tmp_path) -> pathlib.Path:
    origin = tmp_path / "remotes" / "app.git"
    origin.parent.mkdir(parents=True, exist_ok=True)
    git(tmp_path, "init", "-q", "--bare", "-b", "main", str(origin))
    seed = tmp_path / "seed"
    git(tmp_path, "clone", "-q", str(origin), str(seed))
    (seed / "README.md").write_text("app\n")
    git(seed, "-c", "user.email=t@t", "-c", "user.name=t", "add", "-A")
    git(seed, "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "base")
    git(seed, "push", "-q", "origin", "main")
    return origin


def _run(tmp_path, config, *, repo="acme/app", branch="main", remote_base=None):
    plane = FakePlane()
    plane.add_job(
        kind="prepare_repo",
        repo={"id": 1, "full_name": repo, "default_branch": branch},
        runner_id="r-1",
    )
    settings = RuntimeSettings(state_dir=tmp_path / "state")
    executors = build_executors(config, settings, base_env={"PATH": "/usr/bin:/bin"})
    if remote_base is not None:
        executors["prepare_repo"] = make_prepare_repo_executor(
            config, settings, {"PATH": "/usr/bin:/bin"}, remote_base=remote_base
        )
    client = PlaneClient("https://api.autop.test", CREDENTIAL, transport=plane.transport())
    worker = Worker(client, {}, sleep=lambda _: None, executors=executors)
    job = client.claim(wait_seconds=0, request_id="req-1")["job"]
    worker.execute(job)
    return plane.terminal[job["attempt_id"]], plane


def _config(repos_dir=None, **repos):
    raw = {"schema_version": 1, "name": "mini", "repos": {}}
    if repos_dir is not None:
        raw["repos_dir"] = str(repos_dir)
    for name, path in repos.items():
        raw["repos"][name.replace("__", "/")] = {"workspace": str(path)}
    return RunnerConfig.from_dict(raw)


def test_clones_into_repos_dir_and_reports_head(tmp_path):
    origin = _origin(tmp_path)
    repos = tmp_path / "repos"
    report, plane = _run(
        tmp_path, _config(repos), remote_base=f"file://{tmp_path}/remotes/"
    )
    assert report["action"] == "complete", report
    clone = repos / "app"
    assert (clone / ".git").is_dir()
    assert git(clone, "remote", "get-url", "origin") == f"file://{tmp_path}/remotes/app.git"
    assert report["outcome"]["repo"] == "acme/app"
    assert report["outcome"]["path"] == str(clone)
    assert report["outcome"]["head"] == git(origin, "rev-parse", "main")
    assert not list((repos).glob(".prepare-*"))  # no temp dir left behind


def test_rerun_on_an_existing_clone_fetches_and_succeeds(tmp_path):
    _origin(tmp_path)
    repos = tmp_path / "repos"
    base = f"file://{tmp_path}/remotes/"
    first, _ = _run(tmp_path, _config(repos), remote_base=base)
    second, _ = _run(tmp_path, _config(repos), remote_base=base)
    assert second["action"] == "complete"
    assert second["outcome"]["path"] == first["outcome"]["path"]


def test_a_foreign_directory_at_the_target_is_refused(tmp_path):
    _origin(tmp_path)
    repos = tmp_path / "repos"
    (repos / "app").mkdir(parents=True)
    (repos / "app" / "keep.txt").write_text("mine\n")
    report, _ = _run(tmp_path, _config(repos), remote_base=f"file://{tmp_path}/remotes/")
    assert report["action"] == "fail"
    assert report["retryable"] is False
    assert "is not a clone of acme/app" in report["outcome"]["error"]
    assert (repos / "app" / "keep.txt").exists()


def test_missing_remote_fails_retryably_and_leaves_nothing(tmp_path):
    repos = tmp_path / "repos"
    report, _ = _run(tmp_path, _config(repos), remote_base=f"file://{tmp_path}/nowhere/")
    assert report["action"] == "fail"
    assert report["retryable"] is True
    assert not (repos / "app").exists()
    assert not list(repos.glob(".prepare-*")) if repos.exists() else True


def test_without_repos_dir_or_mapping_the_job_fails_for_the_operator(tmp_path):
    report, _ = _run(tmp_path, _config())
    assert report["action"] == "fail"
    assert report["retryable"] is False
    assert "repos_dir" in report["outcome"]["error"]


def test_registry_knows_the_kind(tmp_path):
    executors = build_executors(_config(tmp_path), RuntimeSettings(state_dir=tmp_path))
    assert "prepare_repo" in executors
```

Check `FakePlane._finish` records `action` and `retryable` in `plane.terminal[...]` (`tests/fakeplane.py:197-207`); if it stores only `outcome`, extend the fake to record `{"action": action, "retryable": body.get("retryable"), "outcome": body["outcome"]}` and adjust `test_pr_flows.py` if it reads `terminal[...]` differently (it reads `.get("outcome")`, which stays valid).

- [ ] **Step 2: Run, expect failure** (`ImportError: autop_runner.executor.prepare`).

- [ ] **Step 3: Implement the executor**

```python
"""`prepare_repo`: clone one of the project's repositories onto this runner.

Design: specs/001-atc-platform/prepare-repo.md (D74). The plane queues one of
these per (runner, repo) it wants served; the clone runs inside the job's
lease with the same credential helper every push uses (`credentials.env`), so
the Coder token is fetched on demand and never stored. Idempotent: an existing
clone with the right origin is fetched and reported; a directory that is not
that clone is refused rather than touched.
"""

from __future__ import annotations

import logging
import pathlib
import shutil
import subprocess
import tempfile
from collections.abc import Callable, Mapping

from autop_runner.config import RunnerConfig
from autop_runner.credentials.broker import TokenBroker
from autop_runner.credentials.env import job_env
from autop_runner.executor import publication
from autop_runner.executor.settings import RuntimeSettings
from autop_runner.worker import LeaseSession, Outcome

log = logging.getLogger("autop.runner.prepare")

GITHUB = "https://github.com/"
CLONE_TIMEOUT = 15 * 60
_TRANSIENT = ("could not resolve", "connection", "timed out", "unavailable", "503", "502")


def _sh(args: list[str], *, cwd: str | None, env: dict, timeout: float):
    return subprocess.run(
        args, cwd=cwd, env=env, capture_output=True, text=True, timeout=timeout
    )


def _origin_of(path: pathlib.Path, env: dict, run: Callable) -> str | None:
    r = run(["git", "-C", str(path), "remote", "get-url", "origin"], cwd=None, env=env, timeout=30)
    return r.stdout.strip() if r.returncode == 0 else None


def _reason(text: str) -> str:
    return publication.redact_diagnostic(text).strip()[:400]


def _retryable(text: str) -> bool:
    lowered = text.lower()
    return any(marker in lowered for marker in _TRANSIENT)


def make_prepare_repo_executor(
    config: RunnerConfig,
    settings: RuntimeSettings,
    base_env: Mapping[str, str] | None = None,
    *,
    remote_base: str = GITHUB,
    run: Callable = _sh,
):
    def execute(session: LeaseSession) -> Outcome:
        repo = (session.job.get("repo") or {}).get("full_name") or ""
        branch = (session.job.get("repo") or {}).get("default_branch") or "main"
        target = config.workspace_for(repo) if repo else None
        if not repo or target is None:
            return Outcome(
                "failed",
                {"error": f"no repos_dir configured on this runner; cannot clone {repo}"},
                effect_free=True,
            )
        url = f"{remote_base}{repo}.git"
        sink = session.sink()
        with TokenBroker(session.client, session.job) as broker:
            env = job_env(broker, base_env)
            if (target / ".git").exists():
                origin = _origin_of(target, env, run) or ""
                if origin.rstrip("/").removesuffix(".git") != url.removesuffix(".git"):
                    return Outcome(
                        "failed",
                        {"error": f"{target} is not a clone of {repo} (origin {origin or 'unset'})"},
                        effect_free=True,
                    )
                sink.activity(f"fetching {repo} at {target}")
                r = run(["git", "fetch", "-q", "origin"], cwd=str(target), env=env, timeout=CLONE_TIMEOUT)
                if r.returncode:
                    reason = _reason(r.stderr)
                    return Outcome("failed", {"error": f"fetch failed: {reason}"}, retryable=_retryable(reason), effect_free=True)
            elif target.exists():
                return Outcome(
                    "failed",
                    {"error": f"{target} exists and is not a clone of {repo}"},
                    effect_free=True,
                )
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                tmp = pathlib.Path(tempfile.mkdtemp(prefix=".prepare-", dir=target.parent))
                try:
                    sink.activity(f"cloning {repo}")
                    r = run(["git", "clone", "-q", url, str(tmp / "clone")], cwd=None, env=env, timeout=CLONE_TIMEOUT)
                    if r.returncode:
                        reason = _reason(r.stderr)
                        return Outcome("failed", {"error": f"clone failed: {reason}"}, retryable=_retryable(reason), effect_free=True)
                    v = run(["git", "rev-parse", "--verify", f"origin/{branch}"], cwd=str(tmp / "clone"), env=env, timeout=60)
                    if v.returncode:
                        return Outcome("failed", {"error": f"{repo} has no branch {branch} on origin"}, effect_free=True)
                    (tmp / "clone").rename(target)
                finally:
                    shutil.rmtree(tmp, ignore_errors=True)
            head = run(["git", "rev-parse", f"origin/{branch}"], cwd=str(target), env=env, timeout=60)
            sha = head.stdout.strip() if head.returncode == 0 else ""
        sink.activity(f"cloned {repo} at {target} ({sha[:12]})")
        return Outcome("succeeded", {"repo": repo, "path": str(target), "head": sha})

    return execute
```

Check `publication.redact_diagnostic` exists (it is used by `implement_reuse._decline`); `sink.activity` is `SessionSink.activity`. Wrap the `subprocess.TimeoutExpired` from `run` in a retryable failure (`except subprocess.TimeoutExpired: return Outcome("failed", {"error": "git timed out"}, retryable=True, effect_free=True)`) around the clone and fetch calls. Format with ruff afterwards; the long `Outcome(...)` lines will be wrapped.

Register it: in `registry.py` add `from autop_runner.executor.prepare import make_prepare_repo_executor` inside `build_executors` and `"prepare_repo": make_prepare_repo_executor,` to `makers`.

- [ ] **Step 4: Run `tests/test_prepare.py`, expect pass; then the whole suite.**

- [ ] **Step 5: Commit** `feat: prepare_repo executor clones under the job's token`.

### Task B5: Installer writes `repos_dir` and stops cloning

**Files:**
- Modify: `runner/autop_runner/setup/layout.py:51-77`
- Modify: `runner/autop_runner/setup/wizard.py:328-357` (`_clones`), `:425-434` (`_write`)
- Modify: `runner/deploy/INSTALL.md:52-56`
- Test: `runner/tests/test_setup_layout.py`, `runner/tests/test_setup_wizard.py`

- [ ] **Step 1: Write the failing tests**

`tests/test_setup_layout.py`, extend the round-trip test:

```python
    text = L.runner_json(
        name="macmini-1",
        max_concurrent_jobs=2,
        repos={"autop-dev/atc-alpha": workspace},
        runtimes=["claude"],
        repos_dir=tmp_path / "repos",
    )
    ...
    assert cfg.repos_dir == tmp_path / "repos"
```

`tests/test_setup_wizard.py::test_setup_writes_config_and_compose_then_enrolls_and_starts`, add after the `config["repos"]` assertion:

```python
    assert config["repos_dir"] == str(machine["clones"])
```

and a new test:

```python
def test_setup_never_runs_git_clone(machine):
    wizard.run_setup(answers(machine), run=machine["run"], sleep=lambda _s: None)
    assert not any(c["argv"][:2] == ["git", "clone"] for c in machine["calls"])
```

Also grep `tests/test_setup_wizard.py` for tests that expect the "is not cloned yet" prompt or a `git clone` call (`grep -n "clone" tests/test_setup_wizard.py`) and rewrite them to expect the new message from Step 3.

- [ ] **Step 2: Run, expect failure** (`runner_json() got an unexpected keyword argument 'repos_dir'`).

- [ ] **Step 3: Implement**

`layout.runner_json`: add parameter `repos_dir: pathlib.Path | None = None` and, in the dict, `"repos_dir": str(repos_dir)` when it is not None (place it after `"repos"`).

`wizard._clones` becomes:

```python
def _clones(
    plan: Plan,
    repos_dir: pathlib.Path,
    ask: Prompter,
    *,
    run: Callable[..., subprocess.CompletedProcess],
) -> dict[str, pathlib.Path]:
    """Map each repository to its workspace. Cloning is the plane's job now
    (prepare_repo, D74): once the runner registers, every policy repository
    without a clone is cloned under a per-job token, so the operator's git
    credentials are never needed here."""
    del run  # kept for the call site's signature; nothing runs
    workspaces = {name: repos_dir / name.split("/")[-1] for name in plan.repos}
    missing = [name for name, path in workspaces.items() if not path.is_dir()]
    if missing:
        ask.say(
            f"{len(missing)} repositor{'y' if len(missing) == 1 else 'ies'} not "
            f"cloned yet ({', '.join(missing)}); Autop clones them into {repos_dir} "
            "after the runner registers."
        )
    return workspaces
```

`wizard._write`: pass `repos_dir=repos_dir` to `runner_json(...)` (the `_write` signature already receives `repos_dir`).

`INSTALL.md` step 4 becomes:

```
4. **Clones directory** (default `~/autop/repos`), written to `runner.json` as
   `repos_dir`. Nothing is cloned here: once the runner registers, the plane
   queues a `prepare_repo` job for every policy repository it lacks and the
   runner clones it into that directory under the job's own token. Watch
   *Jobs* in the console; a failed clone shows its reason there.
```

- [ ] **Step 4: Run the setup tests, then the full suite, expect pass.**

- [ ] **Step 5: Commit** `feat: the wizard records repos_dir and leaves cloning to the plane`.

### Task B6: Gates, push, decision record

- [ ] **Step 1: Full gates in both repos** (commands at the top of this plan), plus `bash -n` / `shellcheck` are unaffected (no shell changed).

- [ ] **Step 2: Self-review the complete diff** in both repos for: a token or URL with credentials in any log/outcome string (none is built from secrets; `redact_diagnostic` covers git stderr); the claim query's parameter order; the settler running inside the lease transaction (`settle_hook` passes `conn`).

- [ ] **Step 3: Push both repos** (`git push` on `main`).

- [ ] **Step 4: DECISIONS.md** in `specs/001-atc-platform/` (local repo): add

```
### D74 — Cloning is a job: `prepare_repo` (2026-09-28)

A runner advertised only the repos it had clones of, so a repo added to a
project never reached an installed runner. Now the plane queues one
`prepare_repo` job per (runner, repo) the policy permits and the inventory
lacks — after registration and after a project's repos change — addressed
to that runner in the claim query, run under the job's Coder token through
the existing credential helper, and settled by adding the repo to the
runner's inventory. `runner.json` gains `repos_dir`; the runner discovers
clones there by origin URL and resolves the clone per job. Protocol 2 → 3.
Amends D-A (a per-job token now also covers a clone of the job's repo) and
D67 (the wizard no longer offers to clone with the operator's credentials).

**Rejected**: cloning at registration with a plane-minted token (a token
outside a lease, against D-A); cloning lazily on the first work job (no
visibility until work stalls, and a clone inside an implement lease eats
its budget); the operator cloning by hand (the failure mode this fixes).
```

Commit the specs repo: `docs: D74, prepare_repo implemented`.

- [ ] **Step 5: Rollout on the Mac mini** (operator hands, from the spec's Rollout section): pull, `autop runner setup --build --upgrade` (it now writes `repos_dir`), then watch the console's Jobs for four `prepare_repo` jobs and the runner card listing `atc`, `runner`, `web`, `landing`.

---

## Self-review against the spec

- Job shape, key, priority, `mutating=false`, project choice: A2, A4.
- Planning triggers (register, create, patch), skips (draining, unregistered, protocol 2, policy): A4, A6.
- Claim predicates: A3.
- Settler updates inventory; failure keeps it and notes the reason: A5.
- Packet unchanged; `runner_id` inside `packet`: A2 (build), A3 (asserted).
- Runner `repos_dir`, discovery by origin, explicit mapping precedence: B2.
- Per-job clone lookup: B3.
- Executor: clone via temp-then-rename, fetch on re-run, refusal of foreign dirs, retryable transient failures, no `repos_dir` refusal, sink lines: B4.
- Registry entry: B4.
- Wizard/INSTALL.md: B5.
- Protocol 3 both sides: A1, B1.
- Console: no change needed (spec §Console); the runner card reads the inventory the settler updates.
- Decision record and rollout: B6.
