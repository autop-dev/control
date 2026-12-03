# Decisions: Review approval gate per repository

## 2026-10-07 — The gate names one of the three existing severities; no MAJOR level

The operator asked for a Reviewer that withholds approval on "blocking and major" findings. The rubric has BLOCKING / SHOULD / NIT and the rule "approve unless a BLOCKING finding remains". The gate is the lowest severity that withholds approval: `blocking` (today, the default), `should` or `nit`.

Rejected alternative: adding a MAJOR severity between BLOCKING and SHOULD. It would change the rubric both copies, the parsers, every prompt that lists the severities, the coder's completion table contract and the public skills' wording, and the three existing levels already express "must fix", "should fix" and "style".

## 2026-10-07 — `review.approval_gate`, a string or a repository-keyed object; no console form

The gate lives in the project configuration's `review` block (the reviewer's own section, next to `skip_files`) as a string for the project or an object whose `*` entry is the project default and whose other keys are repository patterns with spec 014's matching (bare name within the organisation, `owner/repo`, globs, case-insensitive). Resolution prefers a matching key without glob characters, then the first matching glob key, then `*`, then `blocking`. Configurations without the key decide identically to today.

Rejected alternatives: a console form (the JSON editor already shows parser problems; a form is a separate web feature); a list of gate rules each carrying a `repos` filter as spec 014's automerge rules do (verbose for a scalar and harder to read than one object); a top-level key (separates the reviewer's settings).

## 2026-10-07 — Enforced on the plane, told to the runner; protocol 13 with `min_protocol` for non-default gates

The plane revalidates every pr_review report against the gate and never raises a verdict; it also classifies reviewer rounds and builds the round-2 anchor with the gate. The runner's reviewer prompt states the gate and each chunk's verdict follows it before aggregation, because the runner drops the bodies of approving chunks when it aggregates several and the plane could not recover their SHOULD/NIT findings. The `pr_review` packet gains `approval_gate`, the protocol range becomes 1..13 in both repositories, and a packet whose gate is not `blocking` sets `min_protocol: 13` so an older runner does not review a strict project with the lenient prompt; default-gate reviews stay claimable at 12.

Rejected alternatives: plane-only enforcement (misses multi-chunk findings; the prompt contradicts the posted verdict); carrying the gate in `prompt_append` (operator-owned free text, not a contract, and not applicable per chunk); `min_protocol` on every pr_review (would stall default-gate projects while the plane is ahead).

## 2026-10-07 — The gate does not apply to pre-review

C15's pre-review is the coder-side draft gate with bounded repair runs scoped to BLOCKING findings and a per-head attempt cap. The gate applies to the final Reviewer verdict and the address_review loop; a strict project still gets its SHOULD/NIT findings fixed, after the draft is ready.

Rejected alternative: gating pre-review too. It changes the repair contract, the attempt-cap semantics and the ready promotion in the same change; it can be a later spec if wanted.

## 2026-10-07 — An epic with one story per repository

The change spans atc and runner and the protocol bump must land in both. A job's publishing token reaches one repository (C38), so one cross-repo story cannot be delivered by a dispatched job. Two stories under `epic/018-review-approval-gate`: US1 atc (configuration, plane enforcement, packet, protocol 13; upper bound 141 lines, 11 tasks) and US2 runner (prompt, per-chunk gate, protocol 13; upper bound 88 lines, 9 tasks), US2 blocked by US1. Release order atc → runner (spec 012).

Rejected alternative: one story in atc naming the runner files. Within the 300-line budget combined, but undeliverable by a single dispatched job.

## Verification record

Authoring checks: two stories with fifteen scenarios, fourteen FRs each mapped to a scenario, four success criteria, twenty tasks, per-file ranges with upper bounds 141 and 88, both checklists complete. Evidence read on `autop-dev/atc` origin/main ac0e56e and `autop-dev/runner` origin/main ffc8a9b: `atc/projectconfig/policy.py` 37–60, `atc/projectconfig/__init__.py`, `atc/flows/mergepolicy.py` 123–180, `atc/flows/rubric.py` 19–95, `atc/verdicts.py` 267–518, `atc/flows/pr_jobs.py` 41–52 and 148–261, `atc/flows/review_context.py` 686–716, `atc/flows/review.py` 169–285, `atc/protocol.py`, `atc/store/leases.py` 138–146, `atc/flows/pending_queue.py` 115–120; `autop_runner/executor/rubric.py` 19–95, `autop_runner/executor/review.py` 62–176 and 221–515, `autop_runner/protocol.py`; the named test files in both repositories. Spec number 018: at authoring time origin/main held 001–015 and the local `control-016` checkout reserved 016 (`spec/016-outcome-markdown`, not yet pushed); 017 was taken on main by `pre-review-job-state` (555c0ad) before this spec was pushed, so it was renumbered from 017 to 018 before publication. Implementation and gates are future assigned work; gate runtime unknown.
