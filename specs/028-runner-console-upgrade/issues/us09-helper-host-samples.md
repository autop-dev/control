<!-- Prepared 2026-10-11 for `autop issue add --repo autop-dev/runner --priority P1 --title 'Helper samples the host and the Docker engine' --body-file <this file> --parent <epic> --spec autop-dev/control@<SHA>:specs/028-runner-console-upgrade/spec.md#user-story-9`. The Spec: line is appended by the CLI. -->
## Problem
The container's view (US8) misses what the operator sees on the machine: host memory on macOS (no `/proc`), the host disk from the host's own filesystem, and Docker's storage totals. This story makes the helper post a `host` sample every 30 s (`source: "host"` on US8's route): host load average and cores, host memory (`/proc/meminfo` on Linux; `sysctl -n hw.memsize` + `vm_stat` free+inactive+speculative pages on macOS), `disk.home` and `disk.repos`, `disk.engine` from `docker compose exec -T runner df -Pk /` while the runner runs, and `docker` totals (images, containers, volumes, build cache; size and reclaimable bytes parsed from Docker's human sizes) from `docker system df --format '{{json .}}'` refreshed at most every 10 minutes. The hygiene summary (US10) rides on this sample later.

## Type / Priority
feature/infra · P1

## Affected repo(s)
autop-dev/runner

## Size budget
- Changed production code: 60–95 lines; upper bound <=300.
- runner/autop_runner/load.py 35–55 (`darwin_mem`, `host_mem`, `parse_docker_size`, `docker_df`); runner/autop_runner/setup/helper.py 25–40 (`_host_sample`, `_engine_df`, the 10-minute cache, posting every other pass).
- Excluded test work (still required): runner/tests/test_load.py (three new tests), runner/tests/test_helper.py (four new tests).
- Verification: runner: `.venv/bin/pytest -v`, `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `bash -n` + `shellcheck -S warning` on `*.sh`, `plutil -lint deploy/dev.autop.runner.plist` (macOS); observed local suite 6 min 50 s (1436 tests), CI ≈ 3 min per OS. The default 60 min job deadline leaves headroom for implementation, gates, review and publication; no gate is skipped and no timeout raised.
- Count added + deleted code; exclude comments, blank lines, docs and tests.

## Spec
User Story 9 — Helper samples the host and the Docker engine (control `specs/028-runner-console-upgrade/spec.md#user-story-9`; plan.md §US9; tasks.md Phase 9). Acceptance scenarios, verbatim:

1. **Given** the helper polls, **When** 30 s pass, **Then** it posts `{"source": "host", "sample": {...}}` with the host's load average and cores, its memory (`/proc/meminfo` on Linux; `sysctl -n hw.memsize` and `vm_stat` free + inactive + speculative pages on macOS), `disk.home` (the runner home) and `disk.repos` (the clones directory from `runner.json`), and `disk.engine` from `docker compose -f <compose> exec -T runner df -Pk /` when the runner container is running. [FR-039]
2. **Given** `docker system df --format '{{json .}}'` answers its four lines, **When** sampled, **Then** the sample carries `docker: {"images", "containers", "volumes", "build_cache"}` as `{"size", "reclaimable"}` bytes parsed from Docker's human sizes, refreshed at most every 10 minutes and reused between; a failing or slow (over 20 s) call leaves `docker: null` and is logged by type. [FR-039]
3. **Given** `macOS` memory accounting, **When** `vm_stat` output is parsed, **Then** `mem.available` is `(free + inactive + speculative) × page size` and `mem.total` is `hw.memsize`; a parse failure yields `mem: null`, never an exception. [FR-039]
4. **Given** the helper's sample, **When** it is built, **Then** it carries no hostname, username, absolute path, token or environment value — only the three disk labels and numbers. [FR-040]

## Tasks
- [ ] T066 [P] [US9] In runner/autop_runner/load.py add `darwin_mem(run) -> dict | None` (`sysctl -n hw.memsize`; `vm_stat` page size, `Pages free`, `Pages inactive`, `Pages speculative`), `host_mem(system, run) -> dict | None`, `parse_docker_size(text) -> int` (`19.7GB`, `8.2GB (50%)`, `1.2MB`, `0B`, `12.5kB`), `docker_df(run) -> dict | None` (`docker system df --format '{{json .}}'`, timeout 20; the four types → `{"size", "reclaimable"}` bytes; failure → `None`) (S9.2, S9.3; plan §US9.1).
- [ ] T067 [US9] In runner/autop_runner/setup/helper.py add `DF_SECONDS = 600`, `_engine_df() -> dict | None` (`compose exec -T runner df -Pk /` → `{"total", "free"}` from the 1 K blocks; failure → `None`), `_host_sample() -> dict` (`load.sample({"home": home, "repos": <runner.json repos_dir>}, …)` with `host_mem`, plus `disk.engine` when available, `docker` from a 10-minute cache of `load.docker_df(run)`, `hygiene` from `self.last_hygiene` when set), and post it through `client.load("host", sample)` every other `once()` pass (30 s), failures logged by type (S9.1, S9.2, S9.4; plan §US9.2).
- [ ] T068 [P] [US9] In runner/tests/test_load.py add `test_darwin_mem_from_sysctl_and_vm_stat` (S9.3: scripted outputs; a parse failure → `None`), `test_parse_docker_size_table` (S9.2), `test_docker_df_parses_the_four_types_and_tolerates_failure` (S9.2).
- [ ] T069 [US9] In runner/tests/test_helper.py add `test_a_poll_pass_posts_the_host_sample_with_home_repos_and_engine_disks` (S9.1: scripted `df`, the three labels, `source: "host"`), `test_no_engine_entry_when_the_runner_is_not_running` (S9.1), `test_docker_system_df_is_called_at_most_every_ten_minutes` (S9.2: 25 minutes of fake time → two calls), `test_the_host_sample_carries_no_hostname_path_or_token` (S9.4).
- [ ] T070 [US9] Self-review the diff (no absolute path or hostname in the sample, every subprocess bounded by a timeout, the cache never serves a failed read as data), remeasure against the 95 upper bound, run the runner gates as in T011 with progress output, and open the runner PR against `epic/028-runner-console-upgrade`.

## Backwards compatibility
Backwards compatible: uses US8's route and sample shape (`docker` is an optional key already allowed by the validator); no wire change.

## Depends on
- US6 (autop-dev/runner: the helper loop)
- US8 (autop-dev/atc + runner: `client.load`, `load.sample`, the `host` source)

<!-- Blocked-by lines for sibling stories are added by `autop issue add --blocked-by` once their numbers exist: US6, US8 -->

Integration branch: epic/028-runner-console-upgrade

## Links
- Spec: control `specs/028-runner-console-upgrade/` (spec.md, plan.md, tasks.md, research.md, DECISIONS.md F028-1…F028-30)
- Epic: autop-dev/atc#<epic> (spec 028)
- Constitution: control `.specify/memory/constitution.md` v1.1.2

## Out of scope / notes
- Disk hygiene and its triggers (US10) — this story only reports.
- Every subprocess bounded by a timeout (`docker system df` 20 s); a failed or slow read yields `null`, never a stale value presented as fresh.
- No hostname, username, absolute path, token or environment value in the sample.
