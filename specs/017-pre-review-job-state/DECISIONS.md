# Decisions: Pre-review job state reports the run, not the gate

## 2026-10-07 — A pre-review job's state is the run's outcome; the draft and its commit status carry the gate

A `pre_review` job whose runner reported a complete run (`result: "verdict"`, any verdict, with or without a completed repair) ends `succeeded`. Whether the head passed the gate is carried, as before, by the draft staying a draft, the `withheld` post record and the `pre_review` commit status (`failure` without a push, `pending` with one), plus a job note that names the reason. The ported mapping ended every withheld verdict `failed` (and a completed pushed repair `failed` with the retry note), which put normal repair cycles under the console's "Needs attention" filter and into retrospective evidence. Under C15 a changes-requested pre-review followed by a repair is the expected happy path, so reporting it as a failure is a porting artefact; the core's `succeeded`/`failed`/`retrying` naming for this stage predates draft-first review and is not a semantic the plane preserves.

Rejected alternatives:

- Keep `failed` and relabel it in the console: the retrospective, the attempt row and any future consumer would still read a false failure.
- End withheld verdicts `skipped`, as `pr_review` does for holds: the reviewer ran and produced the verdict, and a repair may have pushed; `skipped` names a run that did not happen.
- Add a `withheld`/`retrying` job state: a state-enum, schema and console change for a label the note already carries; D80 chose `failed` + a pending status over a new state for the same reason.
- Flip the state only in the settler and leave the attempt `failed`: the job and attempt badges would disagree on the same run.

## 2026-10-07 — Withheld approvals keep today's `failed` state

An `APPROVE` whose publication is withheld because the head moved after the review, the PR closed or carries a hold, or the linked issue is held keeps ending `failed`. These are not what the operator reported, their right state (`skipped` as in `pr_review`, or `succeeded`) is a separate judgment, and keeping them unchanged holds the diff to two files. A follow-up may align them.

Rejected alternative: fold them into this change under a "job state = run outcome" rule. It would widen the scope into the hold and head-movement paths without a reported problem to anchor the tests.

## 2026-10-07 — Three fixed notes instead of the runner's free text

The job note and status description for a withheld changes-requested run are three plane-owned constants (`requested changes`, `repair declined`, `repair pushed; awaiting a fresh review`). They are testable, short enough for a commit status, and never carry agent text. The runner-failed retry keeps `pre-review repair incomplete — retryable`, which the retrospective reads to name the `retrying` incident.

Rejected alternative: pass the runner block's `note` through. It is agent-adjacent text (`fix run completed`) and would make the retro and console depend on runner wording.

## 2026-10-07 — Scope: atc only, one story

The runner already reports the run as `succeeded`; the console renders the recorded state and note. Estimated 13–36 changed production lines in two atc files (plus a comment); one P2 issue, no epic.

## Verification record

Authoring checks: one story with nine scenarios, nine FRs each mapped to a scenario, four success criteria, eight tasks, per-file ranges with a 36-line upper bound, both checklists complete. Evidence: `atc/verdicts.py` 85–151 and 450–502, `atc/flows/outcomes_pr.py` 137–205, `atc/store/leases.py` 503–526, `atc/flows/retro.py` 34–77, `atc/flows/gates.py` 167–221, `atc/flows/outcomes.py` 258–269, `runner/autop_runner/executor/pre_review.py` 381–663, `web/src/pages/Jobs.tsx` 10–15, and the tests in `test_verdicts.py`, `test_pre_review_retry.py`, `test_review_runtime.py`. Implementation and gates are future assigned work; gate runtime unknown.
