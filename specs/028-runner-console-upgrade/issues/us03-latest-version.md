<!-- Prepared 2026-10-11 for `autop issue add --repo autop-dev/atc --priority P1 --title 'Poll PyPI hourly for the latest runner version and serve update_available' --body-file <this file> --parent <epic> --spec autop-dev/control@<SHA>:specs/028-runner-console-upgrade/spec.md#user-story-3`. The Spec: line is appended by the CLI. -->
## Problem
Nothing compares an installed runner version with a published one. The runner reports `build_tag` (`autop-runner/0.2.2`) and spec 019 publishes `autop-runner==<v>` to PyPI on every runner release, but the console cannot say "update available". This story adds an hourly, bounded poll of PyPI's JSON API (`ATC_RUNNER_INDEX_URL`, default `https://pypi.org/pypi/autop-runner/json`, 10 s timeout) from the existing `Timers` loop, caches `info.version` at platform scope in a one-row-per-key `plane_facts` table, keeps the last value on any failure, and adds `version`, `latest_version`, `update_available` (dotted-integer comparison only) to the console's runner JSON.

## Type / Priority
feature/infra · P1

## Affected repo(s)
autop-dev/atc

## Size budget
- Changed production code: 67–105 lines; upper bound <=300.
- atc/db/migrations/0011_plane_facts.sql 4–6; atc/atc/runner_releases.py (new) 35–55 (client, fetch/parse, read/store, poll, close); atc/atc/settings.py 3–5; atc/atc/services.py 5–9; atc/atc/scheduler.py 8–12 (one tick step, hourly cadence); atc/atc/api/v1_runners.py 12–18 (three fields, latest read once per request).
- Excluded test work (still required): atc/tests/fakegithub.py (fake index host), atc/tests/harness.py (`ATC_RUNNER_INDEX_URL`), atc/tests/test_runner_releases.py (new).
- Verification: atc: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `.venv/bin/pytest -v` (disposable PostgreSQL), `docker compose -f deploy/compose.yml --env-file deploy/.env --profile prod config -q`, secret-canary suite, `shellcheck -S warning deploy/*.sh deploy/backup/*.sh`; observed local suite ≈ 1.5 min on four workers, CI unknown. The default 60 min job deadline leaves headroom for implementation, gates, review and publication; no gate is skipped and no timeout raised.
- Count added + deleted code; exclude comments, blank lines, docs and tests.

## Spec
User Story 3 — Poll PyPI hourly for the latest runner version and serve update_available (control `specs/028-runner-console-upgrade/spec.md#user-story-3`; plan.md §US3; tasks.md Phase 3). Acceptance scenarios, verbatim:

1. **Given** the plane starts, **When** its first timer tick runs and then once an hour, **Then** it fetches the configured index URL (default `https://pypi.org/pypi/autop-runner/json`), stores the index's `info.version` and the check time at platform scope, and keeps the previous value when the index is unreachable, slow (over 10 s) or returns an unparsable body; the poll never blocks a request and logs only the outcome, never the body. [FR-013]
2. **Given** a cached latest version 0.2.3, **When** the console lists runners, **Then** each runner's JSON carries `version` (parsed from its build tag), `latest_version` and `update_available` (true iff both parse as dotted integers and the runner's version is lower); a runner with an unparsable or absent build tag, or an index version lower than the runner's (a yanked release, a runner built from a newer checkout), has `update_available: false`. [FR-014]
3. **Given** the index answers a pre-release or a string that does not parse, **When** it is polled, **Then** nothing is stored and the previous value stands. [FR-013]

## Tasks
- [ ] T017 [P] [US3] Create atc/db/migrations/0011_plane_facts.sql (next free number) with `CREATE TABLE plane_facts (key TEXT PRIMARY KEY, payload JSONB NOT NULL, updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP);` and a header explaining the platform-scope cache (S3.1; plan §US3.1).
- [ ] T018 [P] [US3] Create atc/atc/runner_releases.py with `KEY = "runner_release"`, `class RunnerReleases(url, *, transport=None, timeout=10.0)` holding one `httpx.Client`, `fetch() -> str | None` (GET; 200 and `info.version` matching `parse_version` → the string; any error, timeout or unparsable body → `None`; logs only `runner release check: <ok|failed <type>>`), `latest(conn) -> tuple[str | None, datetime | None]`, `store(conn, version)` (upsert on `key`), `poll(svc) -> str | None`, `close()` (S3.1, S3.3; plan §US3.2).
- [ ] T019 [P] [US3] In atc/atc/settings.py add `runner_index_url: str = "https://pypi.org/pypi/autop-runner/json"` read from `ATC_RUNNER_INDEX_URL` (rstrip `/`); in atc/atc/services.py add `releases: RunnerReleases` built in `build` with `settings.runner_index_url` and the injected `github_transport`, closed in `close()`; add the variable to atc/deploy/.env.example (docs) (S3.1; plan §US3.3–4).
- [ ] T020 [US3] In atc/atc/scheduler.py add `RELEASE_POLL_SECONDS = 3600`, `Timers.last_release_poll`, and the guarded `tick` step `("runner_release", lambda: self._release_poll(svc, now))` (first tick immediately, then hourly); in atc/atc/api/v1_runners.py read the latest version once per request (`svc.releases.latest`) and add `version` (`runner_control.version_of`), `latest_version` and `update_available` to `_runner` (S3.1, S3.2; plan §US3.5–6).
- [ ] T021 [P] [US3] Test support: in atc/tests/fakegithub.py serve `GET https://index.example.test/pypi/autop-runner/json` from `self.runner_version` (default `"0.2.3"`; `None` → 503; `self.index_body` override for an unparsable body) and count the requests; in atc/tests/harness.py set `ATC_RUNNER_INDEX_URL=https://index.example.test/pypi/autop-runner/json` in `settings()` (S3.1).
- [ ] T022 [US3] Create atc/tests/test_runner_releases.py: `test_the_index_is_polled_on_the_first_tick_then_hourly_and_failures_keep_the_value` (S3.1: `Timers.tick` with injected `now`, request count, 503 and garbage bodies keep `0.2.3`, no body in `caplog`), `test_a_prerelease_or_unparsable_version_is_not_stored` (S3.3), `test_runner_json_carries_versions_and_update_available` (S3.2: parsed version, unparsable build tag → False, index lower than the runner → False, both parse and lower → True).
- [ ] T023 [US3] Self-review the diff (no latest-version read per runner in a loop, the poll never blocks a request, no body logged), remeasure against the 105 upper bound, run the atc gates as in T011 with progress output, and open the atc PR against `epic/028-runner-console-upgrade`.

## Backwards compatibility
Backwards compatible: additive JSON fields; new table; optional env var defaulting to PyPI. Document the variable in atc/deploy/.env.example.

## Depends on
- US1 (autop-dev/atc; foundational — `runner_control.version_of`/`parse_version`)

<!-- Blocked-by lines for sibling stories are added by `autop issue add --blocked-by` once their numbers exist: US1 -->

Integration branch: epic/028-runner-console-upgrade

## Links
- Spec: control `specs/028-runner-console-upgrade/` (spec.md, plan.md, tasks.md, research.md, DECISIONS.md F028-1…F028-30)
- Epic: autop-dev/atc#<epic> (spec 028)
- Constitution: control `.specify/memory/constitution.md` v1.1.2

## Out of scope / notes
- The console control routes and `update_available`-gated refusals (US4); the console texts (US11).
- Never log the index body; never block a request on the poll; a pre-release or unparsable version is never stored.
- Versions are dotted integers only (`scripts/bump_version.py`); no `packaging` dependency.
