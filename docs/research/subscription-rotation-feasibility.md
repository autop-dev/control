# Subscription rotation feasibility: Claude and Codex

**Date**: 2026-10-12. **Status**: Final research decision for spec
`specs/046-subscription-rotation-feasibility` user story 1 (issue #20).
**Type**: research only, not an implementation assignment or permission.

## 1. Summary decision

| Provider | Permission verdict (2026-10-12) | Later implementation planning |
| --- | --- | --- |
| Claude (Pro/Max consumer plans, Claude Code CLI) | **Unverified** | **No-go** pending written clarification and separate security decisions |
| Codex (ChatGPT Plus/Pro consumer plans, Codex CLI) | **Unverified** | **No-go** pending written clarification and separate security decisions |

Neither provider's public, official documentation affirmatively permits the
exact use case in section 2. Both document separate local credential state:
`CLAUDE_CONFIG_DIR` profiles for Claude, and a configurable `CODEX_HOME` for
Codex. Neither of these is permission. Both also publish material restrictions that may apply:
Claude on automated access, ordinary individual usage, and credential
intermediation; OpenAI on rate-limit circumvention. None of those restrictions
names this exact mode, so this report does not conclude **Not allowed**. Under
the completion rule, a missing affirmative permission is **Unverified/no-go**.
That outcome completes this story. The draft provider questions in section 5
are not sent, and a provider reply is not needed to finish.

## 2. Use case and provisional ownership

- **Exact use case under review**: one Autop runner, controlled by the customer,
  runs the unmodified native CLI (`claude` or `codex`). When the current
  account reaches its subscription usage limit, the runner **automatically**
  continues the job on another account. The Claude accounts form one set and
  the Codex accounts form another; no account switches across providers. There
  is no resale, sharing, or team/shared pool.
- **Ownership assumption (provisional)**: one person owns and is the authorized
  user of every account, and pays for each subscription. The operator gave this
  as a working assumption ("I guess"). This research did not inspect the
  accounts to verify it. If the accounts have different owners or users, this
  scope is invalid and the analysis must be repeated, because both providers
  forbid account sharing.
- **Three separate questions**: the report keeps these apart and never treats
  one as an answer to another.
  1. *Account ownership*: do I lawfully hold each account? (Assumed, but this
     does not establish permission.)
  2. *Technical login support*: can the CLI keep several logins and select one?
     (Documented for Claude profiles; for Codex only a configurable
     `CODEX_HOME` is documented.)
  3. *Permission to extend usage*: may an orchestrator switch accounts
     automatically to continue past one subscription's limit? (Not established
     for either provider.)
- **Out of scope**: Gemini, team or shared pools, a manual account-picker
  feature, concurrent execution expansion, a PoC, and purchases.

## 3. Evidence

Evidence comes from the pinned preliminary research
(`specs/046-subscription-rotation-feasibility/inputs/research.md`, retrieved
2026-10-12). C2, C3, C5, O2 and O5 were re-read on 2026-10-12 only to answer
the remaining applicability and conflict questions. A re-read of O4 was
attempted but returned HTTP 403. C1, C4, O1, O3 and O4 rest on the
preliminary read from the same day. A source date is recorded only
when the page shows one or the preliminary evidence recorded it from the page,
and the table says which. No date was inferred from crawl metadata. Support levels:
**documented** means stated by the provider; **observed** means seen in pinned
Autop source; **inferred/untested** means analysis or a hypothesis.

### 3.1 Claude

