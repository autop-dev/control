# Unified comment routing contract — feature 074

This is a **proposed** contract. Existing modules are reference/reuse points, not evidence that unified routing exists. Normative for US1–US14. New names below are intentional additions.

## Invocation and targets

Accept a human-authored invocation only at the first nonblank paragraph, after at most three spaces, beginning case-insensitively with `@autop` followed by whitespace or end of input. Four-space/tab code, block quotes, fenced/inline code and prefix lookalikes (`@autop-coder`, `@autopilot`) do not match. A leading bare handle asks for clarification. Bot users and the existing Autop marker cannot invoke it. Multiple unquoted explicit role handles with a unified invocation ask for clarification, never run both routes.

Surfaces: created `issue_comment` on an issue or PR; submitted `pull_request_review` body; created `pull_request_review_comment`. Normalize surface to `issue_comment|review_body|review_comment`; retain the original ID, author login, containing issue/PR number and permalink. Inline/review-body focus is preserved. Edited/deleted webhook events do not start new work. Re-read the source before later boundaries even if no edit/delete webhook was delivered. Modified sources supersede unfinished requests and require a fresh comment.

Resolve exactly one eligible project for the source repository before request creation. Unknown/ambiguous project or cross-repository targets cannot be guessed or fan out. Review on a plain issue requires one verified native linked PR in the same repository and project. Code targets the source issue/PR; issue code→review may resolve the resulting PR from verified publication. A source PR's externally changed head invalidates pending intent; a verified head emitted by a request's own code stage is the allowed dependent handoff.

