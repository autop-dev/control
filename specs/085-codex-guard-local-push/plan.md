# Plan: Codex and Gemini jobs can push to their own scratch repositories

Runner `12986ca`. One story, one PR in `autop-dev/runner`. No wire change
with the plane, so no protocol bump.

## Design

1. **Scratch directory** (`autop_runner/executor/external.py`, `run_external_agent`
   :229-280): new keyword `scratch: str = ""`. Inside the existing
   `TemporaryDirectory`, when `scratch` is empty create `temp_path / "tmp"`
   (mode 0700) and use its `os.path.realpath`; otherwise use the caller's
   value as given. Set `TMPDIR`, `TMP`, `TEMP` in `run_env`. `runtime.run_agent`
   (:153) gains the same keyword and forwards it to the external runtime;
   the authoring executor passes `scratch=broker.scratch` (it already
   exports it as `TMPDIR`, `authoring.py:130`), so S1.2 needs no second
   directory.
2. **Guard** (`guard_script`, :54-118): new keyword `scratch: str`. Before
   each git denial (force push, `origin main`), when `scratch` is non-empty
   the script runs
   `<sys.executable> -P -m autop_runner.executor.push_scope <scratch> <real git> "$@"`
   and skips the denial when it exits 0. `scratch`, the interpreter and the
   real git are embedded with `shlex.quote` at generation time (FR-002).
3. **Matcher** (new `autop_runner/executor/push_scope.py`, ≈30 lines):
   reads the push's repository with `push_refs.repository(args)` (spec 075),
   resolves a configured remote's URLs with the real git
   (`remote get-url --push --all <name>`, honouring the caller's
   `-c`-free environment) or uses the literal argument, then returns
   `push_refs.inside_scratch(urls, scratch)`. Any parse failure, unknown
   option, or git error exits 1 (FR-004).

## Constitution check

- Credential boundaries: no token or secret moves; the scratch path is not a
  secret.
- Fail closed: no scratch, no resolvable repository, or any URL outside →
  today's denial.
- Core semantics: narrowed with DECISIONS.md D1.
- Protocol: unchanged.

## Gates and runtime

`ruff format --check .`, `ruff check .` (seconds); `bash -n` + `shellcheck
-S warning` (the guard is generated sh, tested by running it);
`.venv/bin/pytest -v` (≈8 min Linux CI, 19–30 min on a Mac).
