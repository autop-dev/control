# Implementation Plan: Pre-review uses the provider's built-in code review

**Spec**: [spec.md](spec.md) · **Design** (operator record, not shipped to jobs): [design.md](design.md) ·
**Decisions**: [DECISIONS.md](DECISIONS.md)
**Read against**: atc `16e2d22`, runner `16eb8b8`. Line numbers are hints at
those commits, not contracts.

**Delivery**: an epic with four stories, one PR each.

| Story | Repo | Depends on |
|---|---|---|
| US1 plane effort, no cheap tier, protocol 37 | atc | — |
| US2 runner effort mapping, switch, engine record, protocol 37 | runner | US1 |
| US3 Claude built-in session path | runner | US2 |
| US4 two-run path, per-tier engine selection | runner | US3 |

Both repositories are integration repositories (`epic/101-pre-review-builtin`).
`Release order: runner → atc`: the plane's release makes every pre-review
packet require protocol 37, so the runner that speaks 37 must be published
first, or pre-reviews wait for it. A runner merge to `main` with a version
bump publishes the wheel and image (C40); an atc merge to `main` deploys
(D84/D90). The release PRs state both.

## Summary

The plane keeps a universal `effort` for the pre-review step, drops the
cheap tier from pre-review routes and gates pre-review packets at protocol 37.
The runner maps the effort per provider, records which engine ran, honours an
emergency switch, and runs the built-in review: on Claude as a resumed
two-turn session, otherwise as two independent runs, with today's custom
pre-review as the last fallback. Verdict parsing, repairs (`pre_review_fix`),
spec 089 rounds and plane settlement are untouched.

## Technical Context

- atc: Python 3.13, FastAPI, psycopg 3, PostgreSQL 17, pytest, ruff.
- runner: Python 3.13, pytest, ruff; provider CLIs invoked as subprocesses
  (tests fake them and assert argv).
- No migration: the attempt's outcome detail is stored whole as JSONB
  (`atc/store/leases.py` finish, :957), so `pre_review.engine` rides in it.
- Unknowns resolved in [research.md](research.md).

## Constitution Check

- **Tenancy (I)**: no new store path or query; config is per project. ✅
- **Credentials (II)**: the built-in runs the customer's own CLI login, as
  today; no new credential, nothing read from the CLI's login state. The
  Gemini spike may not touch `~/.gemini`. ✅
- **Fencing (III)**: the built-in turns never mutate GitHub; the repair path
  and its epoch checks are unchanged. ✅
- **Bounded execution (IV)**: built-in turns run under the existing review
  guards (`review_only`, `review_bash_guard`, disallowed tools); no `--fix`,
  `--comment`, `ultra`. Coverage stays complete or reported partial. ✅
- **Versioned contracts (V)**: `PROTOCOL_MAX` 36 → 37 in both repos;
  pre-review packets gated; the core's pre-review prompt divergence is
  recorded in DECISIONS.md. ✅
- **Self-development (VI)**: tests use fake CLIs and disposable databases;
  release order and the deploy/publish consequence are stated. ✅

## US1 — atc: universal pre-review effort, no cheap tier, protocol 37

1. **Validation** (`atc/projectconfig/schema.py`, the per-layer check at
   :430-450). For the layer `flows.pre_review`, `effort` is exempt from the
   "key not used by runtime" problem, and its value must be one of
   `PRE_REVIEW_EFFORTS = ("low", "medium", "high", "xhigh", "max")`; any
   other value (non-string, `ultra`) is a problem naming them. Profiles used
   by pre-review keep today's checks; the universal value lives on the flow.
2. **Resolution** (`atc/projectconfig/resolve.py`, beside `pre_review_route`
   :477). `pre_review_effort(cfg) -> str`: the `agents.flows.pre_review`
   layer's `effort`, read without provider scoping (not via `_pick`),
   normalised; absent or invalid on a stored config → `"high"`.
3. **Route** (`atc/routing.py` `flow_route`, :67-72 and the shared return
   :128-135). For `pre_review`: set `effort = pre_review_effort(cfg)` on the
   full tier and every fallback wire, and return `cheap: None`.
4. **Protocol** (`atc/protocol.py`): comment entry for 37,
   `PROTOCOL_MAX = 37`, `PRE_REVIEW_BUILTIN = 37`.
5. **Packet** (`atc/flows/review.py` `build_pre_review_job`, :564-): set
   `packet["min_protocol"] = max(existing, protocol.PRE_REVIEW_BUILTIN)`.
   Every pre-review enqueue goes through this builder (implement,
   issue_mention, intake, sweep all plan an `enqueue` of kind `pre_review`).
6. Tests (`tests/test_projectconfig*.py`, `tests/test_routing*.py`,
   `tests/test_review_jobs*.py` or the existing pre-review builder tests):
   S1–S6 of US1; S4 asserts `implement` on Claude still drops `effort`.

## US2 — runner: effort mapping, emergency switch, engine record, protocol 37

1. **Protocol** (`autop_runner/protocol.py` :94): `PROTOCOL_MAX = 37` with
   its comment, mirrored from atc.
2. **Claude effort** (`executor/runtime.py`, Claude argv :416-445): accept an
   `effort` already passed into `run_agent` (:173). When set for a Claude
   run, add `--effort <effort>` and do not inject `MAX_THINKING_TOKENS`
   (:406-409). Only pre-review routes carry an effort for Claude (US1), so
   other flows are unaffected; keep that true by not inventing a default.
