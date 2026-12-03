# Implementation Plan: Hand a draft to review at the pre-review round cap

**Branch**: `040-pre-review-cap-ready` (spec identifier) | **Date**: 2026-10-10 | **Spec**: [spec.md](spec.md)
**Input**: spec.md and the constitution.

## Summary

One story in `autop-dev/atc`, filed as one plain issue. The pre-review gate's round-cap branch stops escalating `needs-human` and instead plans the hand-off an approved draft gets: a plane comment for the reviewers that quotes the Reviewer App's latest BLOCKING findings, the existing `ready` action, the linked issue's Ready for Review card move and a human reviewer request (configured obligatory reviewers, else the automerge target's designated human, on `epic/*` bases too). The gate resets both pre-review counters and marks the head as readied so a same-head pick is skipped. The job is recorded `skipped`. No wire, schema, configuration, label or console change.

## Technical Context

**Language/Version**: Python 3.13 (atc)
**Primary Dependencies**: none added
**Storage**: the existing `retry_state` rows (counters and evidence); no migration
**Testing**: `.venv/bin/pytest -v` with the disposable PostgreSQL store and the fake GitHub (`tests/test_pre_review_retry.py` harness: `pre`, `_repair_rounds`, `_create`, `_comments`, `_counter`; `tests/test_review_requests.py` for explanations)
**Target Platform**: the control plane (deployed from `main` by the CI exception)
**Project Type**: single repository
**Constraints**: C19 (no human request on a draft), spec 011 (explanation before request), C15 (a cap is not an approval), spec 007 (native link before ready), bounded loops, redaction of quoted text, `actions.py` already at 962 lines (new executor logic goes in a new module)
**Scale/Scope**: one new module, three edited modules, two edited test files

## Constitution Check

- Tenancy: every counter and evidence call takes the job's workspace and project (`counters.*`); the planned actions carry the job's `repo_id`; no new query path.
- Credentials: the comment quotes text already on GitHub (the Reviewer App's review), redacted and bounded before posting; nothing from the packet or config reaches the comment beyond the round count.
- Fenced mutations: the `ready` action keeps its `claim_current` check and its head/hold/link checks; the reviewer request stays behind `request_reviewers`'s live re-read; the gate's decision, job row, counter reset, evidence write and action plan commit in the gate's one transaction (as every gate stop does).
- Protocol: no wire message changes; the runner is untouched.
- Core semantics: the round cap's *effect* changes from a human hold to a hand-off to review (C50 narrowed) and C28's epic-base exemption is narrowed for this hand-off; both recorded in this feature's DECISIONS.md. `MAX_PRE_REVIEW_ROUNDS`, the per-head cap, the final review's caps and the approval path are unchanged.
- Review hazards named for the reviewer: a `ready` without the issue's holds or native link; a reviewer request that could run on a draft (ordering inside the group, and `request_reviewers`'s own re-read); a second hand-off comment on the same head (the readied mark); recording the cap as an approval (`approved` evidence or a `success` status); an unbounded or unredacted quote; a Markdown fence broken by backticks inside the findings.

## Project Structure

### Documentation (this feature)

```text
specs/040-pre-review-cap-ready/
├── spec.md
├── plan.md
├── tasks.md
├── analysis.md
├── DECISIONS.md
└── checklists/
    ├── requirements.md
    └── autop-readiness.md
```

### Source Code (atc, `main` at `8cd7586` at the time of writing)

```text
atc/flows/gates.py            # _pre_review (242–297): the round-cap branch (269–281); approval helpers (193–221)
atc/flows/pre_review_cap.py   # NEW: hand-off planner, readied-head helpers' notes, blocker quote builder
atc/actions.py                # _comment (281–300), _reviewers (456–502), _designated_reviewer (374–390)
atc/github/issues.py          # ReviewReason (255), obligatory_reason (302), escalation_reason (318), request_reviewers (403)
atc/flows/outcomes.py         # MAX_PRE_REVIEW_ROUNDS (53); Plan.add / Plan.escalate (120–184) — read only
atc/flows/outcomes_pr.py      # pre_review settler (146–224): the approval path being mirrored — read only
atc/flows/review_context.py   # latest_reviewer_verdict (544), PRIOR_CONTEXT_MAX_BYTES (44) — read only
atc/flows/rubric.py           # blocking_only (91), clip (367) — read only
atc/redact.py                 # redact_text (41) — read only
tests/test_pre_review_retry.py  # round-cap tests (692–719) rewritten; new hand-off tests
tests/test_review_requests.py   # explanation for the new reason
```

