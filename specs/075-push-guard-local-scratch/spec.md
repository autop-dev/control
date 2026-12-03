# Feature: An authoring job can push to its own scratch repositories

**Feature branch:** `075-push-guard-local-scratch` · **Created:** 2026-11-13 · **Status:** ready to file
**Repositories:** `autop-dev/runner`

## Problem

The authoring chat's `git` shim (spec 042 FR-038) refuses every `git push`
except `HEAD:refs/heads/authoring/<session>` to the control repository on
GitHub. It applies to every push the agent's commands make, including pushes
by tests into throwaway local bare repositories.

Control's own suite does exactly that: `tests/test_helpers.py`
`test_epic_worktree_uses_epic_tip` and
`test_sync_fast_forwards_clean_main_and_refuses_wrong_org` create a bare
repository in a `tempfile` directory, point `origin` at it through
`url.<path>.insteadOf`, and push. Under the shim both fail. On authoring
session `a0717fae` (2026-11-13, runner 0.2.32) the agent ran the suite
before publishing, saw 48/50, treated the two failures as a failed gate and
stopped before pushing spec 074's draft; the session could not propose.

Allowing every local push is not acceptable: the runner's own clones and
worktrees are local paths on the same machine, and FR-038 exists so an
authoring agent cannot write refs anywhere but its session branch.

<a id="user-story-1"></a>
## User Story 1 — Pushes into the job's scratch directory pass the guard (P1)

As an operator, when an authoring session runs the control repository's
tests, pushes the tests make into repositories under the job's own
temporary directory succeed, while every other push stays refused.

**Acceptance scenarios**

1. **S1.1** Given an authoring job, When the agent runs, Then its
   environment's `TMPDIR` (and `TMP`, `TEMP`) is a per-job scratch
   directory that the job's token broker created, and the broker's `push`
   answer names that directory as `push_scratch`. The directory is removed
   with the broker. [FR-001, FR-002]
2. **S1.2** Given a bare repository under the scratch directory, configured
   as remote `origin` directly or through `url.<path>.insteadOf` (the
   control fixture's shape), When the agent runs `git push origin main` or
   `git push origin epic/feature`, Then the push succeeds. [FR-003]
3. **S1.3** Given a literal absolute path or `file://` URL under the scratch
   directory as the push's repository argument, When the agent pushes, Then
   the push succeeds. [FR-003]
4. **S1.4** Given a remote whose resolved push URL is a local path outside
   the scratch directory (a runner clone, a worktree, `/tmp/x.git` when
   scratch is elsewhere), or a path under scratch that is a symlink
   resolving outside it, or any remote with at least one push URL that is
   not a local path under scratch (`https://`, `ssh`, scp-style
   `host:path`, `ext::`), When the agent pushes, Then the existing FR-038
   refusals apply unchanged. [FR-003, FR-004]
5. **S1.5** Given the agent unsets or replaces `AUTOP_TOKEN_SOCKET` or sets
   `TMPDIR` to another directory, When it pushes to a local repository
   outside the broker's scratch directory, Then the push is refused: the
   scratch root comes only from the broker's answer. [FR-004]
6. **S1.6** Given the existing authoring push tests (allowed session ref,
   refused refs, refused repository, `env -u` attempts), When the suite
   runs, Then they pass unchanged. [FR-005]

## Requirements

- **FR-001** The authoring executor MUST give the agent a per-job scratch
  directory as `TMPDIR`, `TMP` and `TEMP`, created inside the token broker's
  private job directory and removed with it.
- **FR-002** The broker's `push` answer MUST carry `push_scratch`, the
  scratch directory's resolved absolute path ("" when the job has none);
  only an authoring broker sets it.
- **FR-003** The `git` shim MUST let a push skip the ref and repository
  allowances (FR-038) only when the broker names a scratch directory and
  every URL the push would write to, as git resolves it (configured remote:
  `remote get-url --push --all` with `insteadOf`/`pushInsteadOf` under the
  caller's `-c`s; otherwise the literal argument), is an absolute path or a
  `file://` URL whose `realpath` lies inside the scratch directory's
  `realpath`.
- **FR-004** Any other push, or a push when the broker gives no answer or
  no scratch directory, MUST keep today's refusals; the exemption never
  reads `TMPDIR` or any variable the agent can set.
- **FR-005** The exemption MUST NOT change the identity, paused-operation,
  superseded-commit or option pins the shim applies to every push.

## Success criteria

- **SC-001** Control's `python3 -m unittest discover -s tests -v` passes in
  an authoring job on a runner with this change (50/50 at control
  `origin/main` 2026-11-13).
- **SC-002** No push to GitHub or to a path outside the scratch directory
  becomes possible that is refused today (S1.4, S1.5 tests).

## Out of scope

- Implement, review and other jobs: only the authoring executor sets a push
  allowance today, so only it gets the scratch exemption.
- The authoring prompt's guidance on which control tests to run.
- Spec 074 numbering collision of session `a0717fae`'s local draft
  (`074-unified-autop-comments` vs `074-direct-single-story-repos` on main):
  the agent renumbers on its next turn.

## Visual verification

None; headless.
