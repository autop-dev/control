# Control repository decisions

## C1 — Port the workflow, preserve each project's history

2026-09-30, operator request. Bootstrap `autop-dev/control` from the reusable
parts of `autop-dev/control@9fcb281c9f7b8bba0b863d467745b5e267cf6efe`.
Adapt the playbook/constitution/operator guide to the ATC/runner split; borrow
spec-kit authoring tools and templates. Source inventory: `docs/PORTING.md`.
The old backlog, machine paths, board, runtime registration and version pin
remain its history. Rejected: mirror the old repo wholesale, which would send
Autop work to a personal board and the old receiver.

## C2 — Repository readiness is separate from runtime activation

2026-09-30. Existing org board `autop-dev/1` is recorded after a read-only
field check. ATC owns scheduling; the old interactive polling prompt becomes
an assigned-job handoff. No project settings, App installations, runner policy,
issues or scheduler are changed by bootstrap. The parent local control package
keeps no remote; local D102 narrows D16/D19 to permit this separate repository.
Rejected: run a parallel loop or assume the empty repository is already wired
into an active project.

## C3 — One authoring source for both hosts; story-level intake

2026-09-30. Copy seven spec-kit authoring skills to `.claude/skills` and expose
that same tree at `.agents/skills` through a repository-relative symlink.
Keep the shell runtime/templates and their version metadata; omit generic
implementation, converge and task-to-issue workflows because execution belongs
to ATC and intake must use `autop issue` per story. Update the runner's bundled
intake discovery to use the actual configured control repo, including `control`.
Rejected: rename the repo to satisfy a naming heuristic, or maintain separate
Claude/Codex copies that drift. Global skills and the running runner are not
modified by this bootstrap.

## C4 — Helpers preserve active work and epic bases

2026-09-30. Worktree creation accepts an explicit remote base (including epic
branches). Sync covers only the five named autop-dev checkouts, refuses an
unexpected origin and skips dirty, detached or non-default branches. It never
switches branches, stashes, resets or force-pushes. Test with disposable local
remotes. Rejected: old sync helper's automatic checkout of main in every sibling
repository; old worktree helper's unconditional default-branch base.

## C5 — Keep a dated platform design baseline

2026-09-30. Copy the local platform design Markdown at bootstrap so a fresh
checkout has architecture and decision context without the original machine.
It is a historical baseline, not a migration of the local git repo or a live
backlog. New feature decisions belong here. Rejected: linking only to local
absolute paths unavailable to a runner; importing superseded core specs as new work.

## C6 — Attach visual proof to PRs and keep decisions in control

2026-10-02, operator review of `autop-dev/web#2`. Generated test screenshots
are ignored local output and uploaded as inline GitHub PR attachments, outside
Git. GitHub CLI's `gh pr edit --attach` supports this directly; check its help
for support, or use the browser attachment control. Verified both viewports on
web PR #2 using CLI 2.102.0. Actions artifacts may supplement the images but
expire, so download links alone are not the required inline visual evidence.
Do not rewrite published history to purge previous screenshots; untrack them
in a normal commit. Application assets and deliberate visual-test baselines
are not generated test proof.

All new feature decisions live in this repository's feature `DECISIONS.md`;
cross-feature decisions live here. Move web PR #2's implementation record into
`specs/002-job-detail-readability/DECISIONS.md`, preserving its provenance.
A dispatched product-repo job without control publication access puts a proposed
decision in its PR body for authorized transfer, not in a new product decision
file and not through broader credentials. Existing pinned behavior specs remain
unchanged; this operator direction supersedes their screenshot-commit wording.

