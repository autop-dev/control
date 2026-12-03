# Feature: Pre-review skips excluded files and reviews around an oversized one

**Feature branch:** `077-pre-review-oversized-files` · **Created:** 2026-11-16 · **Status:** ready to file
**Repositories:** `autop-dev/atc`, `autop-dev/runner`

## Problem

Pre-review (the draft-readiness gate, C15) splits a draft's diff into
whole-file chunks no larger than `limits.max_diff_bytes` (200,000 bytes).
When one file's patch alone is larger, `_pre_review_chunks` returns
"pre-review input exceeds the complete-file runtime-safe limit" before any
provider call. The plane records a `fail_open` failure, retries the same
head, and after two attempts holds the draft with `needs-human` and tells
the operator to push a new commit. That cannot help: the next commit still
carries the same file.

On `example-co/api#928` (2026-11-16, head `a0a687b5`) the epic story removing
the backend chat feature regenerated `grpc/admin/admin.pb.go`, a 219,725-byte
patch. Every other file fits. The draft stalled with no verdict.

The project's `review.skip_files` cannot rescue it either. The final review
reads the globs from its packet (`review.py` `skip_files`) and drops matching
files, and it keeps going around an oversized file, naming it as not
reviewed. The pre-review packet (`build_pre_review_job`) carries no
`skip_files`, and the runner's pre-review never reads it.

<a id="user-story-1"></a>
## User Story 1 — The plane ships skip_files to pre-review and reports what it did not read (P1)

As an operator, the project's `review.skip_files` reaches the pre-review job,
and when a pre-review approves a draft while skipping an oversized file the
PR says which file it did not read and the exact glob that would exclude it.

**Acceptance scenarios**

1. **S1.1** Given a project whose configuration sets `review.skip_files`,
   When the plane builds a `pre_review` job, Then the packet carries
   `skip_files` with the same globs, in the same order, as the final review's
   packet; with no globs configured it carries `[]`. [FR-001]
2. **S1.2** Given a pre-review report whose verdict approves the head and
   whose block lists `unreviewed_oversized` paths, When the plane settles it,
   Then the draft becomes ready exactly as for any approval, the
   `Autop / pre_review` status is `success` with a description that says how
   many files were not pre-reviewed, and one PR comment (Autop marker) names
   each path with its exact-path `review.skip_files` glob and says the final
   review cannot approve until the file is excluded or split. [FR-003, FR-004]
3. **S1.3** Given a report with an empty or missing `unreviewed_oversized`
   (an older runner, or a draft with no oversized file), When it settles,
   Then the outcome, statuses and comments are exactly today's. [FR-003]
4. **S1.4** Given a report with `unreviewed_oversized` but a verdict that
   does not approve (blockers, a failed repair, a decline), When it settles,
   Then today's non-approving handling applies unchanged and no coverage
   comment is posted. [FR-003]
5. **S1.5** Given the plane after this change, When a runner negotiates,
   Then `PROTOCOL_MAX` is 30 and the new constant `PRE_REVIEW_COVERAGE = 30`
   is documented; no `pre_review` packet sets `min_protocol` because of it,
   so a protocol-29 runner still claims pre-reviews and behaves as today.
   [FR-002]

<a id="user-story-2"></a>
## User Story 2 — The runner's pre-review honours skip_files and reviews around an oversized file (P1)

As an operator, a draft with a generated file larger than the chunk limit
gets a pre-review verdict on every other file instead of an endless
`fail_open`.

**Acceptance scenarios**

1. **S2.1** Given a pre-review packet whose `skip_files` matches a changed
   path, When the runner builds the reviewer input, Then that file's patch is
   absent from every chunk, the input carries the "FILES EXCLUDED FROM
   REVIEW" block naming it (the final review's block), and it is never
   counted against the size limit. [FR-005]
2. **S2.2** Given every changed file is matched by `skip_files`, When
   pre-review runs, Then it calls no provider and fails with the final
   review's `ALL_FILES_EXCLUDED` reason. [FR-005]
3. **S2.3** Given one changed file whose patch exceeds the chunk limit and
   other files that fit, When pre-review runs, Then the provider reviews the
   other files, each chunk's input carries a pre-review "FILES NOT
   PRE-REVIEWED" block naming the oversized path that tells the reviewer to
   judge only the shown diff and not raise a finding about the missing file,
   and a verdict report carries `unreviewed_oversized` with that path.
   [FR-006, FR-007, FR-008]
