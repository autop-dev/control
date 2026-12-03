# Tasks: An authoring job can push to its own scratch repositories

**Delivery:** one standalone issue in `autop-dev/runner` (US1). No epic.
Tests are written with the change and run once the story and its
self-review are complete.

## Story size budget

Added + deleted nonblank production lines, excluding comments, docstrings,
docs and tests. Against runner `ae04c13`.

| Story | File | Estimate | Evidence / assumptions |
|---|---|---:|---|
| US1 | autop_runner/credentials/broker.py | 10–16 | `__init__` keyword + scratch dir (:80-100) 5–8; `push` answer field (:163-166) 1; `request_push_refs` 3-tuple (:272-280) 4–7 |
| US1 | autop_runner/executor/authoring.py | 4–6 | `push_scratch=True` (:116-123) 1; `TMPDIR`/`TMP`/`TEMP` in `aenv` (:125-129) 3–5 |
| US1 | autop_runner/credentials/push_refs.py | 14–22 | `inside_scratch` with file:// strip, absolute check, realpath, commonpath |
| US1 | autop_runner/credentials/git_wrapper.py | 14–24 | `_allowances` returns scratch (:756-769) 4–6; push branch exemption before `for refs in allowed` (:825-838) 10–18 |

Upper bound: US1 ≤ 68 changed code lines (limit 300).
Excluded test work ≈ 160 lines in `tests/test_credentials.py` and
`tests/test_authoring_executor.py`.
Gates: ruff format/check (seconds); pytest -v full suite ≈ 8 min Linux CI,
26–30 min Mac. Fits the job deadline with one re-run; no gate skipped.

## Phase 1: User Story 1 — Pushes into the job's scratch directory pass the guard (P1)

- [ ] T101 [US1] `autop_runner/credentials/broker.py`: `push_scratch` keyword, `self.scratch` (realpath of `self.dir/"tmp"`, 0700), `push_scratch` in the `push` answer, `request_push_refs` returns `(refs, repo, scratch)`. [FR-001, FR-002]
- [ ] T102 [US1] `autop_runner/executor/authoring.py`: broker with `push_scratch=True`; `TMPDIR`, `TMP`, `TEMP` = `broker.scratch` in `aenv`. [FR-001]
- [ ] T103 [US1] `autop_runner/credentials/push_refs.py`: `inside_scratch(urls, scratch)`; extend the module docstring's FR-038 paragraph with the scratch exemption. [FR-003, FR-004]
- [ ] T104 [US1] `autop_runner/credentials/git_wrapper.py`: `_allowances` returns the scratch root; in the push branch resolve URLs (`_push_urls` or the literal positional) and, when `inside_scratch`, skip the ref, repository and dry-run resolution checks only. [FR-003, FR-005]
- [ ] T105 [US1] `tests/test_credentials.py`: unit tests for `inside_scratch` (path, `file://`, under/equal/outside, symlink escaping, scp-style, `https://`, `ext::`, relative, empty list, mixed URLs) and broker `push` answer with and without scratch. [S1.1, S1.4]
- [ ] T106 [US1] `tests/test_credentials.py`: real-shim tests with a live broker: push to a scratch bare repo via `origin` + `insteadOf` and via literal path succeeds (S1.2, S1.3); push to a bare repo outside scratch, a symlink escaping it, and with `env -u AUTOP_TOKEN_SOCKET` or `TMPDIR=<elsewhere>` is refused (S1.4, S1.5); existing authoring push tests unchanged (S1.6).
- [ ] T107 [US1] `tests/test_authoring_executor.py`: the agent env carries `TMPDIR`/`TMP`/`TEMP` equal to the broker's scratch, the directory exists during the run and is gone after. [S1.1]

Coverage: S1.1 → T105, T107; S1.2, S1.3 → T106; S1.4 → T105, T106; S1.5 → T106; S1.6 → T106.
