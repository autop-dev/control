# Research: A refused coder mention or human feedback answers on the PR

Inspected read-only on 2026-10-22: `autop-dev/atc` main `1bcb0963f71560d223acdacc18d4caa1b2b88401`.

## Where a human request is refused today

- `atc/flows/intake_pr.py` `dispatch_review`: gates in the core's order (no PR number, coder's own comment, bot author, marker, reviewer approval, empty body, reviewer mention, coder mention, handled comment, labels, reactive, terminal hold, hold labels, standing); then `w.job({"kind": "address_review", …})` for a formal review (`review_id`) or a comment (`comment_id`, `source: "human"`).
- `coder_mention_job`: standing and the three intake refusals (`_refuse_mention`: unreadable, closed, fork, each a `comment_once` keyed `mention-refused:{repo_id}#{pr}:{reason}`), then `w.job({"kind": "address_review", …})` with the surface's ids.
- `atc/flows/intake.py` `Work.job(spec, *, after=None) -> bool`: `followups.build` inside `try`; `Rejected` → `self.note(f"{spec['kind']} refused: {exc}")`, returns False. `handle` joins every note into the delivery outcome (`intake.set_delivery_outcome`, 500 chars) in the transaction that claims the delivery and applies the work (`Work.apply`: ops, jobs, then `outbox.plan` per group).
- Builder refusals (`Rejected` texts) reachable from these two call sites:

| Origin | Text | Human-actionable? | Decision |
|---|---|---|---|
| `review.Reads.__init__` | `Autop Reviewer is not installed on this repository` | yes (operator) | reply |
| `review.Reads.pull` | `#N is not a pull request of …`; `PR #N is not open — no verdict`; head SHA/branch unavailable | not open: the mention path already explained closed PRs at intake; a closed PR is not a work surface | silent (`is not open`); the others reply |
| `pr_jobs._pr_target` | `automation hold (needs-human)` (feedback only; a mention bypasses holds, D94) | the operator's hold; intake already ignores held PRs silently when the label is in the payload | silent (`automation hold (`) |
| `pr_jobs._pr_target` | `the PR head lives in a fork the coder cannot push to` | yes | reply |
| `pr_jobs.build_address_review_job` | `review N is not on PR #M`; `comment N does not exist`; `review comment N is not on PR #M` (404s) | the trigger is gone or misrouted; nothing to answer to | silent (`does not exist`, `is not on PR`) |
| same | `the review has no body to address`; `empty body — nothing to address` | intake already filters empty bodies; a race | reply (harmless, rare) |
| same, bot round | `no BLOCKING finding — nothing to address`; `policy hold — human decision` | bot trigger | never reached: the trigger is the Reviewer App |
| `pr_jobs._mention` | `coder mentions by bots are ignored` | bot | never reached (intake filters bots) |
| `implement.followup_spec` via `Reads.pr_spec` | spec errors: `the Spec: line names a repository that is not this project's control repo`, `… is unreachable`, `…: <inputs error>`, `… not a plain path …` | yes (fix the pin or the control repo) | reply (the #392 case) |
| `routing.flow_route` via `pr_jobs._job` | a routing refusal for `address_review` | yes (project config) | reply |
| `followups.build` | `repo_id must be one of the project's repositories` | unreachable from intake | reply by default |

- Not `Rejected`: `GitHubError` (caught in `handle`: the project's work cleared, note `GitHub read failed (N); nothing queued`) and `GitHubUnavailable` (re-raised: 502, GitHub redelivers). Neither is a refusal the plane can explain; no reply.

## How the existing refusal comment is posted

- `intake_pr._refuse_mention`: `w.act(f"intake:{d.delivery}", [planned("comment_once", f"mention-refused:{w.repo_id}#{pr}:{reason}", w.repo_id, pr, body=f"{MARKER}\n{token}\n{text}", token=token)])`.
- `atc/store/actions.py` `plan`: `INSERT … ON CONFLICT (workspace_id, dedup_key) DO UPDATE … WHERE state = ANY(rearm)` with `rearm=()` by default, so a second plan of the same dedup key is a no-op.
- `atc/actions.py` `_comment_once`: `issues.find_comment(…, token, ctx.bot)` before `issues.comment`; "already posted" otherwise. Posted as the ATC App (`ctx.bot`).
- Loop safety: `dispatch_review` returns on `login == w.bots["coder"]`, on `[bot]`/`Bot` actors other than the reviewer, and on `MARKER in body`; the reply carries `MARKER` and is authored by the ATC bot, so it is filtered twice.

## Redaction

- `atc/redact.py` `redact_text(value, *, max_len=MAX_STRING)` scrubs token shapes and query strings and clips; used for runner-supplied text and the post-release bundle. The reply's reason passes through it with `max_len=500`.

## Links in the reply

- Conversation comment: `https://github.com/{repo}/pull/{n}#issuecomment-{id}`; inline review comment: `…/pull/{n}#discussion_r{id}`; formal review: `…/pull/{n}#pullrequestreview-{id}`. Public URL shapes without credentials.

## Tests

- `tests/test_intake.py` and `tests/test_review_mentions.py` already assert `mention-refused` comments (`api.fake.comments[("acme/app", 12)]`, `world.run_actions()`, `jobs(api) == []`); `tests/test_followup_spec.py` has the pinned-issue world (`acme/app#7`, PR 12, a foreign `Spec:` pin refusing every follow-up). The new tests combine them.
