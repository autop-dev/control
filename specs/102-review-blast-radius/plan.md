# Implementation Plan: Final PR review catches production hazards outside the spec and the diff

**Spec**: [spec.md](spec.md) · **Decisions**: [DECISIONS.md](DECISIONS.md)
**Read against**: atc `0413f68`, runner `1b60cb1`. Line numbers are hints at
those commits, not contracts.

**Delivery**: an epic with three independent stories, one PR each.

| Story | Repo | Depends on |
|---|---|---|
| US1 blast-radius pass, spec-defect grading, Notes as claims, record | runner | — |
| US2 spec-defect hold | atc | — |
| US3 full-diff re-review after a substantial change | atc | — |

`autop-dev/atc` is an integration repository (`epic/102-review-blast-radius`,
two stories). `autop-dev/runner` is a direct repository: its one story
targets `main` and blocks no story elsewhere. No wire message changes, so
there is no release order. Until atc releases US2, a spec-defect finding is
repaired like any other blocker (today's behaviour). An atc merge to `main`
deploys (D84/D90); a runner merge to `main` publishes only with a version
bump (C40). Each PR states its consequence.

## Summary

The runner's final feature review gains a spec-independent blast-radius pass
with a visible record, grades a production hazard BLOCKING even when the
spec mandates it (`(spec: defect)`), and treats the PR body's Notes and
self-review as claims. The plane holds a review with a BLOCKING spec-defect
finding for a person instead of starting a repair, and sends a commit range
to a re-review only while the change since the last full-diff review is
small and touches no restricted path. Pre-review, promotion review, the
shared rubric text, the verdict contract and the protocol are untouched.

## Technical Context

- atc: Python 3.13, FastAPI, psycopg 3, PostgreSQL 17, pytest, ruff.
- runner: Python 3.13, pytest, ruff; tests fake the provider CLI and assert
  prompt text, decisions and argv.
- No migration, no config key, no protocol change, no new stored state: the
  hold is carried by a marker in the posted review body, and the last
  full-diff review is read from existing review bodies.
- `runner/autop_runner/executor/review.py` (861 lines), atc
  `flows/review_context.py` (955), `flows/intake_pr.py` (915) and
  `verdicts.py` (741) are at or over the ~800-line guideline: new logic goes
  into the new modules named below, and the existing files get call sites
  only.

## Constitution Check

- **Tenancy (I)**: no new store path or query. ✅
- **Credentials (II)**: prompt text and review bodies only; the hold notice
  and reason are receiver-owned prose with no secret or path from the job. ✅
- **Fencing (III)**: the reviewer request and the review post stay on the
  existing verdict-settle path with its checks; a refused repair creates no
  GitHub mutation. ✅
- **Bounded execution (IV)**: the pass runs inside the existing read-only
  review guards and turn limit; an unfinished pass is visible in the
  record. ✅
- **Versioned contracts (V)**: no wire change. The final-review prompt
  diverges from the core's; recorded in DECISIONS.md. ✅
- **Self-development (VI)**: Autop's own PRs are reviewed by this code after
  release; tests use fake CLIs and the fake GitHub. ✅
- **Deterministic plane**: US2 reads the verdict text; US3 reads GitHub
  compare metadata. Neither reads repository code. ✅

## US1 — runner: blast-radius pass, spec-defect grading, Notes as claims

1. **New module** `autop_runner/executor/review_blast.py`. Constants:
   - `RECORD_PREFIX = "BLAST-RADIUS:"`
   - `NOT_RECORDED = "BLAST-RADIUS: not recorded by the reviewer"`
   - `INSTRUCTIONS`, exactly this text (one paragraph, single spaces):

     > After the spec check, do a blast-radius pass that ignores the spec.
     > For every table, column, function, remote call or message field whose
     > meaning this diff changes, search your checkout and any read-only
     > repositories listed below for every other writer, reader and caller,
     > including code the diff does not touch, and decide for each whether
     > it still behaves correctly. Then answer for the change shipped exactly
     > as specified: who is locked out, who gains access or a different
     > role, and what happens to data that already exists. A lockout, an
     > access or privilege change, data loss or broken existing data is
     > BLOCKING even when the pinned spec mandates the behaviour: end that
     > finding with `(spec: defect)` instead of another citation. Conformance
     > to the spec is never a defence, and a re-review that reports such a
     > finding NOT FIXED keeps the `(spec: defect)` citation; report
     > DECLINE ACCEPTED for it only when the coder's status cites a
     > person's decision on the PR. Every item
     > under the PR body's Notes, and every follow-up, kept or declined
     > finding in its self-review, is the coder's claim, not accepted risk:
     > judge each one, and report a real hazard listed there as a finding of
     > the severity it deserves. After the findings, record the pass on
     > lines that start with `BLAST-RADIUS:` and are not list items: one per
     > changed surface, naming the other uses you checked, and one
     > `BLAST-RADIUS: not read — <what>` line for each consumer you could
     > not read (another repository, no checkout, the turn limit). Without a
     > checkout, limit the pass to the supplied diff and say so in such a
     > line.

   - `SCOPED`, exactly: "In a scoped re-review the blast-radius pass applies
     to what the reviewed range changes: a finding that a changed line
     causes in unchanged code is in bounds, located at the changed line."
   - `record_lines(body) -> list[str]`: the lines of `body` outside fenced
     code that start with `RECORD_PREFIX` (use `rubric._unfenced_lines`'s
     public wrapper if one exists, else iterate with the same fence rule).
   - `with_record(body, extra=()) -> str`: `body` plus any `extra` record
     lines not already in it; when the result has no record line, append
     `NOT_RECORDED` (after a blank line when `body` is non-empty).
2. **Instructions** (`executor/review.py` `review_instructions`, :77). Append
   `" " + review_blast.SCOPED` after the sentence ending "unchanged code is
   out of bounds." and insert `review_blast.INSTRUCTIONS + " "` immediately
   before the sentence starting "Never treat CI workflow files". The verdict
   contract (`rubric.rubric_for`) stays last and unchanged.
   `PRE_REVIEW_INSTRUCTIONS`, `RELEASE_REVIEW_INSTRUCTIONS` and
   `executor/rubric.py` are not edited; `pre_review_builtin.py` must not
   pick the new text up (S8 proves it).
3. **Record** (`executor/review.py` `compute_verdict`, the aggregation at
   :636-650). Only when `kind == "feature"`: for a single result,
   `body = review_blast.with_record(body)`; for several, keep the existing
   join of REQUEST_CHANGES chunks and pass the record lines of every chunk
   (approving ones included) as `extra`. An empty result list (the
   incomplete-partial branch) and promotion reviews are left as they are.
   The verdict is never changed here. `rubric.mark_resolved`, `has_gated`
   and `has_unparsed_severity` already ignore these lines because they are
   not list items.
4. **Tests** (`tests/test_review.py`, `tests/test_rubric.py`, new
   `tests/test_review_blast.py`): named in tasks.md.

## US2 — atc: spec-defect hold

1. **New module** `atc/flows/spec_defect.py`:
   - `MARKER = "<!-- autop-spec-defect-hold -->"`
   - `NOTICE`, exactly: "Autop spec-defect hold: the reviewer reports that
     the pinned spec mandates a production hazard, so automatic repair is
     paused. Reply on this PR with the decision and what the coder should
     do."
   - `blocking_defects(findings) -> int`: the number of
     `rubric.parse_findings` entries with severity `BLOCKING` whose text
     matches `\(spec:\s*defect\)\s*$` (case-insensitive). Lines the runner
     rewrote as `- Resolved: …` do not parse as findings, so they never
     count.
   - `held(review_body) -> bool`: `MARKER in review_body`.
   - `reason(count) -> issues.ReviewReason` with key `"spec-defect"`, text
     "Autop Reviewer reports that the pinned spec mandates a production
     hazard (N BLOCKING finding(s) cited `spec: defect`). Automatic repair
     is paused until a person decides.", action "Decide whether the spec or
     the change is right, then reply on this PR with the decision and what
     the coder should do."
2. **Verdict settle** (`atc/verdicts.py`, the body assembly before the
   restricted-path block, :470). When `verdict == "REQUEST_CHANGES"`, the
   PR class is not `promotion`, coverage is not partial-only (a partial
   review still counts its parsed findings) and
   `spec_defect.blocking_defects(body) > 0`:
   - prefix the body with `MARKER`, a newline, `NOTICE` and a blank line.
     Do this before the restricted-path prefix is added, so the policy
     marker stays the first line when both apply;
   - resolve humans as the restricted-path branch does
     (`config.reviewers_for(self.repo)`, else `mp.designated_human(...)`):
     factor that lookup into one private helper used by both branches;
   - when humans exist, call `pulls.request_reviewers(..., reason=
     spec_defect.reason(count), author=self.bots["atc"], head=self.sha)`.
     `GitHubUnavailable` propagates (settle is retried, as today). Any other
     `GitHubError`, a `False` return (PR not open and ready) or no humans:
     log one warning and continue. The review is still posted with the
     notice; the job does not fail. This differs from the restricted-path
     branch on purpose (spec US2 S8);
   - the hold applies on PRs into an epic integration branch too.
   - `Posted` gains `spec_defect_hold: bool = False`, set on this path and
     included in its detail dict beside `policy_hold`.
   The request's explanation is keyed by reason and head by the existing
   `issues._explain`, which gives S6's "one request per head".
3. **Refuse automatic repairs** (`atc/flows/pr_jobs.py`
   `build_address_review_job`, :225). When the job is built from a
   `review_id` whose author is the Reviewer App (not `source` `human`,
   `external` or `mention`), read that review's body where the builder
   already reads the review (add one `pulls.review` read if this branch has
   none) and, when `spec_defect.held(body)`, raise
   `Rejected("spec-defect hold — waiting for a person's decision")`. This
   is the single gated creation path (`followups.build`), so the webhook,
   sweep, retry and arbitration paths are all covered.
4. **Intake note** (`atc/flows/intake_pr.py`, the `review_id` branch before
   `w.job`, :360). When `login == reviewer` and `spec_defect.held(body)`:
   `w.note("spec-defect hold — waiting for a person's decision")` and
   return, without marking the review handled and without a refusal
   comment. A person's comment or review takes the existing branches and is
   not affected (S2). The intake check avoids a queued-then-refused job;
   the builder check is the guarantee.
5. **Tests** (`tests/test_verdicts.py`, `tests/test_review_feedback.py`,
   `tests/test_pr_jobs.py`, new `tests/test_spec_defect.py`): named in
   tasks.md.

## US3 — atc: full-diff re-review after a substantial change

1. **New module** `atc/flows/review_range.py`:
   - `FULL_SCOPE_LINE = "Reviewed scope: full PR diff."`;
     `rc.review_scope_body` (review_context.py :216) returns this constant
     instead of its own literal.
   - `MAX_DELTA_LINES = 100`.
   - `last_full_review_commit(reviews, reviewer_bot, continuity) -> str`:
     among the Reviewer App's reviews in `rc.REVIEW_VERDICT_STATES` whose
     body parses with `rc.parse_review_continuity` to a continuity equal to
     `continuity` and has a reviewed commit, and whose body contains
     `FULL_SCOPE_LINE` as a whole line, the reviewed commit of the newest by
     `submitted_at`; `""` when there is none or `continuity` is `None`.
   - `requires_full(comparison, restricted, skip_globs) -> bool`: `True`
     when the comparison's `status` is not `"ahead"`, `files` is not a list
     or has 300 or more entries, any entry lacks a string filename or
     integer `additions`/`deletions`, any filename is in
     `rc.restricted_files(names, restricted)`, or the sum of
     `additions + deletions` over files matching none of `skip_globs`
     (`fnmatch.fnmatchcase`, the matcher `rc.restricted_files` uses) exceeds
     `MAX_DELTA_LINES`. Otherwise `False`.
2. **Builder** (`atc/flows/review.py`, the `incremental` block, :331-345).
   Keep today's conditions. Before setting `incremental`:
   - `full = review_range.last_full_review_commit(reviews,
     reads.bots["reviewer"], continuity)`; empty → leave `incremental`
     `None`;
   - `since_full = delta` when `full == previous.commit`, else
     `pulls.compare(gh, token, reads.repo, full, sha)` (a `GitHubError` →
     leave `incremental` `None`);
   - `review_range.requires_full(since_full,
     mergepolicy.restricted_paths_for(config.automerge, reads.repo),
     config.review_skip_files)` → leave `incremental` `None`.
   The prior-findings anchor (`rc.prior_blockers_block`, :360) is appended
   whenever a previous verdict exists, so a full-diff re-review keeps it
   (S6); `forced` already skips the block (S7). The pre-review builder
   (:562) is not touched.
3. **Tests** (`tests/test_review_jobs.py`, new `tests/test_review_range.py`):
   named in tasks.md.

## Contract changes and consumers

- Final-review body: `BLAST-RADIUS:` lines (runner writes, people read; the
  plane passes them through).
- Finding citation `(spec: defect)` (runner prompt writes, atc
  `spec_defect.blocking_defects` reads).
- Review body marker `<!-- autop-spec-defect-hold -->` and notice (atc
  writes and reads).
- Human-review reason key `spec-defect` (atc `issues` explanation).
- Verdict settle detail `spec_defect_hold` (atc job detail; console shows
  job detail JSON as today).
- No config key, label, board field, schema or protocol change.

## After release (operator check, not a task)

SC-002: force a final re-review of the customer PR's first reviewed head on
a copy or fork and read whether the lockout is reported BLOCKING with
`(spec: defect)`. Review never blocks on it.
