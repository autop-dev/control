# Decisions: Human review explanation

## 2026-10-05 — Explain every existing human PR review handoff

The operator confirmed one P2 ATC feature issue covering restricted verdict, target restricted/needs-human policy, obligatory review and PR escalation. A factual PR comment must state why the human is needed and what action to take, while preserving reviewer selection, readiness, approval timing and merge policy.

Rejected alternative: cover only web#21/AGENTS.md or add console UI. The requested behavior applies whenever ATC requests the operator's human review and the GitHub PR is the existing review surface.

## 2026-10-05 — Share comment establishment and reconcile existing explanations

Extend the current common GitHub request helper with reason/author context. Use a deterministic head/reason/recipient marker among the acting ATC bot's comments, establish explanation before reviewer notification, and reuse/enrich the existing escalation comment. Existing PostgreSQL action/verdict state remains authoritative.

Rejected alternative: separate per-caller comments, a new table/protocol/config, or accepting another author's marker. These duplicate explanations, expand scope or trust unowned content.

## 2026-10-05 — Describe available evidence without inventing success or paths

Preserve obligatory requests at ready when final automated review is not configured. Mention automatic approval only when verified. Explain unavailable changed-file evidence instead of presenting targetmerge's conservative synthetic .env as a real change. Use prospective wording so rejected reviewer POSTs leave no false success claim.

Rejected alternative: universal “automated review and CI passed” copy or fabricated detailed needs-human causes. Existing policy paths do not establish those facts.

## Verification record

Authoring checks cover spec/plan/tasks consistency, nine FRs, eight scenarios, ten named tasks, the per-file 145–250 production-line bound and all thirteen readiness items. New reason/path display bounds follow existing escalation evidence (2,000 characters) and review-abort (20 paths) precedents. Implementation and ATC gates remain future assigned work. Current gate runtime is unknown; control C20's 1,180-test, 486.39-second observation is prior proof only.

Control authoring verification passed: all eight unittest cases (including shipped provenance hashes and provider-entrypoint parity), bash syntax and warning-level shellcheck for the eight control helper scripts, artifact-count/budget/gate assertions, and staged whitespace review. Only this feature's eleven Markdown files are staged; generated .specify/feature.json is intentionally ignored local selection state. Control main was fast-forwarded to 84155d6 before publication; no feature-number collision or unrelated local change was found.
