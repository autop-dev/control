# Implementation Plan: Epic finalize proceeds past environment limits and reads the epic from its packet

**Branch**: `071-finalize-environment-limits` | **Date**: 2026-11-10 | **Spec**: [spec.md](spec.md)
**Delivery**: one epic in `autop-dev/atc`, three stories: US1 (runner), US2 (atc), US3 (runner, blocked by US2). **Integration branch** `epic/071-finalize-environment-limits` in `autop-dev/atc` and `autop-dev/runner`; `Integration repositories: atc, runner`; `Release order: atc → runner`.

## Summary

Two stops ended epic atc#302's finalize. US1 replaces the legacy finalize prompt's "if it cannot run for an environmental reason, stop and explain" and the R031/R037 carve-outs with one rule: a gate that cannot start here (tool, service, container runtime, credential scope) is recorded under `Gates not run locally` with the CI job that runs it and the PR is opened; a gate CI does not run, or any failure after a gate started, still stops. US2 puts the epic's redacted title and a bounded excerpt into every finalize packet (protocol 28). US3 renders them as untrusted evidence, tells the agent the PR title is the epic's and that a sibling 404 is the token's scope, never a blocker. Declared repositories (spec 059) and every other flow's prompt are unchanged.

## Technical Context

- **runner** (inspected at `37386ba0715b7dfed3214aef09dbeed244a79e6c`): Python 3.13, pytest. `autop_runner/executor/epic.py`: `epic_reference` (:166), `_release_set` (:185), `SIBLING_READ_GATE` (:219-229), `CONTAINER_RUNTIME_GATE` (:233-246), `HUMAN_ONLY_CHECK` (:254-262), `build_prompt` (:265; `elsewhere` :281; legacy `ending` :306-315 with the stop sentence at :308-309), `make_epic_finalize_executor` (:340; `gatedecl.load` :385; `epic_ref` :388; `build_prompt(...)` :391-404). `autop_runner/executor/prompts.py`: `MAX_EVIDENCE_BYTES = 4_096` (:77), `_bounded` (:349), `build_task_packet`'s label (:380), `implement_contract` scope sentence (:249-258). `autop_runner/protocol.py`: `PROTOCOL_MAX = 27` (:72). Tests: `tests/test_pr_flows.py` (world `run(kind, scenario, **packet)` :288; finalize tests :1458-1900, research R8), `tests/test_prompts.py`.
- **atc** (inspected at `e1f3e06738149db6b05ec6b982fada9c2f0655ba`): Python 3.13, FastAPI, psycopg 3, pytest with a disposable PostgreSQL. `atc/flows/epic.py`: imports (:32-41), `_INTEGRATION_BRANCH_RE` (:45), `build_epic_finalize_job` (:199; `epic = queries.issue(...)` :223; `body = …` :237; `packet` :292-300; `packet.update(...)` :306-314; `JobRecord` :316). `atc/redact.py` `redact_text` (:41). `atc/protocol.py` `PROTOCOL_MAX = 27` (:74), `FALLBACK_CLAIM = 27` (:89). Tests: `tests/test_epic_release.py` (`_epic` :209, packet assertions :285-300, :467-482), `tests/test_sweep.py` (:411), `tests/fakegithub.py`.
- Contract: [contracts/epic-finalize-packet.md](contracts/epic-finalize-packet.md), declared in `inputs.json`.

## Constitution Check

Pre-design and post-design: PASS.

