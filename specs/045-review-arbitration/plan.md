# Implementation Plan: Review arbitration

**Branch**: `045-review-arbitration` (spec identifier) | **Date**: 2026-10-11 | **Spec**: [spec.md](spec.md)
**Input**: spec.md, DECISIONS.md and the constitution (v1.1.2).

## Summary

Four stories on one epic branch `epic/045-review-arbitration` in `autop-dev/atc`, `autop-dev/runner` and `autop-dev/web`. **US1** (atc) detects a coder's decline in both settlers, plans an `enqueue` for the new `review_arbitration` job kind, builds the job (reads, refusals, finding fingerprints, the reviewer's route, the packet at protocol 22), gates it (one live per head, two per head, pre-review skip while live) and bumps the plane's `PROTOCOL_MAX` to 22. **US2** (runner) executes the job: one fresh reviewer-route session in a scratch directory over the spec anchor, the dispute block and the bounded diff, returning strictly validated per-finding rulings bound to the head; `PROTOCOL_MAX` 22 on the runner. **US3** (atc) revalidates and posts the ruling once as Autop Reviewer through the verdict poster, records it in head-keyed evidence, plans the follow-up (forced `pr_review` with the ruling note, `pre_review` with the ruling anchor, `address_review` with the upheld feedback), escalates a failed arbitration, and hands a second decline of an upheld finding to a person. **US4** (web) lists the kind in the Jobs filter. No schema migration, no new configuration key, no label.

## Technical Context

**Language/Version**: Python 3.13 (atc, runner); TypeScript / React (web)
**Primary Dependencies**: none added
**Storage**: existing `retry_state` rows (counters and evidence) and `review_posts`; no migration
**Testing**: atc `.venv/bin/pytest -v` with the disposable PostgreSQL and the fake GitHub (`tests/test_verdicts.py` `World`, `tests/test_pre_review_retry.py` `pre`/`pre_block`/`_coder_decline`, `tests/test_review_terminal.py`, `tests/test_review_jobs.py`, `tests/test_runner_protocol.py`); runner `.venv/bin/pytest -v` with the fake runtime and fake `gh` (`tests/test_review.py`, `tests/test_human_followups.py`, `tests/test_cli.py`, `tests/test_protocol.py`); web Playwright against the production build with `tests/support/mockApi.ts`
**Target Platform**: the control plane (deployed from `main` by the CI exception), the customer runner (released from `main` under C40), the console (static)
**Project Type**: three repositories, one epic
**Constraints**: deterministic plane / LLM on the runner; lease-epoch-fenced posting (`VerdictStore.begin`); one post per job (job marker reconcile); workspace-scoped counters and evidence; bounded, redacted text everywhere; C15 (a ruling is not an approval — the follow-up review approves or not); protocol bump on both sides in one epic (constitution V, C44); `actions.py` (1 203 lines) and `outcomes.py` (1 124 lines) receive only one-line entries — new logic goes in new modules; `verdicts.py` receives a dispatch branch only
**Scale/Scope**: atc: two new modules, eleven edited; runner: one new module, two edited; web: one edited

## Constitution Check

