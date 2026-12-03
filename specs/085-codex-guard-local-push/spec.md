# Feature: Codex and Gemini jobs can push to their own scratch repositories

**Feature branch:** `085-codex-guard-local-push` · **Created:** 2026-11-25 · **Status:** ready to file
**Repositories:** `autop-dev/runner`

## Problem

Non-Claude runtimes (Codex, Gemini) run behind PATH guard wrappers
(`autop_runner/executor/external.py` `guard_script`, ported from the core's
`_guard_script`). The `git` wrapper refuses any push whose argv contains
` origin main ` or ` origin main:` with `autop: push to main denied`, exit
126, without looking at where the push goes. Because the wrapper is first on
`PATH`, it also catches `git` run by the agent's subprocesses, such as a test
suite.

The runner's own suite creates bare repositories under pytest's temporary
directory, names them `origin`, and runs `git push -q origin main`
(`tests/test_authoring_executor.py`, `tests/test_audit.py` and others). Under
the wrapper those fixtures fail. Epic 079's finalize (`autop-dev/atc#392`,
route `codex` / `gpt-6-astra`) ran the suite twice on 2026-11-24 (jobs
`95a1c1c5`, `3542e8db`): 2,878 passed, 25 failed, 366 setup errors, every
failure a fixture push exiting 126. The agent correctly refused to publish;
the third attempt (`b1489b08`) stopped at the epic-finalize retry cap. The
same denial ended runner#186's conflict fixes. Claude jobs are unaffected:
`--disallowedTools` matches only the agent's own commands.

Spec 075 fixed the authoring credential wrapper the same way for authoring
jobs only; this wrapper is separate and still unconditional.

<a id="user-story-1"></a>
## User Story 1 — Pushes into the run's scratch directory pass the guard (P1)

As an operator, when a Codex or Gemini job runs a repository's tests, pushes
those tests make into repositories under the run's own scratch directory
succeed, while pushes to `main` and force pushes anywhere else stay refused.

**Acceptance scenarios**

1. **S1.1** Given a Codex or Gemini run, When the agent starts, Then
   `TMPDIR`, `TMP` and `TEMP` name a per-run scratch directory (mode 0700)
   inside the run's private temporary directory, and the directory is
   removed when the run ends. [FR-001]
2. **S1.2** Given an authoring job whose executor already supplies the token
   broker's scratch directory (spec 075), When it runs on Codex, Then that
   directory is the run's scratch directory and no second one is created.
   [FR-001]
3. **S1.3** Given a bare repository under the scratch directory, configured
   as remote `origin` directly or through `url.<path>.insteadOf`, or named
   by a literal absolute path or `file://` URL, When a process under the
   agent runs `git push origin main` or `git push --force origin main`, Then
   the push succeeds. [FR-002, FR-003]
4. **S1.4** Given a push whose resolved URLs include any URL that is not a
   local path inside the scratch directory by real path (a GitHub `https://`
   or `ssh` remote, a scp-style `host:path`, a local path outside scratch, a
   symlink under scratch resolving outside it), When it names `origin main`
   or a force option, Then it is refused with today's message and exit 126.
   [FR-003, FR-004]
5. **S1.5** Given the agent sets `TMPDIR` to another directory before
   pushing to a local repository outside the run's scratch directory, When
   it pushes `origin main`, Then the push is refused: the wrapper's root is
   fixed when the run starts. [FR-002]
6. **S1.6** Given the existing guard tests (force-push and push-to-main
   denial, `gh` restrictions, wrappers first on `PATH`), When the suite
   runs, Then they pass unchanged. [FR-005]

## Requirements

- **FR-001** Every external (Codex, Gemini) run MUST give the agent a scratch
  directory as `TMPDIR`, `TMP` and `TEMP`: the caller's explicit scratch
  directory when it passes one (authoring), otherwise a new 0700 directory
  inside the run's private temporary directory, removed with it.
- **FR-002** The `git` guard MUST embed the scratch directory's real path,
  captured when the run starts; it never reads `TMPDIR` or any variable the
  agent can set.
- **FR-003** The guard MUST let a push skip its push-to-main and force-push
  denials only when every URL the push would write to, as git resolves it
  (a configured remote's `remote get-url --push --all`, with `insteadOf` and
  `pushInsteadOf` applied; otherwise the literal repository argument), is an
  absolute path or `file://` URL whose real path lies inside the scratch
  directory.
- **FR-004** Any other push MUST keep today's denials and message; a URL the
  guard cannot resolve counts as outside scratch.
- **FR-005** The `gh` guard, the Claude runtime's `--disallowedTools`, and
  the authoring credential wrapper (spec 075) MUST NOT change.

## Success criteria

- **SC-001** The runner's `.venv/bin/pytest -v` reports no `autop: push to
  main denied` failures when run by a Codex job (25 failures and 366 errors
  on 2026-11-24).
- **SC-002** No push to GitHub, or to a local path outside the run's scratch
  directory, becomes possible that is refused today (S1.4, S1.5 tests).

## Out of scope

- Pushes made through `git -C <dir> push` or other global options before
  `push`: the guard checks only `$1 = push` today, and this change keeps
  that.
- Parking jobs that fail because of an Autop blocker instead of retrying:
  spec 086.
- Re-running epic 079's finalize: an operator step after release.

## Visual verification

None; headless.