4. **S2.4** Given every non-excluded changed file is oversized, When
   pre-review runs, Then it calls no provider and fails with a reason that
   names the oversized path(s) (bounded like other diagnostics). [FR-006]
5. **S2.5** Given an annotated chunk that exceeds the runtime-safe input
   limit or more chunks than the invocation budget allows, When pre-review
   plans, Then today's "exceeds the runtime-safe limit" and invocation-budget
   refusals apply unchanged. [FR-006]
6. **S2.6** Given a packet without `skip_files` (an older plane) and no
   oversized file, When pre-review runs, Then the input, verdict and report
   are exactly today's; the implement-time local pre-review
   (`implement_pre_review`) still refuses an oversized file as today.
   [FR-005, FR-009]
7. **S2.7** Given the runner after this change, Then `PROTOCOL_MAX` is 30.
   [FR-010]

## Requirements

- **FR-001** `build_pre_review_job` MUST add `skip_files`, the project's
  `review.skip_files` globs as the final review's packet carries them.
- **FR-002** The plane MUST raise `PROTOCOL_MAX` to 30 and add
  `PRE_REVIEW_COVERAGE = 30` with a comment; it MUST NOT gate `pre_review`
  claims on it (an older runner ignores the field and behaves as today).
- **FR-003** On an approving pre-review report whose block carries a
  non-empty `unreviewed_oversized` list, the plane MUST settle the approval
  as today and additionally post one coverage comment; on any other report
  it MUST behave as today.
- **FR-004** The coverage comment MUST name each path in the plane's
  receiver-safe display form with its exact-path glob
  (`literal_review_skip_glob`), MUST say the paths were not pre-reviewed and
  that the final review cannot approve until they are excluded or the PR is
  split, and MUST stay within the plane's existing comment bounds (the final
  review's `oversized_review_remediation` partitioning); the status
  description MUST name the count of unreviewed files.
- **FR-005** The runner's pre-review MUST apply the packet's `skip_files`
  exactly as the final review does (`split_review_files`,
  `with_excluded_files`, `skipped=` to `review_chunks`), including the
  all-excluded refusal; an absent field means no globs.
- **FR-006** The runner's pre-review MUST call `review_chunks` with
  `degrade_oversized=True` and, when oversized paths remain, send only chunks
  that contain reviewable paths; when none remain it MUST fail naming the
  paths. The runtime-safe and invocation-budget checks MUST run on the
  annotated chunks.
- **FR-007** Each pre-review chunk input MUST carry a receiver-authored
  "FILES NOT PRE-REVIEWED" block, placed and clipped like the final review's
  block, that names the oversized paths and tells the reviewer to judge only
  the shown diff and not report their absence as a finding.
- **FR-008** A pre-review `verdict` report MUST carry `unreviewed_oversized`
  (the oversized paths, in diff order) when it is non-empty; failure reports
  are unchanged.
- **FR-009** The implement-time local pre-review MUST keep refusing an
  oversized file (its behaviour is unchanged).
- **FR-010** The runner MUST raise `PROTOCOL_MAX` to 30.

## Success criteria

- **SC-001** Re-running pre-review on a draft shaped like `example-co/api#928`
  (one 220 KB generated patch, every other file under the limit) ends with a
  verdict, not "exceeds the complete-file runtime-safe limit".
- **SC-002** With `review.skip_files: ["**/*.pb.go"]` on such a project, the
  generated file never reaches the pre-review input.
- **SC-003** No pre-review that succeeds today changes its input, verdict,
  statuses or comments (S1.3, S2.6 tests).

## Out of scope

- The final review's handling of oversized files and its refusal to approve
  partial coverage: unchanged.
- Raising `max_diff_bytes` or splitting one file's patch across chunks: a
  file stays indivisible (core 307aa9d).
- The `needs-human` comment wording after the attempt cap ("push a new
  commit") for other failure reasons.
- The implement-time local pre-review (`implement_pre_review`, LOCAL_PRE_REVIEW
  protocol 9): keeps today's refusal (FR-009).
- Changing project configuration on the operator's behalf: the comment only
  proposes globs.

## Visual verification

None; headless.
