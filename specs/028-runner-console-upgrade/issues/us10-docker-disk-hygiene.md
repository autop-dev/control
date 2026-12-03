<!-- Prepared 2026-10-11 for `autop issue add --repo autop-dev/runner --priority P1 --title 'Autop-owned Docker disk hygiene in the helper and autop runner clean' --body-file <this file> --parent <epic> --spec autop-dev/control@<SHA>:specs/028-runner-console-upgrade/spec.md#user-story-10`. The Spec: line is appended by the CLI. -->
## Problem
Every runner upgrade leaves the previous ~2 GB image behind (six upgrades on 2026-10-10 alone), nothing removes untagged layers or crashed probe containers, and on 2026-10-10 Docker Desktop's 59 GB VM disk hit 100 % and stopped the runner mid-upgrade (`ENOSPC … mkdir /tmp/claude-502`). The manual prune that freed 52 GB also removed other projects' volumes — which is exactly what automatic cleanup must never do. This story adds `autop_runner/setup/hygiene.py`: a pass that removes only `ghcr.io/autop-dev/runner` images other than the compose-pinned one and `helper.json.previous.image` (by id, never `-f`), dangling images filtered by the image's new OCI source label (`LABEL org.opencontainers.image.source` added to `deploy/Dockerfile`), and exited containers filtered by `com.docker.compose.project=autop-runner` — and never a volume, build cache, network, or any unfiltered prune (a test oracle `argv_allowed` pins the allow-list). The helper runs it on start, daily, before every upgrade, after every successful upgrade or rollback, and when the engine disk's free space is below 10 GiB (at most hourly), and puts the summary on its next host sample; `autop runner clean [--dry-run]` runs the same pass by hand. Job worktrees stay with the existing `reap_worktrees` job kind (spec 306).

## Type / Priority
feature/infra · P1

## Affected repo(s)
autop-dev/runner

## Size budget
- Changed production code: 108–164 lines; upper bound <=300.
- runner/deploy/Dockerfile 1 (one `LABEL`); runner/autop_runner/setup/hygiene.py (new) 80–120 (plan ≈35, apply ≈35, summary/allow-list ≈15, dataclasses ≈10); runner/autop_runner/setup/helper.py 15–25 (five triggers, summary on the sample); runner/autop_runner/cli.py 12–18 (`runner clean`, `cmd_clean`).
- Excluded test work (still required): runner/tests/test_hygiene.py (new, six tests), runner/tests/test_helper.py (two new tests), runner/tests/test_cli.py (two), runner/tests/test_dockerfile.py (label). Docs: deploy/INSTALL.md §2.
- Verification: runner: `.venv/bin/pytest -v`, `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `bash -n` + `shellcheck -S warning` on `*.sh`, `plutil -lint deploy/dev.autop.runner.plist` (macOS); observed local suite 6 min 50 s (1436 tests), CI ≈ 3 min per OS; plus `docker build -f deploy/Dockerfile .` where Docker is available (CI's docker job otherwise) because the Dockerfile changes. The default 60 min job deadline leaves headroom for implementation, gates, review and publication; no gate is skipped and no timeout raised.
- Count added + deleted code; exclude comments, blank lines, docs and tests.

## Spec
User Story 10 — Autop-owned Docker disk hygiene in the helper and autop runner clean (control `specs/028-runner-console-upgrade/spec.md#user-story-10`; plan.md §US10; tasks.md Phase 10). Acceptance scenarios, verbatim:

1. **Given** local images `ghcr.io/autop-dev/runner` at 0.2.0, 0.2.1, 0.2.2 (pinned in `compose.yml`) and 0.1.9 (`helper.json.previous.image`), **When** a hygiene pass runs, **Then** it runs `docker image rm` for 0.2.0 and 0.2.1 by image id (never `-f`; an image in use is skipped and listed as kept with the reason), keeps 0.2.2 and 0.1.9, and logs each removal with its size. [FR-041]
2. **Given** dangling images, some labelled `org.opencontainers.image.source=https://github.com/autop-dev/runner` and some not, **When** the pass runs, **Then** it runs `docker image prune -f --filter dangling=true --filter label=org.opencontainers.image.source=https://github.com/autop-dev/runner` and nothing broader; the Dockerfile carries that label from this feature on. [FR-041, FR-042]
3. **Given** exited containers labelled `com.docker.compose.project=autop-runner` and other projects' containers, **When** the pass runs, **Then** only the former are removed (`docker container ls -a --filter label=com.docker.compose.project=autop-runner --filter status=exited`, then `rm` by id); no `docker system prune`, `volume prune`, `builder prune` or `network prune` is ever run. [FR-041, FR-043]
4. **Given** the helper, **When** it starts, when a day has passed since its last pass, before every upgrade it performs, after every successful upgrade or rollback, and when the latest host sample's `disk.engine.free` is below 10 GiB (at most once an hour), **Then** it runs the pass and includes `hygiene: {"at", "removed", "freed", "kept"}` (counts and bytes; names bounded to 20) in its next host sample. [FR-044]
5. **Given** `autop runner clean --dry-run` (and `--home`), **When** run by hand, **Then** it prints the plan — what would be removed, kept and why, with sizes — and runs nothing destructive; without `--dry-run` it runs the pass and prints the result; exit 0, or 1 when a removal failed. [FR-045]
6. **Given** any argv the pass builds, **When** tests inspect them, **Then** none starts with `sudo`, none names a volume, network, build cache or another image repository, and every filter is one of the three above. [FR-043]

