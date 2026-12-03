# Plan: An authoring job can push to its own scratch repositories

Runner `ae04c13`. One story, one PR in `autop-dev/runner`. No wire change
with the plane (the broker socket is runner-local), so no protocol bump.

## Design

1. **Broker** (`autop_runner/credentials/broker.py`): `TokenBroker` takes
   `push_scratch: bool = False`. When true it creates `self.dir / "tmp"`
   (mode 0700) after `self.dir` and stores its `os.path.realpath` as
   `self.scratch`; otherwise `self.scratch = ""`. The `push` answer adds
   `"push_scratch": self.scratch`. `request_push_refs` returns
   `(refs, repo, scratch)`, treating a missing `push_scratch` as "" (an
   older broker in the same process tree cannot exist, but the default keeps
   the reader total). The existing `shutil.rmtree(self.dir)` removes it.
2. **Executor** (`autop_runner/executor/authoring.py`): pass
   `push_scratch=True` to `TokenBroker`; add `TMPDIR`, `TMP`, `TEMP` =
   `broker.scratch` to `aenv`.
3. **Shim** (`autop_runner/credentials/git_wrapper.py`): `_allowances()`
   returns the scratch root too. In `main()`'s push branch, before the ref
   checks: when scratch is non-empty, resolve the push's URLs (configured
   remote → `_push_urls`; else the literal positional) and call
   `push_refs.inside_scratch(urls, scratch)`. When true, set `allowed = []`
   and `repo = ""` so the ref, repository and dry-run resolution checks are
   skipped; everything after them (pins, paused, guarded, published) runs
   as today.
4. **Matcher** (`autop_runner/credentials/push_refs.py`):
   `inside_scratch(urls, scratch) -> bool` — false for an empty list; each URL
   must be an absolute path or `file://` + absolute path (no host); the
   `realpath` must equal or lie under `realpath(scratch)` by path
   components (`os.path.commonpath`). Anything else (scp-style `host:path`,
   `ssh://`, `https://`, `ext::`, relative) is false.

## Constitution check

- Credential boundaries: no token or secret moves; the scratch path is not a
  secret. The allowance's root stays runner-owned (FR-004).
- Fail closed: no broker answer → today's `_NO_ALLOWANCE` refusal; no
  scratch → no exemption.
- Protocol: unchanged (runner-local socket only).

## Gates and runtime

`ruff format --check .`, `ruff check .` (seconds); `bash -n` + `shellcheck
-S warning` (no shell change); `.venv/bin/pytest -v` (≈8 min Linux CI, 26–30
min on a Mac). Run the focused files first, then the full suite once.
