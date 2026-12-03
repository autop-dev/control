# Plan: Runners implement direct epic stories instead of refusing them

ATC `da51d2a`, runner `c73ddda`. Epic in `autop-dev/atc` with two stories, one
per repository, no blockers between them.

Integration branch: `epic/078-direct-epic-story-runner`, created in both
repositories. Both repositories are **integration** on purpose (D2): the
direct route is the defect this epic fixes, and today's runners refuse it.

## Wire

- Packet `implement.epic_direct: true` (plane → runner), only when the
  resolved epic is set and the resolved base is `None`.
- `implement.min_protocol >= 31` on those packets, so a runner below 31 is
  never offered them (`LeaseStore.claim_next`).
- `PROTOCOL_MAX` 30 → 31 in both repositories; plane constant
  `EPIC_DIRECT = 31`. If another spec takes 31 first, the implementer takes
  the next free version in both repositories and records it.

Either side can ship first. A new plane with old runners: direct stories wait
in Todo for an upgraded runner instead of failing. A new runner with an old
plane: negotiates 30 and behaves as today.

## Design — US1 (`autop-dev/atc`)

1. `atc/flows/implement.py` `build_job` (:368), after the `pre_review` and
   `spec_inputs` gates (:494-505), where both `epic` and `base` from
   `epic_routing.resolve` (:433) are in scope: when `epic and base is None`,
   set `packet["epic_direct"] = True` and `packet["min_protocol"] =
   max(int(packet.get("min_protocol") or 0), protocol.EPIC_DIRECT)`. It must
   follow the `pre_review` branch, which assigns `min_protocol` without
   `max`.
2. `atc/protocol.py`: history line "31 — implement packets of direct epic
   stories carry epic_direct and need it (control spec 078)",
   `PROTOCOL_MAX = 31` (:79), and `EPIC_DIRECT = 31` with a comment
   ("A runner below 31 refuses an epic packet without an epic/ base").

## Design — US2 (`autop-dev/runner`)

1. `autop_runner/executor/implement.py` `make_implement_executor` guard
   (:206-220): when `packet.get("epic_direct") is True`, the packet is valid
   only if `packet.get("base") is None`; otherwise keep today's `epic/`
   condition unchanged. Same reason string and `spec_unresolvable` subtype on
   refusal. Downstream code already treats `base=None` as the default branch
   (`gitops.prepare_worktree`, `gitops.base_branch`).
2. `autop_runner/protocol.py`: history line for 31 and `PROTOCOL_MAX = 31`
   (:77).

## Constitution check

- Fencing: the guard still stops any epic packet without a valid base unless
  the plane marked it direct; no new GitHub mutation.
- Protocol: range bumped on both sides; the new field is claim-gated because
  an older runner would refuse it (D1).
- Tenancy and secrets: unchanged; no new data.
- Core semantics: spec 074's routing is unchanged; only the runner's guard
  learns its packet shape.

## Gates and runtime

- atc: `ruff format --check .`, `ruff check .` (seconds); `pytest` full suite
  needs `ATC_TEST_DATABASE_URL` (PostgreSQL 17), about 10 min on a Mac with
  xdist; `tests/test_vm_ssh_script.py` needs GNU `timeout` and fails on macOS
  without it, independent of this change.
- runner: `ruff format --check .`, `ruff check .`; `pytest` about 17 min on a
  Mac, about 8 min in Linux CI.