## Tasks
- [ ] T071 [P] [US10] In runner/deploy/Dockerfile add `LABEL org.opencontainers.image.source="https://github.com/autop-dev/runner"` after `FROM` with a comment naming the hygiene filter and GHCR's package link (S10.2; plan §US10.1).
- [ ] T072 [P] [US10] Create runner/autop_runner/setup/hygiene.py per plan.md §US10.2: `IMAGE`, `LABEL`, `PROJECT`, `LOW_ENGINE_BYTES = 10 * 1024**3`, `Image`, `Plan`, `Result`, `plan(spot, helper_json, *, run) -> Plan` (`docker image ls --digests --format '{{json .}}' --filter reference=ghcr.io/autop-dev/runner`; keep the compose-pinned digest/id as "pinned" and `helper_json["previous"]["image"]` as "previous"; `docker container ls -a --filter label=com.docker.compose.project=autop-runner --filter status=exited --format '{{.ID}}'`), `apply(plan, *, run, log) -> Result` (`docker image rm <id>` per image, never `-f`, failures kept with Docker's last line; `docker image prune -f --filter dangling=true --filter label=<LABEL>` with its reclaimed line parsed; `docker container rm <id>`), `summary(result) -> dict`, `argv_allowed(argv) -> bool` (S10.1–S10.3, S10.6).
- [ ] T073 [US10] In runner/autop_runner/setup/helper.py add `HYGIENE_DAILY_SECONDS = 86400`, `HYGIENE_LOW_SECONDS = 3600`, `self.last_hygiene`, `self.last_hygiene_at`, `self.last_low_at`, `_hygiene(reason) -> None` (plan + apply + summary + one log line), and its five triggers: after `recover()` on start, when a day has passed (in `once()`), in `_upgrade` before the wizard and after success or a completed rollback, and in `_host_sample` when `disk.engine.free < LOW_ENGINE_BYTES` and an hour has passed since `last_low_at` (S10.4; plan §US10.3).
- [ ] T074 [US10] In runner/autop_runner/cli.py add the `runner clean` subcommand with `--home` and `--dry-run`, and `cmd_clean(args)` printing the plan (`remove <tag> <id[:12]> <size>`, `keep <tag> (<reason>)`, `container <id>`) and, without `--dry-run`, the result; exit 1 when `result.failed` (S10.5; plan §US10.4).
- [ ] T075 [P] [US10] Create runner/tests/test_hygiene.py: `test_plan_keeps_the_pinned_and_previous_images_and_removes_the_rest` (S10.1: digest-pinned, locally built id-pinned), `test_apply_runs_the_three_filtered_commands_and_sums_the_freed_bytes` (S10.1–S10.3: argv sequence, prune line parsed), `test_an_image_in_use_is_kept_with_dockers_reason` (S10.1), `test_only_exited_autop_runner_containers_are_removed` (S10.3), `test_argv_allowed_rejects_every_broad_prune_and_sudo` (S10.6: `system prune`, `volume prune`, `builder prune`, `network prune`, unfiltered `image prune`/`container prune`, `image rm -f`, `sudo`, another reference), `test_summary_bounds_the_kept_list` (S10.4).
- [ ] T076 [US10] In runner/tests/test_helper.py add `test_hygiene_runs_on_start_daily_before_and_after_an_upgrade_and_after_a_rollback` (S10.4: fake time and argv recorder), `test_a_low_engine_sample_triggers_hygiene_at_most_hourly_and_the_summary_rides_the_next_host_sample` (S10.4); in runner/tests/test_cli.py add `test_runner_clean_dry_run_prints_the_plan_and_removes_nothing` (S10.5) and `test_runner_clean_exit_code_follows_failures` (S10.5); in runner/tests/test_dockerfile.py add `test_the_image_carries_the_oci_source_label` (S10.2).
- [ ] T077 [US10] Update runner/deploy/INSTALL.md §2 (what Autop cleans, when, and what it never touches; `autop runner clean --dry-run`) (docs, excluded from the budget).
- [ ] T078 [US10] Self-review the complete diff (every destructive argv passes `argv_allowed`; the pinned image is read from the compose file the runner actually uses; no `-f` on `image rm`; the Dockerfile builds), remeasure against the 164 upper bound, run the runner gates as in T011 plus `docker build -f deploy/Dockerfile .` where Docker is available (CI's `docker` job otherwise) with progress output, and open the runner PR against `epic/028-runner-console-upgrade`.

## Backwards compatibility
Backwards compatible: additive label (images pulled before it are tagged and handled by the reference filter); a new subcommand; no wire change (the summary is an optional key on US8's sample).

## Depends on
- US7 (autop-dev/runner: `helper.json.previous.image`, the upgrade hook points)
- US9 (autop-dev/runner: `disk.engine.free` on the host sample, `parse_docker_size`)

<!-- Blocked-by lines for sibling stories are added by `autop issue add --blocked-by` once their numbers exist: US7, US9 -->

Integration branch: epic/028-runner-console-upgrade

## Links
- Spec: control `specs/028-runner-console-upgrade/` (spec.md, plan.md, tasks.md, research.md, DECISIONS.md F028-1…F028-30)
- Epic: autop-dev/atc#<epic> (spec 028)
- Constitution: control `.specify/memory/constitution.md` v1.1.2

## Out of scope / notes
- Never `docker system prune`, `volume prune`, `builder prune`, `network prune`, an unfiltered `image prune`/`container prune`, `image rm -f`, or `sudo`; never another image repository.
- Worktrees are not touched (the reaper owns them and knows the busy branches); build cache is not pruned (cannot be scoped to Autop; Autop ships a prebuilt image).
- No console-triggered cleanup button; no plane-side job refusal on a low disk.