Exact trimmed case-insensitive shortcuts after the handle:
- `review` → review
- `status` → explain
- `code` → code (use the issue's authorized scope or clear PR context; ask when no coding intent is established)
- `code then review` → code_review
- `review then fix` → review_fix_review
Every other nonempty string goes to interpretation. Do not consume a leading word and silently discard the rest. Unsupported clear operations are refused. Old `@autop-coder`, `@autop-reviewer` and leading `/autop` retain their existing routes, including the existing `/autop review` coder behavior; this feature does not claim an existing `@autop-atc` route.

## Authority and policy

Current `reads.has_write_access` is required for all unified requests, including explanations. Author-association payloads are an early filter, never sufficient proof. Bind workspace/project/repository and source author to live GitHub evidence. Reuse existing eligibility/App-coverage/ownership checks and existing issue/PR/epic/release/credential holds. Do not accept a project from a model, override held work, reset terminal counters or infer owner-only console authority from repository write access.

Revalidate before interpreting (to prevent disclosure), before every request-owned role dispatch, before request-owned publishing-token issuance and before plane-owned publication. Unknown or transient policy reads wait/fail closed; a definitive missing/deleted source supersedes it, revoked permission refuses it. Keep the existing lease epoch and outbox fencing at the actual mutation boundary, not just an earlier request check.

Issue code uses the normal issue-comment attempt cap instead of the old mention cap bypass. PR repair and review retain their current configured limits. `forced_review`, `_vouched_pre_review`, human-terminal rearm and hold-removal logic are not generic unified adapters. Route unified comments before those legacy side effects. Draft review uses configured pre-review and its established bounded repair behavior; ready review uses pr_review. Disabled review is refused, not enabled.

Reused lifecycle jobs retain their independent authority and are never cancelled or globally restricted because a later requester loses access. Request-owned descendants inherit the request association in the plane ledger before publication/dispatch. A fresh unrelated human comment is never silently adopted as an answer to a prior request.

A racing remote write already in flight or a previously issued short-lived credential cannot be retroactively revoked by changing request state. Revalidation applies at the controlled boundaries above; preserve existing credential-helper fencing and do not claim rollback or instantaneous revocation.

## Durable state and atomicity

New additive tables:
- `comment_requests`: id, workspace_id, project_id, repo_id, source_surface/id, source_author, source_digest, source_updated_at, source_permalink, number, target_kind, target_head, template, state, revision, safe result/reason, next_check_at, timestamps.
- `comment_request_steps`: workspace_id, request_id, ordinal (0–2), action, condition, target number/head, state, owned job_id or reused evidence reference, source revision, result evidence.

Use composite (workspace_id,id) foreign keys to project/request/job records, consistent with existing authoring tables. Repository membership is validated under the project's workspace at every access. Unique (workspace_id,repo_id,source_surface,source_id) prevents redelivery from creating a new request; it intentionally excludes edited body digests. Unique (request_id,ordinal) prevents repeated stages. Index due nonterminal requests and linked job references. Every helper takes workspace_id; unknown foreign IDs refuse without disclosure. Project/workspace deletion cascades; terminal records remain durable dedup tombstones rather than being removed by generic job/event retention. Job references must tolerate normal job retention without losing verified outcome evidence.

Request states: received, interpreting, ready, running, waiting, needs_clarification, succeeded, refused, failed, blocked, superseded. Stage states: pending, running, succeeded, skipped, blocked, failed. No unbounded state payloads: at most three logical stages, bounded safe notes, and compact verified evidence. A missing interpreter is waiting; an invalid final report is failed.

Serialize request changes using a row lock and expected revision. Source acceptance, audit and initial outbox advance commit in the delivery transaction. Stage transitions and their durable dispatch/reply intents commit together. Reconcile after ambiguous transaction or external write before retry.

Build jobs after fresh external reads, then re-lock and confirm the request revision/target/policy snapshot, and link/create the gated job in the same transaction via `followups.create_in`. Never create a job and later attempt to attach its provenance. Existing lifecycle creation must join the same target/purpose serialization before duplicate detection/insertion. Use the established target locking/counter-lock pattern in both unified adapters and the shared creation path; all duplicate decisions are workspace scoped. No invented process-local lock is authoritative.

Existing scheduler tick selects bounded due requests in eligible workspace/project scope; it writes revision-keyed `comment_advance` outbox intents. The normal plane action executor advances them and uses its established fencing. Terminal/cancel hooks may wake requests, but recovery scanning is sufficient after a lost wakeup. No second board poller or detached service is introduced.

## Runner wire format

New kind: `comment_interpret`, non-mutating. Add `COMMENT_INTERPRET` and raise PROTOCOL_MAX in ATC and runner to the same next unused version (26 at the inspected heads). Keep PROTOCOL_MIN=16; set packet.min_protocol to the new version. If a concurrent feature allocates 26 before implementation, choose the next common unused version and update both PRs/tests together, without changing this shape. Existing jobs remain compatible.

Packet uses existing job envelope and route fields, plus:
- `request`: exactly `id` (UUID string), `revision` (positive integer), `source_digest` (64 lowercase hex), `surface`, `number` (positive integer), `target_kind` (issue|pr), `head_sha` (40 hex or null).
- `instruction`: complete invocation, UTF-8 text.
- `context`: bounded redacted conversation with explicit untrusted-data delimiters and retained surface focus; optional old context may be dropped, never the instruction/target silently.
- `facts`: up to 32 objects with exactly `id`, `text`, `source`; public-target observations only, each text at most 1000 characters.
- `route`: existing isolated `retro` flow route; only its full native Claude/Codex analyst configuration, with existing tool/extra-argument restrictions.
- `min_protocol`: new feature minimum.

The serialized instruction/context/facts bundle is at most 32 KiB and must also fit the selected runtime's input ceiling with the format-reminder reserve. If the irreducible invocation/focus is too large, refuse with a bounded explanation; do not use mention_context's possible overrun as a hard-cap guarantee. Redact before bounds checks. No GitHub credentials, arbitrary private state, shell commands or repo paths are new packet fields.

Successful report `detail.interpretation` has exactly:
`request_id, revision, source_digest, kind, template, question, reason_code, fact_ids`.
- Identity fields exactly echo the packet; plane validates them against its ledger.
- `kind`: plan|clarify|refuse.
- plan: `template` is code|review|explain|code_review|review_fix_review; question=null; reason_code=null.
- clarify: template=null; nonempty question at most 400 characters; reason_code=null.
- refuse: template=null; question=null; reason_code=unsupported|insufficient_context.
- fact_ids: array of distinct supplied IDs, at most 32; for explain these identify facts to render, not arbitrary generated prose. Other templates use [].
Reject unknown fields, malformed types, bool-as-int, unknown IDs, oversized output (>8 KiB), NUL, invalid enum combinations, mismatched identities and unsupported targets. Accept no arbitrary graph, executable instruction, authority field or output-defined repository. Plan and runner independently validate the same fixture matrix.

The interpreter uses existing `retro.analyst_env/run_analyst`, not a general coding executor and not the less restrictive review-only shell environment. No broker, clone, worktree or token request. One model call plus at most one format reminder; no cross-provider fallback or further repair loop. Preserve cancellation/provider fault reporting, strip raw results from terminal detail and events. Non-plan output never creates a role job. ATC refuses publication-token requests for this kind even if a caller bypasses the executor.

## Templates and lifecycle evidence

| Template | Logical stages | Completion |
|---|---|---|
| code | code | Verified publication or existing verified reply-only/NO_CHANGE outcome, reported honestly |
| review | review | Complete, posted review at the selected head, with draft lifecycle handling |
| explain | explain | A bounded fact-based response posted once |
| code_review | code → review | Verified coding publication then complete posted review of its resulting head |
| review_fix_review | review → repair-if-findings → review-if-repair | Clean review skips remaining stages; actionable findings follow existing finding policy/repair lifecycle, then review the verified resulting head |

Actionable findings follow the configured existing severity/finding policy; the model cannot invent findings to start a repair. No-change repair must not be described as a fix: use existing verified disposition/arbitration outcomes or report blocked. An unresolved finding cannot become success because the repair process exited successfully. Existing pre-review/repair/arbitration chains run under their existing limits, not three artificial process attempts.

Match reusable work by workspace, project, repo, target, purpose and head. For mutation, also require the same instruction/finding/source identity; unrelated work is busy. Pre-review completion is not a final posted ready-PR review. Never satisfy a new head with an old review, incomplete coverage, an unverified runner PR number or a raw success state. Follow verified publication to the actual resulting PR. Association with already-completed matching evidence is allowed; it need not run a redundant review.

## Replies and unknowns

Use existing marker-backed `comment_once` with a dedup token derived from request ID, revision and outcome type. Re-read marked comments before retrying an uncertain write. Post on the containing issue/PR and link the source review/inline comment. Selected/waiting and terminal replies are separate bounded effects; do not flood the thread every scheduler tick. Each body at most 2000 characters after redaction, including the marker and permalink.

Public facts are restricted to source repository issue/PR state, labels, native blockers/links, public checks and already-posted Autop outcomes visible on that target. Never disclose workspace owners, runner names/health, provider credentials/configuration, internal logs, cross-repository private issue text or other tenants. Unknown facts are explicitly unavailable. No raw model prose is used for factual status; bounded clarification questions are treated as untrusted text and redacted.

Clarification has no continuing privileged session: ask one focused question and request a new self-contained `@autop` comment with the resolved instruction. The new source is authorized afresh. Unsupported administrative commands receive a limitation response rather than a new human task.

## Release

ATC expansion first, runner publication second. During the gap deterministic adapters can work with their existing job protocol, while interpretation waits for a runner at the new version. New protocol advertised on a runner requires its parser/executor to ship together. Existing main CI handles the approved ATC deploy and normal runner patch publication; child PRs do not deploy. No destructive schema contraction or manual production step is required. If rollback is needed, retain additive tables and disable the new intake through a reviewed code repair; do not automatically roll back migrated state or discard requests.