Rejected: committing proof binaries, a separate Git screenshot branch,
expiring artifact links as the only PR evidence, and duplicate decision logs
in product repositories. Reference: [GitHub CLI attachments](https://docs.github.com/en/github-cli/github-cli/attaching-files-with-github-cli).

## C7 — GitHub App icons share the landing page's terminal language

2026-10-02. Keep the three editable SVG masters and their standalone preview in
`assets/github-apps/`. Reuse the landing stylesheet's charcoal canvas/panel,
sage, blue and amber values exactly. Each icon shares a chamfered terminal
housing and sage prompt signature; routing nodes distinguish ATC, a command
prompt distinguishes Coder, and a check distinguishes Reviewer. Shape and color
both communicate role. Use a 512-square viewBox, self-contained vector paths,
accessible titles/descriptions, and generous padding for avatar crops. The
preview includes small sizes, circular crops and light-background placement.
This work supplies assets only; GitHub App settings are not changed.

Rejected: unrelated illustrations for each App, font-based glyphs whose
rendering depends on installed fonts, and publishing the asset review page
through the production landing site.

### C7 revision — Central symbols only

2026-10-02, operator visual review. Remove terminal housings, header marks,
prompt signatures and footer lines from all three icons. Enlarge and center
the existing role symbols on the charcoal canvas; preserve orange/amber ATC,
blue Coder and green Reviewer. Regenerate both 200- and 512-pixel PNG copies
from the simplified SVGs. Rejected: retaining decorative details that compete
with the central symbol at GitHub avatar sizes. This supersedes C7's shared
housing and signature treatment.

2026-10-02, operator requests a less-padding variant. Preserve the original
assets and add `assets/github-apps/tight/` with symbols scaled uniformly by 1.4
around the canvas center, reducing minimum edge padding to about 12%. Export
both PNG sizes and link the previews for comparison. Rejected: overwriting the
original spacing or stretching the symbols to fill the square.

2026-10-02, operator requests no padding at all. Add `edge-to-edge/` copies
cropped to each symbol's stroke-inclusive vector bounds, with rectangular
canvases preserving the shapes' proportions. Export PNGs at 200 and 512 pixels
wide. Keep the earlier square variants available. Rejected: stretching the
symbols to touch every side of a square, clipping their geometry, or describing
remaining vertical margins as zero padding.

2026-10-02, operator correction: `edge-to-edge/` must remain square. Extend the
canvas equally above and below the existing tight bounds, keeping horizontal
edges flush and symbol proportions unchanged. SVGs and 200/512 PNGs are square.
This supersedes the rectangular-canvas choice; reject stretching the symbols.

2026-10-02, operator supplies `favicon (1).svg` as the ATC identity reference.
Replace routing nodes with its control-tower silhouette in every spacing
variant. Strengthen the antenna and base, balance the trapezoid window, and
use existing orange `#ebc077` on charcoal `#121415`. Keep sharp geometry and
square canvases. The tallest tower variant touches top/bottom with equal side
space, while the wider Coder/Reviewer retain their existing fit. Regenerate
ATC PNGs from the vectors; leave the source download intact. Rejected: retaining
the routing-tree identity, the reference's blue/white palette, or stretching
the tower to fill the square.

## C8 — Bound implementation stories before filing

2026-10-02, operator request after `autop-dev/atc#2` consumed most of an hour.
That issue put telemetry, pricing, persistence, protocol and UI work across
three repos into one 12-task story; its timeout comment records 3,300 seconds
with pytest as the last gate. A task-count limit did not bound the work.

The runner's bundled `autop-add-issue` now requires at most 300 changed
production-code lines per story, summed across repos as added + deleted lines
(replacements count both sides), excluding blank lines, comments/docstrings,
documentation and tests/test-only fixtures. SQL, scripts, production config,
markup and styles count. Authors record inspected per-file estimate ranges,
a credible total upper bound and assumptions in tasks and issue bodies.
Oversized or insufficiently bounded work becomes an epic with multiple bounded,
verifiable story sub-issues; preserve contracts, acceptance coverage and native
blockers. The 12-task limit remains an additional gate. The no-spec fallback
has the same sizing requirement.

Keep required tests/gates; record their observed runtime or unknown and allow
implementation, review and publication headroom. This is an authoring constraint,
not a runtime timeout change or an automatic diff enforcement mechanism.
Align control's intake, tasks template and readiness checklist; refresh the
managed global authoring skills from the checkout. Existing pinned specs,
issue #2 and its recovery branch require a separate refinement/recovery pass.

Rejected: task-count-only sizing, net line growth, a separate 300-line allowance
per repo, omitting tests to save time, or extending the job timeout to accommodate
large stories. Reference: https://github.com/autop-dev/atc/issues/2.

## C9 — A blocked implementation is preserved, never promoted by recovery

2026-10-02, operator requests an immediate fix after `autop-dev/web#6`.
The coder ended cleanly with pushed acceptance tests and a human blocker;
publication recovery opened a draft and ATC made it ready despite unfinished
implementation. Correct this narrow ported behavior from the source core's
`dispatcher.py` implement/publication recovery paths; a CLI success and a
remote branch prove neither completed implementation nor resolved blockers.

Before runner recovery/resume/publication, read the worked issue's live
`blocked-on-question`, `needs-human` and `human-task` labels, native blocked-by
dependencies, and structured `Blocked-by:` body references. Open dependencies
and unreadable/malformed hold state withhold publication. Retain the worktree
and preserve WIP on the existing branch under its job credential and lease;
do not resume a held session or recover a missing PR. Apply the same guard to
resumed runs, timeout endings, inherited PRs and exact-SHA credential recovery.
Use the new `implementation_blocked` run subtype; ATC settles it as
`needs_human`, moves the card to Blocked and never enqueues review or ready.

ATC independently rechecks live holds on legacy implementation reports before
settlement, outside the store transaction and under the workspace/current lease
scope. Keep the report's transport action for idempotent terminal replays;
the corrected run determines the blocked job state. Recheck again before a
delayed ready/card action, pre-review dispatch, and pre-review publication,
so a later hold cannot be bypassed by an already planned action. Preserve
human-owned card statuses, cancellation, credentials, fencing and retry policy.

Correct the human-handoff prompt to create an actual `human-task` issue and
place `needs-human`, a native blocked-by link and a `Blocked-by:` body reference
on the worked issue. Card moves belong to ATC; the runner's board commands
remain denied. A confirmed question/human handoff is an explicit exception to
the prompt's requirement to finish with an open PR. Human holds require the
operator to remove them after resolving their dependency; ordinary dependency
continuation retains the existing scheduler rules.

Both protocol ranges now end at **6**, carrying this terminal subtype. Protocol
minimums and existing packet shapes remain compatible; old runners are also
protected by ATC's live completion and publication checks. Future paired wire
changes must allocate their version from this baseline. This immediate fix
does not implement the proposed input-staging feature, repair web PR #6, change
live scheduling, or change CI-fix completion/status semantics.

Rejected: inferring a handoff from titles or free-text terminal prose; accepting
`run.ok`/a pushed branch as implementation completion; granting product jobs
broader tokens; relying only on a prompt or a stale dispatch-time snapshot;
and introducing a second queue or an unrestricted agent-result protocol.

## C10 — Human review requirements do not invent code blockers

2026-10-02, operator correction after `autop-dev/atc#8`. The runner's review
verdict was APPROVE with only SHOULD/NIT findings. ATC changed it to
REQUEST_CHANGES because the PR contained a migration and no reviewer request
was made. The verdict path looked only at `obligatory_reviewers`, ignoring
the target policy's human reviewer as another supported configuration source.

Flag restricted paths clearly in the review body and keep the substantive
verdict. Request the repo's configured obligatory reviewers as Autop ATC;
when that list is absent, resolve the actual PR's target policy and use its
designated human. Reuse the existing user/team request translation so
`@login` becomes a user login and `org/team` becomes a team slug. Successful
approvals explicitly say human review is required. Real BLOCKING findings
remain REQUEST_CHANGES and eligible for coder revision, without a synthetic
restricted-path policy-hold record.

Missing human configuration or a rejected reviewer request is an explicit
posting failure with no fabricated code-change verdict. Transient GitHub
outages retry through the existing fenced post/reconciliation path before
approval. Keep the existing current-head, partial-coverage and human-approval
merge gates. No runner wire change, production database repair, or scheduler
configuration change is part of this fix; main CI deploys under D84/D90.

Rejected: treating migrations as defects, using REQUEST_CHANGES to signal
missing reviewer configuration, silently omitting configured reviewer
requests, or posting an approval after a required reviewer request failed.

## C11 — Run Astra retros through an environment-free Codex analyst

2026-10-02, operator request to select `codex-astra-high` for retrospective
analysis. Extend D38's Claude-only analyst while preserving its boundary:
untrusted incident/reviewer evidence cannot become a repository or GitHub action.
Claude retains `--tools ""`. Codex uses its unmodified app-server CLI and own
login, over private stdio, in a disposable scratch directory. The runner never
reads, copies or proxies the CLI's provider credential.

Require Codex CLI 0.160.0 or newer. Start an ephemeral thread with empty
execution-environment, workspace-root, capability-root and dynamic-tool lists.
Before sending evidence, require the thread to acknowledge no environments and
the requested model. Discover inherited MCP server names through the native
inventory, disable them in the thread configuration, and require every remaining
inventory entry to report disabled status with empty tools/resources/templates.
An empty MCP configuration table would merge with inherited entries, not erase
them. Disable hooks, plugins, Apps, browsing, computer use, web, image generation,
skills, memories, delegation, goals and configurable bookkeeping tools. Abort
configuration warnings, server approval/tool requests, unexpected tool items or
model reroutes. Codex may retain model-catalog internal utility affordances; it
has no filesystem execution environment or enabled external tools. This replaces
the exact Claude CLI mechanism, not the boundary it protected.

Reject Codex retro `extra_args` and non-native backends. Keep retro single-route:
no cheap tier or fallback chain, one strict-JSON format retry, existing proposal
bounds/fingerprints, and only the project's control repo as the filing target.
Jobs remain workspace-scoped, without a repository or broker, and nonmutating.
No transcript contents are added to evidence.

Bump ATC and runner protocol maxima to 7, keeping minimum 1. Codex retro jobs
carry `min_protocol: 7` and runtime `codex`; older runners must leave them queued
rather than feed an Astra model name to Claude. The project's default and explicit
profile precedence now apply to retro as they do to other agent flows. The
operator's full example config selects `codex-astra-high`, preserves existing
cadence/concurrency, and leaves daily retros disabled pending a separate UTC-hour
choice. The example is not applied to live settings by committing it.

Validation includes fake-CLI isolation/failure/JSON-retry tests, an old/new runner
claim regression, and the product repository gates. A separate installed-CLI
preflight confirmed the empty ephemeral environment and disabled inherited MCP
inventory, stopping before inference. No live project job was dispatched.

Rejected: launching the ordinary coding runtime in a read-only sandbox (it can
still read files and inherit integrations); pretending an unsupported Codex
`--tools` flag exists; weakening isolation through profile arguments; substituting
a different model on failure; reading CLI auth files or adding a plane-held API
key; silently enabling the daily schedule; and offering Codex retro to old runners.

## C12 — Complete configured pre-review before creating any PR

Superseded by C15 for newly scheduled work. Existing protocol-9 packets retain
this contract while they drain.

2026-10-03, operator correction after ATC PR #16, explicitly including drafts.
A configured `pre_review` now belongs to the implementation lease, before PR
creation. The coder commits local work and prepares an ignored `.autop/pr.md`
with the title, description, compliance table and validation evidence. The
runner reviews the complete committed diff against the pinned spec with the
configured second model, returns BLOCKING findings to the implement route,
and independently reviews the resulting diff again. A coder's decline is
evidence to evaluate, never approval. Up to two repairs and eight review/repair
invocations share the remaining implementation deadline. Provider routing
keeps its existing bounded tiers and the configured reviewer timeout remains
an upper bound.

Approval is bound to a clean local commit. The runner rechecks the commit,
live issue/dependency holds, cancellation and remote push proof before creating
the PR with its reviewed description. Agent-side PR writes are deferred through
the shared gh shim; only the runner's publication environment creates the PR.
Review findings remain in local run evidence, rather than being appended to a
PR body or posted as a pre-review comment. ATC requires the approval/head
evidence and checks the current PR head again before marking it ready. Ordinary
final PR review and human-review requirements remain in force.
The prepared description is also checked against the reviewed text. A retry
can re-review and publish a kept commit without manufacturing another commit.

Reviewer failures, missing/contradictory verdicts, dirty or moved work, failed
repairs and exhausted budgets withhold creation. Local work and its ownership
evidence are retained; failed pre-review gets an explicit human handoff. Timeout
draft recovery cannot bypass this gate. Exact-SHA credential recovery remains
a no-agent operation and refuses to create a PR when local pre-review is
required; the operator must resolve the incident and retry implementation.
Existing draft jobs may finish their bounded workflow, but the plane no longer
posts their pre-review findings or marks them ready on failure, a decline, an
unreviewed repair or an unknown head. A repaired draft needs approval of its
new head.

The paired ATC/runner protocol maximum becomes **9**, minimum stays 1. Version
8 is reserved for spec 004's service-information work (ATC PR #16). Implement
jobs with local pre-review require version 9 and both configured primary
runtimes, so old or incapable runners leave them queued. Projects without
pre-review retain their existing workflow. Roll out the updated runner before
the plane when possible; otherwise such jobs safely wait for a compatible
runner. Do not rewrite already leased packets or hot-reload the installed
package into an active job. The ATC main push deploys via the existing D84/D90
CI exception.

This deliberately supersedes D36's draft-first, "never trap a draft" behavior
for configured pre-review. Rejected: publishing the findings after PR creation;
treating a repair push or coder decline as independent approval; failing open
to final review; and allowing timeout/recovery paths or older runners to skip
the gate.

## C13 — Keep verification output observable through Claude heartbeats

2026-10-03, operator-requested fix after conflict-fix job
`097c9cf2-248c-44d4-bde1-b85598e75371` for `autop-dev/atc#16` was killed
as `phase_stall`. Its pytest command piped all output through `tail -25`, so
the runner observed no command output for 300 seconds. The run never reported
a pytest result or published its local conflict resolution.

The shared runtime instruction now explicitly requires `autop-tool-output`
for test suites and other long verification commands, one command per shell
call with environment assignments before the wrapper and no output pipelines
or redirects. This applies to Claude and the external runtimes receiving that
instruction. It preserves full local evidence, the command's exit status and
the existing per-command progress marker.

The investigation also found Claude's heartbeat frames use a synthetic
`tool_use_id` and the real invocation's `parent_tool_use_id`. For heartbeat
frames only, the watchdog may use that parent when the direct id is not an
active command. An active direct id always wins, and only growth of that
command's unambiguous wrapper marker re-arms its timer. Elapsed-time frames,
unchanged markers and unrelated commands cannot keep a silent command alive.
The 300-second default, absolute job deadlines and pytest handoff budgets stay
unchanged. This adapts the ported core `a7a5bd3`/`8197c16` stream handling;
there is no runner-plane wire change.

Rejected: increasing/disabling the stall timeout, treating heartbeat presence
as proof of progress, relying on the model's requested tool timeout, or
automatically rewriting arbitrary shell commands. The instructions guide test
command construction; they are not a shell-policy enforcement boundary.

## C14 — Repair every board epic to integrate children before release

2026-10-03, operator instruction: "EPIC SUBISSUES MUST BE MERGED IN THE EPIC
branch. not the main. Fix all epics on board." Every implementation child
uses its parent's named epic branch in each affected product repository.
Control is the planning location, not necessarily a release repository.

Board audit: atc#2 uses `epic/004-job-detail-insight` in atc/runner/web; atc#9
uses `epic/005-execution-completion` in atc/runner; control#1 uses
`epic/006-console-design` in web. Create the five missing refs from the current
main heads, preserve web's existing 006 branch, retarget atc PRs #16/#13/#15,
and retain web PR #18's correct base. Mirror the integration branch in every
implementation child's body, preserve native parents/blockers and human holds,
and replace spec 004's direct-to-main instructions and commit pins. The
operator-access child atc#14 remains human-only; this repair grants no access.

Already merged atc PR #8 and web PR #20 remain historical exceptions; their
commits are included in the new 004 refs. Never rewrite main to disguise them.
Final release requires an epic-to-main PR in each affected product repo and
integrated gates. Current single-repo finalization limitations do not permit
child PRs to bypass the epic. No live scheduler configuration, credentials,
installed runner or production infrastructure is changed by this board repair.

Rejected: using main as a substitute integration branch; moving all child
issues to the epic's repository; force pushes; reverting already deployed
stories; or removing existing holds to accelerate work.

## C15 — Self-review, then draft, then independent pre-review and fix

2026-10-03, operator correction: **Implementation → self review loop → PR
draft → PreReview and Fix → PR Ready for review → Review/Revise → CI/Request
review if needed → Merge**. This supersedes C12's requirement to run the
independent model before creating a draft, and D36's earlier fail-open draft
promotion remains superseded.

The implementation agent completes its full-diff self-review/fix loop and local
gates before opening a draft. The configured independent `pre_review` then runs
as a separate runner lease. BLOCKING findings go to the implement route for a
bounded repair; a push or coder decline is never approval. A fresh review must
approve the current PR head before ATC marks it ready and moves its card to
Ready for Review. Reviewer failures, unknown/moved heads, unreviewed repairs,
holds and exhausted attempts leave the draft unready. Existing attempt caps,
timeout handoffs, lease checks and live issue/dependency guards remain in force.
Findings stay in run evidence, without a pre-review comment on GitHub.

Final review/revision begins once the PR is ready, without waiting for CI.
The legacy `review_ci` setting remains accepted for saved-config compatibility
but no longer delays final review. CI may already run on draft/push events;
configured merge policy and branch protection still require their checks and
approvals. Routine obligatory-reviewer requests move after automated approval
and revalidate that approved head before posting. Projects without automated
final review request their configured humans at ready. Restricted-path and
failure/escalation requests remain explicit policy handoffs and may happen
earlier. No review or CI merge requirement is removed.
Merge also checks configured obligatory humans directly, including on the
GitHub-automerge arming path, so an approval webhook arriving before the later
reviewer-request action cannot bypass their current-head approval. Team
obligations retain the existing conservative manual-merge handling because a
team name cannot prove an individual approval; epic child PRs retain their
existing exception from obligatory-reviewer requests.

The paired protocol maximum becomes **10**, minimum stays 1. Newly built
implement packets with configured pre-review omit the protocol-9 `pre_review`
field and require version 10; only the coder runtime is needed for that lease.
The separate pre-review lease requires both its reviewer and repair runtimes.
Existing queued/leased protocol-9 packets retain C12's original contract,
including approval evidence, recovery refusal and current-head validation.
Upgrade runners between jobs; do not hot-reload an active installed package.
Projects without configured pre-review keep that stage optional. ATC main
pushes deploy only through the existing D84/D90 CI exception. No live scheduler
settings, credentials, installed runner or infrastructure are changed here.

Rejected: pre-review before the draft; dropping the coder's self-review loop;
promoting after an unreviewed repair, decline or failure; waiting for CI before
starting final review; requesting routine human review while automated blockers
remain; and rewriting in-flight packets to silently change their contract.

## C16 — Enforce epic bases in executable dispatch and merge paths

2026-10-03, following the operator's request for extensive tests of C14.
The board repair alone did not enforce the rule: regression tests reproduced
missing implement packet bases, recovery drafts targeting main, and automated
child merges into main. The implementation adds guards in ATC and preserves
the assigned base throughout runner recovery.

ATC resolves native ancestry for every implement builder entry, including
board sweeps, direct requests and exact-SHA recovery. Parent repositories must
belong to the workspace's project or its control repository; cross-repo
parents are supported without querying an unrelated repository. An absent,
malformed, ambiguous, conflicting or unavailable integration branch refuses
work. Cyclic/deep ancestry, lookup failures and parent `human-task` holds
also refuse work. The branch must exist in the implementation repository. Standalone
issues keep their existing default/explicit-base behavior.

Both receiver-owned merge and GitHub auto-merge arming check the native epic's
branch, including qualified cross-repo closing references and the conventional
worked-issue head. Immediately before mutation they re-read the PR and reject
changed head/base/body/readiness or a changed parent constraint. GitHub's
existing head-SHA merge condition remains in force. These are bounded API
checks, not a claim of an atomic base compare-and-swap: GitHub's merge API
conditions only the head, and repository protections remain necessary for
changes made outside ATC. The legacy all-children-to-main shortcut no longer
closes an epic or hides its declared release branch. Cross-repo finalization
itself remains the explicit per-repo release process recorded in C14.

The runner retains the assigned base on new and reused worktrees and uses it
for orphan/empty-branch handling, recreation, freshening, publication proofs,
session resume and both timeout publication paths. Existing queued packets
naming an epic without an epic base are refused before worktree/agent work;
they require a newly built job, never an automatic fallback to main. Actual
PR-base reads still take precedence when reviewing an existing PR, and an
unreadable actual PR base still skips freshening.

No wire field, protocol range, credential scope, lease fencing or job schema
changes: `base` and `epic` are existing packet fields with these meanings.
Deploy both repository fixes to obtain the complete behavior; an installed
runner is upgraded by its operator. Preparing these changes does not restart
the active runner or change live scheduler configuration. A future ATC main
merge may deploy through the existing D84/D90 CI gates.

Validation includes failing-before-fix cases and regression matrices for
cross-repo dispatch, caller overrides, malformed/missing branches, ancestry
cycles/depth, API failures, human holds, retarget/head/body/parent races,
native and receiver-owned merge paths, final epic release, historical main
merges, and runner recovery. Local bare-Git fixtures separate epic commits
from unrelated main commits; fake GitHub/provider CLIs and a dedicated
disposable PostgreSQL keep tests off live services.

Rejected: testing only the board-edit script or documentation, accepting
main when an epic branch cannot be resolved, relying on agent prose to choose
the base, treating a matching head SHA as proof of an unchanged PR base, or
rewriting already released history.

## C17 — Verify completed work with observable test progress

2026-10-03, operator instruction after atc PR #15 exhausted both conflict-fix
attempts at the 300-second shell inactivity limit. Both attempts reported a
local conflict resolution, then hid pytest output behind `tail` and never
pushed. The operator requested tests only when implementation is ready, before
PR creation, and output that prevents false stall detection.

Complete implementation, acceptance coverage and the self-review/fix batch
before executing tests. Run required full gates once before draft creation or
repair publication. After a failed gate, complete the repair batch and rerun
affected gates; do not repeat passing gates without a relevant change. This
supersedes the older test-first/TDD execution ordering in runtime prompts and
the active control playbook, constitution and task-authoring templates. Named
acceptance coverage and all publication gates remain mandatory. Historical
commit-pinned specs are not rewritten; the current runtime execution-order
instruction explicitly preserves their tests and acceptance criteria.

Build on C13's `autop-tool-output` instruction: tracked Claude runs now receive
a PreToolUse guard that rejects recognized direct test commands without the
wrapper, and test commands inside pipelines, redirections, background jobs,
compound shells or nested shell strings. It returns a concrete corrected
command shape before execution. This is a bounded usability check for common
commands, not a security sandbox or a general shell parser. Codex/Gemini receive
the shared instructions; they do not have this Claude hook.

The capture wrapper makes direct pytest invocations verbose, including
`python -m pytest`, and sets Python unbuffered output without changing test
selection, other gate options or the exit status. Progress remains attributed
to the original command. All runtimes read the per-command output marker; the
watchdog also checks real output growth at its deadline when the runtime emits
no intermediate events. Output-free heartbeats, stale markers and ambiguous
concurrent commands do not prove progress. Long individual tests must report
meaningful progress; generic sleep/heartbeat loops must not conceal a hang.

No wire, schema or timeout changes. Ship the runner update between jobs; do not
hot-edit an installed package or restart an active job. The PR's needs-human
hold is not removed by this code change.

Rejected: running baseline/red/green suites between implementation steps;
weakening final verification; increasing/disabling the stall timeout; fake
periodic output; silently rewriting arbitrary shell pipelines; or relying only
on the same prompt warning already ignored by the failed Claude attempts.

## C18 — The intake skill mirrors epic integration branches on stories

2026-10-03, follow-up to C14/C16. The runner's bundled `autop-add-issue`
(runner `151a632`) now records the epic's `Integration branch: epic/NNN-<slug>`
line verbatim on every story body, creates that branch from the default
branch in each repository a story changes before filing that repository's
stories, and forbids pointing a story at the default branch as a shortcut.
Without this, every epic child filed by the skill would have been refused by
C16's dispatch guard. The template and the `--spec` error text stop naming
`<project>-autopilot`; the CLI already accepted any control repository name
(C3/D102). Rejected: appending the line automatically in `autop issue add`
(deferred; the skill must still create the branch and show it at
confirmation), and relying on the board repair alone.


## C19 — Human review requests require an open, ready PR

2026-10-03, operator report of web PR #21: Autop ATC requested example-user while
its PR was still a draft. The PR changes AGENTS.md, a restricted path; target
merge's designated-human handoff ran before its draft gate. C15's early
policy/failure handoffs must also respect draft readiness. Every human request
now re-reads the PR at the shared GitHub mutation boundary and sends nothing
unless it is open and explicitly non-draft. Read errors fail closed. Routine
requests retain their current-head automated-approval checks. Escalations still
record their explanation, needs-human label and incident while deferring the
GitHub reviewer request. Restricted-path verdict posting records a withheld
result if the request is deferred; later ready-PR evaluation can request the
configured human. No draft is marked ready just to notify a human.

Rejected: guarding only routine requests (already guarded), allowing policy or
failure notifications on drafts, or checking only an earlier GraphQL snapshot.
The final read narrows races; GitHub offers no atomic draft-conditioned review
request. No wire or schema changes. The main push uses the existing CI-gated
ATC deployment exception.

## C20 — Keep headless Claude verification attached to its shell tool

2026-10-05, operator-requested systematic repair after atc#21 again stalled.
The recorded run launched `autop-tool-output .venv/bin/pytest -v` with Bash's
separate `run_in_background: true` input. The C17 guard checked only command
text and allowed it. Claude returned a task id, ending the original tool's
watchdog attribution, then silently waited in a `while kill -0 …; do sleep 5;
done` shell. Real test output could not rearm that unrelated tool, which
correctly stalled at 300 seconds.

Runner PR #8 subsequently added the background-field guard. Replaying the
actual request against that merged guard exposed another gap: shlex split the
PostgreSQL URL assignment at `:` and `@`, hiding the pytest invocation after
it. Preserve complete shell words with whitespace splitting while retaining
operator tokenization. Cover unquoted/quoted database URLs and ordinary URLs
with both background and foreground flags; replay the actual recorded input.

Force `CLAUDE_CODE_DISABLE_BACKGROUND_TASKS=1` for every headless Claude
launch, including untracked runs and foreground subagents. This documented
Claude setting disables explicit and automatic task detachment. Set its
foreground Bash default and maximum timeout to the existing job wall budget;
the runner's absolute deadline, cancellation, lease loss and per-command
inactivity watchdog remain authoritative. The PreToolUse guard also rejects
the separate background input even when command text is correctly wrapped.
Shared instructions require waiting for the original foreground result and
prohibit sleep/PID polling as verification. No protocol, schema or credential
boundary changes. Upgrade the running checkout only after it drains.

Reference: https://code.claude.com/docs/en/env-vars

Rejected: increasing the inactivity timeout; emitting fake heartbeats; sharing
an unrelated command's progress marker with a polling shell; and relying on
another prompt-only warning. Tracking detached tasks across every provider
event shape is unnecessary when these disposable headless jobs can keep their
verification attached.

C20 live-retry follow-up: the first corrected run of atc#19 reached foreground
wrapped pytest, but a *different* root Bash call proposed alongside the
foreground review Skill remained queued without a tool result. Its watchdog
started at proposal and falsely expired after 300 seconds, killing the active
review tests. Deadline-time marker sampling already works; this was not a
missing Skill heartbeat. For tracked Claude runs, the existing PreToolUse Bash
hook records an opaque per-tool admission marker. A proposed shell waits for
that marker before its inactivity clock starts; completion cancels pending
admission polling. Each admitted tool still owns only its own output and
progress marker, and the absolute runtime deadline bounds never-admitted work.
A marker-write failure denies execution rather than silently losing the guard.
Untracked Claude and other providers retain their existing watchdog path.

Rejected: sharing nested test progress with the queued parent call, disabling
the watchdog during Skills, or increasing the inactivity timeout. Tests cover
queued siblings, actual test output, eventual silent admission, cancellation,
and hook denial/write failure. These invocation markers contain no command,
credential or protocol state and remain local diagnostic files.

Operator-authorized restart evidence (2026-10-05): production PostgreSQL,
ATC, backup and Caddy restarted on their existing images; `/readyz` returned
ready on build b9e48fff09a2d64df4a08d4d2a21c1f9201b3c56. Compose `start`
also tried its historical migration dependency (image 63949a5…), which safely
refused the already-newer migration 6. Restored the existing ATC/Caddy/backup
containers with `docker start`; do not use dependency-aware Compose `start`
for an operational restart of this stack. The brief outage fenced the live
atc#21 attempt; its runner stopped on 409 and the plane reconciled no PR before
requeueing. Production diagnostics used the read-only atc-diag account; the
restart used the operator's existing registered SSH key. No release, schema,
credential, DNS or infrastructure changes were made.

Final repair proof: runner commits dde297e and 894013560fdea1b8ee42e3717a11940fb4fe5d97
passed Linux/macOS CI; the complete local suite passed 1,153 cases. The live
atc#21 job 5d1a5609-a6ed-4c19-a62c-a83dae86c56d ran foreground wrapped pytest
against disposable PostgreSQL and completed 1,180 tests in 486.39 seconds,
without detachment or shell-phase stall. Its original attempt then lost its
lease for a separate, confirmed host suspension: macOS recorded Clamshell
Sleep at 13:23:47 +0400, Maintenance Sleep at 13:23:57, and lid wake at
13:27:11. Heartbeats stopped and the plane expired the lease at 09:24:54 UTC;
the runner stopped on its first resumed heartbeat's 409, and reconciliation
preceded retry. Retain this fencing behavior; do not extend leases or pretend
an asleep runner is active. The new attempt is active on the corrected runner.
Atc#19's same-shell-stall hold is also returned to Todo for the corrected runner
once the epic's active sibling releases its lock.


## C21 — Verify published PR identity through the REST head repository

2026-10-05, operator-authorized repair of web#8 / web PR #21. The GitHub CLI
GraphQL `headRepository.nameWithOwner` projection returns an empty string for
this existing same-repository App-authored PR, while REST reports
`head.repo.full_name = autop-dev/web`. The runner consequently classified
successful PR creation as `pre_review_failed` with a repository mismatch.

Read PR refs through the existing job-authenticated `gh api repos/{repo}/pulls/{pr}`
path, using REST's head repository, branch, SHA, base, draft and state. Preserve
the same-repository and exact-approved-head checks; an unreadable response or
missing repository identity cannot authorize publication. No credential,
protocol, review-policy or retry-budget change is needed. Regression cases
cover same-repository, fork, missing identity, malformed responses and read
failure, plus the existing implementation/recovery flows.

Rejected: assuming the head repository equals the target when GraphQL omits
its identity, which would weaken fork rejection; increasing pre-review retries,
which cannot repair a deterministic publication identity error.

The operator also authorized a graceful local runner restart and repairing
PR #21 to target `epic/004-job-detail-insight`. Its current head already contains
the actual epic base, so no rebase, force-push or code change is required.
The draft must receive current-head pre-review approval before promotion.


C21 verification and rollout (2026-10-05): runner `dc92ddc44816b3c7aaa15a3f7c392cbc7c088838`
passed all 1,163 local tests, ruff format/lint, bash syntax, shellcheck, plist
validation and bundled skill checks. GitHub CI run 37308168127 passed on macOS
and Linux. A live read-only call of the corrected helper resolved web PR #21's
repository and exact head successfully.

The local runner drained without cancelling its active lease. That atc#10 run
reached its existing deadline, preserved unpublished commits to `feat/issue-10`
and reported its terminal result before process exit. Reinstalled the tested
checkout with the existing uv-managed venv and restarted the runner; it
registered all five repos and both runtimes and resumed claiming work.

Web PR #21 now targets `epic/004-job-detail-insight`, with its original head
`27a8e513aba152bb6378695c0955639ef50e3a4f` intact. Corrected the release metadata,
removed the premature human reviewer request and the issue's false publication
hold, and restored its card to In Progress. It remains a draft awaiting fresh
current-head pre-review approval; no manual approval or ready transition was
used to bypass the configured review stages.

## C22 — Reuse live native dependency evidence within the job token scope

2026-10-05, investigation of implement job
`6ecedb6f-2b41-4816-95c6-9a8249df710a` for atc#10. The job failed before
launching an agent (zero turns, no process return code) after about 17 seconds
with `could not verify implementation holds`. Multiple fresh jobs repeat the
same failure at the sweep interval. Both existing native blockers, atc#6 and
runner#1, are closed, and the issue repeats them in `Blocked-by:` body lines.
The runner currently reads their live native states, then redundantly reads
runner#1 with the job's ATC-repo-only Coder token, which cannot read that private
repository. Earlier agent logs confirm that token's runner-repo reads return
404. No direct cross-repo read is needed for a blocker already returned by
the worked issue's live native dependency endpoint.

Reuse a closed native dependency only when its exact GitHub API issue URL
identifies the same organisation/repository/issue as the body reference.
Process every returned page before clearing body refs. Open or malformed
native dependencies still hold; unmatched or body-only dependencies still
require a successful read and fail closed when unreadable. Preserve repo-only
tokens, current-lease publication boundaries and the live-read requirement.
This is a runner read optimization under C9; the plane already has its own
organisation-scoped read authority and its hold decisions stay unchanged.

Also replace the inherited-PR report's headline when a hold overrides its
initial success and render `implementation_blocked` with the actual reason.
The original synthetic success carried `Agent exited rc=None ... died mid-run`,
which is not process evidence and survived the hold override unchanged.

Rejected: widening the Coder token, trusting the queued packet's historical
dependency state, treating failed reads as closed, removing body fallback
checks, or increasing retry limits. No protocol or scheduler-policy change.
Keep this repair separate from the remaining cross-repo implementation work:
atc PR #27 remains a draft, and human task atc#26 records the missing runner
half and the required sizing/spec update for feature 005 US1. Fixing this
read failure does not complete that work or approve its publication.

C22 verification (2026-10-05): runner commit `b1a7a45` passed all 1,173 tests
in 384 seconds, ruff format/lint, bash syntax, shellcheck, plist validation and
bundled skill/frontmatter/packaging checks. Control's eight tests passed. A
read-only diagnostic fed the current atc#10 issue and native dependency data
into the corrected helper with every additional read refused: it cleared the
two closed blockers using only the worked issue and its dependency endpoint.
The change is isolated from the active runner; live activation remains a
separate operational step.

C22 local rollout (2026-10-05): the operator explicitly requested updating and
restarting the locally running runner. PR runner#9 was already merged, with
all macOS/Linux Python, shell and deployment CI gates successful. Drained PID
77692 to a clean exit before changing its installed checkout. Fast-forwarded
local runner main to `82dea691432ec62fdabe559cd4aab9069263305e` (the merged tree
matches tested `b1a7a45`), reinstalled the editable package with the existing
uv-managed venv, and restarted it with its existing runner configuration and
direct-host execution mode. New PID 8610 successfully registered all five
repositories and both configured runtimes against api.autop.dev; protocol
remains 1..10. No credential, scheduler-policy or issue/PR hold change.

## 2026-10-05 — End implementation at verified draft publication

ATC issue #22 produced draft PR #23 and green CI, but its implement agent
entered a silent 540-second `gh pr checks` loop. The 300-second shell inactivity
watchdog correctly stopped that command, producing a recovery hold. The
legacy implement prompt allowed finite remote-CI observation despite assigning
all post-draft stages to the plane. Remove that permission and explicitly end
the agent run after verifying draft publication; record pending CI in the PR
body and let plane-owned CI-fix/review jobs handle subsequent failures. The
deferred-publication path already ends at committed local gates.

Rejected: raise the shell watchdog deadline, fabricate output heartbeats, or
convert an arbitrary stalled run into success merely because a PR exists. Those
approaches can hide unfinished verification. Keep local gates and publication
proof mandatory and preserve stall failure handling. This is a deliberate
clarification of the ported core's implement prompt, not a protocol change.

Operator-requested PR recovery also moves the feature-009 implementation
decisions from ATC into its control spec and completes the companion README
correction. No live project config, credentials, scheduler or runner service
installation changes are part of this repair.

## C23 — Public skills as Autop's single source of truth

2026-10-05, operator decision. `autop-dev/skills` is a PUBLIC Apache-2.0
repository and the single source of truth for every Autop skill. `runner`,
`control`, `atc`, `web` and `landing` remain private. The seven spec-kit skills
retain their MIT attribution in NOTICE. D16's interactive-only development
still applies to the skills checkout; publication does not activate scheduling.
Control's `.claude/skills` and `.agents/skills` remain unchanged for now as
transitional copies; a later task may switch their discovery to the public repo.

Remove runner's bundled skills: job execution needs no installed skills because
prompts come from ATC. Keep `autop skills install` as an explicit thin clone or
fast-forward-pull of https://github.com/autop-dev/skills into `~/.autop/skills`,
copying each `skills/<name>` into `~/.claude/skills` and `~/.agents/skills`.
Preserve `.autop-bundled` marker ownership: never overwrite an unmarked
directory. `autop skills list` lists installed managed copies locally. `--ref`
pins a tag or commit; omitting it returns to main with fast-forward-only
updates. No other runner command gains a skills-related network call, and no
protocol change or range bump is needed.

Rename `add-autop-issue` to `autop-add-issue`; installation removes the legacy
copy only if it carries the marker. Installer tests may use real Git solely
against disposable local bare repositories, with no live network or provider
CLI. Public skill checks validate directory/frontmatter names, descriptions
and recognizable token formats. Spec-kit skills supply instructions, not the
control checkout's `.specify` helpers; verify compatible helpers before use.
Update pending spec references to the public skill paths without mutating
GitHub issues or re-pinning already published work in this session.

Rejected: maintaining divergent runner/control bundles as independent sources,
keeping the old skill name, overwriting user-owned skills, fetching skills at
job startup, resetting divergent local Git work, or publishing private product
repositories. Public GitHub repository creation remains restricted: prepare and
commit locally, then stop for the operator to create and push `autop-dev/skills`.
Do not push any checkout until the operator confirms that repository exists.

C23 publication authorization (2026-10-05): the operator explicitly requested
creating the public repository and opening all necessary PRs. Created
https://github.com/autop-dev/skills as public; publish the original initial
commit on main as the PR base and the reviewed corrections on a feature branch.
Runner and control changes use PR branches incorporating their current main.
Rejected: publishing the review changes directly to main or creating a remote
for the local design repository. PR creation does not authorize merging, live
runner reinstallation, App installation or production deployment.

## C24 — Break the implement loops on sibling-repo holds and kept-branch splits

2026-10-06, board investigation (operator-requested monitoring loop). Two
deterministic refusals re-dispatched a fresh implement job every sweep:

1. **Sibling-repo holds.** web#22 (`Blocked-by: autop-dev/atc#21`, closed and
   natively linked) ended `could not verify implementation holds` eight times
   in 20 minutes *after* C22 was live, as atc#10 had ~50 times before it. The
   repo-scoped Coder token cannot read the sibling issue, and GitHub also
   omits that row from the worked issue's native endpoint, so C22's reuse never
   applies. The runner reported `implementation_blocked`; the card went Blocked;
   `rule_unblock` (org-wide view) saw the blocker closed and moved it to Todo;
   the sweep picked it again.
   Decision: the runner leaves an *unreadable* blocker in another repository of
   the same organisation to the plane. A readable one still holds; an
   unreadable same-repo or other-organisation reference still fails closed.
   The plane already re-reads every non-blocked implement report live with
   organisation scope (`implementation_hold.verify_report`) and re-checks at
   each promotion boundary (`actions`, `verdicts`, `review`), and the sweep
   never picks a card with an open blocker. This narrows C22's rejection of
   "treating failed reads as closed" to the one read the job token can never
   make; the live read still happens, on the plane.
