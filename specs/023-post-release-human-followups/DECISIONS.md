# Decisions: Post-release human follow-ups

## 2026-10-09 — H1: Analyze the full release in one tool-free runner job

**Decision:** Once every final release PR is open or merged, ATC freezes cited epic body and discussion comments, pinned spec, and all release PR bodies and discussion comments, then dispatches one `epic_human_followups` model job to a runner. Substantive Coder/bot comments remain eligible; known machine-status comments are excluded. The model returns bounded candidate actions; ATC validates and publishes them. The job may finish after epic closure and does not hold release on failure.

**Why:** The operator wants automatic discovery from prose in the epic/spec/final PRs. A per-repository `epic_finalize` agent cannot reliably see sibling PR notes or deduplicate a global action. `retro` already establishes a tool-free runner analyst with no GitHub credential, so ATC stays deterministic and credential boundaries hold.

**Rejected:** Explicit-only declarations would miss existing notes and contradict the operator's selection. Asking each finalizer to file issues would fragment evidence, widen its publishing role and duplicate global actions. Running the model on ATC violates the plane/runner boundary.

## 2026-10-09 — H2: File early, release only on exact merge proof

**Decision:** Accepted actions become standalone `human-task` issues on the project's board as Blocked before the final release merge when timing permits. A workspace-scoped durable pending record is authoritative; a special sweep gate moves open tasks to Todo only after every exact recorded release PR proves merged into its recorded target branch. The PR's head SHA may change under normal review. Native blocked-by epic links and `Blocked-by:` body lines provide human-visible context, but epic closure alone is not merge proof.

**Why:** Early board visibility prevents the note from being missed, while exact release-set gating prevents a partial or manually closed epic from releasing a live-test or tagging task too soon. Standalone tasks cannot prevent the epic's children-complete finalization rule.

**Rejected:** Creating tasks only after the last merge delays visibility and contradicts the operator's selection. Making them epic children or blockers would stall release. Relying only on GitHub blocker state or a removable label would allow a premature Todo move. Pinning the head SHA would strand tasks after routine repairs.

## 2026-10-09 — H3: Reconcile all issue writes by stable identity

**Decision:** ATC derives a stable epic/action identity, adds a bot-authored marker to the issue, searches all issue states before creation, and repairs missing labels, native dependency and board placement on retries. Closed matches stay closed. Valid model `[]` is distinct from absent or malformed output.

**Why:** An action may be interrupted after GitHub creates the issue but before the plane receives the response. Existing generic `_file_issue` only searches open title matches and treats board registration as best effort, so it cannot guarantee one visible task.

**Rejected:** Replaying `create_issue` on timeout can duplicate tasks. Reopening a closed match would undo a person's completed decision. Treating a failed model report as empty would silently lose the handoff.

## 2026-10-09 — H4: Keep implementation stories in their own repositories

**Decision:** File the plane routing/protocol story (US2) in `autop-dev/atc` and the runner protocol/executor story (US3) in `autop-dev/runner`, each with one issue and one PR. They form one versioned wire change in the epic integration/release set; ATC's packet is gated from older runners until the runner side arrives.

**Why:** The current `epic_routing.resolve` requires an epic integration branch in each child issue's own repository. A US2 child in control would require a control branch even though it changes only atc and runner. `epic_release._members` would then detect that branch in control as an unlisted release member and stop finalization. Repo-local stories preserve implement routing and the declared two-repository release set.

**Rejected:** A cross-repository US2 issue in control would not execute without a control branch; adding that branch would create a spurious control release PR. Splitting into an additional seventh story is unnecessary because US2 and US3 remain individually below 300 production lines.

## 2026-10-10 — H5: Release the runner half by hand after the finalize retry cap

**Decision:** The runner release PR (autop-dev/runner#74) was opened by the operator from the merged integration branch, not by an `epic_finalize` job. The branch now numbers `epic_human_followups` as protocol 17 with range 16..18, matching atc main, and the spec 029 login-fault reclassification lives in the shared `retro.run_analyst` so both analysts report it. The runner's in-repo decision for US3 is renumbered R018 because main's spec 029 took R014 first. The atc merge commit's failed `deploy ATC` check run was re-run; its superseded-commit step skipped every deploy step, so the run went green without touching production and the release-order gate could read the atc half as deployed.

**Why:** Autop's two runner finalize attempts both stopped before opening the PR: the branch had taken 16 for the new kind while runner main released spec 027 (16, now the floor) and spec 029 (18). The epic-finalize cap then labelled the epic `needs-human`. Removing the label does not reset the attempt counter (`atc/flows/gates.py`, `counters` reset only on a green finalize), so a third plane attempt would have been stopped at the gate again. `epic_release._state` accepts any open PR whose head is the integration branch and whose base is not `epic/*`, so a hand-opened PR is adopted as the release and no finalize job is needed.

**Rejected:** Resetting the counter directly in PostgreSQL (an undocumented production write). Re-numbering atc to 16 instead (main already released 16 as the git-identity floor). Re-running the failed deploy with a live deploy (the superseded commit must not replace production; the skip step guarantees it does not).

## 2026-10-16 — H6: Judge human-only work by the action, not the source's label or job scope

**Decision:** Tighten the runner analyst's classification instructions for all work, including documentation, Git maintenance and browser verification. Require a source-evidenced human-only boundary and isolate that step. A `human tasks` heading, an existing `human-task` label, the current job's inability to publish to control, or this tool-free analyst's isolation does not establish that boundary. Exclude routine decision/contract transfers, integration-branch refreshes and staging quickstarts absent additional human-only evidence. Do not propose a new task to complete an issue already explicitly referenced in the sources, open or closed. Keep the five-field proposal contract and deterministic plane validation unchanged.

**Evidence:** web#118 asks for a staging authoring quickstart; web#119 copies decisions and updates contracts because web PR #116's job cannot write control; atc#201 repeats explicitly referenced atc#172. The first two source quotations demonstrate work but no exclusive human authority. #172 was completed on 2026-10-16 with four published merge commits, so #201 is now also redundant. Runner main's earlier fix (PR #111, 2026-10-15) requires human-boundary evidence but still says to exclude only code work, leaving these non-code cases ambiguous.

**Verification:** Regression fixtures carry these three source patterns through the actual fake-CLI invocation and format retry and assert the classification instructions and source evidence arrive intact. They test prompt delivery, not model semantic accuracy; arbitrary prose classification remains model-owned under FR-005. The source bundle is frozen and does not fetch arbitrary referenced issues, so this change cannot discover completion absent from that bundle. It prevents duplicating an explicitly named task without needing that read.

**Rejected:** Keyword filtering on the plane would misclassify mixed workflows (a staging test can have a genuine human credential handoff). Treating all job permission restrictions as human-only would create routine documentation handoffs forever. Automatically executing or relabelling these tasks from the tool-free analyst would widen its authority; this repair changes future analysis only and does not rerun settled jobs or edit existing tickets.
