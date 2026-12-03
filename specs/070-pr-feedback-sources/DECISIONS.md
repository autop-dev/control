# Decisions: Configurable PR feedback sources

## 2026-11-10 — The setting lives in the project JSON, inside `review` (operator)

A `review.feedback` object beside `skip_files` and `approval_gate`, exposed through the console's raw JSON editor, the starter help and the effective values on the project payload (the spec 068 pattern). Rejected: a console toggle or a dedicated settings field (a second repository and an epic for a setting an operator changes rarely).

## 2026-11-10 — Two knobs and a cap, not one "handle all comments" switch (operator)

`humans` (who among GitHub users), `bots` (which named bots), `max_rounds_per_head`. Rejected: a single boolean (it would admit the Coder's own replies, CI and coverage bots, Dependabot and Copilot's thread-less summary, each costing a run, and let two reviewers ping-pong the Coder).

## 2026-11-10 — Every bot is named; `*` is a repository key only (operator)

`bots` maps `*` or `owner/repo` to lists of `[bot]` logins; a wildcard login is a validation problem. Rejected: `"bots": "*"` (every bot that ever comments would steer the Coder).

## 2026-11-10 — No `reply_threads` in this feature

The operator's field reference included `reply_threads` on the premise that the Coder already answers each human thread. It does not: the completion contract (`review_completion.completion_contract`) is one marked reply or a push. Per-thread replies and resolution are a runner prompt and completion-check change with protocol questions of their own; adding the key now would make it a no-op or widen the feature into the runner. Recorded as a follow-up; the spec's Out of Scope names it. Rejected: shipping the key as a no-op (a setting that does nothing is worse than none); a runner story in this epic (a second repository, a protocol decision, and the incident needs none of it).

## 2026-11-10 — The digest is the review's own inline comments, not GraphQL threads

The job's feedback is the review body plus the top-level inline comments of the triggering review, read from `GET /repos/{repo}/pulls/{n}/reviews/{id}/comments`. Copilot's inline comments carry the display login `Copilot` while its review carries `copilot-pull-request-reviewer[bot]`, so the mention context's thread listing (GraphQL `reviewThreads`, authors by display login) cannot be filtered by the review's author reliably, and a freshly submitted review's comments are unresolved by construction. Rejected: the mention-context thread digest filtered by author (display-login mismatch; would also carry other people's open threads, which the task text would then tell the Coder to address); every unresolved thread (feedback nobody asked for).

## 2026-11-10 — A review without inline comments builds nothing

Copilot and CodeRabbit post a summary review with no inline comment when they found nothing; a job would spend a run on "no issues". The one exception is `changes_requested` with a body and no inline comment, which forwards the body. Rejected: forwarding every body (a run per summary).

## 2026-11-10 — `source: "external"` on the existing packet, no protocol bump

The external-review job uses the fields of today's human-review packet with `source` `"external"`. The runner's `address_review` executor compares `source` only with `"mention"` (`review_task.build_task`, `address_review.py` mention context), so every runner version takes the findings path; the plane's `outcomes_pr.address_review` compares with `"bot"` and `"mention"`, so the external job settles like a human review (consumed review id, no reviewer-retry state). No packet key is added or renamed; `PROTOCOL_MIN/MAX` are untouched. Rejected: `source: "human"` (misleading in the job log and the console for a bot's review); a new packet key naming the bot (a wire change for a fact the review id already carries).

## 2026-11-10 — The round cap is `review.feedback.max_rounds_per_head`, 1–10, default 2

Scoped to the feedback sources this block introduces, with its own range. Rejected: a fourth key in spec 068's `limits` (its 1–50 range is sized for Autop's own flows; a third party's rounds on one head should stay small); counting human-triggered jobs too (a person steering the Coder is not the loop this guards against).

## 2026-11-10 — The cap escalates `needs-human` with a comment, as the Reviewer App's round cap does

`external-review-round-cap` reuses the `_review_refused` shape (a stopped `pr_review` record with an `escalate` plan step). Rejected: a silent drop (unanswered threads nobody is told about); a status only (no label, so the PR still looks mergeable to a person).

## 2026-11-10 — `humans` governs only the implicit route

`write` (D52), `any` (the core's original rule), `none`. Mentions of `@autop-reviewer` and `@autop-coder` keep their write-standing gate; a human comment still re-arms the terminal retry state. Rejected: a mode that also disables mentions (nothing but the console could then steer the Coder on that repository).

## 2026-11-10 — Automerge does not wait for a listed bot

The feedback is best effort while the PR is open. Rejected: a merge wait with a timeout (a new automerge state for a reviewer the plane cannot see coming; the Reviewer App remains the gate).

## 2026-11-10 — Listing Autop's own Apps is accepted and has no effect

The Coder self-check and the Reviewer App's rules run before the allowlist is consulted, so a listed `autop-coder[bot]` or `autop-reviewer[bot]` changes nothing. The validator does not know the plane's App logins (they are settings, not configuration), so it does not refuse them; the starter help says they are never governed. Rejected: threading the App logins into the validator (a settings dependency in the configuration package for a message).

## 2026-11-24 — Bot identity is the App slug, not the webhook's display login

Research R2 read Copilot's review through the REST API, where its author is `copilot-pull-request-reviewer[bot]`, and the spec's tests sent that login in the webhook fixture. GitHub's real `pull_request_review` and `pull_request_review_comment` payloads name the same author `Copilot` (type `Bot`, user id 175728472, `html_url` `https://github.com/apps/copilot-pull-request-reviewer`), so the listed login never matched at intake and every Copilot review on another product's Autop PR was noted `bot author` and built nothing (example-co/web-admin#669, #674, #679; example-co/api#956; example-co/support-manual#104). A person had to mention `@autop-coder` each time. The plane now derives `<slug>[bot]` from a Bot author's App page URL before consulting `review.feedback.bots`, so the configured `copilot-pull-request-reviewer[bot]` matches both shapes and no configuration changes. Rejected: accepting `Copilot` in the configured list (the validator's `[bot]` rule exists so a display name that any account could take is never an allowlist key; the App slug is the stable identity); matching on the numeric user id (the list is logins, and the id is not shown anywhere a person configures). A Bot whose `html_url` is a profile, not an App page, keeps its own login and stays unmatched.