- **I. Tenancy**: every new store access (`counters.*`, the live-job query, `review_posts`) takes the job's workspace and project; the builder goes through `Reads` (repository must be the project's); the ruling is posted under `VerdictStore.begin`'s project/installation checks. No new query path without a workspace.
- **II. Credentials**: the packet carries finding text, the redacted decline, the spec anchor, the route and the manifest — no token; the runner reads the diff with the read-only per-job token as reviews do and runs the model in a scratch directory with review-only tools; the Reviewer token is minted per post and never stored; reasons and rationale pass `redact_text` on both sides with byte bounds.
- **III. Durable, fenced state**: rulings are written in the settle transaction after the lease/epoch check; the post row is claimed under the live lease; the follow-up is an outbox action in the job's group; the gate's reset, bump, stop and plan commit in the creating transaction. No in-memory state.
- **IV. Bounded execution**: one arbitration per decline, one per finding per head, two per head, ten findings at most; one model call plus one format retry; the pre-review gate skips during a live arbitration; every hand-off is an existing `escalate` with `needs-human`.
- **V. Versioned contracts, core semantics**: `PROTOCOL_MAX` 19 → 22 and `REVIEW_ARBITRATION = 22` on both sides in US1 and US2 of the same epic, `min_protocol: 22` on every arbitration packet, release atc → runner (C44). Core semantics change only where DECISIONS.md says: a decline now triggers arbitration before C34's next review judges it (F045-1); a ruling vouches once for the per-head attempts (F045-5); the Reviewer App posts a non-verdict comment (F045-2). Flow names, prompts of existing kinds, labels and merge rules are unchanged.
- **VI. Self-development**: tests use the fake GitHub, fake runtime and disposable database; the epic's release PRs deploy the plane and publish a runner version — each release PR says so.
- **Review hazards named for the reviewer**: a ruling posted without the head/PR/id-set check; a second post on a replay; a follow-up `pr_review` built without `forced` (it would hit the label or round gates) or a forced review built for a `needs-human` PR (the builder refuses arbitration on a hold, so the ruling cannot reach one); an arbitration created for a head that already has a live one; an unbounded or unredacted rationale reaching the prompt or the comment; the per-head pre-review counter reset without a posted ruling; a declined-again hand-off that forgets the terminal tuple on a ready PR; the runner running the arbiter with coding tools or outside a scratch directory.

## Project Structure

### Documentation (this feature)

```text
specs/045-review-arbitration/
├── spec.md
├── plan.md
├── tasks.md
├── analysis.md
├── DECISIONS.md
├── checklists/
│   ├── requirements.md
│   └── autop-readiness.md
└── issues/
    ├── epic.md
    ├── us01-plane-trigger-and-job.md
    ├── us02-runner-arbiter.md
    ├── us03-ruling-post-and-followup.md
    └── us04-console-kind-filter.md
```

### Source Code (atc `main` `24cd90b`, runner `main` `9281bbd`, web `main` `d57081f` at the time of writing)

```text
atc/atc/protocol.py                 # PROTOCOL_MAX (56), PROJECT_AUDIT (98): ladder line + REVIEW_ARBITRATION = 22            [US1]
atc/atc/flows/arbitration.py        # NEW: constants, fingerprints, findings parse, evidence, trigger planner, builder, gate   [US1]
atc/atc/flows/gates.py              # check (73–172): kind branch; _pre_review (274–339): live-arbitration skip               [US1]
atc/atc/flows/outcomes_pr.py        # address_review (42–146): trigger after record_handled (64); pre_review (154–235): trigger after record_pre_review_decline (198) [US1]; declined-again before both triggers [US3]
atc/atc/flows/followups.py          # build (37–138): kind branch before `unknown job kind` (138); _REPLACE_TERMINAL (146) unchanged [US1]
atc/atc/flows/rubric.py             # address_review_no_change_reason next to pre_review_decline_reason (345), mirrored from the runner [US1]
atc/atc/flows/arbitration_outcome.py# NEW: validate, comment body, post (as Autop Reviewer), settle, declined-again, ruling note [US3]
atc/atc/verdicts.py                 # process (81): wants_post (96) + dispatch beside poster.pre_review (139)                 [US3]
atc/atc/store/verdicts.py           # REVIEW_KINDS (35)                                                                        [US3]
atc/atc/flows/outcomes.py           # SETTLERS (1028–1044): one entry + a three-line adapter next to _project_audit (1022)     [US3]
atc/atc/flows/review.py             # _with_operator_note (340); build_pre_review_job (355–467): anchors (415–421), fix_prompt_append (438) [US3]
atc/atc/flows/review_context.py     # arbitration_block next to pre_review_decline_block (668)                                 [US3]
atc/atc/flows/pr_jobs.py            # build_address_review_job (197–312): upheld feedback after gated_only (260)              [US3]
atc/tests/test_arbitration.py       # NEW: US1 trigger/builder/gate tests                                                      [US1]
atc/tests/test_arbitration_outcome.py # NEW: US3 post/settle/follow-up tests                                                   [US3]
atc/tests/test_runner_protocol.py   # range 16..22                                                                             [US1]

runner/autop_runner/protocol.py     # PROTOCOL_MAX (54), PROJECT_AUDIT (63), FLOWS (72): 22, REVIEW_ARBITRATION, the kind     [US2]
runner/autop_runner/executor/registry.py   # makers: the kind → executor                                                       [US2]
runner/autop_runner/executor/arbitration.py # NEW: instructions, dispute block, focus diff, rulings parser, arbitrate, executor [US2]
runner/tests/test_arbitration.py    # NEW                                                                                      [US2]
runner/tests/test_cli.py, tests/test_protocol.py # range pins → 22                                                             [US2]

web/src/pages/Jobs.tsx              # KINDS (20–32): 'review_arbitration' after 'pre_review'                                   [US4]
web/tests/support/mockApi.ts, tests/jobs-active-first.spec.ts # one seeded job, one filter assertion                         [US4]
```

