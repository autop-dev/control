# Implementation Plan: Issue authoring recommends the most capable model

**Branch**: `062-authoring-model-guidance` | **Date**: 2026-11-09 | **Spec**: [spec.md](spec.md)
**Delivery**: one epic (`autop-dev/atc`), three stories. **Integration branch** `epic/062-authoring-model-guidance` in `autop-dev/skills`, `autop-dev/atc` and `autop-dev/web`; `Integration repositories: skills, atc, web`; `Release order: atc → web` (`skills` unconstrained).

## Summary

The named-model eligibility rule for issue authoring (D100: Fable high thinking or SOL high effort; Opus/Sonnet/Terra ineligible) becomes a recommendation — *the most capable model available, at its highest reasoning setting* — on every surface that states it. The public skill (US1) rewrites Step 2.5 as guidance that informs and continues. The plane (US2) accepts any native Claude or Codex `issue_authoring` route, fills `think-hard`/`high` where the configuration sets no reasoning (the audit's rule, moved into the resolver), keeps today's unconfigured defaults, and tells the console which routes the project offers (`route.choices`: the default plus the project's accepted named profiles), accepting a chosen profile by name while still resolving the two legacy ids. The console (US3) renders the picker from `choices` with no model name of its own. The control playbook is amended in this spec's commit.

## Technical Context

- **skills**: Markdown; CI `.github/workflows/check.yml` runs `python .github/check.py` (frontmatter, profile example, scaffold manifest, credential patterns) and `test_check.py`, `test_discovery.py`, `test_questions.py`. Surface: `skills/autop-add-issue/SKILL.md` lines 184–200 at `96db09e` ("Step 2.5 — Enforce the issue-authoring route": the purpose matrix and the delegate-or-stop paragraph). No other file in the repository names a model (verified: `git grep -i -E 'fable|\bsol\b|astra' origin/main` hits only those lines; `terra` hits are Terraform). `templates/control-repo/` is hash-manifested and untouched.
- **atc** (`05bd1bd`): Python 3.13, FastAPI, psycopg 3, pytest with disposable PostgreSQL (`tests/world.py`). Resolver `atc/projectconfig/resolve.py`: `purpose_error` (:390), `_AUTHORING_DEFAULTS` (:369), `AUTHORING_RUNTIME_REASON` (:373), `_authoring_default` (:434), `purpose_config` (:450), `thinking_configured` (:246), `profile_config` (:316, returns `profile=name`), `primary_profile_name` (:308), `fallback_configs` (:347), `route_problems` (:496, `issue_authoring route invalid`). `atc/routing.py`: `_high_reasoning` (:47, hardcodes flow `audit`), `flow_route` `issue_authoring` branch (:100). `atc/flows/authoring_models.py` (23 lines): `route(cfg, model)`. `atc/api/v1_authoring.py`: `MessageIn` (:49), `_route_view` (:268), `list_sessions` (:395), `post_message` (:440). `atc/flows/authoring.py`: `build_turn_job` (:174 `authoring_models.route` when `session.model`), `send_message` (:358 validates and stores the model, drops `provider_session`). `atc/flows/setup_facts.py` `_routes` (four-key shape asserted by `tests/test_setup_facts.py`). Schema: `THINKING_LEVELS` (`schema.py` :29), `AGENT_PROVIDERS`. Tests pinning today's policy: `tests/test_issue_authoring_route.py` (`STRONG` table), `tests/test_authoring_api.py` :792–845 (`fable`/`astra` choice, refusal of `sonnet`/`sol`), `tests/test_api_v1.py` :149 (routing endpoint defaults — unchanged), `tests/test_projectconfig.py` :196 (default — unchanged), `tests/test_routing.py` :24–125 (audit fill — unchanged), `tests/test_project_starter.py` (unchanged).
- **web** (`b956574`): Vite + React + TypeScript, Playwright against the production build (local gate), oxlint, `tsc -b`. `src/components/ChatControls.tsx` `ModelPicker` (:16–24), `src/api/types.ts` `ChatModel` (:509), `AuthoringRouteView` (:388), `src/api/endpoints.ts` `postAuthoringMessage` (:123), `src/pages/Chat.tsx` (:47–54, :91), `src/pages/AuthoringSession.tsx` (:201, :223, :270, :404). Tests: `tests/chat.spec.ts` (:270–330 `model_only_before_first_message`, :220–300, :345–417, :871–879), `tests/authoring.spec.ts` (:330, :333–343, :978, :1039, :1054, :1074–1090, :1145), `tests/console-ux-system.spec.ts` (:189–200, :239–248, :285–314), `tests/support/mockApi.ts` (:1197 route fixture, :1935 default route, :1956–1970 messages handler), `tests/staging-authoring-fixtures.spec.ts` (:121, :410), `tests/screenshots.spec.ts` (:84).
- **control** (this commit): `AGENTS.md` :231–233, `OPERATOR.md` :51, `.specify/memory/constitution.md` :70–71 and version line, `.ai/task-intake.md` :16.

## Constitution Check

Pre-design and post-design: PASS.

- I Tenancy: `choices` and the chosen route are computed from the project's own configuration (`projectconfig.for_project`) inside the workspace-scoped `/api/v1` routes; no new store path; a foreign project id still answers 404.
- II Credentials: a choice is a project profile or the default — the plane never forwards an arbitrary model name or CLI argument; the packet's `route` shape is unchanged; no secret touches the response (`choices` carries provider/model/reasoning only).
- III Durable state: the chosen id is stored as today (`authoring_sessions.model`) in `send_message`'s locked transaction; no new state.
- IV Bounded execution: a runner report cannot widen policy — unchanged; the plane validates the chosen id against the project's profiles before queueing; `""`/unknown/backend/unsupported choices answer 422 and store nothing.
- V Versioned contracts and core semantics: no wire message changes (the authoring packet keeps `FlowRoute`); the protocol range is untouched; the `implement` eligibility of the core is preserved; the departure from D100 is a dated decision with its rejected alternative (`DECISIONS.md`); runtime and public authoring instructions stay aligned (the skill names the console's choice, the console lists the plane's). The constitution's own sentence naming "the D100 Fable/SOL route" is amended in this commit (1.1.2 → 1.1.3), as its governance section requires for a playbook change.
- VI Self-development: atc main deploys and web main deploys after CI (D84/D90) — the US2 and US3 PRs say so; the stories touch no scheduler, lease or publication code.

## Design

### US1 — skill (skills)

`skills/autop-add-issue/SKILL.md`: replace lines 184–200 with "Step 2.5 — Choose the authoring model (guidance, not a gate)": one paragraph on why (the brief is the specification), the bold recommendation, the "names no model" sentence, the pre-Step-3 statement of the session's model and reasoning with the "select or delegate" offer and "continue when the person prefers", and the alignment sentence (console "Plan work" chat offers the project's configured authoring profiles; the implementation route is the project's routing). Keep the step number so Step 3's "Before Step 3" cross-references hold. Nothing else in the file changes; the templates, the README and the scaffold are untouched (FR-002 is a grep, not an edit).

### US2 — plane (atc)

1. **`atc/projectconfig/resolve.py`**
   - `purpose_error`, `issue_authoring` branch: `if resolved.backend or resolved.provider not in IMPLEMENT_PROVIDERS: return AUTHORING_RUNTIME_REASON; return None`. Delete the strong-model string. `implement` branch untouched.
   - New `high_reasoning(cfg, flow, tier) -> AgentConfig` (body of `routing._high_reasoning` with `flow` replacing the literal `"audit"`).
   - `purpose_config`: after `resolved = …`, `if purpose == "issue_authoring": resolved = high_reasoning(cfg, purpose, resolved)` before `purpose_error`.
   - Module docstring: "One approved change (spec 042 …)" paragraph reworded per FR-009; `_AUTHORING_DEFAULTS` comment: "the plane's strongest native route per implement provider when nothing is configured (spec 062: a default, not an eligibility rule)".
2. **`atc/routing.py`**: `_high_reasoning(cfg, tier)` becomes `return res.high_reasoning(cfg, "audit", tier)` (or the two audit call sites call `res.high_reasoning` directly and the helper is deleted); `issue_authoring` branch comment and module docstring reworded.
3. **`atc/flows/authoring_models.py`** (rewrite, ≈ 70–90 lines):
   - `LEGACY = {"fable": ("claude", "fable", 10000, None), "astra": ("codex", "gpt-6-astra", 0, "high")}` with a comment: accepted, not offered; conversations and consoles before spec 062.
   - `reasoning_label(tier) -> str | None`: Claude → the `THINKING_LEVELS` key whose value is `tier.thinking_tokens` (None for 0/unknown); Codex → `tier.effort`.
   - `_profile(cfg, name) -> AgentConfig | str`: `profile_config(cfg, "issue_authoring", name)`; None → `"unsupported runtime"`; `high_reasoning`; `purpose_error` → its reason; turns: the profile's own when `raw.get("max_turns")` or `raw["budget"]["turns"]` is set, else `agent_config(cfg, "issue_authoring").max_turns`.
   - `choices(cfg) -> list[dict]` per FR-006 (default entry first when needed; profiles sorted; `default` flag from `primary_profile_name(cfg, "issue_authoring")`).
   - `route(cfg, model) -> dict` per FR-007 (profile → legacy → `Rejected("unknown authoring profile '<model>'")`), same return shape as today.
4. **`atc/api/v1_authoring.py`**: `MessageIn.model: str | None = Field(default=None, min_length=1, max_length=64)`; `_route_view(project, model)`: wrap the `authoring_models.route` call in `try/except Rejected` → `{"ok": False, "provider": None, "model": None, "reason": str(exc)}`; `list_sessions`: `"route": {**_route_view(project), "choices": authoring_models.choices(cfg)}` (one `projectconfig.for_project(project)` read for both).
5. **`atc/flows/authoring.py`**: unchanged (`send_message` already validates through `authoring_models.route` and stores the id; `build_turn_job` already prefers `session.model`).
6. **Tests**: `tests/test_issue_authoring_route.py` — the `STRONG` table becomes an accepted-with-fill table (S2.2), the deepseek and gemini rows keep `NATIVE` (S2.3), the default rows unchanged (S2.4), header docstring reworded; `tests/test_authoring_api.py` — the choice test parametrised over a profile id, the legacy ids and the default, the refusal test over `zzz`/backend/gemini/`""` with the 422 body, a new `choices` test (S2.5, S2.6); new `tests/test_authoring_models.py` — unit tests of `choices`, `reasoning_label`, `route` precedence (profile named `fable` wins), turns rule; `tests/test_routing.py`, `tests/test_setup_facts.py`, `tests/test_api_v1.py`, `tests/test_project_starter.py` pass unmodified (S2.4, S2.9); a grep assertion that the strong-model string is gone (S2.2).

### US3 — console (web)

1. **`src/api/types.ts`**: `export type ChatModel = string`; `export type AuthoringChoice = { id: string; provider: string | null; model: string | null; reasoning: string | null; default: boolean }`; `AuthoringRouteView` gains `choices?: AuthoringChoice[]`.
2. **`src/components/ChatControls.tsx`**: `choicesOf(route: AuthoringRouteView | undefined): AuthoringChoice[]` (the plane's list, or the synthesized default when `choices` is absent and `route.ok`, else `[]`); `defaultChoice(choices)` (the `default: true` entry, else the first, else `''`); `choiceLabel(c)` = `${c.id || 'Project default'} (${[c.provider, c.model].filter(Boolean).join(' ')}${c.reasoning ? `, ${c.reasoning}` : ''})`; `ModelPicker({ value, choices, onChange, disabled })` maps `choices` to `<option value={c.id}>{choiceLabel(c)}</option>`, same id/label/aria-label/title/class.
3. **`src/pages/Chat.tsx`**: `const choices = choicesOf(list.data?.route)`; `const model = chosenModel ?? defaultChoice(choices)`; render `ModelPicker` when `choices.length > 0`; pass `model || undefined` to `postAuthoringMessage`.
4. **`src/pages/AuthoringSession.tsx`**: `const choices = choicesOf(route)`; `const model = chosenModel ?? s?.model ?? defaultChoice(choices)`; render the picker when `!started && writable && choices.length > 0`; `postAuthoringMessage(…, model || undefined)`.
5. **`src/api/endpoints.ts`**: `model?: string` (the `model ? { model } : {}` spread already omits `''`).
6. **Tests**: `tests/support/mockApi.ts` — the `p-alpha` route and the default route gain `choices` (`""` default, `claude-opus-high`, `codex-astra-high`), `authoringSession(..., { model })` unchanged, the `/messages` handler keeps `if (body?.model) session.model = body.model`; `tests/chat.spec.ts` `model_only_before_first_message` and the UX052 tests select mock ids and assert the three option texts (S3.1–S3.4); `tests/authoring.spec.ts` saved-model and follow-up tests use `codex-astra-high` and assert "no `model` key" for the default (S3.2, S3.3); `tests/console-ux-system.spec.ts` keyboard test types `c` and expects `claude-opus-high`, the draft test selects `codex-astra-high` (S3.7); a new test for a route without `choices` (S3.5); `tests/staging-authoring-fixtures.spec.ts` and `tests/screenshots.spec.ts` route fixtures gain `choices` or rely on the synthesized default; a grep assertion script step in the test task (S3.6).

## Contracts and consumers

- **Console API** `GET …/projects/{id}/authoring` `route.choices` (additive; shape in spec §Key Entities) — producer `atc/api/v1_authoring.py`, consumer `web/src/pages/Chat.tsx`, `AuthoringSession.tsx`. `POST …/messages` `model`: `string` 1–64 (a profile name, `fable`/`astra` legacy) — producer web, consumer atc; refusal `422 {"error": "route", "reason": …}` (existing shape). Spec 042's `contracts/authoring-api.md` is superseded for `RouteView` and `model` by this section; no file under `contracts/` is declared (no `inputs.json`).
- **Configuration semantics** (no key change): `issue_authoring` accepts any native Claude/Codex route; `agents.profiles` entries become selectable authoring choices; `thinking`/`effort` unset → `think-hard`/`high` filled.
- **Wire**: none. The authoring job packet's `route` keeps the `FlowRoute` shape; `PROTOCOL_MIN`/`PROTOCOL_MAX` unchanged; the runner is not in the epic.
- **Skill text**: Step 2.5 of `autop-add-issue`; the console's "Plan work" sentence is the alignment point (constitution V).
- **Control playbook** (this commit): `AGENTS.md`, `OPERATOR.md`, constitution 1.1.3, `.ai/task-intake.md`.

## Project Structure

Control: spec.md, plan.md, tasks.md, DECISIONS.md, checklists/autop-readiness.md (no research/data-model/contracts: the design is small and fully stated here).

| Story | Repo | Files |
|---|---|---|
| US1 | skills | `skills/autop-add-issue/SKILL.md` |
| US2 | atc | `atc/projectconfig/resolve.py`, `atc/routing.py`, `atc/flows/authoring_models.py`, `atc/api/v1_authoring.py`; tests `tests/test_issue_authoring_route.py`, `tests/test_authoring_api.py`, new `tests/test_authoring_models.py` |
| US3 | web | `src/api/types.ts`, `src/components/ChatControls.tsx`, `src/pages/Chat.tsx`, `src/pages/AuthoringSession.tsx`, `src/api/endpoints.ts`; tests `tests/support/mockApi.ts`, `tests/chat.spec.ts`, `tests/authoring.spec.ts`, `tests/console-ux-system.spec.ts`, `tests/staging-authoring-fixtures.spec.ts`, `tests/screenshots.spec.ts` |

## Verification and runtime

- skills: `pip install PyYAML && python .github/check.py`; `python .github/test_check.py -v`; `python .github/test_discovery.py -v`; `python .github/test_questions.py -v` (about 30 s on CI, observed on spec 034); read the changed `SKILL.md` in full. PRs into `epic/*` run no CI (C56): run the four commands locally in the job.
- atc: `.venv/bin/ruff format --check .`; `.venv/bin/ruff check .`; `.venv/bin/pytest -v` (disposable PostgreSQL; CPU-bound, ≈ 0.5 s CPU per test, sharded in CI; a full run on a loaded Mac can flake "GitHub unavailable" — rerun the named tests with `-n 0`); `docker compose -f deploy/compose.yml --env-file deploy/.env --profile prod config -q`; secret-canary suite. One full run after self-review, one affected re-run after fixes.
- web: `npm run lint`; `npm run typecheck`; `npm test` (Playwright against the production build, local only — CI runs lint, typecheck and `npm run build:prod`); screenshots 1280×900 and 390×844 are human verification (the picker is visual; the implementer runs headless), listed under `## Verification (human)` in the US3 issue.
- Each story fits one job: the atc story's suite runtime is the known constraint and is unchanged by this feature; the web story adds no new spec file beyond one test.

## Rollout and complexity

1. Epic branch `epic/062-authoring-model-guidance` in skills, atc and web (created at filing from each default branch). US1 and US2 start at once; US3 after US2 (Blocked-by).
2. Release order atc → web: the console reads `choices` the plane must already send; the console tolerates its absence, so the order is a courtesy, not a correctness requirement. The plane keeps the legacy ids so the old console works meanwhile. `skills` releases independently (its CI runs on the release PR into main).
3. After release: nothing to configure; projects with named profiles see them in the picker at once; a project that wants a specific authoring model names it in `agents.flows.issue_authoring` or as a profile.

Complexity tracking: the legacy alias table in `authoring_models.py` is the one place a model name survives outside the defaults (kept for saved conversations and the release window; a later cleanup once no conversation carries one). Moving `_high_reasoning` into the resolver instead of importing `routing` from `authoring_models` avoids a `routing → resolve → routing` cycle and keeps the audit behaviour byte-identical.