2. **Kept-branch split.** skills#2: an operator-cancelled run left one
   unpushed commit on top of the pushed `feat/issue-2`. `branch_ahead_count`
   reported the split as None, i.e. orphan `unknown`, retryable, and the plane
   mapped an `unknown` orphan to plain `failed` with no bound — three attempts
   every five minutes, indefinitely. Decision: a proven split is its own class,
   `diverged`, refused effect-free with `needs_human` and handed off through
   the existing orphan task (card Blocked behind the task); nothing local or
   remote is touched. The plane also counts an `unknown` orphan on the
   transient reuse-unavailable cap (12) so a failing branch/PR query can no
   longer loop unbounded.

Rejected: widening the Coder token (credential boundary), passing dispatch-time
blocker states in the packet (stale, and a wire change), letting an agent
reconcile a split branch, resetting or force-pushing either side, and a
plane-only fix that would still have burned an agent claim per sweep. No
protocol change: `diverged` rides the existing free-form refusal detail, and an
older plane maps it to plain `failed` exactly as before.

## C25 — A live PR job locks its issue's card against a new implement

2026-10-06, board investigation. atc#7's implement succeeded at 22:05 with
draft PR #32; four minutes later the sweep dispatched another implement for
the same card. Its three attempts were abandoned in nine seconds on the
busy `feat/issue-7` worktree (the draft's pre-review held it) and the plane
escalated `transient worktree contention exhausted`, labelling a healthy
issue `needs-human`. Since draft-first (C15) the card stays In Progress while
its draft is pre-reviewed, and the sweep's working set counted only live
`implement`/`epic_finalize` jobs, so the card looked unworked.

Decision: a live job of any other kind whose target is one of the card's open
linked PRs covers that card (the same "already being worked" lock). Those jobs
use the issue's worktree; the card becomes pickable again when they end.
Rejected: excluding every In Progress card with a draft PR (the runner's
open-PR path is the existing re-drive for a stranded draft) and slowing the
runner's busy-tree retries (the dispatch was the defect, not the backoff).

C25 addendum (2026-10-06): runner#16, the draft for runner#2, carries no
native closing reference, so it is not among the card's linked PRs. The lock
also matches a live PR job's head branch (`packet.branch` or
`packet.pr.branch`) against the card's `feat/issue-N` in the same repository.

## C26 — Plane downtime does not expire runner leases

2026-10-06, board investigation. The atc release at 23:13 UTC answered 503
for about 50 seconds. Runner heartbeats failed throughout, and within three
seconds of serving again the plane fenced three live leases (control#3 after
101 agent turns, web#14, atc#34). Each was reclaimed, and control#3's
worktree was set aside and restarted from scratch. Every push to atc main
deploys (D90), so this discarded live work on every release.

Decision: at startup, before serving or sweeping, the plane extends every
live lease to at least one `runner_lease_seconds` window from now. Only
`expires_at` moves: epoch, attempt and holder are unchanged, no lease is
shortened, and a runner that really died is fenced one window later.
Rejected: a longer lease TTL (slows recovery from real runner loss),
counting failed heartbeats on the runner (the plane is the lease authority),
and zero-downtime blue/green releases (an infrastructure change, restricted).

## C27 — A completed pre-review repair releases the per-head cap

2026-10-06, board investigation. atc#34's pre-review repaired `6a2b767` to
`5c5a61a`, then `5c5a61a` to `d3c9516` (fix `ok`, push verified). The next
pre-review of `d3c9516`, which had never been reviewed, was refused as "attempts
exhausted on unchanged head". atc#27 and runner#5 ended the same way.
`_pre_review_retry` records the pushed SHA as the sequence's head without a
reset. That rule (core 23baf41) is for an *incomplete* repair, so a partial
push cannot buy a fresh budget. Under draft-first (C15), every completed
repair also takes this path ("requires approval after repairs; still draft"),
so each draft got at most two review rounds in total.

Decision: pin the pushed head only when the repair was incomplete
(`fix_retryable`, or `fix.ok` not true). A completed repair is a moved head,
and ed6add5's per-head rule releases the cap as it would for any new commit.
Rejected: raising `MAX_PRE_REVIEW_ATTEMPTS` (still caps progressing drafts and
lets an unchanged head buy more runs) and a new total-round cap (a policy
change with no observed need; each round already requires a verified new head).

## C28 — No human review requests on epic-targeted PRs

2026-10-06, operator request: "Remove human review requests for Epic
targeted PRs." Routine reviewer requests already skipped `epic/*` bases
(C15), but three other paths still requested `example-user` on every child PR and
the merge waited for that approval: the restricted-path policy in the
verdict poster (`AGENTS.md`, `DECISIONS.md`, workflows, deploy), the
automerge sweep's designated-human request with its restricted-path merge
requirement, and escalation hand-offs with `designated_reviewer`.

Decision: for a PR whose base is an epic integration branch, none of these
request a reviewer, and restricted paths do not require a human approval to
merge into the epic. The approval review notes that the epic's release PR
reviews those paths. Escalations keep their `needs-human` label and comment.
The release PR (`epic/*` → default branch) is an ordinary PR, not a
promotion, so it carries every restricted change and keeps the full human
gate; nothing reaches the default branch without it. An explicit
`human_reviewer_approve_needed` target rule for `epic/*` is operator config
and is still honoured. A manual review request still blocks merge until
answered.
Rejected: removing the restricted-path gate everywhere (removes the only
human check before production) and silently dropping requests while still
waiting on the approval (stalls every restricted child).

## C29 — Approvals do not consume PR-review rounds

2026-10-06, board investigation. web#27 and web#28 (children of
`epic/006-console-design`) were approved twice by the reviewer bot (once
more by the operator). Each sibling merge into the epic made them conflict;
`conflict_fix` merged the base in, and the new head needed a fresh review.
That review was refused as "review rounds exhausted (2 of 2)", and both PRs
were labelled needs-human. The core's `_reviewer_review_count` counts every
Reviewer App review. That bounds a non-converging request-changes loop, but
it also counts approvals. With epic siblings landing one by one, an
approval-only history exhausted it.

Decision: count only the Reviewer App's non-approving reviews toward
`MAX_REVIEW_ATTEMPTS`. Two rejections still hand off to a human; a re-approval
after a base merge does not. Rejected: resetting the count on a base-only
merge (needs merge-commit classification) and raising the cap (still strands
long-lived epic children).

## C30 — Surface a person's stalled draft behind a Ready for Review card

2026-10-06, operator question "why is atc PR #29 stuck?". The PR was a
recovered branch the operator opened as a draft (`feat/issue-18`), its card
was already Ready for Review, and its CI was cancelled in the Actions outage.
No automatic path could move it: stranded-draft pre-review takes only
Coder-App drafts, review and merge skip drafts, and the card was not
pickable. The operator reran CI and marked it ready.

Decision: each sweep with a complete open-PR list keeps a plane-only
escalation (`human-draft-stalled`, scope `pr:<repo>#<n>`) open for every open
`autop` draft that a person opened from `feat/issue-N` while that card is
Ready for Review. It resolves itself once the draft is marked ready, merged or
closed. It shows in the console's "Needs a human"; nothing is commented or
labelled on the person's PR.
Rejected: pre-reviewing human drafts automatically (a person's draft is
their own signal that it is not ready) and a GitHub comment/label hand-off
(noise on the operator's own PR).

## C31 — Bound the implement self-review loop by passes and deadline

2026-10-06, operator request to analyse atc#20. The implement run finished its
code at 21:49Z, then ran six back-to-back `/code-review high` passes. Each
pass reported 4–10 new low-severity test-hardening findings, the agent fixed
and committed them, and that commit made the next pass mandatory. The prompt
said to "repeat the fresh full-diff review … until that final diff has no
unresolved actionable findings", with no cap and no deadline. The final full
`pytest -v` (about 9 minutes) started at 22:20Z. The gate watchdog killed it
after 233s, five minutes before the 3600s deadline, so the issue went to
implement recovery with unverified WIP on draft PR #33. Only one PR-guard
denial fired; the loop came from the prompt, not the guard.

Decision: `implement_contract` allows at most three high-effort review
passes. The agent re-reviews after a fix batch only when the pass reported
a blocking finding (production behaviour, security, tenancy, secrets or an
acceptance criterion) and a pass remains. Otherwise it makes no further
review-driven commits and lists the non-blocking findings as follow-ups in
the PR body. That leaves the last review fresh for the pre-PR guard. The
agent starts no new pass when less than 20 minutes remain before
`$AUTOP_RUN_DEADLINE`. The draft PR waits on no unresolved *blocking*
findings, not on zero actionable findings. Independent pre-review on the
plane still reviews every draft.
Rejected: a runner-side counter that kills the loop (the agent cannot see it
coming and loses the gate window anyway), relying on the guard's
three-denial budget (it counts PR attempts, not review passes), and raising
the implement timeout (a non-converging loop fills any budget).

## C31 — Lease clocks restart when runners can reach the plane again

2026-10-06, board investigation. After the `db2ac7e` release, a pre-review and
an implement were fenced at 06:14:33 UTC and requeued, although C26 was live.
The release (`deploy/release.sh`) starts atc and waits for its healthcheck,
then force-recreates Caddy with `--wait`. Runners saw 503s and then
connection errors for about 2.5 minutes. C26's grace ran at process startup,
when no lease had expired yet; the sweep kept running while the proxy was
still down, and fenced the leases once their window passed.

Decision: the background lease sweep of a fresh process waits for the first
`/api/runner/` request, at most 10 minutes. That request first runs the
same grace (every live lease gets one window from now), then is handled. One
reachable runner releases the hold for all. If none arrives in 10 minutes,
fencing resumes, so a runner that really died is still recovered.
Rejected: reordering or overlapping the release steps (production
deployment change, restricted), and a longer fixed startup grace (guesses the
proxy delay; still fails on a slow release).

C31 correction (2026-10-06): the incident's cause is misattributed above. The
runner Mac's lid closed at 10:12:42 +04 (06:12:42 UTC), and it slept from
06:13:41 to 06:16:05 UTC (`pmset -g log`). The release's 503s and the later
connection error were real, but the runner could not heartbeat either way,
so the fencing at 06:14:33 is explained by runner sleep. Whether the proxy gap
alone exceeds a lease window is unproven. C31 stays as a cheap safeguard for
that gap. The later losses on runner#3 and atc#33 (07:00–07:30 UTC) were also
"Maintenance Sleep" cycles. Mitigation on the operator machine:
`caffeinate -i -s -w <runner pid>`, re-armed whenever the runner restarts. Lost
attempts still charge the pre-review cap, so atc#33 was handed off as
"exhausted on unchanged head" without any completed review. Open follow-up,
not changed here.

## C32 — Autop Coder pushes prove implement-branch ownership

2026-10-06, atc#30. Implement job `d4fbe0d5` resumed `feat/issue-19` as
`resumable` and pushed four commits (10:14–10:32 UTC, all as
`autop-coder[bot]`). At 10:33 the runner could not reach the plane (connect
and read timeouts; no Mac sleep in `pmset -g log` and no ATC release in that
window, so the cause is unknown). The lease was superseded and the attempt
ended `lost`, without a report. The ownership ledger (D39, the core's
receiver-ownership record) only learns heads from a settled attempt's
`branch_head`. So the next implement run, 15 seconds later, saw head
`c2be366` as unowned and classified the branch `foreign`. It filed orphan
human task atc#24, and after #24 was closed with the branch unchanged, the
same task again as atc#30, for work Autop had published itself.

Decision: the plane records ownership from GitHub. A verified `push` delivery
to the Autop ATC App (it already subscribes to Push) whose sender is the
Coder App's bot, to a live `feat/issue-N` head, is stored in
`pushed_branch_heads`. It is stored for each project the delivery concerns
that has an implement job for that issue, keyed by workspace and project.
`implement.recovery_state` puts the newest ten of those heads first in
`owned_branch_heads`. Only the plane mints Coder tokens, one per job, so such
a push is proof that an Autop job made the head, however its attempt ended.
The runner's checks are unchanged: the checkout must equal the remote head
and no closed PR may name the branch before it resumes. A project that never
ran the issue (another tenant owning the same organisation, D23) records
nothing. Rows are pruned after 90 days. No protocol change: the packet field
already exists.

This changes how the core keeps its ledger: the core's record came only from
the receiver's own runs. Rejected: runner-side push events during the run (a
wire change in both repos, and still lost if the push lands just before the
connection drops), and accepting a late, record-only report from a superseded
lease (it weakens fencing for a stale epoch). Limit: a push before this
release was never recorded, so atc#30 is still resolved by hand.

## C33 — Removing a card's structured blockers releases it

2026-10-06, operator-requested fix for atc#10.

ATC #10 was Blocked by the sweep on two native `blocked_by` links. The
operator re-scoped the issue and removed both links; the card stayed Blocked,
and the next sweep's `rule_unblock` saw no blocker and escalated it as a
freeform block (`needs-human` plus the policy comment). The sweep now reads
the issue timeline of each Blocked card that would be escalated as freeform:
a `blocked_by_removed` event means the card waited on structured blockers
that a person removed, so the card moves to Todo like a card whose blockers
closed. A failed native-blocker or timeline read now leaves the card alone
for that sweep instead of counting as "no blockers" (it used to escalate).
A card that a person later moves back to Blocked by hand without a reason
is released again; the rare false release only re-queues work, whereas the
false escalation stopped it.
Rejected: matching the sweep's own past `blocked` report in `sweep_runs`
(pruned by retention, and blind to cards blocked before a restore) and
handling the `issue_dependencies` webhook (the sweep already reads blockers
every pass; the webhook would only shorten the delay).

## C34 — The next pre-review of a declined head judges the decline

