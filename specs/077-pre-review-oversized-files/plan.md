# Plan: Pre-review skips excluded files and reviews around an oversized one

ATC `5a6f828`, runner `78e6326`. Epic with two stories, one per repository.
Neither story blocks the other: an older runner ignores the new packet field,
and an older plane ignores the new report field, so both repositories are
**direct** (spec 074) and each story PR targets `main`.

Integration branch: `epic/077-pre-review-oversized-files` (release-set key
only; no branch is created).

## Wire

- Packet `pre_review.skip_files: list[str]` (plane → runner), same value as
  `pr_review.skip_files`.
- Report `pre_review.unreviewed_oversized: list[str]` on `result: "verdict"`
  (runner → plane); absent when empty.
- `PROTOCOL_MAX` 29 → 30 in both repositories; plane constant
  `PRE_REVIEW_COVERAGE = 30` documents the version. No `min_protocol`: both
  fields are optional and the old behaviour on either side is today's.
  If another spec takes 30 first, the implementer takes the next free version
  in both repositories and records it.

## Design — US1 (`autop-dev/atc`)

1. `atc/flows/review.py` `build_pre_review_job` (:394, packet at :478): add
   `"skip_files": list(config.review_skip_files)` next to `limits`.
2. `atc/protocol.py`: `PROTOCOL_MAX = 30` with a history line ("30 —
   pre_review packets carry skip_files; verdict reports may carry
   unreviewed_oversized (control spec 077)") and `PRE_REVIEW_COVERAGE = 30`.
3. `atc/flows/review_context.py`: `pre_review_coverage_comments(project_name,
   paths) -> tuple[str, ...]`, reusing `oversized_review_remediation`'s entry
   format and partitioning with a pre-review header ("## Pre-review did not
   read every file" … "the final review cannot approve this PR until they are
   excluded by `review.skip_files` or the PR is split").
4. `atc/flows/outcomes_pr.py` `pre_review` (:262), approval branch (before
   :364): read `block.get("unreviewed_oversized")` (list of non-empty
   strings, else ignored); when non-empty, add one `plan.add("comment",
   "pre-review-coverage", body=…)` per body and suffix the status `note`
   with "; N file(s) not pre-reviewed (size)" within the status bound. No
   other branch changes.

## Design — US2 (`autop-dev/runner`)

1. `autop_runner/executor/pre_review.py` `_pre_review_chunks` (:588): read
   `packet.get("skip_files") or ()`; `kept, skipped =
   rd.split_review_files(skip, files)`; all excluded → `(None,
   rd.ALL_FILES_EXCLUDED)`; build chunks from
   `rd.with_excluded_files(context, skipped)` with `skipped=tuple(skipped)`
   and `degrade_oversized=True`. Oversized paths: keep chunks with `paths`;
   none → fail "no reviewable file: N file(s) exceed the complete-file
   review limit — <paths>" (bounded with `review_path_display`); else
   annotate each chunk's context with the pre-review block. Run the existing
   runtime-safe and invocation checks on the annotated chunks. Return
   `(chunks, oversized, "")`.
2. `autop_runner/executor/review_diff.py`: `with_unreviewed_oversized_files`
   gains `stage: str = "review"`; `"pre_review"` emits "=== FILES NOT
   PRE-REVIEWED (single-file chunk limit) ===" telling the reviewer to judge
   only the shown diff and not report the missing files as findings.
3. `compute_pre_review` (:401): unpack the oversized tuple; add
   `"unreviewed_oversized": list(oversized)` to the verdict `out` (:527) when
   non-empty; it survives the repair branches that return `out`.
4. `autop_runner/executor/implement_pre_review.py` (:89): adapt to the new
   return shape and keep refusing (`reason` "pre-review input exceeds the
   complete-file runtime-safe limit") when oversized paths remain (FR-009).
5. `autop_runner/protocol.py`: `PROTOCOL_MAX = 30` with the history line.

## Constitution check

- Tenancy: the plane reads `skip_files` from the project's own configuration;
  no new query.
- Secrets: paths only; displayed through `review_path_display`.
- Fencing: no new GitHub mutation outside the existing outcome plan.
- Protocol: range bumped on both sides; optional fields, no claim gate.
- Core semantics: pre-review still never approves for the final review; the
  final review's partial-coverage refusal is unchanged (D1).

## Gates and runtime

- atc: `ruff format --check .`, `ruff check .` (seconds); `pytest -v` full
  suite CPU-bound, sharded in CI; run the focused files first.
- runner: `ruff format --check .`, `ruff check .`; `bash -n` + `shellcheck`
  (no shell change); `pytest -v` ≈ 8 min Linux CI, 26–30 min on a Mac.
