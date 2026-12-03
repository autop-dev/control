# Wire contract: `ci_failure` on the `ci_fix` terminal report

## Range

- `atc/atc/protocol.py`: `PROTOCOL_MAX = N` and `CI_CLASSIFICATION = N` with the history line `# N — ci_fix terminal reports may carry a `ci_failure` classification (control spec 020)`.
- `runner/autop_runner/protocol.py`: `PROTOCOL_MAX = N` with the matching history line.
- `N` is the next unused version above every version on `main` of both repositories and above spec 018's released number: expected **15** (atc main holds 13 for C39's `REPAIR_SPEC`; spec 018 is expected to release as 14). US2 (atc) is blocked by atc#51 and US3 (runner) by runner#25 so the number is settled before either story starts; if the number differs from 15 at implementation, the story uses the next unused one and records it in `DECISIONS.md`.
- No `min_protocol`: the field is optional; a runner below `N` never sends it and the plane settles as today.

## Terminal report (runner → plane), `ci_fix` only

```json
{
  "run": {"ok": true, "subtype": "", "result": "…", "…": "…"},
  "sha": "<head before freshen>",
  "final_sha": "<worktree head after the run>",
  "remote_head_before": "<40-hex>",
  "remote_head_after": "<40-hex, equal to remote_head_before>",
  "progress": false,
  "freshness": "fresh",
  "status": {"context": "ci_fix", "sha": "<remote_head_before>", "state": "failure",
             "description": "not a code failure: github_outage"},
  "ci_failure": {
    "cause": "infrastructure",
    "category": "github_outage",
    "evidence": "jobs never acquired a runner; githubstatus incident 'Degraded performance for Actions' 2026-10-08 09:10 UTC",
    "checks": ["tests", "lint"]
  }
}
```

- `ci_failure`: present only when the runner accepted the verdict: the file parsed and validated, the CLI ended successfully (`run.ok` true, subtype not cancelled or max-turns), and the PR's remote head did not move (`remote_head_before == remote_head_after`, both full SHAs). The outcome state is then `succeeded`.
- `ci_failure_ignored`: present (a short string) when a verdict file existed but was not accepted: `invalid: <reason>` (shape, vocabulary, consistency) or `fix submitted` (the agent also pushed; the submitted fix wins and the report is today's). Never present together with `ci_failure`.
- Vocabulary and limits: `cause` ∈ {`infrastructure`, `billing`}; `category` ∈ {`github_outage`, `runner_unavailable`, `network`, `external_service`} for `infrastructure`, {`spending_limit`, `payment_failed`} for `billing`; `evidence` redacted (`autop_runner.redact.redact_text`) and cut to 600 characters; `checks` at most 20 names, each redacted and cut to 120 characters.
- Every other fact of the report is unchanged. A report without `ci_failure` is settled exactly as before this feature.

## Plane acceptance (`atc.flows.outcomes._ci_fix`)

A `ci_failure` is acted on only when all hold: `fix_head` found no submitted fix; `ci_rerun.validate` accepts the object (same vocabulary and limits, `atc.redact` applied again); `run.ok is True`; `run.subtype` not in `("cancelled", "error_max_turns")`; `remote_head_before` and `remote_head_after` are full SHAs and equal. Otherwise the report takes today's branches and the note gains `; classification ignored`.

## Agent contract (runner prompt, `ci_verdict.instructions()`)

The `ci_fix` task text gains this paragraph before today's "find the ROOT cause … push" sentence, and the completion line says "or, for a non-code failure, write `.autop/ci_verdict.json` and stop":

> Classify first. From the failing checks and logs decide whether the failure is caused by this PR's code, by infrastructure, or by billing. Infrastructure categories: `github_outage` (a GitHub Actions or API incident, 5xx answers from GitHub; check https://www.githubstatus.com/ and its history for an overlapping incident — an unavailable status page is unknown, not proof), `runner_unavailable` (the job never acquired a runner, or lost communication with the server), `network` (connection, DNS, download or registry timeouts and resets inside a job), `external_service` (a third-party service the pipeline uses answered an outage). Billing categories: `spending_limit`, `payment_failed` (GitHub says the job was not started because of the spending limit or a failed payment). A code failure: fix it as described below. Any other verdict: do NOT change, commit or push anything; write `.autop/ci_verdict.json` as `{"cause": "infrastructure" | "billing", "category": "<one of the six>", "evidence": "<at most 600 characters: the decisive log lines, and the incident for an outage>", "checks": ["<failing check names>"]}` and stop. Never work around a billing problem. When in doubt, it is a code failure. The file is runner scratch: never commit it.

## Verdict file (agent → runner, worktree-local)

`<worktree>/.autop/ci_verdict.json`: a JSON object with the four fields above. The runner removes any existing file before the agent starts (`ci_verdict.clear`) and reads then removes it after the run (`ci_verdict.read`). `.autop/` is runner-generated scratch (`gitops.RUNNER_GENERATED_ROOT_DIRS`) and is never committed by the agent.
