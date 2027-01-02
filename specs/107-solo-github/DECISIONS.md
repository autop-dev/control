# Decisions: 107-solo-github

## G1 — The local forge stays the authority; GitHub is a mirror kept by the plane (owner, 2027-01-02)

The plane pushes the approved head, opens the pull request, and polls it.
GitHub facts are copied into the local forge and the existing loop handles
them.
**Rejected**: (a) the runner does it: new job kinds for publish and sync,
network git in the solo runner (ruled out by 106 R5), and a second poller
outside leases; (b) switching a published task to the cloud code path: it
assumes three App identities, webhooks and organisation repositories.

## G2 — The plane runs one fixed-form push (owner, 2027-01-02)

One `git push` of one commit to one branch of the recorded repository,
from the registered directory, with hooks and the directory's
configuration inactive. The plane still clones and checks out nothing.
**Rejected**: pushing through the GitHub API (it cannot transfer commits
practically) and a runner job (G1).

## G3 — The token comes from `gh auth token` at each use (owner, 2027-01-02)

The plane asks `gh` when a sweep or a publish needs GitHub and drops the
value afterwards. It is never stored, logged, or sent to the runner.
**Rejected**: an environment variable (the startup boundary check refuses
it, and it would live in the process for its lifetime); a token stored in
PostgreSQL; handing the token to the runner through `/token`.

## G4 — A command confirms the first push; later pushes are automatic for approved heads (owner, 2027-01-02)

`python -m atc.solo.setup publish` is the confirmation and is refused
unless the approval is on the current head. After it, the loop pushes any
later head the local reviewer approved.
**Rejected**: confirming every push: each review round on GitHub would
wait for the person twice.

## G5 — Never force, never the default branch; a moved branch stops the mirror (2027-01-02)

A non-fast-forward push is not retried. A GitHub head Solo did not push
sets the mirror to `diverged` and ends pushing for that change.
**Rejected**: importing the foreign commits; it needs a fetch into the
directory and a review of code the loop did not write.

## G6 — The approval is a pull request comment (owner, 2027-01-02)

GitHub refuses an approval by the pull request's author, and Solo has one
login. Each pushed head gets one comment naming the reviewer and commit.

## G7 — Solo's own comments are recognised by a marker and by recorded ids (2027-01-02)

The owner agreed to recognition by id. A hidden marker in each posted
comment is added so that a crash between posting and recording cannot
make Solo import, or post again, its own text.
**Rejected**: recognition by login: the person's feedback and Solo's
posts share it.

## G8 — Inline comments are folded; bots and users without write access are ignored (owner, 2027-01-02)

A review becomes one local comment with its body and each inline comment
as `path:line`. The local forge gains no inline-comment table.
**Rejected**: mirroring threads: it needs replies and resolution, which
the local loop does not have.

## G9 — CI evidence is the failing checks with links; the agent reads logs itself (2027-01-02)

The packet carries what the cloud packet carries (`name: STATE link` per
failing check). The agent reads logs with its read-only `gh`. This
refines the chat wording of 2027-01-02 ("log excerpt"): the cloud plane
never put logs in the packet either.

## G10 — The agent's `gh` uses the person's own login, read-only and pinned to one repository (owner, 2027-01-02)

The wrapper runs the real `gh` with no token from the runner; the login
is the one already on the machine. Commands are an allowlist of reads on
the recorded repository. The shims are fences, not a sandbox (accepted on
2026-12-21): an agent can reach the real `gh` by path.
**Rejected**: a token minted or forwarded by the plane (G3).

## G11 — Outgoing text names local numbers as local tasks (2027-01-02)

`#12` and `Closes #12` refer to local records; on GitHub they would link
or close an unrelated issue.

## G12 — The real repository is recorded at `init`, on github.com only (owner, 2027-01-02)

Personal repositories are allowed. The login needs push access. Forks and
GitHub Enterprise hosts are out of scope.

## G13 — Mirror actions are guarded by a lock and the approval, not a lease (2027-01-02)

They belong to no job. One advisory lock per mirror serialises the
command and the loop; each push re-reads the approval of the head it
pushes inside that lock.

## G14 — Eleven stories, atc released first, protocol 40 (2027-01-02)

Both repositories are integration repositories. The wire names in
plan §Wire let them proceed in parallel.
