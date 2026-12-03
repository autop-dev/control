# Decisions: Issue authoring recommends the most capable model

## 2026-11-09 — Guidance supersedes D100's eligibility matrix (operator)

D100 (2026-09-30, `docs/platform-baseline/DECISIONS.md`) and the ported skill named the eligible authors (Claude Fable with high thinking, Codex SOL with high effort) and the ineligible ones (Opus, Sonnet, Terra), and required delegation or a stop. The operator's request: remove the specific names and state that the smartest model with high reasoning is strongly recommended. Every surface that states the policy — the public skill, the control playbook (`AGENTS.md`, `OPERATOR.md`, the constitution, `.ai/task-intake.md`), the plane's `issue_authoring` acceptance rule and the console picker — now carries the recommendation and names no model. D100 and the spec 042/047/048 records stay as history. Rejected: keeping the matrix with updated names (the names went stale within six weeks: the console offered Astra, which the plane's rule did not accept, and a session had to record a per-request override, D047-06); updating only the documents and leaving the plane's refusal in place (the console would still refuse the models the documents now allow).

## 2026-11-09 — The plane fills high reasoning; it enforces no floor (authoring default)

`purpose_error("issue_authoring")` refuses only a backend or a non-Claude/Codex runtime (`AUTHORING_RUNTIME_REASON`). Where the configured route sets no reasoning, the plane fills `think-hard` on Claude and `high` on Codex, exactly as the audit route does (spec 035 FR-002, `routing._high_reasoning`, moved into the resolver as `high_reasoning(cfg, flow, tier)`); an explicit `thinking: none` or a lower effort is honoured. Rejected: keeping a `think-hard`/`high` floor (a rule the guidance asks us to stop making; it would refuse a project that deliberately configures less); filling nothing (a project naming only a model would author at no reasoning, the opposite of the recommendation).

## 2026-11-09 — The unconfigured defaults are unchanged (authoring default; open question for the operator)

`_AUTHORING_DEFAULTS` (`claude` → `fable`/`think-hard`; `codex` → `gpt-5.6-sol`/`high`), `_authoring_default` and `starter.json` stay as they are: they are the plane's choice of the strongest route when a project configures nothing, not a document naming eligible models, and the request asked to remove the mentioning, not to change what runs by default. Whether the Codex default should move to `gpt-6-astra`/`high` (the model the console has offered for Codex since spec 048, and the one the operator preferred over SOL on 2026-10-12) is a product decision raised in the authoring report; it is a one-line change plus the matching test rows and can be added to US2 before filing. Rejected: changing the Codex default in this spec without the operator's word (it silently changes which model every Codex project authors with).

## 2026-11-09 — The picker lists the project's routes: the default and its accepted profiles

`GET …/authoring` `route.choices` carries the resolved `issue_authoring` route ("Project default", id `""`) and every `agents.profiles` entry that passes the authoring policy (native Claude or Codex), each with provider, model and reasoning, the primary profile flagged `default`. The console renders exactly that list and carries no model name. Rejected: a built-in per-provider list on the plane or in the console (re-hardcodes model names — the thing being removed); a free model field (spec 042's rule stands: the plane never accepts arbitrary model names or CLI arguments from the console; a choice is always a route the project's configuration already describes); hiding the picker when only the default exists (the single option tells the person what will run, and the layout tests expect the control).

## 2026-11-09 — The legacy ids `fable` and `astra` are accepted, not offered

`authoring_models.route` keeps resolving the two ids of spec 048's picker after trying the project's profiles, for conversations whose `model` column already holds one and for the console until US3 releases (release order atc → web; the old console posts them). A profile of the same name wins. Rejected: migrating saved sessions to `null` (a saved Astra conversation on a Claude-default project would silently continue on Claude and lose its provider session); refusing the ids (breaks every open conversation and the console in the release window).

## 2026-11-09 — The epic lives in `autop-dev/atc`; branches in skills, atc and web; `Release order: atc → web`

The plane owns the `choices` contract the console consumes, so the epic and its release set are anchored there (as spec 060's). `skills` is a release repository with its own CI on the release PR into main and no ordering constraint (`parse_order` leaves an unnamed repository unconstrained). Rejected: three standalone issues (the console and plane halves share a contract and must land on one integration branch); the epic in control (control is not a release repository of this change).

## 2026-11-09 — The control playbook edits ship with the spec commit

`AGENTS.md`, `OPERATOR.md`, `.specify/memory/constitution.md` (1.1.2 → 1.1.3) and `.ai/task-intake.md` are amended in the same commit as this spec: they state the policy the spec changes, the constitution's governance section asks for the amendment to travel with its motivating playbook change, and a pinned story reads the constitution at the pinned commit. Rejected: a fourth, control-only story (nothing for a runner to build; the authoring session has the write access).

## 2026-11-09 — The `implement` model eligibility is out of scope

`purpose_error`'s `implement` branch (Opus/Sonnet/Fable, DeepSeek through Claude, Terra/SOL) is the core's implement-model eligibility, preserved by the architecture invariant "implement-model eligibility … carry over from the receiver unchanged unless a DECISIONS.md entry says why they change". The request is about issue creation; a separate decision would be needed to relax implementation. Rejected: relaxing both in one spec (different owners and consequences — an implement route runs the customer's code and publishes).
