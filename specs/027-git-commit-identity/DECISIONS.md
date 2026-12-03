# Decisions — 027 git commit identity

Dated, with the rejected alternative. Operator decisions are quoted; inferred
details are marked so the operator can veto them.

## F027-1 — The commit identity is a project setting, resolved by the plane

2026-10-09, operator decision ("add optional git identity on the project
(plane)"). The author line is how a team wants autopilot work attributed in
its repositories; that is a property of the project, set in the console and
applied by every runner serving it. The plane resolves it and hands it to the
runner with the claimed job.

Rejected: a per-repository identity in the runner's configuration (a machine
property; invisible in the console; a second runner on the same project would
leak its operator's identity again); both with the runner as fallback (the
fallback is exactly the leak).

## F027-2 — Unset means the Autop Coder bot; the machine identity is never used

2026-10-09, operator decision ("If it is not set, use Coder App identity,
never machine (runner) identity"). The default author is
`autop-coder[bot] <334160847+autop-coder[bot]@users.noreply.github.com>`, the
form GitHub links to the App's bot account (avatar in history and blame,
pusher and author agree). A runner that is handed no identity refuses the job
rather than falling back to the machine.

Rejected: defaulting to the machine identity with a per-project opt-out
(every new runner stamps its operator's personal email into customer history
until someone notices; the operator's report was exactly this).

## F027-3 — The bot user id is a plane setting, not a run-time lookup

2026-10-09, operator confirmation ("Good" to the setting after the id was
shown). `ATC_CODER_BOT_USER_ID` is required at startup like the App id; the
App setup script prints it (`GET /users/<slug>[bot]` is public). The number is
GitHub's user id of the bot account, not the App id — the App id does not
link the commit.

Rejected: a lookup on the job path with an in-process cache (a GitHub call
and a failure branch for two constant strings); the id-less
`<slug>[bot]@users.noreply.github.com` form (not reliably linked).

## F027-4 — The identity rides the claim reply, resolved at claim time

2026-10-09, inferred. The claim reply builder already shapes the packet per
negotiated protocol and reads claim-time facts; adding `git_identity` there
means one place on the plane, no change to the dozen job builders, and a
changed setting applies to the next claimed job. Name and email are sent
once and used for both author and committer.

Rejected: storing the identity in each job packet at creation (a dozen
builders; a stale identity for queued jobs); separate author and committer
pairs (no use case; the core has one identity).

## F027-5 — Both minimum protocols rise to 16

2026-10-09, operator confirmation for the plane; the runner side inferred. A
runner below 16 would ignore the field and commit as the machine — the very
leak being closed — so the plane must tell it (HTTP 426, drain) rather than
offer it work. A protocol-16 runner against a protocol-15 plane would claim
every job and abandon it for want of an identity, burning attempts, so the
runner's minimum rises too and it drains with the documented message. The
rollout is plane first, then runners; the runner's refusal of an identity-less
claim (FR-011) stays as defence in depth.

Rejected: per-job `min_protocol` gating (touches every mutating job builder;
an old runner sits idle with no message — the "stuck queue" failure already
seen once); keeping the runner's minimum at 1 (an abandon loop against an
older plane).

## F027-6 — The container wizard stops handling a git identity

2026-10-09, inferred. With the plane's identity set in the job environment
nothing reads the rendered `<state>/gitconfig` (spec 022 F022-7), so the
wizard no longer reads, asks for or renders one, the compose file no longer
binds it, and a leftover file is removed on the next setup run with one
printed line. A fresh machine without a gitconfig installs cleanly.

Rejected: keeping the rendered file as a harmless artefact (misleading: it
suggests the identity matters); requiring the wizard to still ask (an install
step with no consumer).
