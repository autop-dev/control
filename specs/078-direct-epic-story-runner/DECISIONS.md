# Decisions: 078 direct epic story runner

## D1 — An explicit `epic_direct` flag, claim-gated at protocol 31 (2026-11-18)

**Decision:** the plane marks a direct story's implement packet with
`epic_direct: true` and `min_protocol` 31; the runner accepts an epic packet
without a base only with that flag.

**Why:** the runner's guard (754a004) exists so an epic story that lost its
base never becomes a PR against the default branch. Without a flag the runner
cannot tell that case from a direct story. The claim gate turns today's
failure on older runners (`needs-human` on the first attempt) into a wait for
an upgraded runner; unlike spec 077's optional fields, an older runner here
cannot do the work at all.

**Rejected:** dropping the guard for `base=None` (loses the protection for
damaged epic packets); sending the default branch name as `base` (the runner
would need a second way to recognise it, and the plane's merge guard already
keys direct stories on the absent base); no claim gate (older runners keep
escalating direct stories to a human).

## D2 — Both repositories filed as integration repositories (2026-11-18)

**Decision:** this epic files its two single-story repositories as
integration repositories with `epic/078-direct-epic-story-runner`, not as
direct repositories.

**Why:** the direct route is the defect itself: a direct story is refused by
every runner until US2 ships, so filing either story direct would hold it
`needs-human` like `stargaze-org/stargaze-serverless#777`.

**Rejected:** direct routing for one or both stories (refused today).