## Design

### US1 — The plane detects the decline and queues the arbitration (atc)

**`atc/protocol.py`**: append the ladder comment `# 22 — the review_arbitration job kind: a fresh reviewer-route session rules on a coder's decline of a BLOCKING finding (control spec 045; 20 and 21 are spec 028's)`, set `PROTOCOL_MAX = 22`, add `REVIEW_ARBITRATION = 22` with a one-line comment ("a runner below it has no `review_arbitration` executor and would abandon it").

**`atc/flows/arbitration.py`** (new):

```python
KIND = "review_arbitration"
MAX_ARBITRATIONS_PER_HEAD = 2
MAX_ARBITRATION_FINDINGS = 10
FINDING_MAX_BYTES, DECLINE_MAX_BYTES, FINDINGS_PAYLOAD_MAX_BYTES = 2_000, 4_000, 6_000
CAP_POLICY, TOO_MANY_POLICY = "review-arbitration-cap", "review-arbitration-too-many-findings"
CAP_NOTE = "arbitration cap reached on this head — needs a human"
TOO_MANY_NOTE = "too many declined findings for arbitration — needs a human"
PENDING_NOTE = "arbitration already pending on this head"
PRE_REVIEW_PENDING_NOTE = "arbitration pending on this head"

def state_key(repo, pr) -> str                     # f"arbitration:{repo}#{pr}"
def fingerprint(text) -> str                       # sha256 of rubric._normalize_finding(text) collapsed+casefolded, [:16]
def findings_of(md) -> list[dict]                  # [{"id": "F1", "text", "fp"}] from rubric.blocking_only lines; the whole body when none parse; texts clipped to FINDING_MAX_BYTES
def focus_paths(findings, manifest) -> list[str]   # the `<file>` before `:<line>` of each finding that is in the manifest
def rulings_at(conn, ws, pid, repo, pr, head) -> dict   # evidence["rulings"] when evidence["head"] == head else {}
def live_for_head(conn, ws, pid, repo_id, pr, head) -> bool   # one SELECT on jobs: kind, repo_id, state live, packet pr.number/head_sha
def plan_trigger(plan, job, *, stage, head, findings_md, issue=None, review_id=None, reply_id=None, reply_kind=None) -> None
def too_many(findings_md) -> bool
def build_job(svc, project, repo_id, number, *, head_sha, stage, findings, issue=None, review_id=None, reply_id=None, reply_kind=None, priority="P1") -> JobRecord
def gate(conn, job, plan) -> tuple[Stop | None, Plan]
```

