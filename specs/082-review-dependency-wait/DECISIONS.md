# Decisions: A review blocked only on another PR waits for it instead of spending rounds

## 2026-11-19 — A dependency wait is not a review round (operator)

Trigger: example-co/infrastructure#80 hit "review rounds exhausted (2 of 2)" when its second review only waited for #81 to merge. A review whose every BLOCKING finding is `[WAITS-ON #N]` is marked and excluded from the Reviewer-rounds count, exactly as superseded reviews are (web#1484). Diverges from the core's count, which counted every non-approving reviewer review. Rejected: raising the cap (spec 081 does that per project, but a wait would still spend rounds); counting waits but not escalating (the cap would still be reached on the next real round).

## 2026-11-19 — One declaration shape, two writers (operator)

The coder writes `Waits-on: #N` in the PR body; the reviewer tags `[WAITS-ON #N]`. Rejected: reviewer only (the coder knows first and can stop a useless review); coder only (the reviewer is who decides the remaining blocker is only a merge).

## 2026-11-19 — Retarget, never delete (operator)

On a merged dependency the plane PATCHes stacked waiters' base to the expected base. Rejected: deleting the dependency's Autop-owned head branch (destructive and relies on GitHub's implicit retarget).

## 2026-11-19 — Text markers, no protocol bump (authoring default)

Findings are already free text parsed by both sides' rubric; the tag lives inside a `[BLOCKING]` line. Rejected: a `waits_on` field in the verdict report (a wire change requiring a protocol range bump in both repos for no capability the text does not give).

## 2026-11-19 — Same-repository dependencies only; unmerged close escalates (authoring default)

The dependency must be an open PR in the same repository and not the PR itself; anything else is an ordinary round with a job note. A dependency closed unmerged voids the split plan, which is a person's decision, so the waiters get `needs-human`. Rejected: cross-repository dependencies (job tokens are per repository); silently resuming review on close (the PR would fail review again for the same reason).

## 2026-11-19 — Correct a wrong story base instead of only refusing (authoring default)

`pull_request` `edited` with a base change on an `autop` epic child plans a retarget to `epic_routing`'s expected base; stacking on another open PR's head becomes a wait on that PR. The build also refuses an automatic review on a wrong base (`epic-base`) without spending a round. Rejected: refusing only (needs a person to retarget, which is what the incident required).

## 2026-11-19 — Terminal hold re-arms on base or merge-base change, once per change (authoring default)

The record stores head, base ref and merge-base; a difference in any re-arms, and the next cap refusal stores the new values, so a real loop stops again. Old head-only records behave as before. Rejected: re-arming on any base push (a busy integration branch would defeat the cap).

## 2026-11-19 — Reviewer environment: cause from code reading (authoring default)

On runner `05884b7` the review prompt is prefixed with `TOOL_OUTPUT_INSTRUCTION` ("you MUST run `autop-tool-output`"), Codex reviews run `--sandbox read-only`, and the wrapper writes the evidence directory with no fallback: that explains "the required output wrapper failed under filesystem restrictions". The review runs in an empty temp directory by design (no checkout). The job token covers only the job repository, so any read of another repository 404s by design (spec 079); the incident jobs' exact failing reads were not available to the author. US6 removes the wrapper mandate for reviews, adds a fallback, and tells the reviewer its environment. Rejected: giving reviews a checkout here (spec 079 owns read checkouts).