## Design

### The gate (`atc/flows/gates.py`)

1. Next to `record_pre_review_approval` / `pre_review_approved_head`, add `record_pre_review_readied(conn, job, head)` (after `reset_pre_review`, `counters.set_evidence(... pre_review_key(job), {"readied": head})`) and `pre_review_readied_head(conn, ws, pid, repo, number)` reading `evidence.get("readied")`. Both mirror the approval helpers: a new head's claim (`record_pre_review_head`), a person's `needs-human` removal (`reset_pre_review`) or a later approval rewrites or deletes the row, so the mark never outlives its head.
2. In `_pre_review`, after the approved-head skip and before the rounds read: `if head and pre_review_readied_head(...) == head: return Stop("skipped", pre_review_cap.ALREADY_HANDED_NOTE), plan`.
3. Replace the round-cap branch (lines 269–281): when `rounds >= MAX_PRE_REVIEW_ROUNDS`: if `not head`, `return Stop("skipped", pre_review_cap.UNREADABLE_HEAD_NOTE), plan` (plan nothing; the next sweep re-reads); else `pre_review_cap.plan_handoff(plan, job, rounds)`, `reset_pre_review(conn, ws, pid, job.repo, job.number)`, `record_pre_review_readied(conn, job, head)`, `return Stop("skipped", pre_review_cap.HANDOFF_NOTE), plan`. `PRE_REVIEW_ROUND_CAP_NOTE` is replaced by the new notes (its only user is the rewritten test). The per-head branch below it is untouched.

### The planner and the quote (`atc/flows/pre_review_cap.py`, new)

```python
POLICY = "pre-review-round-cap"
HANDOFF_NOTE = "pre-review round cap: handed to review"
ALREADY_HANDED_NOTE = "pre-review round cap already handed this head to review"
UNREADABLE_HEAD_NOTE = "pre-review round cap: PR head unreadable"

def plan_handoff(plan: Plan, job: Job, rounds: int) -> None:
    # comment → ready → card → reviewers, one group, in this order (C19, spec 011)
    issue = job.packet.get("issue")
    plan.add("comment", "round-cap-comment", body=handoff_body(rounds), quote_reviewer_blockers=True)
    plan.add("ready", "round-cap-ready", **({"issue": int(issue)} if issue else {}))
    if issue:
        plan.add("card", "round-cap-card", int(issue), to="Ready for Review", **{"from": ["In Progress"]})
    config = projectconfig.parse(job.config)[0]
    plan.add("reviewers", "round-cap-reviewers", reviewers=config.reviewers_for(job.repo),
             designated_fallback=True, reason=POLICY, rounds=rounds)

def handoff_body(rounds: int) -> str: ...   # FR-003 text; no mention, no secret, no packet data beyond `rounds`

def blocker_quote(client, token, repo, number, reviewer_bot) -> str:
    reviews = pulls.reviews(client, token, repo, number)
    verdict = rc.latest_reviewer_verdict(reviews, reviewer_bot, None)
    lines = rubric.blocking_only(verdict.findings) if verdict else ""
    if not lines:
        return NO_FINDINGS_LINE   # "No BLOCKING findings could be quoted from the Reviewer App's latest review."
    text = rubric.clip(redact_text(lines, max_len=rc.PRIOR_CONTEXT_MAX_BYTES + 1), rc.PRIOR_CONTEXT_MAX_BYTES)
    fence = "`" * max(4, longest_backtick_run(text) + 1)
    return f"{fence}text\n{text}\n{fence}"