- I Tenancy: the packet is built from the project's own reads (`Reads(svc, project, repo_id)`); no new query path.
- II Credentials: the two fields pass through `redact_text` on the plane and are clipped on the runner; the finalize prompt names the token's scope without widening it; no token moves. The rule tells the agent to record a credential-scope limit, never to request access.
- III Durable state and fencing: no job, lease or counter change; the cap and its counters are untouched (the fix is fewer stops, not a different cap).
- IV Trusted intake and bounded execution: GitHub text enters the prompt only inside a labelled untrusted block, bounded twice; the agent cannot widen policy (the environment rule is prompt text that still requires a CI job name, and the release PR stays human-reviewed with the plane's merge guard unchanged). Attempt caps, holds and publication verification are preserved.
- V Versioned contracts and core semantics: protocol 28 in both repositories (US2, US3), additive fields, no `min_protocol` change; the finalize prompt's semantics change for undeclared repositories with dated decisions in `DECISIONS.md`; declared prompts and every other flow are byte-identical (FR-006, FR-007).
- VI Self-development: tests use the fake agent, fake plane and fake GitHub; the atc release deploys on merge and is inert for runners below 28; the runner publishes on its next version bump (C40).

## Design

### US1 — runner: one environment rule in the legacy finalize prompt

1. `autop_runner/executor/epic.py`: delete `SIBLING_READ_GATE` and `CONTAINER_RUNTIME_GATE` (and their R031/R037 comments; keep the history in the new constant's comment). Add `ENVIRONMENT_LIMIT_GATE` (one string) saying: a gate that cannot START here for an environmental reason — (a) a tool or interpreter is not installed (`command not found`, `No such file or directory` for the executable), (b) a service or database it needs is not reachable (connection refused, no `*_DATABASE_URL`, no socket), (c) no working container runtime (`Could not find a working container runtime strategy`, `docker: not found`, no daemon), (d) a credential scope this job lacks (another repository answering 404, `Repository not found`, `Could not resolve to a Repository`, or a missing token for a sibling fetch) — is not a failed gate when the repository's CI workflow runs that gate: read `.github/workflows` and name the job (and step) whose commands run it. Then record the gate, the command, the exact error and that CI job under `Gates not run locally` inside the description's evidence block and go on to push and open the PR. If the gate is one lane of an aggregate command that stops the other lanes on first failure, run each other lane on its own and get it green. Tests a suite skips because such a service is missing are recorded under the same heading (reason, count, CI job), never stopped on. What still stops: a gate no workflow runs (stop and explain, naming the gate); a failure after the gate started — an assertion, a lint or type finding, reported drift, the tool's non-zero exit on the repository's own files — which is a finding under the rule below or a stop, never an environment limit.
2. Legacy `ending`: "If a gate cannot go green because of a defect in the code, record it as a finding (below) instead of fixing it. " + `ENVIRONMENT_LIMIT_GATE` + `HUMAN_ONLY_CHECK` + findings instructions. The declared branch is untouched.
3. Tests `tests/test_pr_flows.py`: rewrite the two R031/R037 tests into one environment-rule test; update the three tests asserting the old constants; keep R041's test; add a byte-identity test for the declared variant against a frozen expectation built from today's pieces (`declared_gates_block` + `HUMAN_ONLY_CHECK.lstrip()` + `epic_findings.instructions`).

### US2 — atc: the packet carries the epic's title and excerpt

1. `atc/flows/epic.py`: `from atc.redact import redact_text`; `TITLE_CHARS = 256`, `EXCERPT_BYTES = 2_048`; `_MACHINE_LINE_RE = re.compile(r"^\s*(?:spec|blocked[- ]by|integration branch|integration repositories|release order):", re.IGNORECASE)`; `_HTML_COMMENT_RE = re.compile(r"<!--.*?-->", re.DOTALL)`; `_BLANK_RUN_RE = re.compile(r"\n{3,}")`.
2. `def epic_context(epic: Mapping[str, Any]) -> dict[str, str]`: `title = redact_text(str(epic.get("title") or ""), max_len=TITLE_CHARS)`; body → `_HTML_COMMENT_RE.sub("", …)` → drop lines matching `_MACHINE_LINE_RE` → `_BLANK_RUN_RE.sub("\n\n", …).strip()` → `redact_text(…)` → `_clip_bytes(text, EXCERPT_BYTES)` where `_clip_bytes` returns the text when its UTF-8 length fits, else the longest prefix that fits with the marker `…[truncated]` appended (`encode()[:limit - len(marker)].decode("utf-8", errors="ignore") + marker`). Returns `{"epic_title": title, "epic_excerpt": excerpt}`.
3. `build_epic_finalize_job`: `packet: dict = {..., **epic_context(epic)}` right after `deploy_blockers` (both the single-repository and the planned packet get it; `packet.update` for planned fields is unchanged, `min_protocol` unchanged).
4. `atc/protocol.py`: `PROTOCOL_MAX = 28`; `EPIC_CONTEXT = 28` after `EPIC_FINDINGS`, with the history comment per the contract.
5. Tests: `tests/test_epic_release.py` — `_epic` stores a title and a body with prose, a comment and machine lines (the `issue(...)` helper gains a `title` keyword); the planned-packet test and the three-repository test assert the two keys; a pure test module `tests/test_epic_context.py` (no database) covers E1–E4 of the contract; `tests/test_sweep.py` :411 asserts the single-repository packet has both keys; `tests/test_protocol.py` (or the existing protocol assertion file) asserts 28.

### US3 — runner: render the context and the token's scope

1. `autop_runner/executor/epic.py`: import `_bounded` beside `Conventions, declared_gates_block` from `prompts`. `TOKEN_SCOPE` constant (the contract's text, with `{repo}` formatted in). `def _epic_context(epic_ref: str, title: str, excerpt: str) -> str`: `""` when both are empty; otherwise the contract's block with `" ".join(title.split())` and `_bounded(excerpt)`.
2. `build_prompt(..., epic_title: str = "", epic_excerpt: str = "")`: `epic_ref = f"{where}#{issue}"`; after `_release_set(...)` append `_epic_context(epic_ref, epic_title, epic_excerpt)` (as its own paragraph) and `TOKEN_SCOPE.format(repo=repo)`, before the `append`/`ending` tail, in both branches (the tail construction is shared, so one insertion).
3. `make_epic_finalize_executor`: pass `epic_title=str(packet.get("epic_title") or "")`, `epic_excerpt=str(packet.get("epic_excerpt") or "")`.
4. `autop_runner/protocol.py`: `PROTOCOL_MAX = 28` with the history comment.
5. Tests `tests/test_pr_flows.py`: a prompt test for the block (E1, E3, E5, E6, E7 of the contract), a scope-sentence test over four variants (legacy/declared × fields/no fields), the first-line test, and the cross-repo executor test (:1612) extended with the two keys and an assertion on the rendered prompt; `tests/test_protocol.py` (or the existing range test) asserts 28.

## Contracts and consumers

- **`epic_finalize` packet** gains `epic_title` and `epic_excerpt` (contracts/epic-finalize-packet.md). Writer: `build_epic_finalize_job` (every finalize path: sweep single-repository effect, `epic_release`, console manual job, issue-closed). Reader: `make_epic_finalize_executor` → `build_prompt`. Older runners ignore the keys; older planes omit them.
- **Protocol 28** (`EPIC_CONTEXT`) in both repositories; `min_protocol` unchanged.
- **Finalize prompt, undeclared base**: the environment rule replaces the stop sentence and R031/R037; the heading `Gates not run locally` gains environment limits and skipped sets. Consumers: the finalize agent; the person approving the release PR (reads the heading); the plane's merge guard is unchanged (declared checks only).
- **Finalize prompt, every variant**: `TOKEN_SCOPE` and, when present, the untrusted epic block.
- No schema, route, label, board, App-permission or config change; no change to any other flow's prompt.

## Size budgets

Counting rule: added + deleted non-blank production lines; a replaced line counts both sides; comments, docstrings and tests excluded. Against runner `37386ba` and atc `e1f3e06`.

| Story | File | Change | Lines (low–high) |
|---|---|---|---|
| US1 | `autop_runner/executor/epic.py` | delete `SIBLING_READ_GATE` (11) and `CONTAINER_RUNTIME_GATE` (14); add `ENVIRONMENT_LIMIT_GATE` 26–34; legacy `ending` 3 lines replaced by 2–3 | 56–65 |
| **US1 total** | | | **56–65** |
| US2 | `atc/flows/epic.py` | import 1; constants and three regexes 6–7; `_clip_bytes` 5–7; `epic_context` 12–18; packet spread 1 | 25–34 |
| US2 | `atc/protocol.py` | `PROTOCOL_MAX` replaced 2; `EPIC_CONTEXT` 1 | 3 |
| **US2 total** | | | **28–37** |
| US3 | `autop_runner/executor/epic.py` | import list replaced 2; `TOKEN_SCOPE` 10–14; `_epic_context` 10–14; two parameters 2; `epic_ref` + two insertions 3–5; executor kwargs 2 | 29–39 |
| US3 | `autop_runner/protocol.py` | `PROTOCOL_MAX` replaced 2 | 2 |
| **US3 total** | | | **31–41** |

Excluded test work: US1 ≈ 60 lines (`tests/test_pr_flows.py`); US2 ≈ 90 lines (`tests/test_epic_context.py` new ≈ 50, `tests/test_epic_release.py` ≈ 25, `tests/test_sweep.py` ≈ 5, protocol ≈ 5); US3 ≈ 70 lines (`tests/test_pr_flows.py`, protocol).

Gates and runtime (recorded separately from code size): runner — `ruff format --check`, `ruff check` (seconds), `pytest -v` (subprocess-wait-bound: ≈ 8 min on Linux CI, 26–30 min on a Mac runner), `bash -n` + `shellcheck -S warning` on hooks/scripts (seconds; shellcheck is CI-only in the runner image, listed under `Gates not run locally` — the very rule US1 states); one full run plus one affected re-run fit the 3600 s job deadline on Linux with headroom, tightly on a Mac (the known "Pytest gate timeout" is budget, not failure; the operator reruns locally). atc — `ruff format --check`, `ruff check`, `pytest -v` against a disposable PostgreSQL (≈ 1.5 min locally on four xdist workers; 5–6 min CI shards), compose `config -q`, secret-canary suite; fits the deadline with headroom. No gate skipped, no timeout raised.

## Rollout

- US1 merges into runner's `epic/071-finalize-environment-limits` first (independent). US2 merges into atc's branch; US3 (blocked by US2) merges into runner's branch after it.
- Release PRs target `main`: atc first (deploys on merge, D84/D90; its release PR is held on atc's declared CI checks, C88); then runner (its next version bump on `main` publishes the wheel and image, C40). `Release order: atc → runner`.
- Mixed versions are safe: a 28 plane with a 27 runner (keys ignored, today's prompt); a 27 plane with a 28 runner (scope sentences only).
- The release-set table, cap, holds and findings flow are unchanged.

## Project Structure

Control: `spec.md`, `plan.md`, `research.md`, `contracts/epic-finalize-packet.md`, `inputs.json`, `quickstart.md`, `tasks.md`, `analysis.md`, `DECISIONS.md`, `checklists/`.

| Story | Repo | Files |
|---|---|---|
| US1 | `autop-dev/runner` | `autop_runner/executor/epic.py`; tests `tests/test_pr_flows.py` |
| US2 | `autop-dev/atc` | `atc/flows/epic.py`, `atc/protocol.py`; tests `tests/test_epic_context.py` (new), `tests/test_epic_release.py`, `tests/test_sweep.py`, protocol test |
| US3 | `autop-dev/runner` | `autop_runner/executor/epic.py`, `autop_runner/protocol.py`; tests `tests/test_pr_flows.py`, protocol test |

## Complexity Tracking

None: no constitution gate is bent. The one semantic change (the legacy finalize prompt no longer stops on an environment limit CI covers) is a dated decision superseding C88's rejected alternative and spec 059 FR-007/FR-008 for undeclared repositories (`DECISIONS.md`).
