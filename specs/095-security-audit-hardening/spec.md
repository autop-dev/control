# Feature Specification: Security hardening of the plane's GitHub calls, admin identity, dependencies and runner-side git

**Feature Branch**: `095-security-audit-hardening` (spec identifier; authoring on control main)
**Created**: 2026-12-04
**Status**: Ready for filing. Operator decisions of 2026-12-04 (scope, priority, epic shape, neutral public wording) are recorded under Clarifications; design defaults in `DECISIONS.md`.
**Input**: Operator security review of 2026-12-04 across the public repositories. Survey: fix · P1 · `autop-dev/atc` (source of truth for plane semantics) and `autop-dev/runner` · no wire-protocol change · no human task.

## Context

The repositories are public. This specification states the properties that
must hold after the change and the tests that prove them; it deliberately does
not describe how the current gaps could be used. The operator holds the review
notes.

### What is true today (atc `ccc9185`, runner `00d6d50`)

- The plane posts commit statuses for runner outcomes. The commit identifier
  in an implement or revise outcome (`head_sha`, `sha`, `pushed_sha`) is copied
  into the planned status action and from there into the GitHub request path
  without a format check (`atc/flows/outcomes_implement.py`,
  `atc/flows/outcomes_pr.py`, `atc/actions.py` `_status`,
  `atc/github/issues.py`). A validator for full object ids already exists
  (`atc/flows/review_context.py` `commit_oid`).
- `atc/github/client.py` `GitHubClient.request` joins any relative path onto
  the API base without checking its segments.
- Plane actions run with an Autop ATC installation token for the whole
  installation (`atc/actions.py` `_Context.token`), also when the action is
  bound to one repository.
- The platform administrator is recognised by GitHub login
  (`atc/api/deps.py` `PLATFORM_ADMIN_LOGIN`, `is_platform_admin`). Logins can
  change hands; the GitHub user id cannot.
- Session and OAuth cookies are set with `sessions.cookie_kwargs`
  (`Secure` on HTTPS, `HttpOnly`, `SameSite=Lax`, `__Host-` names), but every
  deletion (`atc/api/v1.py` logout, `atc/auth/oauth.py`) passes only the name
  and path. Browsers ignore a `__Host-` cookie header without `Secure`.
- atc's runtime requirements are lower-bound ranges, the image base is an
  unpinned tag, and the production VM builds the image at each release
  (`requirements.txt`, `Dockerfile`, `deploy/release.sh`).
- In container mode the runner and the agent share clones and a group-writable
  home (spec 094). Runner-side git commands on those checkouts use the
  repository's own configuration and hooks and, in places, the inherited
  process environment, which still holds the runner credential when it was
  supplied through `AUTOP_RUNNER_TOKEN`.
- The checked-in `runner/deploy/compose.yml` starts the container as an
  unprivileged user without `SETUID`/`SETGID`, so agent isolation
  (`autop_runner/isolation.py`) falls back to one shared account and only logs
  it. The setup-rendered compose file (spec 094) starts with separate accounts.

## Clarifications

### Session 2026-12-04 (operator)

- Scope: the four outcomes below; GitHub repository settings, deploy identity
  conditions and publishing-token exposure are out of scope.
- Priority P1; one epic with one story per outcome.
- Public wording: outcomes and tests only, no exploitation detail.

### Authoring defaults (recorded in DECISIONS.md)

- The administrator's GitHub user id is a code constant, not configuration.
- A generated hash lock file is excluded from the story's code-line budget.
- Repository-local git configuration that would run a program is refused,
  except the standard Git LFS filter entries.
- A container that cannot separate accounts refuses to start unless the
  operator sets `AUTOP_ALLOW_SHARED_ACCOUNT=1`.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The plane calls only the GitHub endpoint and repository it intends (Priority: P1)

A project owner attaches runners whose reports the plane turns into GitHub
writes. Whatever a runner reports, the plane's writes stay on the intended
endpoint of the intended repository.

**Why this priority**: the plane holds the organisation-wide App credentials;
runner reports are semi-trusted input (constitution IV).

**Independent test**: `.venv/bin/pytest -v tests/test_github_client.py tests/test_outcomes.py tests/test_plane_action_safety.py` (the last is new).

**Acceptance Scenarios**:

1. **S1** **Given** an implement outcome whose `head_sha` is a 40-hex id,
   **When** it settles, **Then** one status action with that id is planned,
   as today.
2. **S2** **Given** an implement or revise outcome whose commit value is not a
   full 40- or 64-hex object id (e.g. contains `/`, `.`, `%`, whitespace, or is
   abbreviated), **When** it settles, **Then** no status action carries that
   value; the status falls back to the existing "no commit named" path (PR
   head) or is skipped, and the settle note names the rejected field, not its
   value.
3. **S3** **Given** a stored status action whose payload `sha` is not a full
   object id, **When** the action runs, **Then** it is skipped with a fixed
   reason and no GitHub request is made.
