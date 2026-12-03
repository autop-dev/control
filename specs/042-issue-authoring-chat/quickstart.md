# Quickstart: validating 042 end to end

Prerequisites: a staging workspace with one active project whose control
repository has `.specify/` (for example `autop-dev` itself with
`autop-dev/control`), the four releases of the epic deployed in order (`atc`,
`runner`, `web`, `skills`), one enrolled runner at protocol 19 with `claude`
or `codex` logged in and the project's repositories prepared, and a second
browser tab on the runner's job list.

1. **Route (US2)**: project settings → routes: `issue authoring` shows the
   strong default (Fable/think-hard or SOL/high). Set
   `agents.flows.issue_authoring.model` to `opus`: the save is accepted but the
   route shows the policy reason and the project page's "Plan work" panel
   shows it instead of "New conversation". Remove the override.
2. **Start (US7, US11)**: project page → "Plan work" → "New conversation". A
   session appears in `open` with the empty-state hint; no job was queued
   (jobs list unchanged).
3. **First turn (US3, US5, US6, US8, US12)**: while an implement job is
   running on the only runner, write "Add a dark theme to the console; the
   console is light-only today." The status line reads "Thinking on
   <runner>…" within seconds (the reserved slot); the jobs list shows an
   `authoring_turn` claimed beside the running implement job. The reply
   arrives within 5 s of the job settling and asks at most four questions
   with choice buttons where it offered options.
4. **Conversation**: answer with a choice button and a free-text message;
   while a turn is live, a second message is refused with the live turn
   named. Cancel one turn: the composer re-enables and a `plane` note explains.
5. **Proposal (US4, US9)**: when the agent proposes, the card shows the epics
   and stories with repositories, priorities, size upper bounds and blockers,
   the spec link opens `specs/NNN-<slug>/spec.md` at the pinned commit on the
   authoring branch, and nothing on the card is editable. Discard it with
   "make story 2 smaller"; the agent re-proposes.
6. **Filing (US13)**: "File N issues" → confirmation names the count and the
   repositories → `filing` with per-item progress → `filed` with links. On
   GitHub: the epic has `epic`, `autop`, its priority, a `Todo` card, the
   `Integration branch:` and `Spec:` lines; each story is a native sub-issue
   with the same `Integration branch:` line, its `Spec:` anchor, `Blocked-by:`
   lines and native blocked-by links; `epic/NNN-<slug>` exists in every
   repository a story names; the authoring branch is merged into the control
   repository's default branch and deleted. Press "File" again (reload the
   page first): nothing new is created.
7. **Sweep**: the board sweep claims the first unblocked story and refuses
   nothing (no "Integration branch missing" or spec fetch error in the sweep
   report).
8. **Resilience (US1, US3)**: restart the runner mid-conversation: the next
   message queues, "Waiting for a runner" shows until the runner is back,
   then the turn runs on it with the worktree reused (the agent's reply does
   not redo the spec). Reload the page at any point: the full transcript is
   there.
9. **Skill (US10)**: `autop skills install`, then read
   `autop-add-issue`'s introduction: it names the console chat and the
   keep-aligned rule.

Automated proof: each repository's gates on the story PRs (plan.md
§Verification); the web CI screenshot artifact for US7–US9; this walkthrough
recorded in the epic's release PR description.