| # | Source (retrieved 2026-10-12) | Source date | Applies to | Relevant claim | Support |
| --- | --- | --- | --- | --- | --- |
| C1 | [Claude Code authentication](https://code.claude.com/docs/en/authentication), multiple accounts | none shown | Claude Code, all login types | `CLAUDE_CONFIG_DIR` keeps a separate settings, history, and claude.ai login or API key per directory. Keyless Console sign-ins are stored elsewhere. | documented: mechanism only |
| C2 | [Claude Code legal and compliance](https://code.claude.com/docs/en/legal-and-compliance) | none shown | Free/Pro/Max under Consumer Terms; Team/Enterprise/API under Commercial Terms | "Advertised usage limits for Pro and Max plans assume ordinary, individual usage of Claude Code and the Agent SDK." OAuth "is designed to support ordinary use of Claude Code and other native Anthropic applications." Developers may not "route requests through Free, Pro, or Max plan credentials on behalf of their users" or "collect, store, or intermediate Claude.ai credentials or session tokens". The page still allows "an end user ... signing in to the unmodified Claude Code binary with their own Claude subscription". For questions about permitted authentication for a use case, it says to contact sales. | documented: restriction plus an allowance; neither addresses automatic rotation |
| C3 | [Anthropic Consumer Terms](https://www.anthropic.com/legal/consumer-terms), sections 2 and 3 | Effective October 8, 2025 | Free/Pro/Max | You may not share login information or credentials, or make the account available to anyone else. Forbidden: "Except when you are accessing our Services via an Anthropic API Key or where we otherwise explicitly permit it, to access the Services through automated or non-human means, whether through a bot, script, or otherwise", and "bypassing any of our systems or protective measures". No clause on multiple accounts. | documented: restriction whose application to this mode is unclear |
| C4 | [Claude Agent SDK with your Claude plan](https://support.claude.com/en/articles/15036540-use-the-claude-agent-sdk-with-your-claude-plan) | October 7, 2026 update (recorded by preliminary evidence; not re-read) | Pro/Max | SDK use, `claude -p`, and third-party use may draw on subscription limits. | documented: headless/SDK use draws on plan limits; not stated to be an explicit C3 permission; does not cover rotation |
| C5 | [Use Claude Code with your Pro or Max plan](https://support.claude.com/en/articles/11145838-use-claude-code-with-your-pro-or-max-plan) | No exact date; the page showed only "Updated this week" when retrieved on 2026-10-12 | Individual Pro/Max consumers only; Team/Enterprise use another article | Lists the options when limits are reached (section 6.1), as re-read on 2026-10-12. The re-read also adds two details: monthly API credits included with Max cannot be used in Claude Code or the Claude apps, including for extra usage, and Max has a separate weekly limit for Fable. Limits are shared across Claude and Claude Code. Says nothing about multiple accounts. | documented: supported alternatives |

### 3.2 Codex / OpenAI

| # | Source (retrieved 2026-10-12) | Source date | Applies to | Relevant claim | Support |
| --- | --- | --- | --- | --- | --- |
| O1 | [Codex authentication](https://learn.chatgpt.com/docs/auth) | none shown | Codex CLI | Stores credentials in a local file or the OS credential store, with a configurable `CODEX_HOME`. API keys are recommended for automation. | documented: mechanism only |
| O2 | [Codex CI/CD authentication](https://learn.chatgpt.com/docs/auth/ci-cd-auth) | none shown | ChatGPT-managed Codex auth only | "The right way to authenticate automation is with an API key." "Use this guide only if you specifically need to run the workflow as your Codex account." "Use one auth.json per runner or per serialized workflow stream." "Do not share the same file across concurrent jobs or multiple machines." Reseed if "another machine or concurrent job rotated the token first". Nothing on multiple accounts or plans. | documented: operational constraints; automation preference for API keys |
| O3 | [OpenAI profiles and sessions](https://developers.openai.com/siwc/token-sharing-open-source/profiles-and-sessions) | none shown (preliminary evidence) | Sign in with ChatGPT route | Documents separate registrations and an account picker. | documented: mechanism for another route; does not establish Autop eligibility or quota extension |
| O4 | [OpenAI Terms of Use](https://openai.com/policies/terms-of-use/), registration and use | **not verified today**: HTTP 403 on 2026-10-12 | Individual ChatGPT/consumer services | Preliminary evidence (same date): the terms forbid account sharing and circumventing rate limits or restrictions. | documented (preliminary); fresh re-read inaccessible |
| O5 | [Codex pricing and limits](https://learn.chatgpt.com/docs/pricing) | none shown (lists future dates such as Oct 14 and Nov 21, 2026 promotions) | Free/Go/Plus/Pro/Business/Edu/Enterprise | Lists the options when limits are reached (section 6.2). Says nothing about multiple accounts. | documented: supported alternatives |

### 3.3 Applicability and conflict review

- **Claude: allowance and restriction overlap, without settling the case.**
  C2 allows an end user to sign in to the unmodified binary with their own
  subscription. That covers native CLI hosting by the account owner. C2 also
  says limits "assume ordinary, individual usage" and bars developers from
  routing subscription requests or intermediating credentials. C3 forbids
  automated access unless Anthropic explicitly permits it. Claude Code's
  headless and SDK documentation (C4) says such use may draw on subscription
  limits. C4 does not say that this satisfies C3's "explicitly permit"
  exception for automation, and no source says an orchestrator may select a
  different account to continue after a limit. Whether Autop, as the orchestrator, counts as a
  "developer ... intermediating" credentials when it selects among CLI-owned
  profiles is the open question. The answer is **Unverified**. It is not
  **Not allowed**, because no clause names this mode, and it is not **Allowed**,
  because C1 is only a mechanism.
- **Codex: restriction risk is high, but not specific.** O4 (preliminary) bans
  rate-limit circumvention, and switching accounts automatically because one
  limit was reached closely resembles circumvention. O2 sends automation to API
  keys. No official text applies the circumvention clause to one person's
  separately paid subscriptions. O3 concerns the separate Sign in with ChatGPT
  developer route and is not evidence either way for Codex subscriptions. The answer is **Unverified**, with high
  policy risk. The current terms page could not be re-read (HTTP 403), which
  adds an **inaccessible-evidence** gap.
- **Plan coverage**: verdicts cover consumer plans only: Claude Pro/Max under
  the Consumer Terms, and ChatGPT Plus/Pro under the OpenAI Terms of Use.
  Claude Free, ChatGPT Free/Go, and Team, Enterprise, Business, Edu, and API
  plans are not covered: they have different limits or agreements and remain
  **Unverified/not assessed**. The operator's exact plans are unknown.
- **Missing evidence**: no affirmative official statement for either provider;
  no source date for most documentation pages; OpenAI terms inaccessible
  today; agreement variants by local jurisdiction or region not reviewed.
  Missing evidence fails closed.

## 4. Permission verdicts

### 4.1 Claude: Unverified (2026-10-12)

- **Ownership**: assumed single owner, which avoids C3's sharing prohibition
  but does not grant permission.
- **Technical login support**: documented (C1). Several profiles can be kept
  and one selected explicitly.
- **Permission to extend usage**: not established. Limits "assume ordinary,
  individual usage" (C2). Automated access needs explicit permission (C3), and
  credential intermediation by developers is forbidden (C2). No source permits
  automatic switching after exhaustion.
- **Readiness**: no-go pending clarification (questions Q-C1 to Q-C3).

### 4.2 Codex: Unverified (2026-10-12)

- **Ownership**: assumed single owner, which avoids the sharing prohibition
  (O4) but does not grant permission.
- **Technical login support**: a configurable `CODEX_HOME` is documented (O1).
  Multiple personal Codex profiles are not documented as such; O3 covers a
  separate developer route.
- **Permission to extend usage**: not established. Rate-limit circumvention is
  prohibited (O4, preliminary; HTTP 403 today), and automation is directed to
  API keys (O2).
- **Readiness**: no-go pending clarification (questions Q-O1 to Q-O3).

## 5. Draft provider questions (unsent)

These drafts are for the operator to send only under a separate instruction.
This story sent nothing and does not need a reply to complete.

Shared context paragraph, prepended to each question set. Operator note, not
for sending: before sending, confirm the ownership statement is true, and edit
it if not, because it is provisional in this report. The setup it describes is
the proposed one, not a deployed or verified one (section 7).

> I personally own and pay for several separate individual subscription
> accounts with you. I run your unmodified official CLI on one machine I
> control, through a self-hosted orchestrator (Autop) that runs coding jobs for
> my own repositories. Each account would be signed in through your own login
> flow, in its own CLI configuration directory or as a token I created, and no
> one else uses these accounts. This setup is proposed and not yet built.
> The accounts are not shared, resold, or used on behalf of others. When the
> current account reaches its subscription usage limit, the orchestrator would
> automatically continue the job with another of my accounts.

**Anthropic (to sales or support, citing the legal and compliance page):**

- **Q-C1**: Under the Consumer Terms (Pro/Max) and the Claude Code legal and
  compliance page, is it permitted to automatically switch to another of my own
  subscription accounts when one reaches its usage limit? Or is that outside
  "ordinary, individual usage" or a bypass of your protective measures?
- **Q-C2**: Does an orchestrator that selects which locally signed-in
  account the unmodified `claude` binary uses count as a
  developer "routing requests through Free, Pro, or Max plan credentials" or
  "intermediating" credentials? Two mechanisms are in question. (a) It
  chooses a `CLAUDE_CONFIG_DIR` profile that was signed in through your login
  flow; the intent is that the orchestrator never reads or copies those tokens,
  though this is not yet verified (section 7 T1). (b) It stores per-account
  tokens that I created and injects the selected one through Claude Code's
  documented environment variable. Here the orchestrator does store and handle
  the token, which is how a single account is configured today. Is either
  mechanism permitted?
- **Q-C3**: If this is not permitted, which supported mechanism do you
  recommend for continuing automated work past a plan limit (usage credits,
  a plan upgrade, or Console API billing)? Does any written permission cover
  multiple personal accounts?

**OpenAI (to support, citing the Terms of Use and Codex docs):**

- **Q-O1**: Under the Terms of Use for my ChatGPT Plus/Pro plans, does
  automatically switching to another of my own accounts when one reaches its
  Codex usage limit count as circumventing rate limits or restrictions?
- **Q-O2**: Is ChatGPT-managed Codex auth (one `auth.json` per `CODEX_HOME`,
  each to be issued by its own login, never seeded from another account's file,
  though the orchestrator's login helper does move and restore that file) an
  acceptable way to run
  several personal accounts on one runner, given that the CI/CD guide
  recommends API keys for automation?
- **Q-O3**: If this is not permitted, is the supported path purchasing
  additional credits (Plus/Pro) or using an API key at standard API rates? Can
  you give written guidance on multiple personal accounts?

Bounded next evidence steps (operator-owned, not part of this story): send the
questions above; re-read the OpenAI Terms of Use once accessible; confirm the
exact plan of each account. A reply that affirms permission in writing for the
named plans would be the only basis for revisiting the verdict.

## 6. Supported alternatives to exhaustion

None of these is a recommendation to buy anything, and no billing change was
made. Plans and credit features are not interchangeable. Each alternative
below adds capacity under a single account and agreement. None pools
subscriptions.

### 6.1 Claude (source C5; individual Pro/Max only)

| Alternative | Plan qualification | Tradeoff |
| --- | --- | --- |
| Wait for reset | All Pro/Max; five-hour session plus weekly limits; Max also has a separate weekly limit for Fable | No spend and no policy risk; adds latency, and jobs pause until the reset |
| Upgrade (Pro to Max 5x, Max 5x to Max 20x) | Individual consumer plans | Higher fixed cost; one account, so no rotation complexity |
| Enable usage credits | Pro/Max with usage credits enabled | Pay per use above the limit; spending must be capped by the operator |
| Console API billing (`/login` with a Console account) | Separate Console account under the Commercial Terms; standard API rates | Supported for automation and the expected route for developers. API rates differ from subscription pricing. Monthly API credits included with Max **cannot** be used in Claude Code or the Claude apps, including for extra usage. |

### 6.2 Codex (source O5)

| Alternative | Plan qualification | Tradeoff |
| --- | --- | --- |
| Finish the current turn, then wait | All plans; an active turn may finish subject to fair use | No spend; adds latency |
| Purchase additional credits | Plus and Pro (the page also offers workspace credits to Business/Edu/Enterprise with flexible pricing; those plans are outside this report's assessed coverage, section 3.3) | Supported way to continue without upgrading; requires a spending decision |
| API key for local chats | Standard API rates; described as "Great for automation in shared environments like CI" | Officially recommended for automation (O2); separate billing, and no subscription refresh-token handling |

## 7. Technical feasibility assessment (not executed)

Pinned code provenance comes from the pinned `inputs/research.md`. Corrections
were made by reading the same commits in the local runner checkout: compose
`:28-31`, `layout.py:48,60`, the env token, and the runner-credential mount.
Those corrections are recorded in D046-03, and the pinned input was left
unchanged. Commits: runner
`f62f625acdbb92edd58f07c5fbcff4e95cc3db33` and ATC
`24cd90bd325d9569e9560a2d2bf5f81ab8f7050c`. These are not assertions about
production versions. **Nothing in this section was executed.** There was no
PoC, no real login or probe, no quota test, and no fake-secret test. Every
"proposed check" is a plan for a separately approved future story.

| # | Area | Current behaviour and label | Proposed check | Pass evidence | Fail evidence |
| --- | --- | --- | --- | --- | --- |
| T1 | Unselected credentials inaccessible to the job | **Observed**: one shared `env_file` carries the Claude login as `CLAUDE_CODE_OAUTH_TOKEN` or `ANTHROPIC_API_KEY` into the job's environment (runner `autop_runner/setup/templates/compose.yml.tmpl:23`, `autop_runner/setup/agentauth.py:77`). The same container, under one UID, mounts the runner state dir that holds `runner-credential.json`, one Claude config path, and the Codex home (compose `:28-31`, `autop_runner/setup/layout.py:43,57`, runner `deploy/Dockerfile:92`). Mutating Claude/Codex execution bypasses the CLI's approval and sandbox guards (runner `autop_runner/executor/runtime.py:251`, `autop_runner/executor/external.py:274`). **Inferred**: environment variables and same-UID sibling directories are readable from the job shell, so separate directories alone are not isolation. The runner's own credential already shares this surface. | Fake-secret canaries in an unselected profile, in an unselected env token, and in the runner credential path, plus an in-job shell that tries to read them under the proposed OS or container isolation | Read is denied, and the canary is absent from the job's filesystem, environment, logs, and events | Any read, listing, or canary echo |
| T2 | Authentication-source precedence | **Documented**: `CLAUDE_CONFIG_DIR` (C1) and `CODEX_HOME` (O1) select the profile; keyless Console sign-ins are stored elsewhere (C1); API keys can override subscription login. **Observed**: one Claude credential choice, held as an env token rather than a config-dir login, and one Codex home/device-auth path (runner `autop_runner/setup/agentauth.py:77,81,121,232,254`, `autop_runner/setup/layout.py:48,60`; the pinned research cites `layout.py:43,57`, which are the runner-credential lines used in T1). **Untested**: precedence when an env token or API key, the OS keychain, and a config dir all exist. | With fake or empty credentials, run the native CLI's identity/status command under each combination of sources | The CLI reports only the selected profile's identity, with no keychain or env fallback | Identity comes from an unselected source, or the source is ambiguous |
| T3 | Independent refreshable sessions | **Documented**: one `auth.json` per runner or serialized stream; do not share it concurrently; a token rotated elsewhere needs reseeding (O2). **Inferred**: copying one session into several directories does not create independent sessions. **Untested**: refresh behaviour of several separately issued logins on one host. | Provenance review that each profile came from its own native login, plus serialized refresh using fake tokens against a mock endpoint | Each profile refreshes independently; no cross-invalidation | A refresh in one profile invalidates another; copied seeds are found |
| T4 | Rate exhaustion versus auth faults | **Observed**: runner routing keys identity by provider/backend; auth faults stop fallback; exhaustion and publication constrain retries (runner `autop_runner/executor/routing.py:92,366,394,432`). Readiness probes are keyed by runtime (runner `autop_runner/executor/agentprobe.py:63,77,172`). **Untested**: whether the CLI output reliably separates subscription exhaustion from auth expiry for each account. | Fake-CLI fixtures emitting each provider's documented exhaustion and auth-error shapes through the classifier | Exhaustion is classified separately; an auth fault still stops with no account switch; one account's readiness is not reused for another | An auth fault triggers a switch, or exhaustion is misclassified |
| T5 | Durable account and circuit state | **Observed**: provider circuits are PostgreSQL state scoped by workspace/project (ATC repo `atc/routing.py:24,132`). **Inferred**: account-level cooldown would need plane-owned durable state, with no local cooldown authority competing with it, and a coordinated protocol/state spec. | Design review in a future spec; disposable-DB tests that account cooldown survives restarts and is workspace-scoped | State is durable, workspace-scoped, and owned by the plane | Runner-local state, or state not scoped to a workspace |
| T6 | Publication and lease reconciliation | **Observed**: exhaustion and publication evidence constrain retries (runner `autop_runner/executor/routing.py:394,432`). **Inferred**: switching accounts mid-job is a retry of mutating work, so it must reconcile any pushed or published state under the current lease epoch first. | Fake-CLI job that pushes and then hits exhaustion; check reconciliation before any switch | Reconciliation and an epoch check run before the switch; no duplicate publication | Retry without reconciliation, or duplicate pushes/PRs |

**Technical summary**: profile selection is technically plausible for both
CLIs. Safe isolation (T1), auth-source precedence (T2), independent refresh
(T3), and correct fault classification (T4) are untested hypotheses for both
providers. Durable account state (T5) and reconciliation before a switch (T6)
are inferred design requirements with no implementation. They would need a separately
authorized validation story using fake secrets and fake CLIs. Technical
feasibility does not establish permission.

## 8. Implementation-planning readiness and gate

| Provider | Planning go/no-go | Remaining blockers |
| --- | --- | --- |
| Claude | **No-go** | (1) Unverified permission: Q-C1 to Q-C3 unanswered. (2) Credential-intermediation applicability (C2) unresolved. (3) T1 to T4 untested (isolation, precedence, refresh independence for OAuth logins, classification); T5/T6 durable state and reconciliation undesigned. (4) Ownership is provisional. |
| Codex | **No-go** | (1) Unverified permission: Q-O1 to Q-O3 unanswered; high rate-limit circumvention risk (O4). (2) OpenAI Terms not re-read (HTTP 403). (3) T1 to T4 untested (isolation, precedence among API key, OS store and `auth.json`, refresh independence, classification); T5/T6 durable state and reconciliation undesigned. (4) Ownership is provisional. |

**Separate implementation gate**: even after a written **Allowed** answer for
the named plans, no rotation work may begin until the following exist:
(a) a separately approved implementation spec (with its own spec-kit packet,
pinned issue, and protocol range plan if the wire changes); (b) explicit
credential and security decisions recorded in `DECISIONS.md` covering
isolation, storage, refresh ownership, and canary tests; (c) a separately
authorized validation story for section 7. This report authorizes none of
these.

**Provisional ownership**: the verdicts assume one person owns and uses every
account (section 2). Any different ownership invalidates this report.

## 9. Actions not taken (FR-005)

The count of live or operational actions is **zero**. During this research:

- No live account or credential was inspected, and no account data or secret
  appears in this report.
- No provider login, CLI status probe, or API call to a provider account was
  made.
- No quota or usage limit was exercised.
- No message was sent to Anthropic, OpenAI, or anyone else.
- No runtime configuration, scheduling, routing, automerge, board, or
  credential change was made.
- No production activation and no purchase or billing change took place.
- Network activity was limited to reading public documentation pages over
  HTTPS without signing in, plus downloading the public ShellCheck 0.11.0
  release to run the repository's local lint gate (section 11). That download
  involved no provider or account.

## 10. Document-review results (T005)

Each test from `specs/046-subscription-rotation-feasibility/inputs/quickstart.md` was reviewed against the final report
text on 2026-10-12.

| Test | Result | Evidence |
| --- | --- | --- |
| R1_provider_permission_scope | PASS | Sections 1 and 4: verdicts exist for exactly Claude and Codex, dated 2026-10-12. Sections 3.1 and 3.2 give the official sources, each with a retrieval date and the plan it covers. They give a source date where the page shows one and state its absence otherwise (3.3 lists the missing dates and the O4 HTTP 403). Section 2 and the ownership / login support / usage permission lines in 4.1 and 4.2 keep the three questions apart. |
| R2_missing_evidence_fails_closed | PASS | Section 3.3 lists the missing, inaccessible (O4, HTTP 403), and non-specific evidence. Sections 4 and 8 give Unverified/no-go. Section 5 has the exact unsent questions Q-C1 to Q-O3, tells the operator to confirm the ownership statement before sending, and states that no reply is required. |
| R3_technical_risk_labels | PASS | Section 7 rows T1 to T6 cover all six FR-003 areas. Each carries documented, observed, inferred, or untested labels, file:line provenance, and pass/fail evidence. Section 7 states that nothing was executed. |
| R4_supported_alternatives | PASS | Sections 6.1 (C5) and 6.2 (O5) cite at least three alternatives per provider, each with plan qualifications and a tradeoff. The section recommends no purchase or pooling and says plans and credits are not interchangeable, for example that Max API credits are unusable in Claude Code. |
| R5_documentation_boundary | PASS | Section 9 records zero live, credential, message, runtime, or activation actions. Section 11 shows the diff is two Markdown files. No secret or account data appears. |
| R6_separate_implementation_gate | PASS | Section 8 gives a no-go for each provider with its blockers and the provisional ownership assumption, and requires a separate implementation spec and security approval before any work. |

## 11. Verification gates and scope (T006)

Production-code change: **0 lines**. The diff adds this report and appends one
entry to `specs/046-subscription-rotation-feasibility/DECISIONS.md`, both
Markdown prose. No scripts, configuration, tests, or product repositories
changed.

| Gate | Result | Time |
| --- | --- | --- |
| `python3 -m unittest discover -s tests -v` | PASS: 49 tests OK | 6.56 s (6.72 s wall) |
| `bash -n` on every tracked shell script | PASS: 9 scripts | 0.01 s |
| ShellCheck 0.11.0 `-S warning` on every tracked shell script | PASS: 9 scripts, no findings (upstream linux.aarch64 0.11.0 release for this arm64 host; the CI sha256 pins the x86_64 tarball, so CI's own run is the hash-verified one; local tarball sha256 `12b331c1d2db6b9eb13cfca64306b1b157a86eb69db83023e261eaa7e7c14588`, not verified against an upstream checksum) | 1.96 s |
| Declared input sha256 verification (`inputs.json`) | PASS: `inputs/research.md` and `inputs/quickstart.md` match; committed `inputs.json` identical to the staged one | 0.04 s |
| `git diff --check` against merge base `87d6de8` | PASS: clean against base `87d6de8` | 0.03 s |

R1 to R6 (section 10) and these gates were re-run on 2026-10-12 against the
final text, after all self-review passes and their fixes. Recording the
results changed only this table.
