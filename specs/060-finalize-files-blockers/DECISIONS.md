# Decisions: Finalize files the defects it finds as blocking bugs

## 2026-11-05 — Finalize never fixes code; every finding becomes an issue (operator)

Including a defect in finalize's own repository. The incident (shop-api#422) left own-repository fixes on an `attempt-preserve/…` ref that no story owned and no review covered. Rejected: finalize commits own-repository fixes in place (unreviewed code outside any story; the sibling fixes would still need issues, so two paths for one class of problem).

## 2026-11-05 — Open sibling release PRs get a pending `Autop / epic-findings` status (operator)

Modelled on the deploy gate (`atc/flows/deploy_gate.py`, spec 300 / D94): a plane record holds automerge, the status and one comment make it visible, cleared when the findings close. Rejected: closing and reopening the release PRs (loses review state and the sibling table, and reopens the race the release set solved); relying on operator approval alone (shop-web#324 and storefront-web#27 said nothing about the defects they carried).

## 2026-11-05 — Three finding rounds per epic; the fourth escalates `needs-human` (operator)

Rejected: 2 (`MAX_FIX_ATTEMPTS`: too tight for a five-repository epic whose first fixes can expose a second contract gap); a per-project configuration key (a limit nobody has needed to tune; it can be added later without a wire change).

## 2026-11-10 — Ten finding rounds per epic; the eleventh escalates `needs-human` (operator)

Supersedes the 2026-11-05 "Three finding rounds" entry. atc#267 (spec 061, eleven stories across two repositories) spent all three rounds on real, distinct defects that the assembled epic exposed one layer at a time (contract drift, test fixtures, a revocation gap), then stopped on a fourth finding (a migration version collision with a spec that landed on `main` meanwhile) that the cap left unfiled, so a person had to read the integration anyway. Each round files reviewed `bug` sub-issues, so a wrong round costs a person one issue to close, while a stopped epic costs a manual finalize. `MAX_FINDING_ROUNDS = 10` (atc#306); the cap text and tests derive from the constant. The pinned spec and contract still say 3 and are read as the historical value. Rejected: removing the cap (a looping agent would file forever); a per-project key (still nobody has needed to tune it per project).

## 2026-11-05 — No credential widening (operator)

Finalize keeps its one-repository Coder token (atc D-A). A finding about a sibling is what the agent observed from the integration it is testing; the bug's implementer, with a token for that repository, verifies it. Rejected: per-job tokens covering sibling repositories (a credential-boundary change needing its own decision).

## 2026-11-05 — `findings` is an optional terminal field; no `packet.min_protocol`

Spec 020's `ci_failure` shape: a runner below 26 never sends it, a plane below 26 ignores it, so the release order is atc → runner. Rejected: `packet.min_protocol = EPIC_FINDINGS` as the sketch suggested ("like HUMAN_FOLLOWUPS") — it gates a *job kind* to capable runners, which for `epic_finalize` would withhold every finalize from an older runner instead of degrading to today's behaviour.

## 2026-11-05 — The fourth round files nothing

The escalation quotes the unfiled findings. Three rounds of fixes that keep exposing new defects is the signal a person must read the integration; filing a fourth batch from a possibly looping agent adds noise the person then has to triage. Rejected: file and escalate (the human can file from the quoted list if the findings are real).

## 2026-11-05 — A bug carries no `Spec:` pin; it carries `## Acceptance criteria`

The reviewer reviews a pinned issue against its story's scenarios, which do not describe the defect, and implement would stage a spec that says nothing about the bug. The unpinned route (`## Acceptance criteria`, parsed verbatim by the reviewer) already exists. Rejected: pinning the epic's `Spec:` line (the sketch's "where applicable") — wrong review contract for a bug.

## 2026-11-05 — Priority: the epic's `P0`–`P3` label, else `P1`

A finding blocks a release that is otherwise done, so it should run before unrelated backlog; inheriting the epic's priority keeps a `P3` epic from pre-empting `P1` work. Rejected: a fixed `P1` (would pre-empt); no priority label (an unlabelled issue is picked last and its comments ignored).

## 2026-11-05 — Identity: a fingerprint of (epic, repository, agent-chosen key), plus a title match

The agent names a stable kebab-case `key` ("the same every time this defect is found"); both sides hash it with the epic reference and the target repository (the audit's recomputed-fingerprint rule, spec 035). Because a model may vary the key between runs, the executor also reuses an open `bug` sub-issue of the epic in the same repository with the same normalised title. A closed issue carrying the marker is a predecessor named in the new bug, never reopened (the follow-up task's rule, spec 023). Rejected: a plane-generated identity from the title alone (titles vary more than keys); reopening closed bugs (overrides a person's decision).

## 2026-11-05 — A findings gate module beside `deploy_gate`, not a parameter of it

`findings_gate.py` mirrors `deploy_gate.py`'s record half and reuses the `status` and `release_status` (marker-addressed comment) executors, so no new action kind and no change to spec 300's module, executor or tests. Rejected: parametrising `deploy_gate` with a gate descriptor (touches every spec 300 call site and the `deploy_gate_comment` executor for ~120 saved lines); one combined gate record per PR (two independent reasons with different lifecycles would flap each other).

## 2026-11-05 — The report is accepted whole or rejected whole; rejection is a failed attempt

As `human_followup_results.validate`. A finding naming a repository outside the release set could never be implemented under the epic (no integration branch there), so the plane rejects rather than filing the rest and silently dropping one; the rejection reaches the finalize cap through `record_last_failure`, where a person reads it. Rejected: filing the valid findings and noting the invalid one (a silently dropped defect is the incident again).

## 2026-11-05 — Refund the claim's charge; never reset the counter

`counters.refund` undoes exactly the charge this claim made, only if nobody charged since, so an earlier real failure stays counted and a findings round can never extend the finalize cap. Rejected: `counters.reset` on a findings outcome (would forgive an unrelated earlier failure); charging as today (the incident spent both attempts on findings).

## 2026-11-05 — The builder reads native blockers too

`autop issue link` and the filing executor write native blocked-by links; the sweep already honours them (`card_blocker_refs`) but `build_epic_finalize_job`'s execution-time re-check parsed only body lines, so a webhook- or console-triggered finalize could run past a native-only blocker. The filing writes both, and the builder now reads both, failing closed on an unreadable list. Rejected: body lines only (a person's `autop issue link` would be invisible to the builder).

## 2026-11-05 — No console or skills story

The console job detail renders the note, `run.headline`/`run.result` and the outcome fields generically; the new subtype, note and `wait:epic-findings-pending` reason appear without a component. `autop-status` may document `Autop / epic-findings` later. Rejected: a web story for a findings panel (no reader asked for it; the bugs themselves are the visible artefact).

## 2026-11-06 — S1.8 covers only the plane's protocol constant; the runner's is S4.7

As filed (`46b2f42`), US1's S1.8 required `PROTOCOL_MAX = 26` and `EPIC_FINDINGS = 26` "on both sides", while T101/T107 and T401/T406 split the work by repository. The pre-review of atc#259 cited S1.8 as BLOCKING against the atc-only diff. Arbitration overruled it once, but the reviewer raised it again on the next head. The coder then built the runner half and could not push it: the job's Coder token covers only `autop-dev/atc` ("Repository not found"). Two attempts were spent and pre-review stopped with `needs-human`. S1.8 now names only `atc/protocol.py`; the new S4.7 names the runner's constants with a named test in T406; FR-004 says which story owns each half. Rejected: keeping S1.8 and overruling the reviewer on every head (the scenario would keep contradicting the task split); widening the job token to the runner repository (credential boundary).