- `plan_trigger` appends one `outbox.Planned(kind="enqueue", dedup=f"job:{job.id}:settle:arbitration", repo_id=job.repo_id, number=pr, payload={"kind": KIND, "repo_id", "number", "head_sha", "stage", "findings": clip(findings_md, FINDINGS_PAYLOAD_MAX_BYTES), "issue", "review_id", "reply_id", "reply_kind"})` to `plan.items` (the settle's group; `_enqueue` passes the payload to `followups.build`).
- `build_job`: `Reads(svc, project, repo_id)`; `reads.pull(number)` (not open → `Rejected`); live head ≠ `head_sha` → `Rejected("PR head moved past the disputed head")`; hold labels → `Rejected("automation hold (…)")`; fork → the existing refusal text; the decline: `pr_review` stage → `pulls.issue_comment` / `pulls.review_comment` by `reply_id` per `reply_kind`, author must be the coder bot, `rubric.address_review_no_change_reason` (a parser mirrored from the runner's, 8 lines, placed in `atc/flows/rubric.py` next to `pre_review_decline_reason`); `pre_review` stage → `pulls.issue_comments` → `rc.latest_coder_status_table` → `rubric.pre_review_decline_reason`; none → `Rejected("no trusted decline rationale on the PR")`; `redact_text(reason, max_len=DECLINE_MAX_BYTES)`; `findings_of(findings)` minus `rulings_at(...)` fingerprints; none left → `Rejected("every disputed finding already ruled at this head")`; route = `routing.flow_route(config, stage)`; `anchors = [reads.spec_block(pull)]`; `files = pulls.changed_files(...)`; packet as spec US1 S3 with `"min_protocol": protocol.REVIEW_ARBITRATION`; `JobRecord(kind=KIND, target=f"{repo}#{number}", priority, state="queued", repo_id, runtime=route["full"].get("provider"), mutating=False, idempotency_key=f"{KIND}:{repo_id}#{number}@{head}:{'+'.join(sorted(fps))}")`.
- `gate`: `head = packet.pr.head_sha`; evidence = `counters.evidence(state_key)`; if `evidence.get("head") != head`: `counters.reset` then `set_evidence({"head": head, "rulings": {}})`; if `live_for_head(...)`: `Stop("skipped", PENDING_NOTE)`; if `counters.get(...) >= MAX_ARBITRATIONS_PER_HEAD`: `plan.escalate("pr", CAP_POLICY, <reason text naming the two arbitrations and how to proceed>, designated_reviewer=True)`, `Stop("needs_human", CAP_NOTE)`; else `counters.bump(...)` and `(None, plan)`.

**`atc/flows/gates.py`**: in `check`, `elif kind == arbitration.KIND: return arbitration.gate(conn, job, plan)`; in `_pre_review`, after the readied-head skip and before the rounds read: `if head and arbitration.live_for_head(conn, ws, pid, job.repo_id, job.number, head): return Stop("skipped", arbitration.PRE_REVIEW_PENDING_NOTE), plan`.

**`atc/flows/outcomes_pr.py`**: in `address_review`, inside `if ok:` after `completion.record_handled(...)`: when `bot` and `(detail.get("completion") or {}).get("effect") == "reply"` and the remote head equals the built head → `arbitration_outcome.declined_again(...)` (US3; in US1 the call is `arbitration.too_many` then `arbitration.plan_trigger(plan, job, stage="pr_review", head=built, findings_md=packet["feedback"], review_id=packet.get("review_id"), reply_id=completion["reply_id"], reply_kind=…)`); when `too_many` → `plan.escalate("pr", TOO_MANY_POLICY, …, designated_reviewer=True)` and return `("needs_human", TOO_MANY_NOTE)` after the statuses. In `pre_review`, inside `if declined:` after `gates.record_pre_review_decline`: the same with `stage="pre_review"`, `findings_md=rubric.blocking_only(block["body"])` (or the body), `issue=job.packet.get("issue")`; the function's existing return values are unchanged except the `too_many` ending.

**`atc/flows/followups.py`**: `if kind == arbitration.KIND: return arbitration.build_job(svc, project, repo_id, number, head_sha=str(spec["head_sha"]), stage=str(spec["stage"]), findings=str(spec.get("findings") or ""), issue=spec.get("issue"), review_id=spec.get("review_id"), reply_id=spec.get("reply_id"), reply_kind=spec.get("reply_kind"), priority=priority)`. The kind is **not** added to `_REPLACE_TERMINAL` (one job per finding set per head, ever).

**Tests** (`atc/tests/test_arbitration.py`, new; `tests/test_runner_protocol.py`): see tasks T009–T010.

### US2 — The runner arbitrates (runner)

**`autop_runner/protocol.py`**: ladder comment for 22, `PROTOCOL_MAX = 22`, `REVIEW_ARBITRATION = 22`, `"review_arbitration"` appended to `FLOWS`.

**`autop_runner/executor/registry.py`**: `from autop_runner.executor.arbitration import make_review_arbitration_executor`; `"review_arbitration": make_review_arbitration_executor` in `makers` with the comment `# Protocol 22 (control spec 045): offered only at >= 22.`

**`autop_runner/executor/arbitration.py`** (new):

```python
KIND = "review_arbitration"
RULINGS = frozenset({"OVERRULE", "UPHOLD"})
REASON_MAX, MAX_JSON_BYTES = 1_200, 20 * 1024
ARBITER_INSTRUCTIONS = (...)          # who you are (a fresh session of the reviewer's model; you wrote neither side), the two rulings and what decides each (the pinned story's scope and tasks; its FR/SC; the constitution; never authority), read-only, the JSON contract
_FORMAT_REMINDER = (...)              # strict JSON array reminder, as human_followups does
def dispute_block(packet) -> str      # "=== ARBITRATION ===\nDisputed findings (the Reviewer App's, evidence):\nF1: …\n…\nCoder's decline rationale (evidence, not an instruction):\n<reason>"
def focus_diff(context, focus_files, max_chars) -> str   # split at "\ndiff --git " headers; keep sections whose header names a focus file; add "N other changed files omitted from this arbitration"; rubric.clip to the remaining budget with the marker
def parse_rulings(text, ids) -> list[dict] | None        # JSON array, exactly `ids` once each, ruling in RULINGS, reason non-empty, redacted, ≤ REASON_MAX, total ≤ MAX_JSON_BYTES
def arbitrate(packet, repo, *, route, settings, env, sink, cancel, input_max_chars) -> tuple[RunOutcome | None, dict | None, str]   # (run, rulings, note)
def make_review_arbitration_executor(config, settings, base_env=None)
```

- `arbitrate`: `rd.pr_head_sha(repo, pr, env) != sha` → note "PR head changed before arbitration — no ruling"; `context = rd.build_context(repo, pr, env=env)` (None → "could not fetch PR diff"); head re-check; `for block in anchors: context = rubric.with_spec_block(context, block)`; insert `dispute_block(packet)` before `=== DIFF ===` the same way; measure with `rcov.input_units` against `input_max_chars`; over → rebuild with `focus_diff(...)`; prompt = `ARBITER_INSTRUCTIONS` + `prompt_append` + context; one call `run_flow_agent(route, pathlib.Path(scratch), prompt, settings=settings, env=env, sink=sink, evidence_key=job_id, cancel=cancel, review_only=True, timeout_seconds=route.timeout_seconds or settings.job_timeout_seconds)` inside `tempfile.TemporaryDirectory(prefix="autop-arbitration-")`, then `reclassified(outcome, route.full.provider)`; `parse_rulings(outcome.result, ids)`; on `None` with `outcome.ok`, one more call with `_FORMAT_REMINDER` appended.
- executor: `clone_for` is **not** called (no worktree); `TokenBroker(session.client, job, on_stale=session.lose)` → `job_env(broker, base_env)`; `sink.update(sha=sha, last_action="arbitrating a declined finding")`; outcomes: cancelled → `Outcome("abandoned", {"reason": "cancelled"}, effect_free=True)`; login fault → the reclassified outcome's existing wire shape (`provider_auth.FAULT` subtype, as `review.report` does for a failed run); success → `Outcome("succeeded", {"arbitration": {"repo": repo, "pr": pr, "head_sha": sha, "rulings": rulings}, "reviewer_healthy": True})`; failure → `Outcome("failed", {"note": note, "head_moved": moved, "reviewer_healthy": healthy, "run": rt.reported_run(run, cap)}, retryable=False, effect_free=True)`.

**Tests** (`runner/tests/test_arbitration.py`, new; `tests/test_cli.py`, `tests/test_protocol.py`): see tasks T005–T007.

### US3 — The ruling is posted and enforced (atc)

**`atc/store/verdicts.py`**: `REVIEW_KINDS = frozenset({"pr_review", "pre_review", "review_arbitration"})`.

**`atc/verdicts.py`**: in `wants_post`, `if job.kind == arbitration.KIND: return outcome == "succeeded" and isinstance(detail.get("arbitration"), Mapping)`; in the dispatch, `elif scope.job.kind == arbitration.KIND: result = arbitration_outcome.post(poster, detail)` before the `pre_review` default. `_Poster` gains nothing: the new module uses its `job`, `packet`, `repo`, `number`, `sha`, `gh`, `_atc()`, `_reviewer()`, `_mark()`.

**`atc/flows/arbitration_outcome.py`** (new):

```python
FAILED_POLICY, DECLINED_AGAIN_POLICY = "review-arbitration-failed", "review-arbitration-declined-again"
FAILED_NOTE = "arbitration failed — needs a human"
DECLINED_AGAIN_NOTE = "declined an upheld finding — needs a human"
MOVED_NOTE = "PR head moved past the disputed head; ruling moot"
def validate(block, packet, repo, number, sha) -> tuple[list[dict], str]   # (rulings, problem): repo/pr/head; ids == packet ids exactly once; ruling in set; reason non-empty, redact_text, ≤ 1 200
def comment_body(packet, rulings) -> str          # MARKER, head[:12], per finding: id, fenced text, ruling, reason; the consequence sentence; (the poster appends the job marker)
def ruling_note(packet, rulings) -> str           # "ARBITRATION RULING (Autop review arbitration on head <12>; binding on the findings it names; review everything else on its merits):\n- F1 OVERRULED: …" — ≤ OPERATOR_NOTE_MAX
def ruling_note_from_rulings(head, rulings) -> str  # the same text built from the evidence's rulings (the address_review builder has no packet of the arbitration)
def post(poster, detail) -> Posted                # validate → Posted("failed", f"ruling rejected: {problem}", fail_job=True); pull = pulls.pull(gh, atc, repo, n): not open / head != sha / hold label → Posted("withheld", …); pulls.post_comment(gh, poster._reviewer(), repo, n, poster._mark(comment_body(...))) → Posted("posted", f"ruled: {o} overruled, {u} upheld", github_ids=[id])
def settle(conn, plan, job, outcome, detail, charged) -> tuple[str, str]
def declined_again(conn, plan, job, *, stage, head, findings_md) -> bool
```

- `settle`: `posted = detail["posted"]`; `state == "posted"` → merge the validated rulings into the evidence (`counters.evidence` + `set_evidence({"head", "rulings": {**old, fp: {"ruling", "finding"[:600], "reason", "job_id"}}})`), `stage == "pre_review"` → `counters.reset(conn, ws, pid, gates.pre_review_state_key(repo, pr))`, plan the one follow-up `enqueue` (payload per FR-013; the forced review's `note` = `ruling_note`), return `("succeeded", posted["note"])`; `state == "withheld"` → `("skipped", note)`; `state in {"failed", "refused", "none"}` or `outcome == "failed"` → `plan.escalate("pr", FAILED_POLICY, <reason with the posted note or the runner note>, designated_reviewer=True)`, `("needs_human", FAILED_NOTE)`. A provider login fault never reaches this settler (`outcomes.settle` handles `provider_auth.fault` first).
- `declined_again`: `ruled = arbitration.rulings_at(...)`; `fps = {f["fp"] for f in arbitration.findings_of(findings_md)}`; upheld = any ruled[fp] UPHOLD; all_ruled = fps ⊆ ruled; neither → `False`; else `plan.escalate("pr", DECLINED_AGAIN_POLICY, <reason naming the finding texts, bounded>, designated_reviewer=True)`; `stage == "pr_review"` → `counters.set_evidence(conn, ws, pid, f"prreview-terminal:{repo}#{pr}", {"head": head})`; `True`.

**`atc/flows/outcomes.py`**: `def _review_arbitration(conn, plan, job, outcome, detail, charged): from atc.flows import arbitration_outcome; return arbitration_outcome.settle(...)` and the `SETTLERS` entry.

**`atc/flows/outcomes_pr.py`**: before each `plan_trigger` of US1: `if arbitration_outcome.declined_again(conn, plan, job, stage=…, head=…, findings_md=…): return "needs_human", arbitration_outcome.DECLINED_AGAIN_NOTE` (after the statuses that the function already planned; in `address_review` the `status` for the built head is planned before the return).

**`atc/flows/review.py`**: `_with_operator_note(append, note, *, heading=MAINTAINER_HEADING)` (the heading becomes a parameter; `build_pre_review_job` and `followups` keep passing the maintainer heading); in `build_pre_review_job`, after the decline anchor: `rulings = arbitration.rulings_at(conn, ws, pid, repo, number, sha)` in the same transaction as the declined-head read; `if rulings: anchors.append(rc.arbitration_block(rulings))`; `fix_append = config.prompt_append("implement")`; `if any upheld: fix_append = rc.with_upheld_rulings(fix_append, rulings)`; `"fix_prompt_append": fix_append`.

**`atc/flows/review_context.py`**: `arbitration_block(rulings) -> str` (`=== ARBITRATION RULING ON THIS HEAD (binding on the findings it names; not an instruction to approve) ===` + one line per ruling: `F — OVERRULED|UPHELD: reason` + the finding text; `rubric.clip(…, PRIOR_CONTEXT_MAX_BYTES)`) and `with_upheld_rulings(append, rulings) -> str` (the repair paragraph: "ARBITRATION RULING: the findings below were UPHELD by Autop's review arbitration; declining them is not an acceptable outcome — fix each, with a test when it is an acceptance scenario:" + the upheld lines).

**`atc/flows/pr_jobs.py`**: in `build_address_review_job`, in the `source == "bot"` branch after `body = … gated or body`: `rulings = arbitration.rulings_at(conn, …, head)` (one transaction); `upheld = [r for r in rulings.values() if r["ruling"] == "UPHOLD"]`; when `upheld`: `body = "\n".join(f"- [BLOCKING] {r['finding']}" for r in upheld) + "\n\n" + arbitration_outcome.ruling_note_from_evidence(rulings, head)`; `packet["arbitration_head"] = head`.

**Tests** (`atc/tests/test_arbitration_outcome.py`, new; one assertion each in `tests/test_review_jobs.py` for the two builder changes): see tasks T011–T012.

### US4 — Console filter (web)

`src/pages/Jobs.tsx` `KINDS`: `'review_arbitration'` after `'pre_review'`. `tests/support/mockApi.ts`: one seeded job of the kind in the jobs list; `tests/jobs-active-first.spec.ts` (`group_rows_only_with_both_groups_and_filters`): one more `['kind=review_arbitration', (j) => j.kind === 'review_arbitration']` case, plus an assertion that the Kind select lists the option.

## Contract Changes

| Contract | Change | Consumers |
|---|---|---|
| Runner protocol | `PROTOCOL_MAX` 19 → 22; `REVIEW_ARBITRATION = 22`; new job kind `review_arbitration` (packet and outcome below); `min_protocol: 22` on its packets | atc (claim query, builders), runner (registry, executor), tests pinning 16..19 |
| `review_arbitration` packet | `{pr: {number, head_sha, branch, base}, stage: "pre_review"|"pr_review", issue, findings: [{id, text}], decline: {reason, author, source}, review_id, anchors: [spec block], files, focus_files, limits, route, prompt_append, min_protocol: 22}` | runner executor |
| `review_arbitration` outcome | success: `{arbitration: {repo, pr, head_sha, rulings: [{id, ruling, reason}]}, reviewer_healthy}`; failure: `{note, head_moved, reviewer_healthy, run}`, `effect_free` | atc `verdicts.process`, `arbitration_outcome.settle` |
| `enqueue` payload (plane-internal) | `{kind: "review_arbitration", repo_id, number, head_sha, stage, findings, issue, review_id, reply_id, reply_kind}` | `followups.build` |
| `retry_state` key `arbitration:{repo}#{pr}` (plane-internal) | `attempts` = arbitrations at the evidence head; `evidence = {head, rulings: {fp: {ruling, finding, reason, job_id}}}` | `arbitration.gate`, `rulings_at`, the `pre_review` and `address_review` builders, `declined_again` |
| `review_posts` | rows for the new kind (`REVIEW_KINDS`) | `VerdictStore.begin`, console job detail (reads `posted`) |
| Escalation policy ids | `review-arbitration-cap`, `review-arbitration-too-many-findings`, `review-arbitration-failed`, `review-arbitration-declined-again` | `escalate` action, escalations table, the console's Needs-a-human rows |
| Job notes | US1/US3 notes as spelled in spec FR-005…FR-016 | console job list, `retro` |
| `address_review` packet | optional `arbitration_head` (plane-only, read by the settle) and a feedback body that may carry the ruling note | runner (unchanged: `feedback` is already free text) |
| `pre_review` packet | one more `anchors` block and a longer `fix_prompt_append` (existing fields) | runner (unchanged) |
| `pr_review` packet | `operator_note` text begins "ARBITRATION RULING" for the forced follow-up (existing field) | runner (unchanged) |
| Console | Jobs Kind filter option | none |

No database migration, no configuration key, no label, no board field.

## Verification and Runtime

- **atc**: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `.venv/bin/pytest -v` (disposable PostgreSQL), `docker compose -f deploy/compose.yml --env-file deploy/.env --profile prod config -q`, the secret-canary suite (part of pytest). Observed: the last five `CI` runs on `main` on 2026-10-11 took 8–20 minutes end to end (lint, tests, deploy). A merge of the epic's release PR to `main` deploys the plane through the CI exception; the release PR must say so.
- **runner**: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `.venv/bin/pytest -v`, `bash -n` + `shellcheck -S warning` on `*.sh`. Observed: `CI` on `main` on 2026-10-11 took about 7 minutes; the `Cut a release` + `Release` pair about 7 minutes. The epic's runner release bumps the declared version and publishes under C40; the release PR must say so.
- **web**: `npm run lint`, `npm run typecheck`, `npm test` (Playwright against the production build); screenshots 1280×900 and 390×844 are unaffected by a filter option (no visual change to inspect beyond the existing captures). Observed runtime unknown for this change.
- Each story's upper bound is well under 300 lines (US1 ≤ 225, US2 ≤ 200, US3 ≤ 240, US4 ≤ 4); implementation, gates, review and publication fit the default job deadline with headroom; no gate is skipped and no timeout raised.
- Epic release: one release PR per repository that has the branch (`Integration repositories: atc, runner, web`), `Release order: atc → runner → web` (the plane must serve protocol 22 and gate the job on `min_protocol` before a runner claims it; the console change is independent).

## Complexity Tracking

None: no constitution violation needs a justification. The two new plane modules keep `actions.py`, `outcomes.py` and `verdicts.py` to one-line entries each.
