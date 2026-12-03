# Decisions — 045 Review arbitration

Dated, with the rejected alternative. Rests on the invariants "deterministic on
the plane, LLM on the runner" and "PostgreSQL is the only runtime-state
authority", on C15 (a decline is never approval), C34 (the next pre-review
judges a decline), C44 (a plane protocol bump never waits for a runner issue;
both halves in one change set), C48 (a maintainer's reviewer mention resumes
the review with the note), C50 (bounded pre-review rounds), C55 (no pre-review
on an approved head) and spec 040 (the round cap hands the draft to review).

## F045-1 — The decider is the reviewer's model in a fresh session, as a job

2026-10-11, operator answer (survey: "Arbiter").

A `review_arbitration` job runs on a runner on the same route as the reviewer
that raised the finding (`pre_review` route for a draft, `pr_review` route
for a ready PR), in a new session seeded with the finding, the coder's
rationale, the pinned spec and the diff. The plane computes no verdict and
runs no model: it triggers, gates, revalidates, posts and drives the
follow-up.

**Rejected**: asking the coder's model (the party whose decline is judged);
a plane-side heuristic (no "decider" without a model, and the invariant
forbids model calls on the plane); a third configured route for arbitration
(one more routing knob for a role the reviewer's route already defines; the
operator chose the reviewer's model).

## F045-2 — The ruling is posted once as Autop Reviewer, through the verdict poster

2026-10-11, inferred by the author (the survey asked for a justified choice); confirmed by the operator on 2026-10-11 (report review, answer 2).

The ruling is a judgment produced on the review side about the review side's
own finding: posting it as the Reviewer App keeps the PR thread readable as
reviewer → coder → reviewer (fresh session) → reviewer verdict, and a reader
sees the dismissal next to the review it dismisses. The post goes through
`atc/verdicts.py` like a verdict: `VerdictStore.begin` confirms the live lease
and epoch, the installations and the repository, claims the `review_posts`
row, and the job marker reconciles an interrupted post. The follow-up actions
(forced review, pre-review, repair round, escalation) are planned by the
settler and executed as Autop ATC, as every plane follow-up is.

**Rejected**: an Autop ATC `comment` outbox action (simpler, but it would read
as a plane policy decision, and the ATC identity is the one that posts holds
and hand-offs — a ruling is not a hold); a formal review event by the Reviewer
App (a `COMMENT` review carries no verdict and would confuse the continuity
reader; an `APPROVE` would be the plane approving, which the invariant and C15
forbid).

## F045-3 — One arbitration per decline; one ruling per finding; never twice at a head

2026-10-11, operator answer ("at most one arbitration per finding per head"),
widened by the author to one job per decline.

A pre-review repair declines every forwarded blocker with one rationale, and
a `NO_CHANGE:` reply answers one review: the dispute is the set of declined
findings. One job rules on each of them separately (per-finding rulings in one
structured answer). Findings are identified by a fingerprint of their
normalised text; a fingerprint already ruled at the head is excluded from a
later job at that head. The job's idempotency key is the PR, the head and the
sorted fingerprints.

**Rejected**: one job per finding (N model calls for one shared rationale;
the reviewer's own findings often share one cause); keying by review id
(a pre-review posts no review; the head is what the ruling binds to).

## F045-4 — At most two arbitrations per head; more than ten findings go to a person

2026-10-11, inferred by the author; confirmed by the operator on 2026-10-11 (report review, answer 3).

Per-finding uniqueness alone does not bound the loop: a reviewer that words a
new finding each round at an unchanged head would buy an arbitration each
time. The counter `arbitration:{repo}#{pr}` counts arbitrations created at the
evidence head (reset when the head changes); the third at one head is a
`needs-human` hand-off (`review-arbitration-cap`). A dispute of more than ten
distinct BLOCKING findings is not a judgment call for a model but a broken
round: the settle hands it to a person (`review-arbitration-too-many-findings`).

**Rejected**: no per-head cap (unbounded in theory); arbitrating the first ten
and leaving the rest (a partial ruling is not binding and complicates the
declined-again rule).

## F045-5 — A posted ruling vouches once for the draft's per-head attempts

2026-10-11, inferred, stated for veto.

The follow-up pre-review of an arbitrated draft must be able to run: when the
dispute arose on the head's second attempt the per-head cap would stop it and
the ruling would be lost. A posted ruling resets the per-head attempt counter
(`pre_review:{repo}#{pr}`) exactly as a C48 vouch does, bounded by F045-4 to
two resets per head. It never resets the C50 round counter (rounds count
pushed repairs; a decline pushes nothing), never touches the approved-head
(C55) or readied-head (spec 040) marks, and never changes the final review's
`MAX_REVIEW_ATTEMPTS` or the terminal tuple (the forced follow-up review
bypasses the count as every forced review does).

**Rejected**: exempting the follow-up pre-review from the gate by a packet
flag (the sweep's own pick of the same head would still hit the cap, and the
ruling anchor must reach whichever pre-review runs — F045-6); resetting both
counters (a ruling is not a person vouching for six more rounds).

## F045-6 — Rulings live in plane state keyed by head; the builders read them

2026-10-11, inferred, to close a race.

The sweep's stranded-draft rule and the arbitration's own follow-up can both
build a `pre_review` for the ruled head; whichever is built first must carry
the ruling. So the ruling is recorded in `retry_state` evidence
(`arbitration:{repo}#{pr}`: head and per-fingerprint rulings) in the settle
transaction, and `build_pre_review_job` appends the `=== ARBITRATION RULING ON
THIS HEAD ===` anchor (and the repair's upheld paragraph) whenever the
evidence head equals the PR head, as it already appends the C34 decline
anchor. The `address_review` builder reads the same evidence for the upheld
feedback. The forced `pr_review` follow-up carries the ruling as the enqueue
spec's `note` (no competing builder of forced reviews exists). While an
arbitration is live for a head, the `pre_review` gate skips a build for that
head, so the two never run a reviewer at once.

**Rejected**: passing the ruling only in the follow-up's enqueue spec (lost
when the sweep builds first); a new wire field on `pre_review` or `pr_review`
packets (the `anchors` / `operator_note` / `feedback` fields already carry
plane-authored, bounded context; a new field would raise those kinds'
`min_protocol` for no added information).

## F045-7 — A failed arbitration hands the PR to a person

2026-10-11, inferred by the author; confirmed by the operator on 2026-10-11 (report review, answer 1).

A runner failure without a ruling (after the runner's one format retry) or a
ruling the plane rejects leaves the dispute undecided. "Ambiguity escalates to
a human": the settle escalates `review-arbitration-failed` with `needs-human`
and the designated reviewer, instead of silently falling back to today's loop
(the next pre-review per C34, or a ready PR that waits unseen). A provider
login fault is the runner's, not the work's, and settles as spec 029 does.

**Rejected**: retrying the arbitration on the next sweep (there is no sweep
rule for ready PRs; a second model run after an invalid answer is more of the
same); treating no ruling as "uphold" or "overrule" (a default is a plane
verdict).

## F045-8 — The arbiter's evidence: spec block, findings, rationale, bounded diff

2026-10-11, inferred.

The arbiter sees exactly what the reviewer saw plus the dispute: the pinned
spec block (story, requirements, constitution, the coder's compliance table as
a claim), the disputed findings by id, the coder's decline rationale framed as
evidence, and the diff — the whole diff when it fits the runtime-safe limit,
else the `diff --git` sections of the files the findings name, clipped with
the marker when even that overflows. The diff is read with the read-only job
token by the runner (the plane never reads a diff); the decline and the
reasons are redacted and bounded on both sides. The grounding rule in the
instructions names what decides a dispute: the pinned story's scope and tasks
(a finding about work the tasks assign to another repository or story is
overruled), its FR/SC and the constitution (a real violation in this diff is
upheld), never the coder's or the reviewer's authority.

**Rejected**: a tool-free analyst with the diff shipped in the packet (the
plane would have to read and store a diff; packets are bounded); giving the
arbiter repository tools (a fresh session with tools could edit; the ruling
needs reading only, like a review).

## F045-9 — The follow-up reuses existing job kinds and their existing notes

2026-10-11, inferred.

Overrule on a ready PR → a forced `pr_review` whose `operator_note` is the
ruling note (the runner frames it as the existing `=== OPERATOR NOTE ===`
context; the note's own heading "ARBITRATION RULING … binding on the findings
it names; review everything else on its merits" says what it is). Overrule on
a draft → a `pre_review` with the ruling anchor (F045-6). Uphold on a ready
PR → an `address_review` of the same Reviewer App review (its logical key is
reusable after the previous round, `followups._REPLACE_TERMINAL`) whose
feedback is the upheld findings plus the ruling note. Uphold on a draft → a
`pre_review` whose repair prompt says a decline is not an acceptable outcome
for the upheld findings. A second decline of an upheld finding, or a decline
of findings all already ruled at the head, is a `needs-human` hand-off
(`review-arbitration-declined-again`) with the PR-review terminal tuple set
for a ready PR, so the Reviewer App's feedback on that head cannot restart
the loop.

**Rejected**: a dedicated "repair" job kind for upheld findings (the repair
paths exist: the pre-review's fix run and `address_review`); a new runner
block for the ruling in review packets (see F045-6); letting the reviewer
re-review an upheld dispute first (the coder, not the reviewer, has the next
move).

## F045-10 — Protocol 22, both sides, release atc before runner

2026-10-11. `PROTOCOL_MAX` is 19 on both `main`s; spec 028 reserves 20 and 21
and spec 042's epic branch uses 20. This feature takes 22
(`REVIEW_ARBITRATION = 22`), bumped in US1 (atc) and US2 (runner) of the same
epic, released atc → runner (C44: the plane bump never waits; the job carries
`min_protocol: 22`, so a 19–21 runner is never offered it and the queue shows
it waiting). If 22 is taken on either `main` first, the next free value is
used on both sides and recorded here.

**Rejected**: bumping only when the runner lands (the plane must refuse to
offer the job to an older runner from the first deploy).

## F045-11 — The console filter entry is its own P3 story

2026-10-11, operator-confirmed (report review, answer 4).

The one-line `review_arbitration` entry in the Jobs page's Kind filter is
filed as the epic's fourth story in `autop-dev/web` (US4, P3) rather than
dropped or folded into a plane story: a story changes one repository, and
the console release is independent of the plane and runner releases.

**Rejected**: dropping the entry (rulings would be findable only by scrolling
the unfiltered list); carrying it in an atc story (a PR cannot span repositories).

## 2026-10-11 — Filed

Spec pinned at control `041b6c0bc4dfb3005e236f852f60398d17030008`. Epic
autop-dev/atc#186 (P1, feature) on board autop-dev/1 with Status=Todo and
the integration branch `epic/045-review-arbitration` created from `main` in
atc (`0550d6d`), runner (`9281bbd`) and web (`a4bacf0`). Stories: US1
autop-dev/atc#187 (P1, foundational); US2 autop-dev/runner#89 (P1, blocked by
atc#187); US3 autop-dev/atc#188 (P1, blocked by atc#187); US4
autop-dev/web#112 (P3). Evidence for the current behaviour: atc `main`
`24cd90b` `flows/outcomes_pr.py` 42–146 and 154–235, `flows/gates.py`
274–339, `verdicts.py` 81–556; runner `main` `9281bbd`
`executor/review_completion.py` 106–270, `executor/pre_review_outcome.py`
178–266; autop-dev/atc#179's reviews and comments of 2026-10-11.
