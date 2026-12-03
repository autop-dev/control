# Implementation Plan: Subscription rotation feasibility

**Branch**: main; feature `046-subscription-rotation-feasibility` | **Date**: 2026-10-12 | **Spec**: [spec.md](spec.md)

## Summary

Deliver one research decision report in `docs/research/subscription-rotation-feasibility.md` through one control PR. Start from the dated preliminary findings in inputs/research.md. Close the exact remaining question: whether one person's Claude subscriptions, and separately their Codex subscriptions, may automatically rotate after exhaustion. Resolve what public evidence permits; otherwise finish with Unverified/no-go and draft provider questions. No provider reply or live experiment is needed to complete the story.

## Technical Context

**Language/Version**: Markdown documentation; repository gates use Python 3 and Bash.
**Primary Dependencies**: Official provider policy, authentication and pricing documentation; existing pinned preliminary evidence.
**Storage**: Git-tracked report and dated decision entry; no runtime state.
**Testing**: Six named document-review tests in inputs/quickstart.md plus full control gates.
**Target Platform**: Autop planning documentation; runtime unchanged.
**Project Type**: Research/documentation only.
**Performance Goals**: Bounded evidence review; no benchmark or runtime target.
**Constraints**: Zero production-code changes, zero credentials/live account probes/messages/activation; one PR, at most 12 tasks.
**Scale/Scope**: Exactly two providers; one person's own accounts; automatic limit-triggered rotation only.

## Constitution Check

Pre-research and post-design: PASS. I: no tenant/query changes. II: no credential collection, login-state copying or proxying; assess CLI-owned state only from public documentation. III: assess durable plane state without adding local authority. IV: preserve auth-fault stops, bounded retries and publication guards. V: no API/schema/config/protocol/label/board changes or consumers to coordinate. VI: no live runner/provider/production work. All non-trivial planning decisions are recorded in DECISIONS.md. No constitution exception.

## Research and Design

Phase 0 is the already completed read-only evidence collection summarized in inputs/research.md. Its result is conditional: account-profile support is documented, automatic exhaustion rotation permission is not established. Remaining research is limited to applicability to the exact use case and evidence conflicts, not proving rotation through live usage.

Phase 1 defines the report contract below and the six review tests in inputs/quickstart.md. No interface contracts or data-model artifact is needed: this changes no external interface or persisted application entity.

### Report contract

The report must contain: clarified use case and provisional ownership; dated source/evidence table with plan/agreement applicability and documented/inferred/untested labels; one permission verdict and one implementation-planning go/no-go per provider; exact uncertainty and unsent provider questions; six technical risk areas from FR-003 with proposed checks and expected pass/fail evidence; supported alternatives and spending qualifications; explicit statement of actions not taken. Do not call technical feasibility legal permission. An Allowed verdict requires affirmative official evidence applicable to automatic post-limit rotation, not absence of a prohibition. A direct applicable prohibition can justify Not allowed; ambiguity/conflict remains Unverified. Later planning remains no-go while either permission or required security decision is unsettled, even if login profiles are technically supported.

A future validation plan may propose fake-secret isolation/refresh-race checks and native CLI identity checks. This story executes none of them and chooses no account-storage, scheduler, or protocol design.

## Project Structure

```text
specs/046-subscription-rotation-feasibility/
  spec.md, plan.md, tasks.md, inputs/research.md, inputs/quickstart.md
  DECISIONS.md, inputs.json, analysis.md
  checklists/requirements.md, checklists/autop-readiness.md
docs/research/subscription-rotation-feasibility.md  # story output; absent until execution
```

inputs/research.md and inputs/quickstart.md are declared inputs with raw-byte hashes in inputs.json. The standard spec/plan/tasks/constitution packet plus these inputs is sufficient; sibling runtime clones are not execution prerequisites. Code references in inputs/research.md are pinned provenance, not instructions to change those files. Future findings go in the output report and a DECISIONS.md appendix, never silently revise the pinned spec.

## Verification and Runtime

Required after the complete documentation diff and self-review: six named report-review tests; `python3 -m unittest discover -s tests -v`; `bash -n` for every tracked shell script; `shellcheck -S warning` for every tracked shell script using CI-pinned 0.11.0; raw-byte input hash verification; `git diff --check`. No new automated tests for this docs-only change. No product-repo gates or nightly integration runs are required because product code/contracts are untouched.

Gate runtime at initial planning: unknown. Record observed runtime after execution separately from the zero-code budget. Keep time for source review, report writing, gates, self-review and publication; do not change the job timeout to fit work. If time is insufficient, report the incomplete evidence as Unverified rather than inventing support or skipping gates.

## Size Budget

US1: report `docs/research/subscription-rotation-feasibility.md` 0–0 production-code lines; decision appendix `specs/046-subscription-rotation-feasibility/DECISIONS.md` 0–0. Combined upper bound 0. Assumption: Markdown prose/tables only, no executable script/config/runtime change. Excluded verification work: six document-review tests in the existing quickstart input and existing repository tests; all still required. One story, one PR; no foundational phase, epic or blockers.
