# Feature: Runners implement direct epic stories instead of refusing them

**Feature branch:** `078-direct-epic-story-runner` · **Created:** 2026-11-18 · **Status:** ready to file
**Repositories:** `autop-dev/atc`, `autop-dev/runner`

## Problem

Spec 074 US1 (atc #342, #346/#366, 2026-11-13) routes a story whose epic
names its repository on `Direct repositories:` to the default branch: the
plane's `epic_routing.resolve` returns no base and the epic ref, so the
implement packet has `epic` set and `base` absent ("A direct story's
implement packet has no base and names its epic").

The runner never learned that shape. Since `754a004` (2026-10-03) its
implement executor refuses every packet that has `epic` without a base
starting `epic/`, before any worktree or agent, with "epic integration base
is missing or invalid" (`spec_unresolvable`); the plane then labels the issue
`needs-human`. `runner/tests/test_epic_base.py`
`test_old_epic_packet_without_integration_base_starts_no_agent` pins that
refusal for `base=None`.

So every direct story fails on its first implement attempt. Observed on
`stargaze-org/stargaze-serverless#777` (epic `#776`, spec 826): refused on
2026-11-15 and held `needs-human` since; the epic's app release waits on it.

The guard itself stays useful: an epic story whose base was lost must never
become a PR against the default branch. The runner cannot tell that case from
a direct story, because the packet carries nothing that says which one it is.

<a id="user-story-1"></a>
## User Story 1 — The plane marks direct epic stories and offers them only to runners that accept them (P1)

As an operator, a direct story's implement job says it is direct and is
claimed only by a runner that implements it, so it never ends `needs-human`
on a runner that would refuse it.

**Acceptance scenarios**

1. **S1.1** Given a story in a repository its root epic names on
   `Direct repositories:`, When the plane builds its implement job, Then the
   packet has no `base`, names the epic, carries `epic_direct: true` and has
   `min_protocol` of at least 31. [FR-001, FR-002]
2. **S1.2** Given a story in an integration repository of the same epic, When
   the plane builds its job, Then `base` is the epic branch and the packet has
   no `epic_direct` key; its `min_protocol` is as today. [FR-001]
3. **S1.3** Given an issue with no epic, When the plane builds its job, Then
   the packet has no `epic_direct` key and its `min_protocol` is as today.
   [FR-001]
4. **S1.4** Given a direct story job and a runner that negotiated 30, When the
   runner claims, Then it is not offered that job; a runner that negotiated 31
   is. [FR-002, FR-003]
5. **S1.5** Given the plane after this change, Then `PROTOCOL_MAX` is 31 and
   the documented constant `EPIC_DIRECT = 31` exists. [FR-003]

<a id="user-story-2"></a>
## User Story 2 — The runner implements a direct epic story against the default branch (P1)

As an operator, a runner given a direct story starts the agent on a worktree
from the repository's default branch and publishes a PR to it, while every
other epic packet without a valid integration base is still refused.

**Acceptance scenarios**

1. **S2.1** Given a packet with `epic`, `epic_direct: true` and no `base`,
   When the implement executor runs, Then it does not refuse with "epic
   integration base is missing or invalid" and prepares the worktree from the
   default branch as for an issue without an epic. [FR-004]
2. **S2.2** Given a packet with `epic`, `epic_direct: true` and any `base`
   (the default branch name or an `epic/` branch), When the executor runs,
   Then it refuses with "epic integration base is missing or invalid" and
   touches no worktree. [FR-004]
3. **S2.3** Given a packet with `epic`, no `epic_direct` (or a value other
   than `true`) and a `base` that is absent, empty or not an `epic/` branch,
   When the executor runs, Then it refuses exactly as today. [FR-005]
4. **S2.4** Given a packet with `epic` and a valid `epic/` base and no
   `epic_direct`, When the executor runs, Then it behaves exactly as today.
   [FR-005]
5. **S2.5** Given the runner after this change, Then `PROTOCOL_MAX` is 31.
   [FR-006]

## Requirements

- **FR-001** The plane's implement job builder MUST add `epic_direct: true` to
  the packet exactly when the resolved epic is set and the resolved base is
  absent (the direct-story case of spec 074); every other packet MUST NOT
  carry the key.
- **FR-002** Such a packet MUST set `min_protocol` to at least `EPIC_DIRECT`,
  combined with any other gate on the same packet by taking the maximum.
- **FR-003** The plane MUST raise `PROTOCOL_MAX` to 31 with a history line and
  add `EPIC_DIRECT = 31` with a comment.
- **FR-004** The runner's implement executor MUST accept a packet with `epic`
  and `epic_direct` exactly `true` only when `base` is absent, and then use
  the default branch; with `epic_direct: true` and a `base` present it MUST
  refuse with today's reason and subtype.
- **FR-005** For every packet without `epic_direct: true`, the runner's epic
  base guard MUST behave exactly as today.
- **FR-006** The runner MUST raise `PROTOCOL_MAX` to 31 with a history line.

## Success criteria

- **SC-001** After both stories ship and the runner upgrades, a direct story
  shaped like `stargaze-org/stargaze-serverless#777` returned to Todo opens a
  PR against its repository's default branch instead of ending `needs-human`.
- **SC-002** No implement packet without `epic_direct` changes, and the
  runner's refusal of an epic packet without an `epic/` base is unchanged for
  it (S1.2, S1.3, S2.3, S2.4 tests).

## Out of scope

- Plane routing of direct repositories (spec 074): unchanged.
- Recovering issues already held `needs-human` by this defect: an operator
  removes the label and returns the card to Todo after the runner upgrades.
- Raising `PROTOCOL_MIN`.

## Visual verification

None; headless.
