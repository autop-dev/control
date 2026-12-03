<!-- Prepared 2026-10-11 for `autop issue add --board autop-dev/1 --repo autop-dev/atc --priority P1 --epic --title 'Review arbitration: a fresh reviewer session rules on declined BLOCKING findings' --body-file <this file> --spec autop-dev/control@<SHA>:specs/045-review-arbitration/spec.md#user-story-1`. -->
## Problem
When the Reviewer App requests changes and the coder declines the finding instead of fixing it, nobody decides. On a draft the pre-review repair posts a `DECLINE:` declaration; the plane records it (C34) and the next pre-review of the same head usually re-raises the finding until the per-head cap (`pre-review-head-attempt-cap`) hands the draft to a person. On a ready PR the `address_review` round posts a marked `NO_CHANGE:` reply; the plane consumes the review and nothing re-reviews the head, so the single `CHANGES_REQUESTED` review holds the merge indefinitely. Evidence: atc#179 (spec 042 US12, 2026-10-11) — one BLOCKING finding ("US12's runner half FR-061 is missing; constitution V same change set"), declined twice during pre-review and once as `NO_CHANGE:` on the ready PR citing spec 042 tasks.md T021 ("one PR per repository") and the atc → runner release order; checks green, merge state clean, held for seventy minutes until the operator posted a C48 maintainer ruling (`@autop-reviewer … overruled`), after which the forced review approved with "DECLINE ACCEPTED". The dispute was answerable from the pinned spec and constitution; the plane had no decider.

**Outcome.** On the first coder decline of a BLOCKING finding at a head — in both loops — the plane queues one `review_arbitration` job: a **fresh session of the reviewer's model** (the reviewer's own route) rules on each disputed finding, grounded in the pinned spec, the constitution, the finding, the coder's rationale and the diff. The plane revalidates the ruling (bound to repository, PR, head and the exact finding set), posts it once as **Autop Reviewer**, records it per head, and drives the consequence: **Overrule** → the reviewer re-reviews the head with the ruling (a forced review on a ready PR, a pre-review with the ruling anchor on a draft) and approves unless other blockers remain; **Uphold** → the coder must fix (an `address_review` with the upheld findings on a ready PR, a pre-review whose repair may not decline them on a draft); a **second decline** of an upheld finding, a decline of findings all already ruled, a failed arbitration, more than ten findings or a third dispute at one head → `needs-human`. At most one arbitration per finding per head, two per head.

## Type / Priority
feature · P1

## Affected repo(s)
autop-dev/atc (primary), autop-dev/runner, autop-dev/web

## Shared contract / architecture
- **Protocol 22** (`REVIEW_ARBITRATION = 22`, `PROTOCOL_MAX` 19 → 22 on both sides; 20 and 21 are spec 028's; if 22 is taken on either `main` first, the next free value on both sides, recorded in control DECISIONS.md F045-10). The job carries `min_protocol: 22`, so a 16–21 runner is never offered it (C44).
- **Job kind `review_arbitration`** (non-mutating, the reviewer's route for the stage). Packet: `{pr: {number, head_sha, branch, base}, stage: "pre_review"|"pr_review", issue, findings: [{id: "F1", text}], decline: {reason, author, source}, review_id, anchors: [spec block], files, focus_files, limits, route, prompt_append, min_protocol: 22}`. Outcome: `{arbitration: {repo, pr, head_sha, rulings: [{id, ruling: "OVERRULE"|"UPHOLD", reason}]}, reviewer_healthy}`, or an effect-free failure `{note, head_moved, …}`. Idempotency key `review_arbitration:{repo_id}#{pr}@{head}:{sorted finding fingerprints}`.
- **Trigger** (plane settle → `enqueue` outbox action → `followups.build`): `pre_review` with `fix.ok && fix.declined`; `address_review` bot round with `completion.effect == "reply"` on the built head. Payload `{kind, repo_id, number, head_sha, stage, findings, issue, review_id, reply_id, reply_kind}`.
- **Ruling evidence** (`retry_state` key `arbitration:{repo}#{pr}`): `attempts` = arbitrations at the evidence head (cap 2); `evidence = {head, rulings: {fingerprint: {ruling, finding, reason, job_id}}}`; reset with the head. The `pre_review` and `address_review` builders read it to carry the ruling (anchor `=== ARBITRATION RULING ON THIS HEAD ===`, repair paragraph, upheld feedback); the forced `pr_review` carries it as `operator_note` beginning "ARBITRATION RULING". No new wire field on existing kinds.
- **Posting** through the verdict poster (`VerdictStore.begin`, `review_posts`, job-marker reconcile) as Autop Reviewer; follow-ups and escalations as Autop ATC. Policy ids: `review-arbitration-cap`, `review-arbitration-too-many-findings`, `review-arbitration-failed`, `review-arbitration-declined-again`.
- **Caps**: a posted ruling resets the per-head pre-review attempt counter once (never the C50 round counter, the C55 approved-head or spec 040 readied-head marks, or the final review's caps); a declined-again hand-off on a ready PR sets the PR-review terminal tuple. Credential boundaries unchanged: no token, transcript or raw comment in packets, prompts, reports or the comment; rationale and reasons redacted and bounded.

## Rollout / compatibility
Backwards compatible, additive, behind protocol 22 bumped in US1 (atc) and US2 (runner) of this epic. No migration, configuration key, label or board field. **Release order atc → runner → web**: the plane must gate the kind on `min_protocol` before a runner announces 22; the runner release publishes a version under C40 (its release PR says so); the console change is independent.

## Ordering
US1 (atc, foundation) → US2 (runner, after US1) and US3 (atc, after US1); US4 (web) independent.

## Sub-issues (one per story; repo, deliverable, code budget each ≤ 300)
- [ ] US1 — The plane detects a coder's decline and queues the arbitration job (protocol 22 on the plane) — `autop-dev/atc` — ≤ 223 lines — foundational
- [ ] US2 — The runner arbitrates in a fresh reviewer-route session (protocol 22 on the runner) — `autop-dev/runner` — ≤ 193 lines — after US1
- [ ] US3 — The ruling is revalidated, posted as Autop Reviewer and enforced (overrule → re-review, uphold → repair, second decline → needs-human) — `autop-dev/atc` — ≤ 249 lines — after US1
- [ ] US4 — The console's Jobs Kind filter lists `review_arbitration` — `autop-dev/web` — ≤ 1 line — independent

## Spec
Control `specs/045-review-arbitration/` — spec.md (US1–US4, FR-001…FR-018, SC-001…SC-005), plan.md, tasks.md, analysis.md, DECISIONS.md F045-1…F045-11, checklists/.

## Backwards compatibility
Backwards compatible (see Rollout).

## Depends on
none

Integration branch: epic/045-review-arbitration
Integration repositories: atc, runner, web
Release order: atc → runner → web

## Links
- Control spec: `specs/045-review-arbitration/` (pinned SHA on every sub-issue)
- Evidence: autop-dev/atc#179 (reviews and comments of 2026-10-11, 10:16–11:57 UTC); control DECISIONS.md C34, C44, C48, C50, C55; spec 040

## Out of scope / notes
A third routing knob for the arbiter (it uses the reviewer's route); more than one arbitration round per finding; arbitrating SHOULD/NIT findings or human reviewers' comments; a dedicated repair job kind; new wire fields on `pre_review`/`pr_review`/`address_review` packets; console detail rendering beyond the generic job outcome; changes to C50's round cap, C55, spec 040 or the final review's caps; the spec 028 / 042 protocol-number overlap (20) — not this feature's to resolve.