4. **S4** **Given** any `GitHubClient.request` path containing a `.` or `..`
   segment, literal or percent-encoded (`%2e`, `%2E`), **When** it is called,
   **Then** it raises a non-retryable GitHub error before any network I/O and
   the log line carries only the `what` label.
5. **S5** **Given** a plane action bound to a repository, **When** its token
   is minted, **Then** the request names exactly that repository's id; an
   action with no repository keeps the installation token.

---

### User Story 2 - Platform administration follows the immutable GitHub identity, and sign-out clears cookies (Priority: P1)

The operator administers the waitlist. Only the operator's GitHub account,
identified by its user id, is the platform administrator, whatever login any
account holds. Signing out clears the browser's cookies in production.

**Why this priority**: the admin routes admit tenants (D99).

**Independent test**: `.venv/bin/pytest -v tests/test_admin_waitlist.py tests/test_auth.py`.

**Acceptance Scenarios**:

1. **S6** **Given** a tenant with `github_user_id` 14872445, **When** it calls
   an admin route, **Then** it is served, whatever its login.
2. **S7** **Given** a tenant whose login equals the operator's current login
   but whose `github_user_id` differs, **When** it calls an admin route or
   `GET /api/v1/me`, **Then** the route answers 404 and `/me` reports
   `platform_admin: false`.
3. **S8** **Given** production settings (HTTPS public URL), **When** logout or
   an OAuth callback deletes a cookie, **Then** the `Set-Cookie` header carries
   `Secure`, `HttpOnly`, `SameSite=lax`, `Path=/` and `Max-Age=0` for the
   `__Host-` name.
4. **S9** **Given** local HTTP settings, **When** a cookie is deleted, **Then**
   the header omits `Secure`, matching how it was set.

---

### User Story 3 - Production runs exactly the dependencies CI tested (Priority: P2)

The operator merges to atc `main` and the VM builds the image. The image
contains exactly the runtime package versions, verified by hash, that CI
installed, on a pinned base image.

**Why this priority**: the plane holds every App key; an unreviewed package
version must not reach it.

**Independent test**: `.venv/bin/pytest -v tests/test_dependency_lock.py` (new).

**Acceptance Scenarios**:

1. **S10** **Given** the repository, **When** the test reads the lock file,
   **Then** every direct requirement of `requirements.txt` (with extras) is
   pinned with `==` and every entry has at least one `--hash=sha256:`.
2. **S11** **Given** the `Dockerfile`, **When** the test reads it, **Then**
   every `FROM` names an image by `@sha256:` digest, and the runtime install
   uses the lock file with `--require-hashes`.
3. **S12** **Given** `.github/workflows/ci.yml`, **When** the test reads it,
   **Then** every job that installs runtime requirements installs the lock
   file with `--require-hashes` (dev tools may follow from
   `requirements-dev.txt`).
4. **S13** **Given** a requirement added to `requirements.txt` without
   regenerating the lock, **When** the test runs, **Then** it fails and names
   the missing package and the regeneration command.

---

### User Story 4 - Runner-side git never executes checkout-controlled programs or exposes the runner credential (Priority: P1)

A customer runs the container runner. Whatever an agent leaves in a clone or
worktree, the runner's own git commands do not run programs configured by the
checkout, and no process the runner starts on an agent-writable checkout
receives the runner credential. The documented compose file isolates the
agent by default.

**Why this priority**: the runner credential claims the workspace's jobs
(constitution II); agent output is untrusted.

**Independent test**: `.venv/bin/pytest -v tests/test_git_hygiene.py tests/test_isolation.py tests/test_credstore.py tests/test_ci_verdict.py tests/test_setup_selfupdate.py` (`test_git_hygiene.py` is new).

**Acceptance Scenarios**:

1. **S14** **Given** a clone whose local config sets `core.fsmonitor` and
   whose `.git/hooks` holds an executable `pre-commit` and `post-checkout`,
   **When** the runner runs any of its own git commands on it (status, add,
   commit, checkout, ls-files, push), **Then** none of those programs run
   (asserted with a marker file the program would create).
2. **S15** **Given** a clone whose local config contains a program-executing
   key from the refused set (FR-012), **When** the runner is about to run its
   own git command on it, **Then** it refuses before running git, the job ends
   with a fixed "unsafe repository configuration" outcome naming the key (not
   its value), and no git process starts.
3. **S16** **Given** the same clone with only the standard Git LFS filter
   entries, **When** the runner works on it, **Then** it proceeds.
4. **S17** **Given** the runner started with `AUTOP_RUNNER_TOKEN` in its
   environment, **When** the credential has loaded, **Then** the variable is
   absent from the runner process environment and from the environment of
   every child process, and a self-update re-exec still authenticates.
5. **S18** **Given** container execution where accounts cannot be separated
   and `AUTOP_ALLOW_SHARED_ACCOUNT` is not `1`, **When** `autop runner run`
   starts, **Then** it exits non-zero before claiming work with a message
   naming the setup command and the opt-in variable; with the variable set it
   starts and logs a warning.
6. **S19** **Given** the checked-in `deploy/compose.yml`, **When** the test
   parses it, **Then** it starts the container as root with only
   `SETUID`/`SETGID` added and `no-new-privileges`, and sets the runner and
   agent uid variables the setup template sets.