3. **Codex clamp** (`executor/external.py` :365-366): map `max` → `xhigh`
   before `model_reasoning_effort`; other values pass through. Gemini: no
   effort argument (today's behaviour).
4. **Engine record** (`executor/pre_review.py` `make_pre_review_executor`
   :704-): every outcome's `pre_review` block gets
   `engine = {path, effort, native, cli_version, reason}`. `native` is the
   value applied (`xhigh` for clamped Codex, `ignored` for Gemini).
   `cli_version` is the provider CLI's `--version` first line, read once per
   job with a short timeout (pattern: `retro_codex.py` :341); failure → `""`.
5. **Switch**: `RuntimeSettings` (`executor/settings.py`) reads
   `AUTOP_PRE_REVIEW_BUILTIN` (`"0"` disables; default enabled). In this
   story the only path is custom, so the switch only sets the record's
   reason `disabled on runner`; US3/US4 consult it before the built-in.
6. Tests (`tests/test_pre_review.py`, `tests/test_run_agent.py`,
   `tests/test_external.py`): US2 S1–S5.

## US3 — runner: Claude built-in session path

New module `executor/pre_review_builtin.py` (≤ ~300 lines), called from
`make_pre_review_executor` in place of `make_reviewer` when the switch is on.

1. **Checkout**: `review_checkout.head_checkout(config, session, repo, pr,
   head_sha, env)` (:111) for the draft's head, plus a fetch of
   `origin/<packet.pr.base>` in that checkout (reuse the checkout's fetch
   helper; the base is in the packet). `None` or a failure → custom
   (`reason` names it). Never the coder's worktree.
2. **Scope of this story**: the built-in runs only when the route's full
   tier is Claude, by calling `run_agent` directly with that tier's config.
   Any other full-tier runtime, and any turn-1 failure, runs today's custom
   pre-review (`make_reviewer`, with its fallbacks) with the reason. Per-tier
   engine selection and exhaustion handling come in US4.
3. **Turn 1**: `run_agent` in the checkout with prompt
   `/code-review <effort> --include-nits origin/<base>...HEAD` (exact target
   syntax verified against a fixture repo; state it in the PR body),
   `effort=<effort>`, `review_only=True`, review guards and disallowed tools
   as `make_reviewer` uses, `max_turns = max(route max_turns, 40)`, the route
   timeout, and the environment paragraph (`review.environment_paragraph`)
   via `--append-system-prompt`. The session id is `RunOutcome.session_id`
   (`executor/outcome.py` :273), already filled from the `stream-json`
   result (`runtime.py` :625).
4. **Turn 2**: `run_agent` with `resume_session_args(extra_args, session_id)`
   (`runtime.py` :112, as `implement_recovery.py` :507 does), the
   route's `max_turns`, and a prompt built by `builtin_verdict_prompt(...)`:
   head "convert the review above into the verdict", then the content of
   `PRE_REVIEW_INSTRUCTIONS` minus its "read-only, do not run commands"
   sentence, the SPEC/REVIEW SCOPE anchors from the packet, `skip_files`
   (findings there dropped; the parser also drops them), `prompt_append`,
   the severity mapping — built-in `important` stays BLOCKING only when the
   rubric calls it BLOCKING (correctness, security or data-loss bug, spec
   failure, acceptance scenario without a test), otherwise SHOULD; `nit` →
   NIT; pre-existing findings → `OUT-OF-SCOPE:` lines; spec failures the
   built-in missed are added — then `rubric.RUBRIC`, and
   `budget_paragraph`. The existing reformat retry resumes the same session.
5. **Verdict**: parse with today's parser; `skip_files` findings removed;
   coverage partial (→ `REQUEST_CHANGES`, `coverage` record) only when the
   turn-2 context was truncated under `settings.review_input_max_chars`.
   Turn 1 + 2 count as one invocation.
6. No session id, or resume fails → hand off to the two-run path (US4); in
   this story, until US4 lands, that hand-off runs custom with reason.
7. Tests (`tests/test_pre_review_builtin.py`, fake Claude CLI emitting
   `stream-json` with a session id): US3 S1–S7.

## US4 — runner: two-run path and per-tier engine selection

0. **Tier selection**: add an optional `run_one(cfg)` hook to
   `routing.run_flow_agent` (default unchanged) so the built-in reviewer runs
   through its tier/fallback/exhaustion handling and picks the engine per
   tier runtime: Claude → session (US3), Codex → two-run, Gemini → custom.
   Replaces US3's full-tier-only call.
1. **Codex run 1** (`executor/external.py`): a `review` mode building
   `codex review --base origin/<base>` with the read-only sandbox flags used
   for review today and `-c model_reasoning_effort=...` (clamped), in the head
   checkout; final text from stdout.
2. **Run 2**: today's custom pre-review (`compute_pre_review` with
   `_pre_review_chunks`, `pre_review.py` :625) with an added anchor
   `BUILT-IN REVIEW FINDINGS` carrying run 1's text in every chunk, truncated
   with a note to fit the input limit (`review_coverage` helpers).
3. Claude turn 1 without a usable session → run 2 with turn 1's text.
4. Run 1 failure other than exhaustion → custom alone with reason;
   exhaustion → next fallback tier, engine re-chosen (§0).
5. Tests (`tests/test_pre_review_builtin.py`, fake Codex CLI): US4 S1–S5.

## Gates

- atc: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`,
  `.venv/bin/pytest -v` (database tests with `ATC_TEST_DATABASE_URL`, else CI).
- runner: ruff as above, `.venv/bin/pytest -v`, `bash -n` on changed shell
  (none expected).
- Before the epic's release: the SC-003 replay of 10–20 past pre-reviews
  (operator, quickstart.md).