```

`handoff_body` says: Autop stopped pre-reviewing after `rounds` review-and-repair rounds without an approval; the PR is now marked ready for review and the human reviewers are requested; the latest pre-review's BLOCKING findings follow for the reviewer; to get another bounded pre-review sequence, convert the PR to a draft and push a new commit. The `Plan.add` names (`round-cap-*`) make the dedup keys distinct from any other action of the job.

### The executor (`atc/actions.py`)

1. `_comment`: when `a.payload.get("quote_reviewer_blockers")`, append `"\n\n" + pre_review_cap.blocker_quote(ctx.svc.github, ctx.token, ctx.repo, a.number, f"{ctx.svc.apps['reviewer'].slug}[bot]")` to the body before the marker. The reconcile-by-marker path is unchanged, so an interrupted post never lands twice.
2. `_reviewers`: before the "no reviewers configured" return, when `a.payload.get("designated_fallback")` and the list is empty, resolve `_designated_reviewer(ctx, a.number)` and use it when non-empty. Choose the reason: `issues.round_cap_reason(int(p["rounds"]))` when `p.get("reason") == pre_review_cap.POLICY`, else today's `issues.obligatory_reason(verified)`. The cap payload carries no `skip_epic_base`, so the existing epic-base return and the approved-head check do not run; `request_reviewers` still re-reads the PR and returns `False` on a draft, which the handler turns into today's `_Skip("PR is not open and ready for review")`.

### The reason (`atc/github/issues.py`)

`round_cap_reason(rounds: int) -> ReviewReason` with key `pre-review-round-cap`, text "Autop stopped pre-reviewing this PR after {rounds} review-and-repair rounds without an approval and marked it ready for review; the latest BLOCKING findings are quoted in Autop's comment above." and action "Review the current head, then approve or request changes." Its identity (repo, PR, head, key, recipients) keeps spec 011's one explanation per request; a later approval's routine request uses `obligatory` and posts its own explanation.

### Tests (`tests/test_pre_review_retry.py`, `tests/test_review_requests.py`)

Rewrite `test_endless_repair_rounds_hand_the_draft_to_a_person` as the hand-off (S1, S2): state `skipped` and `HANDOFF_NOTE`; the fake PR is no longer a draft, has no `needs-human` label; the escalations table has no `pre-review-round-cap` row; the newest Autop comment names the round count, "ready for review" and contains the fenced quote of the fake Reviewer App review's BLOCKING lines; the obligatory reviewer is in the fake's requested reviewers with an explanation whose key is `pre-review-round-cap`; the issue's card is Ready for Review; both counters are reset and the evidence is `{"readied": head}`. Add: designated-human fallback and no-reviewer case (S3); `epic/` base requested (S4); held issue skips `ready` and the rest (S5); same-head second pick skipped with `ALREADY_HANDED_NOTE` (S6); re-draft with a new head starts round one (S7); no `approved` evidence and no `success` pre-review status (S8); mention/tag/oversized findings quoted inert and clipped, and no-findings wording (S9); per-head cap unchanged (S10, the existing test stays); unreadable head plans nothing (edge case). `test_rounds_below_the_cap_keep_reviewing` stays. In `test_review_requests.py`, one test that the round-cap explanation names the head, the recipients and the reason text, and that its identity differs from the obligatory one on the same head.

### Contract Changes

None. No API response, protocol range, configuration key, label, board field or table changes. The `comment` and `reviewers` action payloads gain optional keys read only by their own handlers (`quote_reviewer_blockers`; `designated_fallback`, `reason`, `rounds`); rows planned before the deployment have none of them and behave as today. The job note strings for the cap change (`skipped` with the three notes above instead of `needs_human`).

## Verification and Runtime

Required gates (atc): `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `.venv/bin/pytest -v` with the disposable PostgreSQL, `docker compose -f deploy/compose.yml --env-file deploy/.env --profile prod config -q`, the secret-canary suite (part of pytest). Observed runtime: the atc CI workflow on `main` (lint, tests, then deploy) took 11–15 minutes on each of the last five completed runs between 2026-10-08 and 2026-10-10; a PR run without the deploy step is shorter. The change is one gate branch, one small module, two handler edits and one reason; implementation, review and publication fit the job deadline with headroom; no gate is skipped and no timeout is raised. A push to `main` deploys the plane through the existing CI exception: the PR must say so.

## Complexity Tracking

None.