### Edge Cases

- A status for a revise outcome with `pushed_sha` invalid but `sha` valid
  posts only for the valid id.
- A 64-hex id (SHA-256 repositories) is accepted everywhere a 40-hex id is.
- Absolute `https://` URLs passed to `GitHubClient.request` (pagination
  `Link` headers) are checked by the same segment rule.
- A tenant with the operator's user id whose login changed keeps admin.
- Direct-host execution is unchanged by S18 (it already warns, INSTALL.md).
- The agent's own git processes keep their current configuration, hooks and
  credential helper; FR-010–FR-013 apply to runner-account git only.
- A clone with no local config file passes the FR-012 check.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: A commit identifier taken from a runner outcome MUST pass
  `commit_oid` before it enters a planned status action; an invalid value MUST
  be dropped with a settle note naming the field.
- **FR-002**: The status action handler MUST skip, without a GitHub request, a
  payload `sha` that is not a full object id.
- **FR-003**: `GitHubClient.request` (and every helper built on it) MUST
  refuse a URL whose path has a `.` or `..` segment, literal or
  percent-encoded, before any I/O, with a non-retryable error.
- **FR-004**: A plane action with a `repo_id` MUST use an Autop ATC token
  narrowed to that repository id; permissions are unchanged.
- **FR-005**: `is_platform_admin` MUST compare `tenant.github_user_id` with the
  constant 14872445 and nothing else; the login constant is removed.
- **FR-006**: Every cookie deletion MUST pass the same `secure`, `httponly`,
  `samesite` and `path` as the corresponding set.
- **FR-007**: atc MUST carry a runtime lock file with exact versions and
  sha256 hashes for every runtime package, including transitive ones, and a
  documented regeneration command.
- **FR-008**: The Docker build and every CI runtime install MUST use the lock
  with `--require-hashes`; every `FROM` MUST pin a digest.
- **FR-009**: A test MUST fail when `requirements.txt` and the lock disagree or
  when FR-008 is violated.
- **FR-010**: Every git process the runner account starts MUST run with
  `core.fsmonitor=false`, `core.hooksPath=/dev/null`, no system configuration
  and a global configuration file owned by the runner outside agent-writable
  paths, set with command-scope precedence over repository configuration.
- **FR-011**: Every git process the runner account starts MUST receive an
  environment without the runner or enrollment credential.
- **FR-012**: Before running its own git command on a checkout an agent could
  write, the runner MUST refuse when the repository-local or worktree config
  sets any of: `core.fsmonitor`, `core.hooksPath`, `core.sshCommand`,
  `core.gitProxy`, `core.askPass`, `core.editor`, `core.pager`,
  `sequence.editor`, `diff.external`, `diff.*.textconv`, `diff.*.command`,
  `merge.*.driver`, `filter.*` (except the standard `filter.lfs.*` values),
  `credential.*`, `include.*`, `includeIf.*`, `gpg.program`, `gpg.*.program`,
  `uploadpack.packObjectsHook`, `alias.*` with a `!` value.
- **FR-013**: The runner MUST remove `AUTOP_RUNNER_TOKEN` and the enrollment
  token from its own process environment once the credential is loaded, and
  pass the credential explicitly to a self-update re-exec.
- **FR-014**: Container execution that cannot separate the runner and agent
  accounts MUST refuse to start unless `AUTOP_ALLOW_SHARED_ACCOUNT=1`.
- **FR-015**: The checked-in `deploy/compose.yml` MUST launch with separate
  accounts as the setup template does; README and compose comments MUST
  describe the isolation accurately.
- **FR-016**: No wire message, migration, packet field, flow name, label or
  automerge rule changes.

## Success Criteria *(mandatory)*

- **SC-001**: No value from a runner report can change the path of a plane
  GitHub request; 100% of status writes name a validated full object id.
- **SC-002**: Exactly one GitHub account, by user id, is platform
  administrator; a login change on any account changes no admin decision.
- **SC-003**: After sign-out in production the browser holds no Autop session
  cookie.
- **SC-004**: Two image builds from the same commit install identical package
  versions; a version not in the lock cannot be installed.
- **SC-005**: Zero checkout-configured programs run as the runner account in
  the S14–S16 fixtures; the runner credential appears in zero child
  environments.
- **SC-006**: A fresh container install from the documented compose file runs
  the agent under a separate account.
- **SC-007**: All existing tests of both repositories pass.

## Assumptions

- The platform administrator has GitHub user id 14872445 (verified through the
  GitHub API on 2026-12-04).
- The production VM is linux/amd64; the lock carries hashes for every
  published wheel of each pinned version, so it installs on CI and the VM.
- Runner-side commits and pushes need no repository hooks; the agent's own
  commits keep theirs.
- Git LFS standard filter values are `git-lfs clean -- %f`,
  `git-lfs smudge -- %f`, `git-lfs filter-process` and `required = true`.
- Spec 094's separate-account mode is implemented in runner `00d6d50`.
