# Preliminary evidence: automatic subscription rotation

**Retrieved**: 2026-10-12. **Purpose**: Seed the remaining permission decision, not repeat general account-auth research or authorize implementation. No live login, credential inspection, provider call/probe, quota exercise, support message, or operational change was performed.

## Decision and rationale

One person's automatic switching among Claude subscriptions, and separately among Codex subscriptions, after exhaustion has no affirmative permission established by this evidence. Initial permission verdict: **Unverified for each**; implementation-planning recommendation: **no-go pending clarification**. This is not a claim that owning multiple paid accounts is categorically prohibited. Account-profile support, applicable policy permission and runtime safety are separate findings.

Alternative rejected: infer permission from per-account config directories or paid subscriptions and schedule implementation immediately. That confuses mechanism with permission and ignores rate-limit, refresh and credential-exposure risks.

## Official evidence

All references were retrieved on 2026-10-12. Source versions/effective dates should be recorded where the page supplies them; do not invent a date from crawl metadata. Local/global agreement applicability remains a provider question if the operator's exact plans are unknown.

| Evidence | Documented finding | Scope limitation |
| --- | --- | --- |
| [Claude authentication](https://code.claude.com/docs/en/authentication), multiple accounts | `CLAUDE_CONFIG_DIR` separates work/personal settings, history and claude.ai login/API key. Keyless Console sign-ins are an exception stored elsewhere. | Supports saved accounts and explicit selection; does not affirm exhaustion rotation. |
| [Claude legal/compliance](https://code.claude.com/docs/en/legal-and-compliance) | An end user may sign in to an unmodified hosted binary with their own plan; developers may not collect/store/intermediate claude.ai credentials or route subscription requests on users' behalf. Advertised subscription limits assume ordinary individual usage. | Exact automatic rotation mode requires clarification; native CLI hosting and developer credential pooling differ. |
| [Anthropic consumer terms](https://www.anthropic.com/legal/consumer-terms), account/use sections | Forbid account/credential sharing and automated access unless API-key based or expressly permitted. | One person's own accounts differ from a shared pool. Explicit Claude Code allowances must be read together with applicable terms; do not infer a blanket automation ban. |
| [Claude SDK plan clarification](https://support.claude.com/en/articles/15036540-use-the-claude-agent-sdk-with-your-claude-plan), Oct 7, 2026 update | SDK, `claude -p` and third-party usage may draw subscription limits. | Does not authorize automatic capacity pooling. Do not infer that credits described for SDK/API are included in native Code usage. |
| [Codex authentication](https://learn.chatgpt.com/docs/auth) | Supports local file/OS credential storage and configurable `CODEX_HOME`; API keys are recommended for automation. | Local state separation is technical evidence, not automatic-rotation permission. |
| [Codex CI/CD authentication](https://learn.chatgpt.com/docs/auth/ci-cd-auth), operational rules | One refreshable auth file per runner/serialized stream; do not share it concurrently across jobs/machines. Refresh rotation elsewhere can invalidate it. | Copying one session into separate directories is not independent-session isolation. |
| [OpenAI accounts and sessions](https://developers.openai.com/siwc/token-sharing-open-source/profiles-and-sessions) | Separate registrations and an account picker are documented for that Sign in with ChatGPT route. | Does not establish proprietary Autop integration eligibility or permit extending quotas. |
| [OpenAI terms](https://openai.com/policies/terms-of-use/), registration/use | Forbid account sharing and rate-limit/restriction circumvention. | High policy risk for limit-triggered rotation; exact applicability is not settled merely by owning several paid accounts. |

## Supported alternatives to assess

- Claude: [Pro/Max usage guidance](https://support.claude.com/en/articles/11145838-use-claude-code-with-your-pro-or-max-plan) lists waiting for reset, plan upgrade, enabling usage credits, or Console API billing. Preserve plan-specific qualifications; draft comparison only, no purchases or billing changes.
- Codex: [Pricing and limits](https://learn.chatgpt.com/docs/pricing) describes additional credits for eligible Plus/Pro usage and API-key billed local work. Waiting for reset or deliberate billed capacity differs from rotating subscriptions. No spending is authorized here.

## Current code provenance and technical risks

Observed local checkout commits: runner `f62f625acdbb92edd58f07c5fbcff4e95cc3db33`; ATC `24cd90bd325d9569e9560a2d2bf5f81ab8f7050c`. Treat the following as inspected-source context, not production-version assertions.

| Source in repo | Observed surface | Risk / proposed evidence (not executed) |
| --- | --- | --- |
| runner `autop_runner/setup/agentauth.py:77,81,121,232,254`; `setup/layout.py:43,57` | One Claude credential choice and one Codex home/device-auth path; not an account registry. | Native login/state source precedence and profile identity must be demonstrable without runner credential reads/copies. |
| runner `autop_runner/setup/templates/compose.yml.tmpl:23,28`; `deploy/Dockerfile:92` | Shared env and Claude/Codex mounts; one Claude config path. | Unselected credentials must be inaccessible to jobs; path aliases alone do not establish that. |
| runner `autop_runner/executor/runtime.py:251`; `executor/external.py:274` | Claude/Codex mutating execution bypasses built-in approval/sandbox guards. | Same-UID directories do not protect credentials from shell access; propose OS/container isolation evidence and fake-secret access checks, not a design change. |
| runner `autop_runner/executor/agentprobe.py:63,77,172` | Readiness/probes are runtime keyed. | One account's readiness cannot substitute for another; no real probe is authorized in this story. |
| runner `autop_runner/executor/routing.py:92,366,394,432` | Identity is provider/backend, auth faults stop fallback, exhaustion/publication constrain retries. | Separate exhaustion from auth faults; preserve bounded retries and publication evidence across any future selection. |
| ATC `atc/routing.py:24,132` | Provider circuits are PostgreSQL state scoped by workspace/project. | No competing local cooldown authority; future state/protocol changes require their own coordinated spec. |

Proposed future validation must also cover independent refresh-session provenance/serialization and lease/publication reconciliation before retry. Each finding is documented (provider), observed (code), or inferred/untested (risk/design hypothesis); none proves a safe implemented rotation path.

## Remaining exact questions (draft only)

For each provider, describe: one person's multiple separately paid subscription accounts; unmodified native CLI on one customer-controlled Autop runner; automatic selection of another account when the current subscription limit is reached; no resale or sharing. Ask whether this precise behavior is allowed under the named plans/agreement, whether it is considered circumvention/usage intermediation, and which official supported mechanism or written permission governs it. Ask Claude specifically how developer credential-intermediation restrictions apply to local CLI-owned profiles selected by an orchestrator; ask OpenAI specifically how its rate-limit restrictions apply to automatic subscription exhaustion switching. Drafts are for the operator only; do not send or require an answer to finish.

## Investigation completion rule

Review only fresh official evidence relevant to those exact applicability questions, record changes/conflicts, then finalize the report. No affirmative applicable permission means Unverified/no-go; a direct applicable prohibition may yield Not allowed. Do not expand into Gemini, teams, manual selection features, concurrency expansion or PoC work. A future Allowed result still needs separate security/credential decisions and a reviewed implementation spec.
