# Plan: A job blocked by Autop itself files a bug and waits instead of retrying

Runner `12986ca`, ATC `6505824`. Epic in `autop-dev/atc` (source of truth).
`autop-dev/atc` is an integration repository (three stories on
`epic/086-autop-blocker-park`); `autop-dev/runner` is a direct repository
(one story, blocks no ATC story: the plane treats the field as optional;
it waits on epic 079, `autop-dev/atc#392`).

## Wire contract (protocol 34)

Run outcome `run.autop_blockers`: list of at most 10
`{"guard": "codex-git"|"codex-gh"|"credential-git"|"credential-gh",
"operation": str (≤60), "message": str (≤300, redacted), "count": int,
"gate": str (≤200, redacted)}` plus `run.autop_blockers_total: int`. Absent
or empty means none. Runner `PROTOCOL_MAX` 33 → 34 once epic 079 has released the
runner's protocol 33 (`read_repos`): claiming 34 earlier would advertise 33
packets the runner cannot run, so US1 is blocked by `autop-dev/atc#392`; ATC `MAX` 33 → 34 and
`AUTOP_BLOCKERS = 34`. Either releases first: the plane ignores a missing
field; the runner sends it only when the negotiated version is ≥ 34.

## Runner (US1)

1. `autop_runner/tools/tool_output.py`: the gate wrapper exports
   `AUTOP_GATE_COMMAND=<redacted argv, ≤200>` to its child.
2. Refusal log `<tool_output_dir>/guard-refusals.jsonl`, path set by
   `runtime_prep.tool_output_env` (`runtime_prep.py:214-237`) as
   `AUTOP_GUARD_LOG` and embedded literally in the PATH shims.
3. `executor/external.py` `guard_script` (:54-129): each refusal appends one
   JSON line (guard, operation, message, `$AUTOP_GATE_COMMAND`) with
   `printf`; failure to write never changes the exit code.
4. `credentials/git_wrapper.py` (refusals :717-751, :906, exit 1) and
   `credentials/gh_wrapper.py` (:137-190, exits 2/4): one shared
   `credentials/refusal_log.py` helper called at each refusal.
5. `executor/outcome.py`: `RunOutcome.autop_blockers` and `_total`; a
   reader dedupes by (guard, operation, message), keeps lines with a gate,
   caps, redacts; `to_wire` (:432-456) emits them when non-empty. Filled in
   `runtime.py` and `external.py` after the agent exits.

## ATC (US2–US4)

- **US2** `atc/protocol.py` (:85) MAX 34. New `atc/flows/autop_blocker.py`:
  `classify(job, detail)` (mutating kind, `ok` false, no PR, non-empty
  list); `park(conn, plan, job, detail, charged)` refunds via
  `counters.refund`, writes park record `autopblocker-park:<repo>#<n>:<kind>`
  and reverse key `autopblocker-waiters:<repo>:<fingerprint>` (the
  `review_wait.py` counter-evidence pattern, advisory lock per key), plans
  `file_autop_blocker`. Called in `outcomes.settle` right after the
  credential-invalid branch (:482). Pre-dispatch refusal for parked targets
  in `followups` (the single entry for every job creator).
- **US3** `atc/actions.py` registers `file_autop_blocker`; new
  `atc/autop_blocker_task.py` modelled on `atc/epic_finding_task.py`:
  fingerprint marker `<!-- autop:autop-blocker:<sha256 12> -->`, search open
  issues with the marker, create (`github/issues.create_issue`) or comment,
  native `add_blocked_by` for issue targets, one target comment. Labels
  `bug`, `autop-blocker` added to the label set Autop ensures.
- **US4** `atc/flows/intake.py` `closed` branch (:437): when the issue
  carries the marker, `autop_blocker.resume`. `resume` drops the records and
  creates one job per target via `followups` unless the target is closed,
  merged or held. `atc/flows/sweep.py` (:283 area): resumes records whose
  blocker is closed.

## Constitution check

- Tenancy: every park key and query is workspace- and project-scoped; the
  issue is filed only in the job's own repository (D1).
- Secrets: blocker text is runner-redacted, plane-redacted again
  (`redact_text`), directive-neutralised; never full logs.
- Fencing: filing is a plan action under the settle transaction's epoch
  checks; resume goes through `followups` pre-dispatch gates.
- Protocol: bumped in both repositories in the same release set.

## Gates and runtime

Runner: ruff, `bash -n` + shellcheck, pytest ≈ 8 min Linux CI / 19–30 min
Mac. ATC: ruff, pytest with disposable PostgreSQL (CI three shards ≈ 10 min;
Mac ≈ 15 min), compose config, secret canary.
