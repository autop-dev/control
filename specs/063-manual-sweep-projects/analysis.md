# Specification Analysis Report

Reviewed 2026-11-10 after task generation. Scope: spec.md, plan.md, tasks.md, research.md, constitution. Requirements-quality review, not implementation validation.

## Findings and resolution

| ID | Severity | Finding | Resolution |
|---|---|---|---|
| A1 | HIGH | A one-shot that bypassed `_acquire` (a "manual sweep" path) would let two plane processes sweep one project at once and would skip the ownership and coverage re-checks `sweep_due` performs before every sweep. | The flag only admits the project to `_candidates`; the sweep still goes through `_acquire`'s single statement and `sweep_due`'s checks (FR-001, FR-003, S1.2; DECISIONS "consumed by the lease acquisition"). |
| A2 | HIGH | If `_acquire` kept the `requested` key, a manual-only project would sweep on every tick after one request (`next_at` is set to `now + 0`, so always due). | FR-003: the same `DO UPDATE` statement removes the key; S1.1 asserts the third tick runs nothing and the row has no `requested`. Edge case recorded for the `now + 0` due time. |
| A3 | HIGH | Changing `policy.scheduler`'s default from 0 to 5 would silently start sweeping every existing project with an empty or partial config after the deploy. | Decision 4 / FR-007: only project creation applies 5 (starter and partial request configs); parse and stored configs unchanged; S1.9 asserts an existing config without the key stays 0. |
| A4 | MEDIUM | `test_create_project_saves_complete_starter_config` compares the saved config to `new_config(...)` verbatim; adding the default in `create_project` for the `{}`/omitted case would break it. | Plan US1 step 5: the `{}`/omitted case still saves `new_config(...)` unchanged (which now carries 5); `with_default_cadence` applies only to a non-empty request config. `test_create_project_preserves_explicit_config` (explicit 0) stays true. |
| A5 | MEDIUM | "Once per config change" needs a signal; `updated_at` moves on every patch, not only config saves. | `config_version` is bumped only when `config` is in the patch (`store/workspace.py:578`); FR-005 keys the memo on it; S1.6 advances it with a config `PATCH`. |
| A6 | MEDIUM | The memo in process memory could be mistaken for runtime state (constitution III). | It only de-duplicates a log line; the candidate decision is taken from PostgreSQL rows alone (plan §Constitution Check; DECISIONS "process-local, not runtime state"). |
| A7 | MEDIUM | The console could compute the notice from `config.scheduler.poll_minutes` and miss the `{}` and malformed cases that caused the incidents. | FR-006 exposes the plane's effective values; FR-008 reads only `project.scheduler`; S1.7 covers explicit 0, a positive cadence and a malformed config. |
| A8 | LOW | A console released before the plane would look for a field that is not there. | FR-009 / S2.3: no row, no notice, no error without the field; release order atc → web recorded anyway. |
| A9 | LOW | The notice contains a product phrase ("Sweep now") and a config key that a reviewer might want to localise or link differently. | The wording is the operator's (decision 2); FR-010 fixes the two link targets and the viewer fallback so the text is testable. |
| A10 | LOW | The request route could be read as needing a new response field for the console's amended confirmation. | FR-004 keeps `202 {"requested": true}`; the console decides the text from the project payload it already holds (FR-010, S2.4). |
| A11 | LOW | A `caplog` test over `sweep_due` could pick up unrelated INFO lines. | T107 filters on logger `atc.scheduler` and the exact line prefix; the message text is fixed in FR-005. |

All findings resolved. No constitution amendment: the core's `poll_minutes` 0 = disabled semantics are preserved for existing configs; the creation default and the one-shot are recorded in this feature's DECISIONS.md with their rejected alternatives (constitution V).

## Coverage

| Requirement | Scenarios | Tasks |
|---|---|---|
| FR-001 candidate rule (cadence or request) | S1.1, S1.6 | T101, T106, T107 |
| FR-002 request writes the flag, idempotent | S1.1, S1.3, S1.4 | T103, T106 |
| FR-003 acquisition consumes the flag, lease unchanged | S1.1, S1.2, S1.4 | T103, T106 |
| FR-004 request route unchanged (paused refusal, 202) | S1.5 | T104, T107 |
| FR-005 one INFO line per project per config version | S1.6 | T102, T107 |
| FR-006 effective `scheduler` on the project payload | S1.7, S1.8 | T104, T107 |
| FR-007 creation default 5; parse and stored configs unchanged | S1.8, S1.9 | T105, T107 |
| FR-008 About row: cadence or notice, both viewports | S2.1, S2.2, S2.5 | T202, T203, T204, T205 |
| FR-009 no row without the field | S2.3 | T201, T202, T204 |
| FR-010 links and the amended confirmation | S2.1, S2.4 | T202, T203, T204 |