2026-10-06, observed on control#10: a pre-review repair declined its only
blocker (`DECLINE:` / `reason:`) without a push, the next pre-review of the
unchanged head re-raised the identical finding because it never saw the
decline, and the per-head cap handed the PR to a person after two identical
rounds. ATC now records the declined head in the per-head pre-review
evidence and, while the head is unchanged, adds the coder bot's newest strict
`DECLINE:` block to the next pre-review's `anchors` as round-2 context. C15
holds: a decline is never approval; only a fresh reviewer APPROVE of the head
publishes the draft, and a rejected decline still reaches the cap. `anchors`
already exists on the wire, so the protocol range is unchanged (atc#38).
A write-access person removing `needs-human` from an open draft now resets
the per-head sequence and queues a pre-review; before, an unchanged head
re-capped at once and the hand-off could only be undone by a new commit.

A PR-scoped hold also stops the sweep from re-picking the PR's issue
(atc#39): an open linked PR with `needs-human` is a skip reason, so implement
no longer re-publishes the same draft every sweep (atc#33).

Rejected: treating an all-declined repair as approval (contradicts C15);
raising the per-head cap (buys identical reruns); a new packet field (needs
a paired protocol bump for no added information).

## C35 — A final approval supersedes a stale pre-review failure on its head

2026-10-07, observed on web#33: a forced final review approved a ready PR's
head after its pre-review had failed on a declined repair. The failure status
stayed in the rollup, `mergepolicy` read the PR as failing, and automerge
held an approved PR. With pre-review configured, an `APPROVE` verdict now
re-posts `Autop / pre_review` as success on the approved head (atc#40).
Drafts are untouched: C15 still promotes only on a pre-review approval.

Rejected: excluding Autop's own contexts from the merge rollup (would also
hide a live pre-review failure) and requiring a person to re-run pre-review
on a ready PR (no path exists for non-draft PRs).

## C36 — Cross-repository epic finalization is a known gap; release by hand

2026-10-07, observed on control#1 (spec 006): every child is merged into
`autop-dev/web`'s `epic/006-console-design`, but the epic issue lives in
`autop-dev/control`. `boardrules.rule_finalize_epic` emits the finalize for
the epic's own repository, and `epic.build_epic_finalize_job` refuses on
every sweep ("cannot find integration branch") because the branch is not in
control. Nothing escalates, so the epic and its dependants (web#23) wait
silently. The epic body's `Integration repositories:` line names the real
targets but no code reads it.

Interim: the release PR was opened by hand (web#34, `Closes
autop-dev/control#1`), unlabelled so it waits for the operator's approval
like every epic release. Follow-up (needs a spec): finalize per listed
integration repository, carry the epic's repository in the packet (a paired
protocol bump), close the epic only when every release PR has merged, and
escalate a refused finalize instead of retrying it silently.

Rejected for now: building the cross-repository finalize unsupervised (a
wire change and a new release contract) and hiding the refusal.

Resolved by spec 012 (`specs/012-cross-repo-epic-release/`, 2026-10-07):
coordinated per-repository releases, protocol 11, escalation instead of
silent refusal.

## C37 — A reclaimed job waits for its own superseded attempt

2026-10-07, observed on web#23: a Mac sleep expired an implement lease, the
plane requeued the job, and on wake the same runner claimed it again while
its superseded attempt still held the worktree. Every new attempt was
abandoned as busy and the job's three attempts were spent in about six
seconds, handing the issue off as "transient worktree contention". The
runner now tracks live attempts by job id; a reclaimed job stops its fenced
older attempt and waits up to 120 s (the new lease heartbeating) for the
worktree before running. A stuck attempt still hands the claim back, so the
plane's contention hand-off is unchanged (runner#21). No wire change.

Rejected: raising `max_attempts` (the burst would spend any budget) and a
plane-side delay before requeueing an expired lease (slows every genuine
runner-loss recovery to fix a same-runner race).

## C38 — Implement agents read a sibling repository's 404 as token scope

2026-10-07, from atc#14. The implement job for cross-repo story atc#12
delivered the ATC half, met `Could not resolve to a Repository` on
`autop-dev/runner`, and filed a human-task asking to install the Autop Coder
App there. The installation already covered the repository. The publishing
token is minted for exactly the job's repository (`repository_ids=[repo_id]`,
D-A, C22), so the 404 was scope, not access. The runner's implement contract
said "open one PR per repo" and nothing about the token's scope, which invited
the guess.

The implement contract now says the token covers only this job's repository,
that a sibling repository's 404 is that scope, and never to request an App
installation, repository access or a wider token. The agent delivers its own
repository's tasks, lists the other repository's tasks as undelivered in the
PR body, and files one human-task asking for a repo-local child issue pinned
to the same `Spec:` line, without blocking the worked issue on it. "One PR
per repo" became "one PR in this repository". The leftover from atc#12 is
runner#20, a repo-local child of epic atc#9, following the US4/runner#10
pattern. Prompt-only change to the core's implement contract; no wire,
protocol or plane change.

Rejected: widening the Coder token to every project repository (breaks the
D-A least-privilege boundary), and having the agent file the child issue
itself (its token cannot reach the other repository either).

## C39 — A feature declares every file its jobs need beyond the four documents

2026-10-07, from landing#16. Spec 013's US2 binds its copy to
`contracts/content.md` (FR-007), but the feature had no `inputs.json`. The
implement packet therefore carried only `spec.md`, `plan.md`, `tasks.md` and
the constitution (spec 005 legacy mode). The job's token cannot read control,
so the coder wrote the copy from the spec instead. Pre-review flagged it, the
repair declined it as unreadable, and a second repair searched the runner's
whole disk until the runner killed it. ATC then handed the PR to a person.
The plane behaved as spec 005 designed it. The gap was in authoring: neither
this playbook nor `autop-add-issue` asked for the manifest. Authoring now
writes `inputs.json` (version 1, path and raw-byte sha256 per file, under
`contracts/` or `inputs/`) for every file a story's tasks bind to, before the
spec commit that issues pin. Spec 013 gained its manifest, and its open issues
moved to the new commit.

Rejected: having ATC stage the whole feature folder (it would bypass spec
005's declared, hashed and bounded inputs and their limits), and widening the
Coder token to control (breaks D-A least privilege).

## C40 — The runner releases itself from `main` under the CI deployment exception

2026-10-07, operator-approved in the intake chat for spec 019
(`specs/019-runner-release-publishing/`). The public installer fails because
`autop-runner` was never published and `ghcr.io/autop-dev/runner` is absent;
the existing tag-triggered release workflow never ran to completion. The
operator chose public distribution (PyPI wheel, public multi-architecture
GHCR image) and an automatic release: after `autop-dev/runner`'s CI gates pass
for a push to `main`, a release run publishes the image, the wheel, the git tag
`v<version>` and a GitHub release whenever the declared version has no tag
yet. This extends the D84/D90 CI deployment exception (atc, web, landing
deploys from `main`) to the runner's release artifacts. PRs never publish;
the trusted publisher is registered for `release.yml` and environment
`release`; no index or registry token is stored. Constitution VI and the
self-development hazards in `AGENTS.md` are amended with this entry.
Per-feature rationale and rejected alternatives: `F019-1`–`F019-7`.

Rejected: a self-hosted wheel on `autop.dev` (hides nothing, adds a
cross-repository deploy identity and custom upgrade logic); releasing every
`main` push with development versions; manual tag pushes (today's broken
state).

## C41 — The CI screenshot artifact is the visual proof; review never blocks on human-only evidence

2026-10-07, operator decision after `autop-dev/web#43`. Spec 016's SC-004
asked for a maintainer-uploaded screenshot pair as an inline PR attachment.
Pre-review flagged its absence as BLOCKING; the repair job, holding only an
Autop Coder installation token, cannot upload GitHub inline attachments (no
public API exists for them), so it declined twice and the per-head cap
handed the PR to a person. No App can ever satisfy that requirement.

The visual proof of record is now CI: web's workflow captures
`tests/screenshots.spec.ts` on every PR and `main` run after `npm test` and
uploads `screenshots/` as the Actions artifact `screenshots-<head sha>`
(30 days). Jobs still capture and inspect screenshots locally. Inline PR
images are optional and human-added. The shared review rubric (ATC and
runner copies) now says screenshot proof is satisfied by that artifact and
by the job's own inspected captures, and that a missing inline image or any
evidence only a human can supply is never BLOCKING, at most SHOULD or NIT.
This supersedes C6's inline-attachment requirement; pinned specs that ask
for inline attachments (002, 006, 010, 015, 016 and others) stay unchanged
and are read through this entry. Proof images still never enter Git.

Rejected: release assets (a release per PR head pollutes releases and needs
`contents: write` in CI); an evidence branch in Git (C6 already rejects proof
binaries in Git); a GCS bucket (new infrastructure, identity and retention to
operate); an ATC gate that checks the artifact through the Actions API
(deferred: needs `Actions: read` on the Autop ATC App, an App permission
change).

## C42 — A conflict_fix waits while another job holds the PR branch

2026-10-08, from landing#20. ATC queued a `conflict_fix` for the PR while an
`address_review` was running in the same branch worktree. The runner claimed
it three times in six seconds, found the checkout busy each time and handed
it back; abandons requeue at once, so the attempts ran out long before the
holder finished, and `_abandons_exhausted` posted a false
`transient-worktree-contention` needs-human. The holder had merged the base
itself, so the PR was already mergeable.

`build_conflict_fix_job` (atc 435918a) now refuses while another live
(queued, leased or reconciling) mutating job of the project has the same
`packet.branch` in the repository. The sweep notes the refusal and asks again
on a later pass if the PR still conflicts. An existing live `conflict_fix`
still returns unchanged when the same job is requested again. The runner's
worktree lock remains the backstop for the small race between the check and
job creation, and for the reverse order (a repair queued beside a running
`conflict_fix`). No wire or protocol change.

Rejected for now: a growing delay before requeueing a contention abandon
(still burns a claim per retry, and the right delay depends on the holder's
remaining run).

## C43 — A branch is a queue: one change-making job per branch at a time

2026-10-08, from landing#20, superseding C42 as the safety rule. C42 refused
only a `conflict_fix` and only when it was created, so any other pair of
change-making jobs on one branch, or the reverse order, could still be claimed
into a busy worktree, abandoned within seconds and escalated.

`LeaseStore.claim_next` (atc f3dd8c8) now skips a mutating job while another
mutating job of the workspace on the same repository branch is leased or
reconciling, on any runner. The branch is `packet.branch`, or `packet.pr.branch`
for pre_review. A per-branch advisory lock and a re-check after the job is
picked close the race in which two runners both find no holder before either
commits. The waiting jobs stay queued in claim order (priority, then arrival);
other branches, read-only work and jobs with no branch are unaffected. A
reconciling holder keeps the branch until reconciliation decides. The console
queue says "the <kind> job running on its branch". C42's builder check stays
only as a filter against queueing a redundant fix: the holder usually merges
the base itself, and the runner's conflict_fix does not check for a conflict
before it starts the agent. The runner's worktree lock and the
transient-contention hand-off remain as backstops. No wire or protocol change.

Rejected: a growing delay before requeueing a contention abandon (still claims
into a busy checkout and guesses at the holder's remaining run); a partial
unique index over leased jobs per branch (the second claim would fail with an
error instead of waiting, and the migration would fail on any duplicate live
rows at deploy time).

## C44 — Protocol 13 lands on both sides; a plane bump never waits for a runner issue

2026-10-08, from the stuck pre_review queue. atc#54 (atc 9d8944a) shipped the
closing issue's pinned spec on `pre_review` and the PR repair jobs and gated
those packets to protocol 13, deferring the runner half to "a separate runner
issue" that was never filed. Every such job then sat queued behind a
protocol-12 runner with idle capacity (atc#58, landing#21, the repaired heads of
runner#29/#30); nothing escalated, because an unclaimable queued job is not a
failure.

Runner 868ef7f completes protocol 13: each of `pre_review` (its repair run),
`ci_fix`, `conflict_fix`, `address_review`, `apply_suggestion` and
`address_issue_comment` stages `packet.spec` to `.autop/spec/` after its
worktree is prepared (after the review reset that cleans it), replacing any
stale copy, adds a prompt note, and refuses with `spec_unresolvable` before any
agent starts when staging fails. Same day, runner 93180be: `autop-tool-output`
markers carry the absolute evidence path; a bare name sent atc#50's agent on a
`find /` hunt that the shell watchdog stopped.

Rule restated: a plane change that raises a packet's `min_protocol` merges only
with the runner change that understands it, in the same change set (workspace
AGENTS.md). Rejected: filing the runner half as a follow-up issue (the queue
stalls silently in the gap).

## C45 — A multi-repository epic's release PRs go on the board as their own items

2026-10-08, from atc#51. Spec 012 SC-12 keeps closing keywords off a release
that is one of several (`Part of <epic>`), so one member's merge never closes
the epic early. GitHub's "Linked pull requests" reflects only closing keywords,
so the epic's card showed no release PR and the operator could not find
atc#64 / runner#32.

atc 266cd3e: when an `epic_finalize` with `closes: false` publishes its PR,
`outcomes.published` plans one best-effort `board_item` plane action
(dedup per PR) that adds the open release PR to the project board with Status
"Ready for Review" under the action's live claim. The sweep's board read
skips non-Issue items; the console view renders them. Single-release epics
keep `Closes` and their native link.

Rejected: a closing keyword on the last release in the declared order (merge
order is a human's, so an early close stays possible); a manual Development
link (no API).

## C46 — Production configuration comes from GitHub variables and Secret Manager, rendered on the VM

2026-10-08, operator request, from atc#47. Production `atc` read every setting
from a hand-edited `/srv/atc/shared/.env` and the App keys from
`shared/keys/*.pem`, written once over SSH (atc RUNBOOK §7–§8). CI's deploy job
uploaded code only, so switching the signup allowlist for spec 013 took a
restricted VM session and a `setv` edit, with the value reviewable nowhere but
on the VM.

Two sources, never mixed. Non-secret `ATC_*` settings are the `autop-dev/atc`
repository's Actions **variables** (repository level, no `environment:`): CI
serialises `toJSON(vars)` filtered to the prefix into `atc-config.json` and
uploads it with the archive. Secrets and App keys are nine **Secret Manager**
secrets in `autopilot-88d34` (`atc-db-password`, `atc-session-secret`,
`atc-webhook-secret`, `atc-client-secret`, `atc-coder-webhook-secret`,
`atc-reviewer-webhook-secret`, `atc-private-key`, `atc-coder-private-key`,
`atc-reviewer-private-key`), read at release time **on the VM by its own
identity `atc-vm`** through the metadata server, each granting
`roles/secretmanager.secretAccessor` to that identity alone; the deploy
identity holds no role on them. `deploy/render_env.py` validates the
variables (refusing a secret-backed, release-managed or non-`ATC_*` name)
before reading a secret, fetches and checks everything before writing, and
replaces `shared/.env` and the keys atomically; `release.sh` renders after
extraction and loads `Settings.from_env()` in the new image before stopping
the old API. Today's values move once, by an operator `human-task` that
blocks the epic's release through the deploy gate (spec 300 / D94). The
plane also logs one value-free settings line at startup so the allowlist
state is verifiable (`signup=open|allowlist`); atc#47's check named a line
that did not exist. Spec 021.

Rejected: Actions secrets for everything (readable by anyone who can change
a workflow on `main`, and shipped to the VM on every deploy); CI fetching the
secrets with the deploy identity and piping them over SSH (the secret
transits the Actions runner and the deploy identity gains read on every
secret); a GitHub `environment:` for the deploy job (changes the OIDC subject
the Workload Identity provider condition and binding depend on); keeping the
hand-edited file (the problem).

## C46 — C27 stands: a completed pre-review repair releases the per-head cap

2026-10-08, from atc#68. Spec 017 FR-004 says per-head accounting "MUST be
unchanged" but describes the pre-C27 rule ("a pushed repair's head becomes the
sequence head without a reset"). atc#58 implemented the wording
(`e6065a5`, test "supersedes … C27"), so after two review-and-repair rounds the
review of the new, never-reviewed head was refused as "attempts exhausted on
unchanged head" — the atc#34 regression.

atc 4f48968 restores C27: only an incomplete repair (`fix_retryable`, or
`fix.ok` not true) pins its push; a completed repair's push is a moved head.
Spec 017 FR-004 is read with that correction; its other requirements stand.
Open: progressing drafts have no total-round bound (runner#29 took 16
commits); a total cap is a separate policy decision, not taken here.

## C47 — A lost lease on an unchanged head costs no pre-review attempt

2026-10-08, from atc#68. The runner's laptop lid closed on battery (macOS
clamshell sleep; `caffeinate -s` only holds on AC). Three pre-review leases
expired in a row; reconcile found the PR head unchanged each time and
requeued, but every claim had charged the per-head cap, so the next
pre-review handed the draft to a human as "attempts exhausted on unchanged
head" without any review having finished.

atc 5863e77: an effect-free requeue (`reconciled: PR head unchanged`) of a
`pre_review` refunds its latest attempt's claim charge via the existing
`counters.refund` guard. The job's `max_attempts` still ends repeated losses
(`exhausted`); a fresh pre-review is not capped. Other kinds keep their
charges: their per-key caps were not observed to misfire this way.
Rejected: not charging at claim (a crash after real work would buy reruns).

## C48 — A waitlisted sign-in names the GitHub account; linking stays owner-bound

2026-10-08, operator report: "Link another organisation" bounced back to the
console and linked nothing. Proxy logs showed every callback ending at
`/signin?…`: the browser was signed in to GitHub as a second, personal account
with no Autop tenant, so the D99 waitlist applied, and the console's
signed-in redirect hid the page because the old session was still valid.
The waitlist already gates only new registration; existing tenants pass.
Decision: the callback adds the public GitHub `login` to the waitlist
redirect and logs each failure code or waitlisted login (no tokens); the
console keeps `/signin` when it carries an error or waitlist outcome, names
the account used, explains switching GitHub accounts, and links back.
Rejected: letting a non-tenant sign-in link organisations into another
tenant's workspace — it breaks the owner-bound linking rule (spec FR-005)
and a second account's sign-in is a registration, which the waitlist exists
to gate.

## C48 — A maintainer's reviewer mention on a draft resumes its pre-review with the note

2026-10-08, from atc#69. A capped draft's coder declined a finding that was a
spec conflict; the operator ruled with `@autop-reviewer …`. The plane forced a
`pr_review`, planned its own unlabel, and the bot removal left the per-head
pre-review cap spent, so the stranded-draft sweep re-escalated `needs-human`
before the verdict posted ("on hold — verdict withheld"). The draft's gate,
`pre_review`, never saw the ruling at all.

atc (this change): a write-access reviewer mention on an open draft resets
the per-head counter, removes `needs-human`, and queues one vouched
`pre_review` whose reviewer prompt carries the note as a bounded "MAINTAINER
NOTE" in the existing `prompt_append` (no wire change). A vouched build
ignores only the `needs-human` hold the same delivery removes. Non-draft PRs
keep the forced `pr_review` with its note.
Rejected: passing the note only to the forced pr_review (drafts are gated by
pre-review, C15); making the plane's own unlabel reset the cap (a bot removal
is not a human vouching for another sequence).

## C49 — Bare names on `Integration repositories:`; requeued implements refresh owned heads

2026-10-08. Epic atc#59 said `Integration repositories: atc, runner`; the
plane read only `owner/repo` and refused the release ("names no repository"),
though `Release order:` already matched bare names. atc bbbbf52: a list made
only of bare names is qualified with the epic's own owner (a project is
organisation-bound); prose stays unreadable.

runner#36's implement lost its lease after pushing (Mac clamshell sleep).
Reconcile requeued the job with its creation-time packet, so
`owned_branch_heads` lacked the push the plane had already recorded (C32) and
the retry handed its own commits to a human as foreign residue. atc 012c6f0:
an implement requeued by reconcile merges the newest recorded Autop Coder
pushes into its stored packet. Rejected: computing owned heads at claim on
the runner side (the plane holds the push ledger; no wire change).

## C50 — A bounded number of pre-review repair rounds per draft

2026-10-08, from runner#44 (operator report). C27 releases the per-head cap on
every completed repair's push, which is right for one round but left drafts
with no total bound: a reviewer finding a new edge case each round looped
(runner#29 16 commits, atc#68 17, runner#44 14+).

atc 5f9181e: each pushed repair counts one round per PR
(`pre_review_rounds:{repo}#{pr}`). At `MAX_PRE_REVIEW_ROUNDS = 6` without an
approval, the next pre-review escalates `pre-review-round-cap` to a person:
ready the draft, rule via `@autop-reviewer` (C48), or remove `needs-human` for
another six rounds. Approval and both human-vouch paths reset both counters.
Rejected: tightening the reviewer prompt in late rounds (changes core review
semantics); raising the per-head cap (still unbounded across heads).

## C51 — No ci_fix for a superseded or green head

2026-10-08, from runner#45. A `ci_fix` built for a red head ran after a
pre-review repair had moved the PR to a head whose CI was green. Spec 020
(US2-S8) ignores a classification for another head and settles the attempt
`failed`, whose sha-less "no published fix" status landed on the new, green
head as a false `Autop / ci-fix` failure; a further `ci_fix` with no failing
checks was then queued for it.

atc (this change): the `ci_fix` builder refuses while the current head's
repository rollup (Autop statuses excluded, `reads.checks_state`) is
`success` or `pending`; a report whose remote head before the run differs
from the packet's `head_sha` settles `skipped` ("PR head moved before the
fix ran; superseded"), refunds its charge and posts no status. This narrows
spec 020 US2-S8's "another head" case.
Rejected: posting the failure with the packet's sha (still a red mark the
next green run must clear, and the attempt fixed nothing).

## C52 — The runner image installs gh from its release, not Debian

2026-10-10, from atc#75/#76/#82/#83/#88/#96 and runner#54. Every implement
the container runner `macmini-1` claimed ended `could not verify
implementation holds` → `needs_human`, and the next sweep escalated the
Blocked card as "no structured `Blocked-by:`". The image's
`python:3.13-slim` base is Debian trixie, whose `gh` is 2.46; `gh api
--paginate --slurp` (used by the hold check, review-completion and mention
reads) arrived in gh 2.48, so every such read exited 1 and the hold check
failed closed. Direct-host runners with a current Homebrew gh were unaffected.

runner (runner#59): `deploy/Dockerfile` pins `GH_VERSION` and installs the
cli/cli release `.deb` for `TARGETARCH`, verified against the release
checksums; the build and CI fail if `gh api --help` lacks `--slurp`; the
direct-host requirement names gh ≥ 2.48. Container runners need the next
release image.
Rejected: dropping `--slurp` for a hand-rolled page splitter (more parsing
code to keep aligned with the plane's policy, and still an unpinned gh);
GitHub's apt repository (unpinned, a second signing key in the image).

## C53 — Closing keywords inside code close nothing

2026-10-10, from landing#41. The PR body quoted an unrelated PR's
`` `Closes #7` `` in a correction note. `closing_refs` returned `[32, 7]`;
landing#7 is a pull request, so the native-link proof before pre-review
publication (control spec 007) read `NOT_FOUND` and withheld an approved
pre-review, and the per-head cap escalated the draft to `needs-human`.

atc (atc#120): `review_context.closing_text` strips fenced blocks and inline
code spans before `CLOSING_RE` matches, in `closing_refs` and epic routing.
This matches GitHub, which ignores keywords in code. A body whose only refs
are in code falls back to the `feat/issue-N` head.
Rejected: skipping a ref that resolves to a pull request at the proof
boundary (still lets prose in code steer merges, sub-issue closes and epic
routing elsewhere).

## C54 — The reviewer trusts GitHub's documented response types

2026-10-10, operator-approved, from atc#92, runner#65, runner#58 and atc#112.
All four reached the six-round pre-review cap (C50). On atc#92 every review
after the first found a narrower malformed-response case (malformed epic
labels, invalid JSON, a token outage, `int(True)` parent numbers, a non-string
`repository_url`); each repair fixed exactly that finding and the next review
went one level deeper.

runner (runner#67, the prompt) and atc (atc#128, the aligned plane copy): one
rubric sentence. A finding that needs GitHub to return a field of the wrong
JSON type (a boolean or fractional number, a non-string URL, an object where a
list is documented) is at most SHOULD, even where the spec requires failing
closed on unreadable state; outages, error statuses, non-JSON bodies and
absent fields stay in scope. This narrows C50's rejected alternative
("tightening the reviewer prompt in late rounds"): the rule applies to every
round and changes one finding class, not the reviewer's severity in general.
Rejected: a late-round "no new hardening findings" rule (asks the reviewer to
judge round history it does not see reliably); raising the round cap (more
rounds of the same escalation).

## C55 — A pre-review never re-runs on an approved head

2026-10-10, from atc#123. Head `261b939d` was approved by pre-review at
09:39:02 and the PR marked ready. In the same second the sweep's
stranded-draft pick, working from a snapshot that still showed a draft,
created a second pre-review with the per-head key the approver had just
released. Its repair declined new blockers and the plane posted
`Autop / pre_review: failure — still draft` on the ready, approved PR, which
held the merge.

atc (atc#134): an approval records its head on the per-head counter row in
the settling transaction; the creation gate skips a pre-review built for that
head ("pre-review already approved this head"). The key release and the
record commit together, so a stale pick either collides with the live key or
sees the approval. A moved head, a person's `needs-human` removal or another
approval resets the row. The stale failure on atc#123 and the orphaned
`Autop / ci-fix` pending on atc#92 (spec 037's case, still in flight) were
replaced by hand with the terminal statuses those jobs owed.
Rejected: re-reading the PR's draft flag at creation (the approver's
`mark_ready` is an outbox action that can run after the pick); suppressing
the failure at settle time (the duplicate run still spends a reviewer and a
repair).

## C56 — No repository CI on PRs into `epic/*` integration branches

2026-10-10, operator request. Child PRs into an epic's integration branch
were running the full CI of `atc`, `runner`, `landing`, `control` and
`skills` (`skills` also on every branch push), and the runner's release
dry run, on every head: four to ten runs per child PR for work that never
reaches a production target. `web` has only ever run CI on PRs into main,
and its children merge on the plane's own `Autop / pre_review` and
`Autop / review` statuses alone (web#73, merged today), so the repository
rollup is not what gates a child merge.

Every CI workflow now runs on `pull_request` and `push` into `main` only
(`workflow_dispatch` stays). The epic's release PR into main carries the
whole integration through the gates once, and a red one is a `ci_fix` on
that PR. This reverses spec 005's `epic/**` PR target for `atc` and `runner`
and spec 007's unfiltered `pull_request` for `control`.
Rejected: keeping a lint-only job on epic-target PRs (still one run per
head, and the plane's reviewer already reads the diff); gating children on
CI through `mergepolicy` (would need the runs this removes).

## C57 — The token broker serves requests concurrently and outlives them

2026-10-10, from skills#2 and landing#43. Between 09:16 and 09:33 both jobs
lost every GitHub call and ended `could not verify implementation holds`.
The per-job broker minted tokens one request at a time with a synchronous
plane call; while the plane was slow, requests queued until the listen
backlog of 8 filled and clients' connects failed with EAGAIN
(`BlockingIOError`), and a client that gave up broke the pipe on `sendall`,
which ended the serving thread for the rest of the job.

runner (runner#70, released 0.1.8): one daemon thread per request whose
handler never raises, backlog 64, and the client retries a full-backlog
connect until its deadline.
Rejected: caching tokens in the broker (removes the plane's current-epoch
check from every mint); a fixed worker pool (one more bound to tune; the
request count per job is small).

## C58 — Concurrent web jobs never share a Playwright preview port

2026-10-10, from web#71. web#71 and web#80 ran implement jobs at once on
`macmini-1`; both suites served `vite preview` on the fixed
`127.0.0.1:4173` with `--strictPort`. One agent polled for the port until
the shell stall guard stopped it (needs-human); `reuseExistingServer` could
also have tested the other worktree's build.

web (web#86): `tests/support/consolePort.ts` keeps 4173 under `CI` and
otherwise derives the port from the checkout path (stable per worktree,
distinct across worktrees); `E2E_PORT` overrides. Config and the mock API's
CORS origin use it.
Rejected: a runner-assigned port variable (a cross-repo contract for one
repository's test setup); serialising web jobs per runner (wastes
concurrency for every other step of the job).

## C59 — The runner image trusts its mounted clones (safe.directory)

2026-10-11, operator-approved security trade-off. On the operator's Docker
Desktop container runner git intermittently refused the runner's own clones
with "detected dubious ownership" although clone and container user were both
uid 502: a runner#66 pre-review attempt (2026-10-10 10:41) and the atc and web
`reap_worktrees` jobs failed; the same commands succeeded when re-run.

runner (runner#76): the image sets `safe.directory = *` system-wide. The
container's only repositories are the runner's clones under the mounted repos
directory, so the owner check protects nothing there. Direct-host installs are
unchanged and keep git's check.
Rejected: trusting only the repos directory at runtime (a per-worktree
allowlist the runner must keep current as worktrees come and go); leaving it
(a burned pre-review attempt is a real cost).

## C60 — The token broker rides out a plane restart

2026-10-12, from atc#188, runner#93 and web#114. atc's deploy of 15205d8
answered 503 from 18:25:03 to 18:27:43 on 2026-10-11; every token request in
flight failed at once, so a 29-minute implement ended `could not verify
implementation holds` and two pre-reviews failed until runner#93 exhausted
its head attempts.

runner (runner#94): `TokenBroker` retries `PlaneUnavailable` with backoff
(2 s → 15 s) for up to 180 s and the client waits 210 s; stale-lease and
credential refusals still answer at once; tokens stay uncached, so every mint
is the plane's current-epoch check.
Rejected: zero-downtime atc deploys first (larger change; the runner must
tolerate a restart regardless); caching a token across the outage (removes
the epoch check).

## C61 — conflict_fix names the PR's base branch

2026-10-12, from atc#193. Told only to "merge the PR's base branch", a
conflict_fix merged `origin/main` into a story branch targeting
`epic/028-runner-console-upgrade`, pulling unrelated main commits into the
epic's diff.

runner (runner#95): the executor reads the PR's base with the job token and
names `origin/<base>` as the only branch to merge; an unreadable base fails
closed before the agent runs. No wire change.
Rejected: adding `base` to the conflict_fix packet (a protocol bump for a
value the runner can read itself).

## C62 — A zero-turn reviewer fault never spends a pre-review attempt

2026-10-12, operator-approved, from atc#195, atc#196 and runner#93. On
2026-10-11 19:23–19:44 every pre-review failed with Codex reconnecting
("workspace routing discovery failed"): `error_during_execution`, 0 turns,
34–48 s, nothing published. The core's runtime-fault rule (3ad2da6) only
counts zero-turn failures under 10 s, so each run charged one of the head's
two attempts and the drafts went to `needs-human` without a review.

atc (atc#198): a zero-turn, nothing-published reviewer run is a runtime fault
up to 300 s (it feeds the existing health incident and the recovery requeue),
and pre_review refunds the claim charge for it, as a lost lease does (C47).
Rejected: classifying provider connectivity as a login fault on the runner
(spec 029 keeps network errors "inconclusive" by design); raising the head
attempt cap (spends real reviews too).

## C63 — A writer removing needs-human from an epic re-arms its finalize

2026-10-12, from atc#154 (epic 042). Its runner finalize timed out on a
protocol-number collision while merging main (main had taken 19 and 22; the
epic used 19, atc released it at 23). After the integration branch was fixed
by hand (runner `ba8ce00`: `AUTHORING_TURN = 23`), removing `needs-human` did
nothing: `epicfinal:*` counters reset only on a successful finalize, so the
next sweep re-escalated at the same cap.

atc (atc#200): a write-access removal of `needs-human` from an open epic resets
every finalize counter of that epic (its own and each per-target release's)
in the delivery's transaction, as a draft's removal resets its pre-review
counters.
Rejected: raising the cap (still dead-ends); resetting on any label event
(a bot's own removal must not buy attempts).

Open: a runner advertising protocol 16..23 also claims 20 and 21, reserved by
spec 028 and implemented nowhere yet; spec 028 must take numbers above 23.

## C64 — Provider quota refusals do not blame the issue or the login

2026-10-12, operator-requested board repair of runner#86 and atc#203.
Claude Code 2.1.295 emitted a rejected seven-day rate-limit event with a
reset timestamp, then `subtype=success`, `is_error=true`, exit 1 and a
structured HTTP 429 / `usage_limit_reached` terminal result. The runner
already detected exhaustion for configured fallback routing, but ATC still
charged the unpublished ending to the three-run unclassified-failure cap.
The periodic login probe also misreported that quota refusal as a dead login.

Use the existing final run's `provider_retry_at` for generic failed outcomes
to classify this cause. Reset the unclassified counter and persist an
issue- and workspace-scoped retry cooldown in the same terminal transaction:
at least 60 seconds, up to the provider reset, capped at 24 hours. Repeated
sweeps coalesce the skipped job instead of invoking an exhausted provider.
A change to the configured route releases the delay; changing injected open
circuits does not. Exact-SHA recovery, publication evidence, turn caps and
startup failures retain their existing handling. Never infer quota from
agent prose or an earlier fallback attempt's telemetry.

For the runner's login probe, a Claude error result with structured quota
metadata is inconclusive, as an ordinary 429 already is for other CLIs.
It preserves the last conclusive login state; it does not prove a login.
This narrows spec 029 FR-006's catch-all for Claude error results. Real login
refusals remain failed. Failed `success` subtypes no longer say the agent
reported success; a trusted reset reports provider rate limiting.

Rejected: clearing labels before fixing the failure accounting; increasing
issue retry caps; interpreting freeform quota prose; repeatedly dispatching
an unavailable provider; changing the operator's routing to work around the
bug. The operator explicitly chose to preserve existing routing. Existing
protocol fields and database tables suffice; no wire or schema change.
Release the runner correction as 0.2.6 through existing CI, then update/restart
the local runner before removing the two false holds and returning their
cards to Todo. The local source Autopilot core remains untouched.

## C65 — Installation starts the runner independently of provider availability

2026-10-13, operator follow-up to C64. Runner 0.2.6 corrected worker quota
classification, but the separate setup probe still treated Claude's weekly
quota refusal as a broken login and blocked launch. Directly starting the
already configured container recovered that machine but left the normal
installation path broken.

Remove setup's live provider probes and automatic provider-authentication
prompts for both fresh installation and upgrades. Setup verifies its local
prerequisites, enrollment and runner registration; it preserves provider
homes and the existing private environment file. An empty provider environment
is valid. Authentication remains an explicit `autop agent auth <provider>`
operation, and `autop agent status` explicitly requests a live check. The
setup summary names both commands without claiming a provider is authenticated.
The worker retains its startup and periodic availability probes and its
existing handling of missing logins, quota and configured fallback routes.
No subscription or model call must succeed for setup to start the runner.

This supersedes R009's setup-only live-login gate; it changes no job credential
boundary, runtime eligibility, routing, wire protocol or provider credential.
Rejected: keeping a second quota classifier in setup; reporting quota as a
successful login; adding a special skip-auth flag; requiring a manual Compose
command after every upgrade. Ship this correction as runner 0.2.7 through
normal CI and verify the ordinary unattended upgrade on the affected machine.

## C66 — Console choice precedes organisation linking

2026-10-13, operator P0 report. An account may own multiple GitHub
organisations, and installation order is not a useful choice of which one to
connect. Sign-in records the active Autop ATC organisation installations
visible to that GitHub user on the short-lived session. The Organisations
page lists every candidate and asks the person to link one explicitly. A
link request must name a candidate from that same live session and recheck
the person's owner role through the ATC installation before writing the
workspace link. Members can see that ownership is required but cannot link.
An installation webhook updates platform installation and repository facts;
it no longer links its sender's workspace automatically. Existing links and
their ownership/coverage reconciliation continue to work.

This supersedes the automatic attachment in baseline US1 scenario 2 and the
sign-in/webhook linking part of D23. Rejected: automatically linking the first
installation, automatically linking every installation, and trusting a
browser-supplied organisation id without a session candidate and live owner
check. The OAuth user token remains revoked immediately after its reads;
only public organisation account ids remain on the session.

## C67 — Recover missed ATC installation intake during sign-in

2026-10-13, operator follow-up to C66. A successful GitHub refresh can return
to the same empty page when the ATC App is installed but its installation
webhook never reached the plane. Sign-in now checks an installation visible
through the user's GitHub App token against the ATC App's own JWT read. Only
an active organisation installation with matching account and installation
ids may fill a missing platform intake row. Existing rows retain webhook and
sweep handling. The session still records only candidate account ids, and
linking still requires the person's live owner role. The console reports the
refresh result; with no ATC installation, it links directly to GitHub's
organisation choice for installing the App.

Rejected: silently returning an empty list after refresh; trusting a user
token's installation payload alone as platform intake; listing all GitHub
organisations from `/user/orgs`, which GitHub documents as empty for GitHub
App user access tokens.

## C68 — Discover owned organisations before installing Apps

2026-10-13, operator correction to C66/C67. The console lists every active
organisation membership where the signed-in GitHub user has the owner (`admin`)
role, using `GET /user/memberships/orgs` with the short-lived GitHub App user
token. This allows a newcomer to choose an organisation before installing any
Autop App. Only public account ids are retained on the session; non-owners are
not offered. The organisation screen groups the three required GitHub App
authorizations into one **Install apps** step and makes **Add to Autop** a
separate action once all three installations are active. A live App-JWT read
checks each installation, so the status refresh and final link work even when
an installation webhook was missed. Linking still checks the owner's current
role through the ATC App installation before writing the workspace link.

This supersedes C66's candidate source and C67's ATC-install-first recovery
and empty-state guidance. Rejected: requiring an ATC installation before an
organisation appears, treating the first App installed as the chosen
organisation, showing a member-only organisation as linkable, and using
`GET /user/orgs` for fine-grained GitHub App user tokens.

## C69 — Preserve watchdog progress through runtime shell wrappers

2026-10-13, recovery investigation for autop-dev/web#126. The saved failure
reported `/usr/bin/bash -lc '... autop-tool-output npm test -- --reporter=line'`.
The runner searched only the outer argv for the output wrapper, so it could
not observe its progress marker or recover its partial output. This explains
a false-stall path; the incident's missing output cannot prove whether its
particular test process was actually making progress.

Unwrap bounded, recognized shell `-c`/`-lc`/`-cl` invocations before matching
one literal wrapper command, allowing leading environment assignments. Do not
interpret expansions, command chains or arbitrary quoted data as execution.
Keep the existing 300-second inactivity deadline, stale-marker protection,
overlapping-command ambiguity protection, redaction and process-group scope.
Report explicitly that the deadline concerns observable command output and
state when no output was captured. No protocol fields or ranges change.

Rejected: increasing the timeout, treating generic runtime heartbeats as
progress, recursively searching every quoted argument, and immediately
redispatching #126 on the unchanged runner. Release runner 0.2.9 through the
existing gated pipeline; after updating the runner, remove `needs-human` and
return #126 to Todo so Autop can inspect and continue `feat/issue-126`. The
recovery branch remains unverified until that run completes its web gates.

## C70 — Give hidden organisations an installation path

2026-10-13, operator report after C68 deployment. GitHub App user tokens can
only access organisation resources where that App is installed; an owner can
therefore have an active membership that `GET /user/memberships/orgs` omits
before Autop ATC is installed. C68's claim that this endpoint discovers every
owned organisation before installation was incorrect. The console now explains
that its list contains organisations GitHub has made available to Autop and
provides GitHub's ATC installation chooser for any missing organisation. Once
ATC is installed, the owner refreshes sign-in, sees the organisation, completes
the remaining Apps in the grouped installation step, and explicitly adds it to
Autop. The existing live owner check remains the authority for linking.

Rejected: claiming that an empty GitHub App-token listing means the user owns
no organisations; changing to `/user/orgs`, which has the same App-token
visibility limit; and adding an OAuth App or PAT solely to discover private
memberships (a new credential and architecture boundary for this phase).

## C71 — Select runner repository access through project checkboxes

2026-10-13, operator request. Runner creation and editing show “Allowed
projects” and one checkbox per workspace project. Selecting a project adds
its current repositories and control repository to the existing repository
policy, deduplicated; clearing it removes those IDs. Shared repositories are
reflected in every affected project's checkbox. No selections still means all
projects, using the existing null policy. Project membership is resolved when
saving; this UI change does not introduce a persistent project policy or a
runner protocol change.

Existing partial repository policies appear as mixed project checkboxes and
remain unchanged until explicitly toggled, so an unrelated name/runtime edit
does not silently expand access. Stale repository IDs are removed on save.
Saving waits for a successful project load. Enrollment retains repository
names for its existing setup guidance.

Rejected: keeping individual repository checkboxes (contrary to the requested
simplification), silently upgrading every partial policy to whole-project
access, or changing the plane/runner policy model for this console-only change.

## C72 — Enumerate board fields before health and repair

2026-10-13: reproduced on example-mail board #1, created through Autop.
GitHub's `field(name: "Priority")` returns a GraphQL NOT_FOUND error when
Priority is absent, alongside valid board data. The board setup and health
query mistook this for a board access failure and could not repair it.
Read the fields connection instead and select Status/Priority locally.
Require a complete list (up to 100 fields, refusing a further page) before
planning any field creation or option update. Keep board access errors,
workspace checks, repair locking and option preservation unchanged.
Rejected: ignoring GraphQL NOT_FOUND errors globally or trusting partial
responses, which could conceal real access failures and unsafe repair reads.
The fake now rejects named lookups of absent fields, matching the live API.


## C73 — Save a complete starter configuration on project creation

2026-10-13, operator request: new projects must show all available settings,
not an empty object relying on hidden runtime defaults. The project-create
API saves `atc/projectconfig/starter.json` when config is omitted or `{}`.
The JSON owns the starter values, includes every project key and flow with
explicit routes/budgets, and carries `_help` and inactive `_examples` for
optional merge rules, branch roles, repo maps, profiles and cheap routing.
The public Coder bot identity is filled from the configured App identity.
New projects use Claude routes (Opus implementation/review, independent
Sonnet pre-review, Fable authoring). Polling and automerge remain disabled.
Explicit `scheduler.retro_hour: null` means no daily retrospective.
Explicit nonempty configurations and existing projects remain untouched.
Rejected: duplicating defaults in the frontend or enabling optional merge
and branch behavior merely to show its field names. Legacy read fallbacks
remain for existing sparse configs; new empty-config creation persists the
editable starter instead.

## C75 — Keep Codex job commands in the runner's prepared environment

2026-10-15, interactive repair authorized by the operator after web#131's
address_review job reported missing autop-tool-output and unauthenticated gh
on macmini-1. A harmless probe in the local 0.2.10 container confirmed that
bash -lc discards a PATH marker while bash -c preserves it. The runner puts
its credential shim, command guards and progress wrapper on that PATH.

Launch Codex with allow_login_shell=false and features.shell_snapshot=false,
after route arguments, for both mutating and read-only jobs. Disable snapshots
as well as login startup so profile-derived state cannot replace the prepared
job environment. Preserve the existing credential broker, environment filtering,
provider login handling and read-only sandbox. This is an intentional Autop
runtime adaptation; no wire change or core modification. Release as 0.2.12
through the existing main CI/release exception. Installed workers still need
a graceful upgrade before affected work is retried.

Rejected: signing gh into a personal account, copying tokens into the job,
editing global shell profiles, prompting the model to repair PATH on every
command, or assuming 0.2.11's maintenance feature fixes shell startup. These
either bypass the per-job identity boundary or leave job behavior dependent
on shell/profile state. Regression tests assert both execution modes keep
the job paths and route overrides cannot re-enable login/snapshot behavior.

Reference: https://learn.chatgpt.com/docs/config-file/config-reference

Verification: runner fac732c; 2,757 tests passed in the full suite, with only
the editable installation's stale 0.2.11 metadata failing against the new
0.2.12 source. Reinstalling the isolated test package and rerunning that
single check passed (2,758 checks covered). Ruff format/check, bash syntax,
shellcheck and launchd plist validation passed. No installed runner changed.

Publication: CI 38712347174 passed on Linux and macOS, including the container
build. Release 38713310281 succeeded and published v0.2.12, verifying the PyPI
wheel, both image architectures and anonymous image pulls. Live installation
and the affected job's retry remain separate operator-controlled recovery.

## C74 — Observe the runner-provided output-wrapper path

2026-10-13, board recovery loop for web#127. Runner 0.2.9's shell parser
rejects `$AUTOP_TOOL_OUTPUT_DIR/bin/autop-tool-output`, the executable used
by the stalled Codex test command. This loses both progress and partial
failure evidence even when the wrapper is producing output. Recognize only
that exact runner-provided executable spelling and its braced equivalent;
arguments must still be literal. Refuse a command that overrides the output
directory. Preserve stale-marker and concurrent-command protections and the
300-second inactivity deadline. Regression coverage exercises the Codex
start/deadline/evidence path, unsupported expansions and ambiguous markers.
Release as 0.2.10 through the existing CI/release pipeline, then update and
gracefully restart the local runner before resuming affected work.

Rejected: general shell expansion, borrowing generic runtime heartbeats,
increasing the timeout, or retrying on the unchanged 0.2.9 worker. The exact
incident's uncaptured output does not establish that its tests were healthy.
No protocol or credential boundary changes.

C74 verification: all 2,483 local runner tests passed; ruff format/check,
shell syntax/shellcheck and launchd validation passed. Commit 7d047dd landed
on runner main; CI 38431418464 and release 38432520776 passed, publishing
v0.2.10 for both image architectures and the wheel. The retained web#127
wrapper log contained 554,224 bytes and had reached approximately test 260
when killed, confirming that the rejected executable spelling hid actual
command progress. Its captured output also contains test failures; this is
not evidence that the recovered branch passed its gates.

The original web#127 main-CI report was separately repaired by web b4fa539:
its failed run 38392354443 showed an accessible-name assertion racing newly
loaded repository links. CI 38393759589 and 38395961653 passed after that fix.
The GitHub status history page returned no usable incident entries during
this check; the assertion and corrective commit, not an outage assumption,
provide the classification. Preserve the unverified feat/issue-127 branch,
but close the superseded main-CI incident after updating the local worker.

C74 recovery: local image and host CLI are now 0.2.10; the graceful setup
upgrade registered the replacement worker at 17:40 UTC. Removed the holds
on web#126 and web#122 (the latter's identical wrapper stall occurred at
17:02 UTC) and closed superseded web#127. Preserved recovery branches.
web#128 was a human-authored draft, intentionally excluded from automatic
Coder-draft recovery. Its recorded local gates and green CI cover head
312cc39, and the native #126 association was independently verified before
marking it ready for normal automated review. Rejected changing the
human-draft ownership rule merely to recover this operator-owned PR.

## 2026-10-16 — Automatable prerequisites are not human tasks (atc#172)

Issue atc#172 was filed by `example-user` on 2026-10-11 at 09:17 UTC, as part of
spec 044's initial issue plan. Its initial labels already included human-task;
there is no implementation-generated handoff comment. F044-12 explicitly
assigned the refresh to an operator because the plane did not refresh existing
integration branches. That is evidence of a planning choice, not evidence that
Git merging requires exclusive human authority. The original authoring session's
private reasoning is unavailable; the issue, timeline and pinned decision are
the evidence for this conclusion.

Extend the existing human-intervention evidence policy in the public authoring
skill and the runner's shared planning/implementation prompt: first check whether
an authorized repo-local PR or automated prerequisite achieves the outcome.
Missing direct actions, zero changed code and multiple repositories do not by
themselves justify human-task. For a stale integration branch, prefer one refresh
PR per repo after the prerequisite release, with gates and a pinned required
commit's ancestry check. The merge policy must preserve ancestry; if it cannot,
plan the automation capability first rather than assuming squash works. The
current ATC target merge path uses squash, so the suggested PR route is not
a drop-in replacement for #172 under the current policy. During
implementation, perform authorized in-scope repairs or report an explicitly
automated prerequisite through the existing handoff, without widening job scope,
claiming incomplete acceptance or manufacturing a human-task for issue filing.

Rejected: merely removing #172's label (its pinned operator/direct-push contract
would remain incompatible with an ordinary implement job); teaching the plane
to rewrite branches as part of this prompt correction (unnecessary expansion);
and treating absence of an existing operation as exclusive human authority.
This corrects future classification, including F044-12's rationale, but does not
silently repin spec 044, change existing issue holds or release policy, or claim
that reporting a prerequisite automatically files it. No protocol change.

## 2026-10-17 — Preserve spec refusal causes and block failed cards

web#159's initial packet was readable but its inputs.json declared four files
outside the supported inputs/ and contracts/ roots. The plane already recorded
the exact validation failure in packet.spec_error, and the runner returned
spec_unresolvable, but settlement replaced that evidence with a generic fetch
error and left the board card In Progress.

For spec_unresolvable, prefer the plane's spec_error, otherwise the runner's
result/headline, with bounded redaction and a neutral fallback for older reports.
Publish that reason with instructions to repair/re-pin changed packets, remove
needs-human and return the card to Todo. Plan the existing guarded In Progress
to Blocked outbox action after escalation; retain the hold and current lease,
tenant, deduplication and action-ordering boundaries. Include the bounded reason
in the job note. No runner, protocol, spec-input allowance or retry-policy change.

Rejected: broadening valid input roots to hide the authoring error; guessing that
every refusal is a GitHub fetch failure; dropping the needs-human hold; or moving
cards that are no longer In Progress. Control's prior packet repair and CI input
check remain independent prevention. Main ATC publication may deploy via the
existing approved CI gates; no direct production operation is needed.

## 2026-10-17 — Lease grace after a store outage while the plane runs

At 18:47 UTC PostgreSQL on the production VM crash-recovered (a backend
exited, the postmaster reinitialised, ~70 s until "ready to accept
connections"). ATC stayed up, answered 503 to every heartbeat and claim, and
its first lease sweep after recovery fenced all five running jobs (four
pre-reviews and one implement, hours of agent work), which were requeued and
restarted from scratch. The same shape lost web#170's first attempt at 16:48.
The restart grace (C26) covers only a plane process that was down.

Decision (atc `fix/store-outage-lease-grace`): the sweep loop remembers a
failed pass (`StateStoreError`) and a stall of more than one lease window
without a successful pass; its first pass afterwards extends every live
lease by one window (`grant_restart_grace`) instead of fencing, and fencing
resumes on the next pass. A runner that really died is fenced one window
later than before; a runner that only could not reach the store keeps its
job.

Rejected: a longer lease (hides every real loss for as long); making the
runner retry heartbeats harder (the plane answered, with 503); skipping
fencing whenever any heartbeat recently failed (needs per-lease state the
sweep does not have). Also noted: the diagnostics tunnel (`atc-diag`) ran on
the e2-micro VM in the minutes before both incidents; heavy verbs (`job`
with events, repeated `jobs`) are to be used sparingly until the VM is
resized or the diagnostics move off-box.

## 2026-10-18 — GitHub Actions spend: no macOS leg, no CI on draft heads

The organisation's Actions were billing-blocked on 2026-10-17 21:33 UTC.
A seven-day review of runs: web CI 110 runs (~2400 wall-clock minutes,
~15 min each, almost all Autop draft heads from pre-review repair loops);
runner CI 35 runs, each with a full-suite leg on `macos-latest` whose only
macOS-specific step was `plutil -lint` on the launchd plist (macOS minutes
bill at ten times Ubuntu); atc CI 34 runs, each three test shards plus
coverage, lint and deployment checks.

Decisions (runner#117, web#209, atc#225):
- runner CI runs on Ubuntu only; the plist is validated with `plistlib`.
- web and atc CI skip draft pull request heads and add the
  `ready_for_review` trigger. The runner already runs each repository's
  full gates before every push, so draft CI duplicated that work; the
  ready head still gets the full gate, and web's screenshot artifact of
  record (C41) is produced for the ready head, which is the one reviewed.
  Consequence for the flows: CI-fix rounds start once a PR is ready, not
  during drafting.

Rejected: keeping the macOS leg on a path filter (the plist changes rarely
and `plistlib` catches the same malformations); running the web suite
with more Playwright workers on drafts (keeps the spend, adds flakiness);
dropping the screenshot step (it is the proof of record).

## 2026-10-19 — Plane housekeeping lives on the project, not in Jobs

Operator request: the Jobs list showed the plane's deterministic
housekeeping — board sweeps (spec 024 US4 merged them in) and the
runner-bound `reap_worktrees` jobs (spec 306 / D94) — between agent work.
They are not work a person follows or acts on, and reaps (one per runner
and repository every 6 hours) pushed agent jobs out of the 100-row and
10-row limits.

Decisions (atc and web, same day):
- Jobs and the project's Recent jobs list agent work only. Board sweeps
  are no longer read on Jobs; `reap_worktrees` is left out.
- `GET /api/v1/workspaces/{id}/jobs` takes a repeatable `exclude_kind`
  (at most 12), applied in SQL before the limit. The console also filters
  client-side, so it stays correct against an older plane that ignores
  the parameter. Console REST only: no runner protocol change.
- The project Summary shows **Last sweep** (finish date and time with age,
  or "running, started …", the recorded error as text, "no sweep yet"),
  read with `GET …/sweeps?project_id=…&limit=1` every 10 seconds.
- Each repository in the Summary shows its newest **Worktree cleanup**
  (linked to the job, its state when not succeeded, time, and the
  plane-authored count note), from one `kind=reap_worktrees` read per
  project every 30 seconds.

Supersedes spec 024 US4's sweep rows in Jobs (the workspace sweep history
endpoint stays). Rejected: a "show housekeeping" toggle in Jobs (keeps the
noise one click away and still needs the limit fix); client-side filtering
only (reaps would still consume the limit, and Recent jobs reads just 10).

## 2026-10-19 — A provider refusing for capacity is a quota wait, not a failure

Overnight the Codex route answered "Selected model is at capacity. Please
try a different model." Three implement runs on web#190 ended that way and
were charged as unclassified failures (D94 cap: `needs-human`, card
Blocked); two pre-review repairs on web#224 ended the same way and spent the
per-head attempts (`needs-human`). The runner already recognises this as
provider exhaustion (its `capacity` pattern), but with one route configured
nothing can fall back, and the plane's quota hold (C64) only acts on a
`provider_retry_at` timestamp, which a capacity refusal never carries.

Decision (atc `fix/provider-capacity-hold`): `implement_quota.capacity_refusal`
reads the same runtime-owned evidence the runner reads (terminal reason,
structured errors, stderr tail; never the agent's `result`) with the
runner's capacity and rate-limit patterns and exclusions. Such an implement
ending records a fixed 15-minute hold and resets the unclassified
sequence; such a pre-review (reviewer or repair run) refunds the claim's
head attempt and holds the PR for the same cooldown, which the pre-review
gate honours. Route changes release the hold, as for C64.

Rejected: a wire change so the runner names the exhaustion reason on the
outcome (right long-term, but a protocol bump on both sides for what the
plane can read today); treating every `error_during_execution` as
retryable (would hide real failures behind the cap).

## 2026-10-19 — An epic release PR gets a larger review invocation budget

Spec 052's release PR (web#226, 32 stories, `epic/052-console-ux-implementation`
into `main`) could not be approved: the reviewer's complete plan needed 20
provider invocations against the plane's story-sized limit of 8
(`review.DEFAULT_LIMITS`), and Constitution IV forbids approving with
incomplete coverage. The reviewer's alternatives were splitting the PR or
adding 18 `review.skip_files` globs, mostly test specs.

Decision (atc `fix/release-review-budget`): `review.review_limits(pull)`
gives a PR whose head is an `epic/…` branch three times the invocation
budget (24); the per-file plan, the diff byte cap and every other PR class
are unchanged. Every child of a release was reviewed on its own PR, so the
release review is a second, whole-diff pass whose cost scales with the epic.

Rejected: `review.skip_files` for the listed test files (coverage loss on
every PR, not just releases); a per-project configurable limit (a store,
API and console change for a value with one sensible default); splitting
the release (defeats the integration branch).

## 2026-10-19 — The reviewer's coverage sentinel is not a prior finding

After the release budget raised web#226's review to a chunked whole-diff
pass, every chunk re-reported the earlier "Full review coverage remains
incomplete" finding (citing Constitution IV) as NOT FIXED, because a chunk
cannot see the files outside it; the coder correctly answered NO_CHANGE
and the PR could only end at the round cap (`needs-human`). The sentinel is
the reviewer's plan state from the previous verdict, not a product finding.

Decision (atc `fix/prior-coverage-sentinel`): `review_context.prior_blockers_block`
drops a prior finding that cites Constitution IV and speaks of coverage,
chunks or inspection; the next run's own plan decides coverage. Product
findings that cite Constitution IV for another reason are kept.

Rejected: telling the reviewer to ignore its own sentinels by prompt (the
runner prompt is shared and the plane owns prior-context selection);
clearing all prior findings after a coverage failure (loses real blockers).

## 2026-10-19 — Prior findings are routed to the chunk that holds their file

On web#226's chunked re-review every chunk received the full round-2
anchor and had to answer FIXED or NOT FIXED for each prior finding; a chunk
that could not see a finding's file answered NOT FIXED ("closure
unverified", "outside this chunk"), so even after the coder fixed
`ProjectDetail.tsx` the verdict stayed CHANGES_REQUESTED and the PR ended
at the round cap. The plane-side sentinel drop (above) covers only the
coverage finding; the general case is the runner's.

Decision (runner `fix/chunk-prior-findings`, released as 0.2.15):
`review_diff.review_chunks` rewrites the round-2 anchor per chunk so a chunk
carries only the prior findings whose path is among its files; a finding
whose file is in no chunk (no longer changed, or no path) goes to the first
chunk only, which reports on it once; a chunk with nothing left drops the
anchor; the coder status table and everything else in the prefix stay in
every chunk; a single-chunk review is unchanged.

Rejected: instructing the reviewer by prompt to mark out-of-chunk findings
OUT-OF-SCOPE (the reviewer already does so inconsistently; the plane counts
any BLOCKING line); aggregating on the plane by chunk file list (the plane
does not know the chunking).

## C76 — The proxy's own errors answer the console as one 503 with CORS

2026-10-20, from an operator report: the console periodically shows "Autop
API unreachable at https://api.autop.dev" and recovers on its own. The plane
had three outage windows that day (Caddy 503s at 08:37–08:38, 09:47–09:48,
09:54–09:55). Caddy answers 503 itself while no upstream passes `/readyz`,
and 502 for a refused, reset or closed upstream connection; those answers
carry no CORS headers (only atc's responses do), so the browser rejected
them before the console could read the status and `fetch` threw, which the
client reports as "unreachable" (it cannot tell a CORS failure from no
network). atc's own 503s (store unavailable) did carry the headers and
showed as "temporarily unavailable".

atc (this change): `deploy/Caddyfile` gains a `handle_errors` block that
answers every 5xx Caddy composes as `503 {"detail":"Autop is temporarily
unavailable"}` with the console origin's CORS headers; the caddy service
receives `ATC_WEB_ORIGIN`. Runners treat every 5xx alike (`PlaneUnavailable`,
retry) and GitHub redelivers a webhook on any 5xx, so folding 502/504 into
503 changes nothing for them. Preflighted mutations during an outage still
fail at the preflight (a 503 OPTIONS cannot pass CORS); the banner is driven
by the polled reads. Rejected: teaching the client that a thrown fetch
probably means the plane is down (it also means no network, a DNS failure or
an expired certificate, and it would hide the difference); serving the 503
from atc (the process is the thing that is down).

web (this change): the API client broadcasts the first successful response
after a broadcast 502/503/network failure and the shell clears an
`unavailable` or `network` banner on it: the pages keep polling, so recovery
needs no click. A GitHub banner (one route's news) and an access banner
(a decision) stay until dismissed. Rejected: clearing every banner on
success (a GitHub outage would vanish on the next unrelated poll).

Also found while reading the plane for the cause of the outages: httpx
replaces a URL's query string when `params=` is passed, so the page
parameters `GitHubClient.paginate` and `paginate_list` add dropped every
filter a caller wrote into the path. Five listings
(`/issues?state=open&labels=…` in `incident_task`, `orphans`,
`actions._retro_file`, `actions._file_issue`, `flows/main_ci`) downloaded
every open issue and pull request of the repository, in full, and searched
them by marker; correct results, needless memory and API quota on every
such plane action. atc (this change): `request` merges the path's query
under `params` (explicit `params` win), with unit tests. Rejected: fixing
the five call sites (the helper's contract was the trap; the next caller
would fall into it again).

The outages themselves (operator's kernel log, same day): both atc deaths
were the memory cgroup's OOM killer inside the atc container, at 08:38:45
(anon-rss 322 MB) and 09:55:24 (310 MB), against the 320 MB `mem_limit`;
the process stood at 212 MB twenty minutes after the second restart, where
the deploy README's sizing assumed ~60 MB idle. The host had 191 MB
available and 226 MB of swap in use, the README's own upgrade trigger.
Postgres crash-recovered at 08:37:54 (as on 2026-10-17) for a reason the
kernel log does not show. A read of the whole package found no unbounded
structure: every cache has a TTL or cap, the loops hold nothing across
iterations, the pool is bounded. What grows is glibc's per-thread malloc
arenas (up to eight per core) under some forty threads, each keeping the
peak of every large short-lived allocation (job packets, GitHub bodies,
event pages).

atc (this change): `MALLOC_ARENA_MAX=2` in the image, and the scheduler
logs `memory: rss N MB` every ten minutes so the slope is visible in
`atc-diag logs atc --grep memory:`. Rejected: raising `mem_limit` (the
host has no headroom; the ceiling would move into swap and the whole VM
would stall, as it did at 09:47 before the kill); recycling the worker
after N requests (one worker, so the recycle is a restart with a 503
window); the e2-small resize alone (it pays for the ratchet instead of
bounding it). Open for the operator: the resize to `e2-small` that the
README's trigger (sustained swap) now calls for, independently of this
change.

## C78 — Automerge waits for a head that contains its base's tip

2026-10-20, from the board monitor: autop-dev/web main went red at
b360462 (web#244), the squash of web#243. #243's head was based on
029eacc; web#242 (the console restructure) merged at 18:37 and #243 at
18:50 with green checks that had run on the old base, and its shell test
failed against #242's chrome. web's main has no branch protection, so
GitHub never reported BEHIND: the PR read CLEAN and `mergepolicy.evaluate`
let it through. The core relied on the same GitHub state; customer
repositories cannot be assumed to require up-to-date branches either.

atc 5020a35: right before a receiver-owned merge or a native
auto-merge arm, `targetmerge._freshen` compares the base branch with the
evaluated head (`GET compare/{base}...{head}`). A head behind its base
waits (`behind`), and the plane calls GitHub's update-branch for it with
`expected_head_sha` = that head, as Autop Coder with a fresh per-repository
installation token after confirming the action's claim. Coder authorship
matters: only Coder pushes re-review (`intake_review`), and the push ledger
records the head (C32), so the updated head gets CI and a re-review before
the next merge pass. A comparison that cannot be read waits
(`base-freshness-unknown`); a refused update (conflict or moved head)
waits with its status and the conflict is DIRTY for the sweep's
conflict_fix. Rejected: routing BEHIND to conflict_fix (an agent run for a
clean merge, and its retry cap would escalate busy repositories); updating
as Autop ATC (the push would not re-review and implement would read the
branch as foreign); requiring strict branch protection (a repository
setting Autop does not own, and it stays the customer's choice).

## C79 — A deploy-time human task gates the release merge, not the finalize

2026-10-21, from mail-web#1388: a production migration ("apply the
additive SEO columns before the epic release") was filed as a `human-task`
that was both a native sub-issue of epic #1380 and a `Blocked-by:` of it.
D94's deploy gate already opens the release PR past open `human-task`
blockers and holds its merge with a pending `Autop / deploy-blockers`
status, but `rule_finalize_epic` first required every sub-issue closed, so
the release PR never opened: the human had to run the migration before the
integrated code and its schema diff were even up for review.

The ordering that matters is migration before deploy, and the deploy is
the release merge. So: (1) atc `boardrules.deploy_time_subs`: an open
sub-issue no longer holds the finalize when it is on the board, labelled
`human-task`, and an open blocker of the epic itself; the deploy gate
lists it like any other blocker. A human-task sub that is not a blocker of
the epic, or is off the board, or has unknown labels, still holds the
finalize, because nothing else would hold the merge on it. (2) skills
`autop-add-issue`: a deploy-time human task is filed with `--human` and no
`--parent`, then made a native blocker and a `Blocked-by:` body line of
the epic (the finalize job reads the body). Story prerequisites (an
account, a secret) stay blockers of their story.

Rejected: filing the human task at finalize time (the gate already orders
it before the merge, and filing it with the epic keeps it visible from the
start); exempting every open `human-task` sub (one that is not an epic
blocker would let the release merge with the step undone). Follow-up: the
console chat's authoring prompt (`runner` `authoring_prompt.py`) needs
the same rule for `human: true` items.

## C80 — PRs run the gates, main only releases; web CI runs no browser

2026-10-22, operator request ("web does not need chromium and screenshots,
it's overkill"; "make release jobs separate, not just run all tests after
merged in main"; "do not run unnecessary CI"). Seven days of runs: web CI
155 PR runs (~6900 wall-clock minutes, the ~15 min Playwright job), atc 17
PR runs (~1240) plus 23 main pushes (~820) that repeated three test shards,
coverage, lint and image builds before every deploy; runner reran its suite
on every merge before `Release` looked at the version.

Decisions (atc#235, runner#122, web#249, landing#49):
- **web CI runs no browser.** The PR gate is lint, typecheck and
  `npm run build:prod`. Playwright (`npm test`), the Hosting emulator suite
  and the screenshot capture are local gates; the Autop coder already runs
  them before every push, and the operator reads screenshots locally. The
  `screenshots-<head sha>` artifact is no longer produced: the visual proof
  is the job's own inspected captures. This supersedes C41's "the CI
  artifact is the proof of record"; C41's other half stands (review never
  blocks on human-only or missing image evidence).
- **A push to main runs only the release.** In atc, web and landing every
  gate job is skipped on `push`; the `deploy` job lost its `needs` and is the
  only job a merge runs. The deploy stays inside `ci.yml` because each
  keyless deploy identity accepts OIDC tokens only from that workflow file
  (atc `deploy/configure-ci.py` pins `workflow_ref` to
  `ci.yml@refs/heads/main`; landing README; web AGENTS.md D90), so a separate `release.yml` would fail
  authentication. `workflow_dispatch` on main still runs the full gate (and
  deploys). Superseded-head skipping and never-cancel-main concurrency are
  unchanged. This narrows D84/D90's "after all repository CI gates pass" to
  "after the PR's gates passed".
- **runner:** CI runs on pull requests (draft heads skipped) and dispatch
  only. `release.yml` keeps its filename (PyPI trusted publishing is bound to
  it) and triggers on a push to main that changes the version, instead of on
  CI completing on main; `cut-release.yml` commits the bump and dispatches
  the release without dispatching and waiting for CI. The image/compose/
  systemd check moved to a path-filtered `deploy-check.yml` (deploy/**,
  pyproject.toml, autop_runner/setup/**); the release PR dry run still
  builds the image.

Consequences: main is no longer re-tested after a merge, so two PRs that are
green alone can combine into a broken main; the release still fails closed
on a build break (Firebase predeploy rebuilds; the VM builds the image), ATC
files any red main run, and the nightly cross-repo run still exercises main.
main has no branch protection, so a direct push now deploys with no gate
at all; required checks would close that. ATC's release-order `_deployed` check reads the merge commit's check runs,
where the skipped gate jobs count as done. The reviewer rubric
(atc and runner `rubric.py`, identical copies, changed in the same PRs) no
longer names the `screenshots-<head sha>` artifact: locally inspected
captures are the proof, and a missing CI artifact is never BLOCKING. runner
R011/R012 carry a superseded note.

Rejected: a separate `release.yml` for atc/web/landing (the OIDC
restrictions pin `ci.yml`; changing them is a restricted infrastructure
change for no saving); path filters on PR CI (ATC's automerge reads the
check rollup and docs-only PRs are rare); keeping Playwright on PRs with
fewer specs (still installs Chromium and keeps the flake surface the
operator asked to remove).

## C81 — No coder job on a PR whose head is the default branch

2026-10-22, operator report: on mail-web#1452, a `main` →
`production` release PR, `/autop review` failed as "worktree_missing:
review worktree missing before run … 'main' is already used by worktree".
`/autop` is the coder command (D98), so ATC queued an address_review. Its
head `main` is the branch the runner's base clone has checked out. Git
refuses a second checkout, and the review preflight never reuses the base
clone, so the run failed with a code that reads like lost state.

Decisions:
- **atc:** `pulls.default_head` (head ref equals the base repository's
  `default_branch`) refuses every coder job in `pr_jobs._pr_target`
  (ci_fix, conflict_fix, address_review, apply_suggestion), as the fork
  refusal does. A coder mention or `/autop` there gets one
  `mention-refused reason=default_head` reply pointing at
  `@autop-reviewer`. An absent `default_branch` refuses nothing.
- **runner:** the review preflight returns a typed `base_checkout` failure
  when the branch is the base clone's own checkout (paths compared
  resolved). It is never repaired. On the wire it travels as the existing
  `worktree_probe_failed` subtype with a `base_checkout:` detail, so the
  plane's replay set and the protocol range are unchanged.

Rejected: reviewing or editing in the base clone (every flow shares it
and it is never handed to an agent); a detached review worktree for
the default branch (the coder's push would still land on the default
branch); a new wire subtype (needs a protocol bump on both sides for a case
ATC now refuses before dispatch); routing `/autop review` to the reviewer
(would change D98; left to the operator).

## C82 — Declared gates: the runner proves what it can, CI proves the rest

2026-10-23, operator analysis of web#1351 ("who proves the code works?") and
choice "Advance 059". Every mutating flow carried the core's rule "run the
repository's full gates until green, stop if one cannot go green". The core
ran on the operator's machine (Docker, sibling checkouts, secrets, unlimited
time); the Autop runner deliberately has none of those (FR-026 container,
per-repo job token D-A, credential boundary, gate budgets). Environment limits
were read as code failures: web#1351 finalize stopped on Testcontainers and
admin's sibling-repo `db-types-sync`, exited 0 with no PR, hit the cap, and
left a resolved merge only in a runner worktree.

Decisions (spec 059):
- **A repository may declare its gates** in `.github/autop-gates.toml`
  (v1): each `local` (a job makes it green) or `ci` (a job never runs it; a
  named CI check proves it). Both runner and plane read it at the **base
  branch tip** only. Without a valid declaration every prompt and merge
  decision is unchanged, so the core rule still holds there.
- **This changes the core's gate semantics for declaring repositories**: all
  seven gate-running flows (implement, pre-review repair, ci_fix,
  conflict_fix, issue_mention, address_review, epic_finalize) run exactly
  the local list; a `ci` gate is never a reason to stop and is listed under
  `Gates not run locally`; a `local` gate that cannot run is still a stop.
- **CI is the judge and the plane checks the judge ran**:
  `mergepolicy.evaluate` adds `declared-check-missing:<check>` until each
  declared check is present and successful on the head (`SKIPPED`/`NEUTRAL`
  count as missing), escalating once per head when it never appears. C15
  stands: review does not wait for CI.
- **No silent stop**: ci_fix, conflict_fix and pre-review caps quote the last
  failure as epic finalize does (`fc58223`), and finalize, ci_fix and
  conflict_fix push stopped work to `attempt-preserve/…` (R029).

Rejected: the agent classifying failures as environmental (unverifiable,
model-dependent); a static+unit default for undeclared repositories (C80 left
web's Playwright to local runs only); Docker in the runner container now (a
sandbox widening; spec 059 P5, deferred); trusting the PR body's list instead
of the check rollup; making the reviewer wait for CI.

## C83 — A draft whose issue a sibling PR merged is still pre-reviewed

2026-10-28, operator report: mail-mcp#74 had two PRs. A person's
#78 (`Closes #74`, into the epic branch) merged and Autop closed #74 while
Autop's implement for #74 was still running. Six minutes later that job
opened draft #82, which carried more tests and decisions on top of #78. The
sweep's orphaned-draft rule (runner#15) treated every closed issue as
abandoned, so it labelled #82 `needs-human` and never pre-reviewed it.

Decisions:
- **atc:** `boardrules.orphaned_coder_drafts` orphans a draft only when
  every linked issue is CLOSED and none of the issue's linked PRs, other
  than the draft itself, is MERGED. A sibling merge counts as proof that
  the issue was completed. The draft then takes the ordinary
  stranded-draft pre-review, and the reviewer judges whether it adds
  anything. An issue closed with no merged PR is still escalated once, as
  runner#15 decided. Landed in atc#248.
- No other gate changes. The pre-review builder checks holds, not the
  issue's state, and an approval moves the card only from In Progress, so
  a Done card stays Done.

Rejected: cancelling the in-flight implement when its issue closes (it
throws away work that was already done, and the job cannot tell a
completed issue from a dropped one any better than the sweep); using the
issue's `stateReason` (GitHub's close button defaults to COMPLETED, so it
proves nothing); closing the late draft automatically (the work in #82 was
not in #78).

## C84 — A coder mention that publishes hands a held issue back

2026-11-04, operator report on example-shop/shop-api#429: an implement
run ended in a `phase_stall` hand-off (`needs-human`, card Blocked, work on
the recovery branch). The operator answered with `@autop-coder continue
working.` The mention ran, but by D86 an `issue_mention` never touches the
issue's labels or card, so even a successful run would have left the issue
saying it needs a human and the card Blocked while its PR went through
review. The operator's question: what does `needs-human` mean if a person
can hand the work straight back to the agent?

Decisions:
- **atc:** the mention builder records `hand_back` when the issue carries
  `needs-human` and is not an epic. When that run succeeds *and* publishes
  a new branch PR or advances the existing one, the plane removes
  `needs-human`, moves the card Blocked → In Progress, and lets the
  publication carry the issue: the pre-review's approval (or, without a
  pre-review route, the ready step) moves the card on to Ready for Review,
  as an implement's publication does. A completion reply alone, a failed
  run and an epic leave labels and card untouched, so the hand-off still
  stands when nothing was delivered. Both writes are idempotent and the
  card moves only from Blocked, so a person's own move wins.
- **runner (R042):** the stall that caused the hand-off was a silent
  `tail --pid=N -f /dev/null` on a backgrounded ~5-minute pytest. Such a
  pure wait now re-arms while process N's tree keeps using CPU; a hung or
  vanished N still stalls (runner `DECISIONS.md` R042).

Rejected: clearing `needs-human` when the mention is accepted, as the
reviewer's forced re-review does for a PR (a failed mention would leave a
Blocked card with no hold label and no one asked to act); re-adding the
label after a failure instead (lease-loss handling deliberately never
labels the issue); and making the mention an `implement` re-dispatch (it
would lose the maintainer's instruction and the D86 refusals).

## C85 — A lease lost after Autop Coder's own push is not a human hand-off

2026-11-04, operator report on example-shop/shop-admin#194: a
`pre_review` repair pushed c99b1a1 and was waiting on CI when the
operator's Mac lid closed on battery (05:15:52 UTC, "Clamshell Sleep").
The container runner froze, its heartbeats stopped, the plane fenced the
lease at 05:17:39, and reconcile saw the PR head moved off the job's head
(d7905b0 → c99b1a1). By D4 that is "ambiguous", so the plane labelled the
PR `needs-human`, published the draft, and stopped. The operator's
question, the same one as in C84: what is `needs-human` for, if the only
thing a person can do is hand the work back to the agent?

Decisions:
- **atc:** reconcile reads the branch's activity
  (`GET /repos/{repo}/activity?ref=refs/heads/<branch>`). When the head
  went from the job's head to the current head through one unbroken
  before→after chain of plain `push` entries, all by Autop Coder, the job
  settles `succeeded` with no label, no comment and no draft publish. The
  new head is then an ordinary new head: the sweep pre-reviews a draft's
  head, and `synchronize` has already re-reviewed a ready PR's. This
  applies to every PR-branch kind (`pre_review`, `ci_fix`,
  `conflict_fix`, `address_review`, `apply_suggestion`). Any other move
  still escalates as before: another pusher, a force push, a chain that
  does not reach the job's head, or an unreadable activity page. A GitHub
  outage leaves the job reconciling for the next pass.
- The push actor proves Autop's authorship and the commit author does
  not: only the plane mints Coder installation tokens, per job (the same
  proof `intake_push` relies on, C32). The `pushed_branch_heads` ledger
  was not used because it depends on a webhook arriving before reconcile
  runs, and deliveries have lagged by up to 25 minutes.
- **Correction (same day):** an earlier draft of this entry called the
  later push 21b487d (05:20:09) an agent that outlived its fence. It was
  not. It came from a legitimate `ci_fix` job on the operator's second
  runner, claimed at 05:17:47 once reconcile had freed the branch. The
  epoch invariant held; nothing for the runner to follow up. Landed in
  atc#253.

Rejected: requeueing the lost job (its packet pins the old head, so it
would re-review stale work); trusting commit author logins or emails
(anyone with write access can forge them); keeping the escalation and
asking operators to remove the label (that is exactly the hand-back the
operator questioned); and silently dropping the escalation for every
moved head (a human's or a force push's effect really is unknown).

## C86 — Removing `needs-human` from a red PR resumes the CI fix

2026-11-04, operator report on example-shop/shop-admin#194, continuing
C85. The Playwright run on 21b487d failed at 05:25 while the PR still
carried the C85 `needs-human`. Its `workflow_run` delivery built a
`ci_fix`, the builder refused it on the automation hold, and GitHub never
redelivers that event. When the operator's side removed the label, the
plane forced a review (its only resume for a ready PR). The reviewer
approved the red head, so nothing was left that would ever fix CI.

Decisions:
- **atc:** a write-access person removing `needs-human` from an open,
  ready, reactive PR first asks for a `ci_fix`. The builder already
  refuses unless the head's CI rollup is failing (C51), so a green or
  running head still gets the forced review, as before. When the fix
  queues, the forced review is skipped: the fix's push is re-reviewed
  through `synchronize`, and a review of the red head would be wasted.
- Drafts keep `_resume_pre_review`. The pre-review runs the gates itself.

Rejected: a sweep rule that replays every red head as a `ci_fix` (it
would re-dispatch fixes that already hit the attempt cap, and the
attempt counter is the only brake); making the reviewer refuse to approve
on red CI (that's a review-policy change; the ready-PR automerge already
waits on green, so the approval was wasted rather than unsafe).

## C87 — The `autop` label is the issue opt-in; the board column is not

2026-11-10, operator report on example-co/support-manual#11. A person opened
the issue without any label and dragged its card to Todo on the shared
*example-product tasks* board. The next sweep picked it and implemented it. The
pick (`boardrules.skip_reason`, ported from the core's `_skip_reason`)
only checked the board status and the hold, blocker, and epic rules. The
`autop` label gated pull requests (merge, replay, conflict fix, drafts)
and, from spec 033, the auto-add to the board. It never gated issues.

Decisions:
- **atc:** a Todo or In Progress card whose issue lacks the `autop` label
  is skipped with the trace reason `no autop label`, and no job starts.
  The check runs last, so a held, blocked, closed, or unpickable card
  keeps its more specific reason in the queue view.
- It applies to In Progress cards too: re-picking a stale In Progress card
  (implement recovery) also needs the opt-in. A person who removes the
  label stops further picks without moving the card.
- Everything Autop files already carries the label (`autop issue add`,
  authoring chat FR-023, follow-up and finding tasks, audits,
  retro proposals), so Autop's own work is unaffected. A person adds the
  label to hand over their own card.

Rejected: a per-project setting (the shared-board case is the only one
that needs it, and the opt-in is the safer default for every project);
leaving the core's column semantics and asking teams to keep their own
cards out of Todo (a shared board's Todo belongs to the team, not to
Autop).

## C88 — Epic children are not held on declared CI gates

2026-11-10, epic atc#302 (spec 065). The atc epic finalize stopped twice
without a release PR. The runner image has no `shellcheck`, PostgreSQL
or Docker engine. No Autop repository declared its gates, so the legacy
finalize prompt said "if a gate cannot run for an environmental reason,
stop". Spec 059's `.github/autop-gates.toml` is the agreed fix (C82), but
the plane reads it at each PR's base and holds the merge until every
declared CI check passes. PRs into `epic/*` run no CI (C56), and an epic
branch inherits main's declaration. Declaring gates on main would have
held every epic child on a check that never runs there.

Decisions:
- **atc:** the merge pass doesn't read the declaration for a PR whose base
  is an epic integration branch (`mergepolicy.is_epic_base`). Children
  merge on Autop's statuses, as before 059. The epic's release PR into the
  default branch is held on the declared CI checks.
- The runner still reads the declaration at the job's base, so epic
  children and finalize get the declared local gates and the CI-only list.
- `atc` and `runner` declare their gates. Local: ruff, pytest (plus
  `bash -n` in runner). CI-only: atc's PostgreSQL suite with coverage
  (`coverage`), its Compose/Caddyfile config, shellcheck and image builds
  (`deployment-checks`), and runner's shellcheck (`shell`). `web` stays
  undeclared: Playwright `npm test` is local-only (C80), so it can't be
  declared `ci`, and runner images have no browser.
- Runner's `deploy` check is path-filtered, so a declared gate on it would
  hold every release that doesn't touch `deploy/`. It stays undeclared.

Rejected: declaring gates only on `epic/065-fallback-routes` (the same
hold hits finding-fix PRs into it); installing shellcheck and PostgreSQL
in the runner image (it fixes one tool, not the class; finalize stops on
the next missing one); another finalize prompt carve-out like R031/R037/
R041 (059 is the home for this class, C82).

## C89 — A push to runner main cuts a patch release

2026-11-19, operator request ("Make the runner release immediately when new
commit is made in main"). Until now a merged runner change waited for someone
to press "Cut a release" (R011/R012), so fixes such as spec 074's sat on main
unreleased while customers' runners kept the old version.

Decision (runner#183): `cut-release.yml` also runs on `push` to `main` and
bumps the patch version, then dispatches `release.yml` as before. A push that
already changes `autop_runner/__init__.py` is skipped (release.yml publishes
the version its author chose); pushes touching only `**/*.md` or `tests/**`
release nothing. The bump commit is pushed with `GITHUB_TOKEN`, which starts no
workflow, so it cannot loop. If `main` moves between checkout and push, the
job re-bumps from the new tip (three attempts). The button stays for minor and
major bumps. C80 is unchanged: main still runs no CI; the code passed ci.yml in
its pull request.

Rejected: bumping in each PR (every concurrent PR would conflict on the one
version line); releasing from `release.yml` without a version commit (the tag,
wheel and image are keyed by the declared version, R011).

## C90 — A reviewer that could not run is not a code verdict

2026-11-22, shop-web#344 (issue #343, spec
`2050-phone-fallback-recovery-and-resend` at example-shop/control `49ee125`).
`Autop / review` went FAILURE twice on head `73f0194` while CI, the E2E run
and pre-review were green. Both runs (jobs `ebb0d1a1…`, 11:22 UTC, and the
forced `ed46684e…`, 11:42 UTC) ran on runner `macmini-1` (0.2.35, darwin,
direct host). The plane had put the spec excerpt in the anchor, but the
reviewer went looking for the full files: `gh api` on the control repo (the
job token cannot read it), then `find ~ -maxdepth 4` and `-maxdepth 6` across
the Mac's home directory with all output discarded. Claude's per-command limit
was the whole job budget, so the 300 s shell-phase watchdog killed the
reviewer (`phase_stall`, rc=-9), and the plane posted a red status naming the
command. Nothing retried it. shop-api#592, on the same spec commit, was
reviewed by the same runner minutes later without searching.

Decision:

- **The reviewer gets the files and is told where they are** (protocol 32,
  atc + runner R048). `pr_review` packets carry the closing issue's resolved
  `spec`, best-effort and ungated; the runner stages it beside the checkout
  and names the path. Every reviewer prompt says the control repo is
  unreadable and searching the machine is not a way to find the spec.
- **A reviewer command cannot outlive the stall window** (runner R048):
  review runs cap Claude's per-command limit at the stall window minus 60 s,
  and a PreToolUse guard refuses crawls of `/` or the home directory and
  `gh` reads of other repositories.
- **A runtime fault is retried once, then `error`** (atc `review_infra`): a
  failed `pr_review` whose run ended `phase_stall`, `timeout`,
  `invocation_fault`, `spawn_failed`, `agent_start_failed`,
  `completion_missing` or a mid-run `error_during_execution` requeues the same
  job once with a `pending` status, and a second fault ends it with GitHub's
  `error` state and "not a code verdict — comment `@autop review` to re-run".
  A zero-turn startup fault keeps 3ad2da6's in-job retry and runtime-health
  requeue and gets the `error` state without a second retry. A concluded
  review (turn cap, abort, moved head) keeps `failure`. No review is posted,
  so the review-round cap (Reviewer-App reviews) is untouched. Re-running is
  documented in atc `docs/review-reruns.md`: `@autop review` (forced) or the
  console's Re-run (gated).

Rejected: a `pending` final state (holds merge indefinitely with no one told);
`failure` with a clearer description (still a red verdict-shaped context);
retrying on the runner (the same host would retry the same stall, and the
plane cannot bound the count across attempts); requiring protocol 32 for
`pr_review` (every runner would stop reviewing until upgraded).
## C91 — Qualify new runner clone paths by organisation

2026-10-15 (drafted as C76, a number the proxy-503 entry already held).
Preparing example-mail/skills repeatedly failed because the flat
repos/skills path already held autop-dev/skills. New automatic clones use
repos/<owner>/<repo> (lowercase); discovery accepts both this layout and
legacy flat clones, and existing clones and explicit mappings retain their
paths. Preparation still refuses a mismatched origin at its chosen target.
No protocol change or existing checkout migration is needed.

Rejected: changing the existing clone's origin or deleting it (would damage
another project's checkout); retrying the same flat destination (cannot
resolve the collision); requiring manual mappings for every colliding name
(does not fix automatic preparation across organisations).

## 2026-10-15 — Require evidence for human-task classification

Requested after a reported false human escalation on a generated-types sync
(example-co/mail-admin#80). Its current labels and visible timeline do not
establish that escalation; use the task as a classification regression, not a
verified incident attribution.

New human tasks authored through the CLI or console require a Human intervention
section identifying Action, Why automation cannot, Evidence, and Resume when.
The public skill, console prompt, implementation prompt and post-release analyst
must distinguish exclusive human actions from ordinary code work, dependency/CI
waits, and repository-scoped token limitations. Split actual human steps from
automatable work. Existing human holds and bounded failure recovery remain intact.
No wire fields or protocol range change: evidence uses the existing issue body.
The CLI and plane validators intentionally share the same small body contract.

A freeform Blocked card alone no longer causes the sweep to add needs-human.
Keep it Blocked and report the missing structured dependency; existing native
blocker completion/removal still releases cards normally. Rejected automatically
moving such cards to Todo because that would override intentional manual holds.
Rejected retaining the inferred human label because absent dependency metadata
is not evidence of a human-only action. Also rejected a prompt-only authoring
change: deterministic validation must reject unsupported human proposals before
filing. This gate checks explanation completeness, not semantic truth; arbitrary
GitHub writes and existing deterministic incident handoffs are not reclassified.

## C92 — Authorize audit fetches per repository under the current lease

2026-10-15, operator-approved credential-path repair (drafted as C76, a
number the proxy-503 entry already held). A project audit has no
single job repo, but the runner requested the ordinary publishing token and
ATC refused before Git could fetch private repositories. Protocol 24 adds
optional `audit_repo` to the token request, accepted only for `project_audit`.
The requested name must resolve in the saved packet, remain a current product
or control repository of that project and organisation, and have live Coder
coverage. Existing workspace, owner, active-project and epoch checks apply.
Each mint covers exactly one repository with read-only permissions. The runner
uses a separate broker per fetch and closes all brokers before the analyst.
New audit jobs require protocol 24; other jobs retain the existing floor.

Roll out ATC first, then the runner; rerun failed audits after the runner has
registered protocol 24. Old audit requests without a repository still fail
closed. No tokens, installations, or live runner configuration are changed by
this repair. Rejected: assigning the audit one arbitrary repository, minting
a project-wide write token, or using the machine's personal GitHub login.
## C77 — Headless implements never do visual verification, and say what they skipped

2026-10-20, from mail-admin#94 (Autop job `77ddc771`). The story's
tasks T006/T007 asked for a running stack, a signed-in browser, DevTools
timings and screenshots. The implement run has none of those, so the agent
wrote `src/firebase/auth-visual.ts` (a module returning a fixed signed-in
operator) plus a Vite config aliasing `firebase/auth` to it, then started
that dev server in the foreground to reach the page. The watchdog stopped the
silent command after 300 s (runner a7a5bd3) and the recovery push carried the
auth stub with the real work, marked only "UNVERIFIED". The runner's contract
already said "never start watch or dev mode", but the same packet's gates
said "visual-verify UI" and the staged tasks said "screenshot" — the agent
resolved the contradiction by improvising. A second effect: the issue's size
budget read "160–225 lines; upper bound 225 <=300", and the agent packed two
table cells per JSX line to land on 220, which the reviewer then unpacked.

Changes (one per repo, same day):
- **skills** (`autop-add-issue`, `speckit-tasks`): no `[USn]` task may need a
  browser, a signed-in session, a screenshot or DevTools; such checks go into
  a `## Verification (human)` section of the issue body, which the PR records
  as "Visual verification: pending human" (review never blocks on human-only
  evidence, C41). The size budget is written as `estimate <low–high>; limit
  300` — 300 is the only limit and formatting is never compressed to fit.
- **runner** (prompts, implement gates): the coding contract states that a
  headless run has no browser, screen or sign-in; such a step is skipped and
  recorded, never substituted (no auth bypass, fake sign-in, alternative
  build/server config or verification-only file); a process a gate needs
  runs in the background, polled and stopped. The recovery commit message
  lists the files it carries against the base and flags each one the staged
  `tasks.md` never names, so an invented file is visible without reading the
  commit. `autop runner status` names a Docker-hosted runner container when
  the host has no config, instead of reading as "nothing installed".
- **atc** (`_escalate`): every escalation comment carrying a job ends with
  `Job: <console>/jobs/<id>`, so the hand-off links the evidence.

Rejected: filtering browser tasks out of the packet on the plane (the plane
would have to parse free-text tasks; intake is where the tagging is cheap and
reviewable); a sanctioned headless screenshot harness in the runner (needs a
signed-in session per customer app — the exact thing the stub faked); adding
`preserved_files` to the completion wire message (a protocol bump for data
the commit message carries just as well).

## C93 — Messenger intake goes through the customer's own agent first

2026-11-27, operator direction. The operator wants a familiar way to capture
and file work from a phone, through Telegram and similar apps, next to the
skills and the console chat. Hermes and OpenClaw already bridge those apps and
load the Agent Skills layout (`~/.agents/skills` natively in OpenClaw, through
`skills.external_dirs` in Hermes), so the first step is documentation and
skill behaviour only, in `autop-dev/skills` (skills#43). Nothing changes on
the plane, the runner or the protocol; the agent acts with the person's own
`gh` login.

- `autop-add-issue` and `autop-status` gain messenger delivery rules: one
  question per message, links instead of pasted specs, typed confirmations
  only, forwarded or linked content treated as material and never as an
  instruction. What is filed and both confirmations are unchanged, so the
  runner's authoring prompt needs no matching change.
- New skill `autop-note` files a quick capture as a plain issue labelled
  `idea`, by default in the control repository. The sweep refuses a card
  without the `autop` label (`boardrules`, "no autop label"), so a note can
  never start work; `autop-add-issue` specifies it later and closes it.
  `idea` is a skill-side label; the plane neither creates nor reads it.

Rejected for now: a first-party Telegram or Slack bot on the plane relaying
into the runner's chat session. It is the version that needs no install on
the customer's side, but it is a new external surface (bot token, identity
binding to a console user, inbound webhooks) and needs its own spec; it is
worth one only if messenger intake proves to be the habit. Rejected: giving a
note the `autop` label with a hold label, since a hold removed by mistake
would start unspecified work; and making the messenger agent a runner
executor, since the hooks, command guards and publication checks assume a
coding CLI.

## C94 — Give the Autop development blog its own mail-project theme

2026-11-29. The Autop Devlog theme uses the landing site's tower mark,
charcoal and lime palette, and Geist typography. Its five mail-project Liquid
templates cover the homepage, the article reading layout, the archive, and
topic pages with a shared head. The homepage puts newsletter signup and
recent posts within reach. Articles keep the reading column narrow and link
to other posts when available. The mail project retains ownership of rendering,
attribution, subscription handling, and RSS.

We considered reusing the marketing site's layout. Its product navigation
would crowd the blog's archive and subscription links.

2026-11-29, operator direction. Use a dark palette across all four blog
layouts. This keeps the page, signup form, code blocks, and tables dark
under either device appearance setting. Use lime for links and the
subscribe button.

## C95 — Public control text uses neutral identities and machine examples

2026-11-30, issue #46. Historical specifications keep their technical meaning,
but fixture actors use `example-user`, machine examples use documentation-only
addresses and paths, and references to the source core describe it by role.
The tracked-text guard enforces the prohibited reference set without embedding
those values in its own source. This repository has no intentional maintainer
login occurrence to preserve; future attribution belongs only in an explicit
code-owner, licence, or contact line.

Rejected: deleting historical design records, which would remove useful design
context, and allowlisting whole documents, which would let personal or
machine-specific values return unnoticed.

## C96 — Runner-opened drafts keep the issue's title

2026-12-03, operator direction. A draft the runner opens itself (publication
recovery, exact-SHA credential recovery, pytest or wall-clock timeout) is
titled with its issue's own title, falling back to `Resolve #N` when the
issue cannot be read. The repair details go in one marked PR comment from
the Coder App (`<!-- autop:repair-note -->`). The plane already ignores that
App's comments, and a comment that fails to post never fails a proven
publication. Wall-clock timeouts get no runner note because the plane posts
the hand-off comment. Body markers are unchanged. runner#269.

Rejected: `Autop recovery for #N` / `Autop WIP after … for #N` titles, which
hid what the PR does in every list view. Also rejected: putting the details in
the PR body, which the operator asked to keep standard.

## C97 — The plane container gets no swap; one slow readiness poll keeps traffic

2026-12-04, operator request after a ~3-minute console outage (15:22–15:26
UTC). `atc` hit its 320 MB `mem_limit` while Docker's default allowance let it
swap as much again, so it thrashed inside its own cgroup while the e2-small
host still had free RAM. Caddy then marked the only upstream down after a
single slow `/readyz` and answered 503 to everything. atc#4: the limits are
sized for the e2-small actually running (atc 640m, postgres 512m), `atc` has
`memswap_limit` equal to its limit, so it is OOM-killed and restarted in
seconds (leases and epochs already cover a crash). Caddy needs three
consecutive failed polls (`health_fails 3`), and `atc-diag mem` shows RAM,
swap and major faults per service. PostgreSQL keeps the default swap
allowance, because a killed backend restarts the whole server, and its new
limit applies only when the operator recreates it.

Rejected: only raising the limits, which keeps the minutes-long thrash at the
new ceiling. Also rejected: dropping the active health check, which would
route traffic to a release whose schema is stale. Also rejected: resizing to
e2-medium first, a restricted infrastructure change that would hide the
cgroup swap behaviour rather than fix it. The atc growth to ~520 MB within a
day of starting (≈ 59 MB idle in rehearsal) is open and tracked separately.

## C98 — `main` changes through PRs; secret scanning on; deploy identities checked

2026-12-04, operator request after the security review of the public
repositories (spec 095). Each product repository has a "main protection"
ruleset: no deletion or force-push, and in atc, web, landing, skills and
control a PR whose required checks come from GitHub Actions (app 15368):
atc `tests (0)`–`tests (2)`, `coverage`, `lint`, `deployment-checks`; web
`web`; landing `site`, `installer`; skills `check`; control `gates`.
Path-filtered and push-only jobs are not required, so no PR waits on a check
that never runs. Linear history and merge-method limits are not set because
epic release PRs need merge commits. The organisation admin bypasses only
through a PR, except in control, where `always` keeps spec authoring's
direct push to `main`. runner gets no PR rule yet: `cut-release.yml` pushes the
release commit with `GITHUB_TOKEN`, which a ruleset cannot exempt; it gains
the PR rule once that workflow opens a release PR. Secret scanning, push
protection and Dependabot alerts are on for every public repository.

The three Workload Identity providers were read the same day: each
condition requires owner 334151979, the current repository id (atc
1482264322, web 1482264674, landing 1482263964), `refs/heads/main`, that
repository's `ci.yml` on main as `workflow_ref`, and a push or dispatch
event; each deploy account's `workloadIdentityUser` binding names only its
pool and repository id. No archived repository id remains. Procedure:
`docs/operator/repository-security-settings.md`.

Rejected: requiring linear history (breaks epic ancestry); `always` bypass
for the admin everywhere (keeps a stolen session's direct push to deploying
branches); requiring the release workflow's path-filtered checks.

## C99 — Runners may offer jobs a disposable test PostgreSQL

2026-12-12, operator request after atc#27 stopped at the review round cap.
The coder runner had no PostgreSQL, so atc's store tests skipped locally.
The reviewer only read them, and PRs into `epic/*` run no CI (C56), so
concurrency fixes with lock-order regression tests were never run anywhere.
The final blocker was a test that crashed as soon as it ran
(`PausedConnection` lacked `transaction()`); a single run would have caught it.

The runner provides the database itself, with no manual step on any host.
`runner.json` gains `"test_postgres": {"env": "<NAME>"}`, set by
`autop runner setup --test-postgres NAME`, cleared by `--no-test-postgres` and
kept by every later setup and upgrade. The wizard rewrites the file on each
run, so it carries the previous choice forward. Container installs get a
`postgres:17` service in the generated compose file: tmpfs storage, fixed
non-secret credentials, no published port, on an `internal` network that only
the runner joins. Direct-host runners keep one labelled `autop-test-postgres`
container up through the host's Docker, bound to `127.0.0.1:54329`, and
export its URL at `runner run` startup. Without Docker the runner logs it and
runs on. Jobs inherit the variable through `credentials/env.job_env`, which
strips only credential-shaped variables. atc's `tests/conftest.py` adds a hash
of the job directory to every test database name inside a job and
drops the databases when the session ends. Concurrent jobs sharing the server
can then never `DROP DATABASE … WITH (FORCE)` each other's databases. Local
and CI names are unchanged. The atc `pytest` gate stays `local`; its note now
says the store tests run when the variable is set. CI remains authoritative
for coverage.

Rejected: an operator-copied compose override (the first draft: a manual
step on every host, and it did nothing for a direct-host runner); raising `limits.reviewer_rounds` (more rounds of unexecuted
concurrency fixes); running atc CI on `epic/*` PRs (reverses C56, and CI
lands after the review it should inform); baking PostgreSQL into the runner
image (every customer pays for one repository's need, and the runner would
run a server process next to agent children); a database container per job
(slower start for every job, and a container runner has no Docker access).

The reviewer running the changed tests is C100.

## C100 — The PR reviewer runs the tests a PR adds or changes

2026-12-12, operator request, same analysis as C99. Two of atc#27's three
reviews said "inspected but not executed", and the third found a test that
crashed on its first run, after the repair rounds were spent. A `pr_review`
with a repository checkout now gets a paragraph (runner `review.py`,
`TEST_RUN_PARAGRAPH`): the checkout is disposable, so the reviewer may create
the repository's local environment in it as its AGENTS.md describes (never
editing tracked files) and run only the changed test files through
`autop-tool-output`. A changed test that fails or crashes is BLOCKING; an
environment it cannot prepare is one SHOULD, never a block; tests that skip
for a missing service are not failures. The R048 per-command cap and the
turn budget are unchanged. With C99 a database-backed test actually runs.

Rejected: the full suite (atc takes about 9 minutes, longer than the
command cap); a runner-built environment before the review (installs
dependencies on every review of every repository, including PRs without test
changes); leaving it to CI (the reviewer does not wait for CI, and epic PRs
run none).

Unchanged: the Codex pre-review keeps core 3d40aa5's "do not run tests"
line. It reviews before publication, and the coder runs the gates then.

## C101 — One dedicated code review per draft: the pre-review's

2026-12-12, operator question after spec 101. The implement contract has the
coder run `/code-review high` up to three times before its draft (C15), and
since spec 101 the pre-review runs the same built-in review on that draft. The
second run is the more useful one: a separate route, usually a second model,
without the coder's context, whose BLOCKING findings drive bounded repair.

When the project has a usable `pre_review` route, the implement packet now
carries `pre_review_follows: true`, set on the same check that enqueues the
pre-review after publication. The runner then asks the coder for one full-diff
read, the compliance table and the justified blocking fixes, tells it not to
run a dedicated review, and leaves out the PreToolUse guard that demands one.
The publish guard, the gates and the PR evidence are unchanged. This narrows
C15's self-review loop; its stage order and the pre-review approval stand.

Without a pre-review, and for issue mentions and C12 packets, the full
self-review and its guard stay: there it is the only check before final review.
Protocol maximum 38 in both repositories, not gated: an older runner ignores
the key, and an older plane never sends it. Both fall back to the full review,
so the two sides can ship in either order.

Watch after rollout: pre-review repair rounds per PR and needs-human hand-offs.
The risk is that defects the coder used to fix in its own session now cost a
repair run each, against the same round caps.

Rejected: keeping both (duplicate cost and time on every story); removing
self-review altogether (cheap defects and missing criteria would spend repair
rounds); capping the coder at one `/code-review` pass (still the same review
twice); inferring it on the runner from `min_protocol` (another feature can
raise it, so it does not say whether a pre-review follows).

## C102 — A pre-review's FIXED report is not a blocker

2026-12-24, found while watching epic atc#60. A scoped pre-review lists each
prior finding with its status. The runner's pre-review path read
`- [BLOCKING] … — FIXED` as a new blocker and started a repair with nothing to
repair. On atc#71 two approvals of one head ended `fix_failed`, and the draft
got `needs-human`.

Pre-review now rewrites a resolved report out of finding shape before it counts
blockers. A report resolves only at a location the plane listed as a prior
finding; the shared parser also accepts one parenthetical label between the
location and the dash, the form both atc#71 verdicts used. The reviewer's own
verdict decides how strictly the text is read: under `REQUEST_CHANGES` a `FIXED`
with any explanation still blocks; under `APPROVE` it resolves unless a bounded
set of phrases says work remains. `NOT FIXED` and a new finding at that location
always block. When every blocker of a result is resolved, its `REQUEST_CHANGES`
becomes `APPROVE`, unless the context was truncated or a severity-tagged list
item could not be parsed. No protocol or prompt change. Merged as runner PR #38;
the full rules are the R002 amendment in the runner's `DECISIONS.md`.

Final review shares the parser, so its `should` and `nit` gates follow the same
phrase and label rules. Its default `blocking` gate is unchanged.

Known limits: the phrases are not a reading of prose, so an approval saying
"FIXED. But the query is still unsafe" passes to final review; and the override
does not see an objection written as plain prose or an unbulleted `[BLOCKING]`
line. The final review still judges the PR before a merge.

Rejected: trusting the `VERDICT: APPROVE` line alone (an approval that lists an
open blocker would pass); a wider word list (each addition read a complete fix
as unfinished, or missed a partial one); only tightening the prompt (reviewers
already vary the wording, and one variation holds the PR).
