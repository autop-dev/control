# Analysis: Publish the runner automatically so the installer works

Cross-artifact consistency check of spec.md, plan.md, tasks.md, research.md and the constitution, 2026-10-07.

## Coverage

| Requirement | Scenarios | Plan | Tasks |
|---|---|---|---|
| FR-001 (release after CI success on main, exact tested commit) | S1, S3 | Design 1 | T004, T005, T002 (`test_release_waits_for_ci_on_main`) |
| FR-002 (native amd64 + arm64, one manifest list, version + latest) | S1 | Design 2–3 | T006, T007 |
| FR-003 (bare-version label matching the wizard) | S1, S6 | Design 3, Contract "Image label" | T007, T002 (`test_release_labels_the_image_the_way_the_wizard_pulls_it`) |
| FR-004 (wheel via trusted publishing from `release`) | S1 | Design 4 | T008 |
| FR-005 (tag + release after artifacts; never moved) | S1, S4 | Design 5 | T009 |
| FR-006 (tag exists → skip successfully) | S2, S4 | Design 1 | T005 |
| FR-007 (safe re-run: image → wheel → tag, skip-existing) | S4 | Design 1, 4, 5; R5 | T004 (order comment), T008 (`skip-existing`), T009, T011 |
| FR-008 (PR dry run builds both arches, no publish) | S5 | Design 1–2, 4 | T006, T008, T011 (observe the dry run) |
| FR-009 (single version source + test) | S6 | Design 7–8 | T003, T001 |
| FR-010 (classifier removed + test) | S6 | Design 7–8 | T003, T001 |
| FR-011 (verify: index download, both platforms, anonymous manifest) | S7 | Design 6; R7 | T009 |
| FR-012 (every job keeps `contents: read` + test) | S8 | Design 1–6; R2 | T005–T009, T002 (`test_every_release_job_keeps_repository_read_access`), T011 |
| FR-013 (no protocol/plane/console/landing change; suite passes) | S9 | Project Structure; Contract list | T011 |
| FR-014 (declared version becomes 0.1.0; 0.0.1 never published) | S1, S6 | Design 7; F019-8 | T003, T001 |

Every FR-001…FR-014 has at least one scenario; every scenario has a named test (S6, S8 unit tests in T001–T002) or an observed run named in quickstart.md and T011 (S1–S5, S7, S9 via the suite). SC-001–SC-004 map to quickstart.md's customer path, the idempotency section, FR-005–FR-007 and the size budget.

## Findings and resolutions

1. **Story size versus a single file.** The workflow rewrite dominates the budget (160–260 of 166–274). Splitting it across stories would put two PRs on one file in sequence with nothing independently shippable in the first (a workflow that builds but cannot publish restores no customer path). Kept as one story; the upper bound is 274 ≤ 300 and 11 tasks ≤ 12. T011 remeasures.
2. **First merge releases `0.1.0`.** The spec (FR-014, S6), plan (§Design 7) and tasks (T003) all say the story bumps `__version__` to `0.1.0` and that `0.0.1` is never published (F019-8); the story issue is blocked by the pre-release human task so that the trusted publisher exists before the wheel step runs. Consistent.
3. **Number drift in the feature identifier.** The feature was requested as 018 but `origin/main` gained `018-review-approval-gate` during intake; the helper assigned 019 and every artifact uses `019-runner-release-publishing`.
4. **`wheel` job gating expression.** plan.md §Design 4 offers the implementer a choice between one `wheel` job with a combined condition and two small jobs; tasks.md T008 asks for one job and the budget's upper bound covers either. No contradiction: the spec constrains the order (image before wheel) and the dry-run behaviour, not the job count.
5. **Anonymous verification on the first release.** spec S7, plan Design 6 and research R7 agree that the `verify` job fails until the post-release human task is done and is then re-run alone; quickstart.md documents the same. Recorded in DECISIONS.md F019-7 with the rejected warning-only alternative.
6. **Constitution VI** named only atc/web/landing deploys as the D84/D90 exception. This commit amends VI and control's `AGENTS.md` alongside root `DECISIONS.md` C40, so the constitution the implementer and reviewers receive at the pinned commit already allows the runner release.
7. **Terminology.** "declared version", "release run", "manifest list", "trusted publisher", "pre-release / post-release human task" are used consistently across the documents; the git tag is always `v<version>` and the image label always `<version>`.

8. **Staged inputs (C39).** No task binds to a file beyond spec.md, plan.md, tasks.md and the constitution; research.md and quickstart.md are authoring evidence only, so the feature has no `inputs.json`.

No unresolved inconsistency remains.
