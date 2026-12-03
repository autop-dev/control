# Quickstart: Finalize files the defects it finds

## Implementers

- **US1 (atc)**: `python3.13 -m venv .venv && .venv/bin/pip install -q -r requirements.txt -r requirements-dev.txt`. Implement `atc/flows/epic_findings.py` from `contracts/findings.md` (V1–V11 and the fingerprint first; assert the worked example's literal and write it into the test as `FINGERPRINT_EXAMPLE`), then `settle`, the `_epic_finalize` hand-off and the rounds reset. Model: `atc/flows/human_followup_results.py`.
- **US2 (atc)**: implement `atc/epic_finding_task.py` from the contract's §Bug issue. Models: `atc/human_followup_task.py` (`_text`, `find`, fences), `atc/authoring_actions.py` (`_links`, `_card`, the body-line write). Register the kind in `atc/actions.py`.
- **US3 (atc)**: implement `atc/flows/findings_gate.py` from `atc/flows/deploy_gate.py`'s record half; reuse `deploy_gate.candidates`/`release_candidates` and the `status`/`release_status` executors; wire the sweep, `targetmerge.consider` and `intake_pr` as the deploy gate is wired; add the native read to `epic.open_blocker_labels`.
- **US4 (runner)**: `python3.13 -m venv .venv && .venv/bin/pip install -q -e ".[dev]"`. Parametrise `executor/ci_verdict.py`'s file helpers, implement `executor/epic_findings.py` (copy the atc `FINGERPRINT_EXAMPLE` literal into the test), then the prompt and the outcome branches in `executor/epic.py`. Snapshot today's finalize prompt before editing so the assertions change only where the spec says.

## After release (operator, not a story)

1. Nothing to configure. Watch the next epic whose finalize reproduces a defect: the job should end "blocked by N finding(s) — filing bugs", the bugs should appear as sub-issues of the epic, and any open sibling release PR should show `Autop / epic-findings` pending within a minute.
2. If a fourth round escalates, read the epic's open bugs and the `epic-findings-round-cap` comment, then remove `needs-human` to start a fresh sequence (rounds and finalize attempts reset together).
