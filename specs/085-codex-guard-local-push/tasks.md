# Tasks: Codex and Gemini jobs can push to their own scratch repositories

**Delivery:** one standalone issue in `autop-dev/runner` (US1). No epic.
Tests are written with the change and run once the story and its
self-review are complete.

## Story size budget

Added + deleted nonblank production lines, excluding comments, docstrings,
docs and tests. Against runner `12986ca`.

| Story | File | Estimate | Evidence / assumptions |
|---|---|---:|---|
| US1 | autop_runner/executor/external.py | 22–36 | `guard_script` keyword + two guarded denials (:54-80) 12–20; `run_external_agent` keyword, scratch dir, env (:236-280) 10–16 |
| US1 | autop_runner/executor/push_scope.py | 22–34 | new module: argv read, URL resolution via real git, `inside_scratch` |
| US1 | autop_runner/executor/runtime.py | 2–4 | `run_agent` (:153) `scratch` keyword forwarded to `run_external_agent` |
| US1 | autop_runner/executor/authoring.py | 1–3 | pass `scratch=broker.scratch` to `run_agent` (:155-160) |

Upper bound: US1 ≤ 77 changed code lines (limit 300).
Excluded test work ≈ 140 lines in `tests/test_external.py` and
`tests/test_authoring_executor.py`.
Gates: ruff format/check (seconds); pytest -v full suite ≈ 8 min Linux CI,
19–30 min Mac. Fits the job deadline with one re-run; no gate skipped.

## Phase 1: User Story 1 — Pushes into the run's scratch directory pass the guard (P1)

- [ ] T101 [US1] `autop_runner/executor/push_scope.py`: `main(argv)` → exit 0 only when every resolved push URL is inside scratch (reuse `push_refs.repository` and `push_refs.inside_scratch`); exit 1 on any failure. [FR-003, FR-004]
- [ ] T102 [US1] `autop_runner/executor/external.py` `guard_script`: `scratch` keyword; force-push and `origin main` denials consult `push_scope` first when scratch is set; quote embedded values. [FR-002, FR-003]
- [ ] T103 [US1] `autop_runner/executor/external.py` `run_external_agent`: `scratch` keyword; create `temp/tmp` (0700) when absent; `TMPDIR`/`TMP`/`TEMP` in `run_env`; pass scratch to `guard_script`. [FR-001]
- [ ] T104 [US1] `autop_runner/executor/runtime.py` `run_agent` forwards a `scratch` keyword; `autop_runner/executor/authoring.py` passes the broker's scratch. [FR-001]
- [ ] T105 [US1] `tests/test_external.py`: run env carries the three variables pointing at an existing 0700 directory that is gone after the run; an explicit scratch is used as given. [S1.1, S1.2]
- [ ] T106 [US1] `tests/test_external.py`: executing the generated guard against a real bare repo under scratch: `push origin main` via remote, `insteadOf`, literal path and `file://` succeed; `--force` too. [S1.3]
- [ ] T107 [US1] `tests/test_external.py`: refused with exit 126 and today's message: GitHub `https://` remote, scp-style URL, local path outside scratch, symlink under scratch escaping it, mixed push URLs, `TMPDIR=<elsewhere>` at push time; existing guard tests unchanged. [S1.4, S1.5, S1.6]
- [ ] T108 [US1] `tests/test_authoring_executor.py`: an authoring run on Codex passes the broker scratch; no second directory. [S1.2]

Coverage: S1.1 → T105; S1.2 → T105, T108; S1.3 → T106; S1.4, S1.5, S1.6 → T107.
