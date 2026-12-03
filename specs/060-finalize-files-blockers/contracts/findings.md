# Contract: epic-finalize findings (protocol 26)

Shared by the runner (`autop_runner/executor/epic_findings.py`, US4) and the
plane (`atc/flows/epic_findings.py`, US1; `atc/epic_finding_task.py`, US2;
`atc/flows/findings_gate.py`, US3). Both validators implement exactly these
rules and carry the same table-driven cases (§Validation); a disagreement is
a bug in one of them.

## Range

- `atc/atc/protocol.py`: `PROTOCOL_MAX = 26`, `EPIC_FINDINGS = 26`, history
  line `# 26 — epic_finalize terminal reports may carry structured findings
  (control spec 060)`.
- `runner/autop_runner/protocol.py`: `PROTOCOL_MAX = 26`, `EPIC_FINDINGS = 26`,
  the matching history line.
- No `packet.min_protocol`: the field is optional. A runner below 26 never
  sends it and the plane settles as today; a plane below 26 ignores it, so
  the epic's release order is atc → runner. If 26 is taken on `main` of
  either repository when a story starts, the story uses the next unused
  number on both sides and records it in `DECISIONS.md`.

## Findings file (agent → runner, worktree-local)

`<worktree>/.autop/findings.json`, written by the finalize agent instead of
fixing a defect:

```json
{
  "version": 1,
  "findings": [
    {
      "repo": "example-shop/shop-web",
      "key": "booking-fallback-operation-id",
      "title": "Booking fallback uses a mismatched operation id",
      "problem": "The booking client's fallback path sends operation id X while the API expects Y; the request fails with 404 and the booking is never confirmed.",
      "evidence": "On epic/2034-shop-auth of shop-api with the web client at its integration branch: POST /bookings with a stale token -> fallback -> GET /operations/X -> 404; expected the fallback to use the id returned by the 401 body.",
      "repairs": "story shop-web#301 (auth resume)"
    }
  ]
}
```

The runner removes any existing file before the agent starts and reads then
removes it after the run (`ci_verdict`'s discipline: a bounded regular file
opened without following symlinks; a path the repository tracks is never the
agent's; at most 64 KiB is read). `.autop/` is runner scratch and is never
committed.

## Validation (both sides, in this order; the first violation is the reason)

| # | Rule | Reason text |
|---|---|---|
| V1 | the document is a JSON object with exactly `version` and `findings` | `not a findings document` |
| V2 | `version` is the integer 1 | `unsupported version` |
| V3 | `findings` is a list of 1 to 10 objects | `findings must be a list of 1 to 10` |
| V4 | each finding has exactly the keys `repo`, `key`, `title`, `problem`, `evidence`, `repairs` (runner); the plane additionally requires `fingerprint` | `finding N does not have exactly <sorted keys>` |
| V5 | every value is a string without NUL; `repo`, `key`, `title`, `problem`, `evidence` non-empty after `strip()`; `repairs` may be empty | `finding N has an empty or non-text field` |
| V6 | `repo` (case-insensitive) is in the allowed set — runner: `{job repo} ∪ packet.release_repos`; plane: the same names resolved to the project's repositories in its organisation — and is returned in the canonical spelling | `finding N targets a repository outside the release set` |
| V7 | `key` matches `[a-z0-9]+(-[a-z0-9]+)*` and is at most 64 characters | `finding N has an invalid key` |
| V8 | after redaction (`redact_text` of each side) the lengths are: title ≤ 120, problem ≤ 2000, evidence ≤ 2000, repairs ≤ 200; the runner cuts to the cap, the plane rejects a value over it | runner: cuts silently; plane: `finding N exceeds a field cap` |
| V9 | `fingerprint` (plane) equals `fingerprint(epic_ref, repo, key)` | `finding N has a foreign fingerprint` |
| V10 | two findings with the same fingerprint are exact duplicates (same six fields) or the report is rejected; exact duplicates collapse to one | `finding N repeats a fingerprint with different content` |
| V11 | the serialized accepted list (`json.dumps(..., ensure_ascii=False, separators=(",", ":"))`) is at most 32 KiB | `the findings exceed 32768 bytes` |

Runner-only, before V1: a file over 64 KiB or not a regular file → `invalid:
not a JSON object`; a path the repository tracks → `invalid: tracked by the
repository` (the `ci_verdict` reasons). The runner's reasons are prefixed
`invalid: `.

### Fingerprint

```python
def fingerprint(epic_ref: str, repo: str, key: str) -> str:
    """16 hex characters; the same on both sides. `epic_ref` is `owner/repo#N`
    of the epic (packet.epic_repo or the job's repo, and packet.issue)."""
    text = f"{epic_ref.strip().lower()}\n{repo.strip().lower()}\n{key.strip()}"
    return hashlib.sha256(text.encode()).hexdigest()[:16]
```

Worked example, asserted literally by both test suites:
`fingerprint("example-shop/shop-api#422", "example-shop/shop-web", "booking-fallback-operation-id")`
= `FINGERPRINT_EXAMPLE` (compute once in the atc test and copy the literal
into the runner test).

## Terminal report (runner → plane), `epic_finalize` only

```json
{
  "run": {"ok": true, "subtype": "epic_findings",
          "result": "finalize stopped on 2 finding(s): Booking fallback uses ...; Shop resume ...", "...": "..."},
  "issue": 422, "branch": "epic/2034-shop-auth", "detached": false,
  "findings": [
    {"repo": "example-shop/shop-web", "key": "booking-fallback-operation-id",
     "title": "...", "problem": "...", "evidence": "...", "repairs": "...",
     "fingerprint": "0123456789abcdef"}
  ]
}
```

- `findings` is present only when the agent's run ended `ok`, no PR exists
  for the integration branch, and the file validated. The runner publishes
  nothing for this outcome; `preserved_branch` follows today's rule (set only
  when HEAD moved or the tree is dirty and the push succeeded).
- `findings_ignored` (a short string) is present instead when a file existed
  but was not used: `invalid: <reason>`, `PR opened` (the PR path is
  reported as today) or `run failed`. Never together with `findings`.
- Every other fact of the report is unchanged; a report without `findings`
  settles exactly as before this feature.

## Plane acceptance (`atc.flows.outcomes._epic_finalize` → `epic_findings.settle`)

Hand-off condition: `run.get("ok") is True and run.get("subtype") ==
"epic_findings" and not detail.get("pr")`. The settle then:

1. re-validates V1–V11 on `detail["findings"]` (`atc.redact.redact_text`
   applied again; the allowed set resolved through the project's
   repositories in its organisation, `epic_findings.covered`);
2. on rejection: `record_last_failure(..., epic_key(job), "findings report
   rejected: <reason>")`, charge kept, returns `("failed", "findings report
   rejected: <reason>"[:120])`;
3. on acceptance: `counters.refund(conn, ws, pid, epic_key(job), charged)`;
   `rounds = counters.bump(conn, ws, pid, f"epicfindings-rounds:{epic_ref}")`;
4. `rounds > MAX_FINDING_ROUNDS (3)`: plan `escalate` (policy
   `epic-findings-round-cap`, entity `issue`, at the epic's repository) with
   the reason below; return `("needs_human", "max finding rounds — needs a
   human")`;
5. otherwise: merge each finding into the record `epicfindings:{epic_ref}`
   (`findings[fp] = {repo, title, round, issue: <kept if present else
   None>}`); plan one `file_epic_finding` per fingerprint (group and dedup
   `epic-finding:{project_id}:{fp}`, `rearm=("failed", "skipped")`, `repo_id`
   = the target repository, payload below); plan one `comment` on the epic
   (`plan.add("comment", "findings", epic number, at_repo=job.issue_repo_id, body=…)`,
   deduplicated per job by `Plan.add`);
   return `("succeeded", f"blocked by {n} finding(s) — filing bugs")`.

### `file_epic_finding` payload

```json
{"fingerprint": "...", "repo": "example-shop/shop-web", "key": "...", "title": "...",
 "problem": "...", "evidence": "...", "repairs": "...",
 "epic": "example-shop/shop-api#422", "epic_repo_id": 123, "epic_number": 422,
 "integration_branch": "epic/2034-shop-auth",
 "finalize_repo": "example-shop/shop-api", "round": 1, "job": "<job id>"}
```

No priority travels in the payload: the executor reads the epic (it needs
its body for the `Blocked-by:` line anyway) and labels the bug with the
epic's `P0`–`P3` label, else `P1`.

### Round-cap reason (planned text)

> Epic-finalize findings cap: finalize stopped on new defects for the 4th
> time (3 rounds of findings were already filed as bugs under this epic).
> Automation has stopped and these findings were NOT filed:
>
> - `<repo>` — <title>
>
> Review the epic's open bugs and the integration branch, then remove
> `needs-human` to start a fresh finalize sequence.

### Epic comment (planned text)

> Finalize of `<finalize repo>` stopped on N defect(s) and published no
> release PR (findings round k of 3). Autop files each as a `bug` sub-issue
> that blocks this epic and runs finalize again once they are closed:
>
> - `<repo>` — <title> (<repairs>)

## Bug issue (plane → GitHub, `file_epic_finding`)

Title: the finding's title. Labels: `autop`, `bug`, `<priority>`. Body:

```
<!-- autop:epic-finding:<fingerprint> -->
Found by Autop while finalizing epic <epic ref> in `<finalize repo>`
(integration branch `<branch>`).

## Problem

<problem>

## Evidence

<evidence>

## Repairs

<repairs or "—">

## Acceptance criteria
- [ ] The reproduction under Evidence no longer fails on `<branch>` of `<repo>`.
- [ ] A test covers the defect.

Integration branch: <branch>

Finding: <fingerprint>
Predecessor: <owner/repo#N>        (only when a closed issue carried the marker)
```

Neutralisation of model text (`_text`): `redact_text`, cut at the cap,
`\n`-normalised, `<!--` → `<!​--`, `@` → `@​`, and a zero-width
space after the first word of any line starting with `Blocked-by:`,
`Integration branch:`, `Spec:`, `Finding:`, `Predecessor:`, `Closes`,
`Fixes` or `Resolves` (case-insensitive). No `Spec:` line is ever written.

Lookup before create: the epic's native sub-issues (`reads.sub_issues`) in
the target repository — an open one whose body carries the marker, else an
open one labelled `bug` whose NFKC-normalised, whitespace-collapsed,
casefolded title equals the finding's; a closed one carrying the marker is
the predecessor. An unreadable listing creates nothing. Writes, in order,
each fenced on the row's live claim: ensure labels; create (≥ 120 s of lease
left; number and node id saved on the row before anything else); native
sub-issue of the epic; native blocked-by on the epic; the epic body's
`Blocked-by: <repo>#<N>` line (read, append if absent, PATCH, read back; at
most three writes); board card Todo + Priority; the record's `issue` under
`hold_claim` with the completion.

## Findings gate (plane → GitHub, sweep / synchronize / merge)

- Record `findings-gate:<repo lower>#<pr>`: `{epic, refs, unfiled, state, sha, version}`.
- Status `Autop / epic-findings` (`issues.status_context("epic-findings")`):
  `pending` "Waiting on N open finding(s): <refs>[, k being filed]" (≤ 140),
  `success` "Findings closed".
- Comment: `release_status` action with marker `<!-- autop:epic-findings -->`
  and the body: pending → "**Findings open.** Finalize of this epic
  reproduced defects in this repository that are filed as bugs under the
  epic. This release PR must not merge until they are closed: - [ ] <ref> …
  Until then `Autop / epic-findings` stays pending and Autop will not merge
  this PR."; success → "**Findings closed.** Every finding bug of this epic
  in this repository is closed, so `Autop / epic-findings` is now success.
  The usual review and merge rules still apply."
- Which PRs: every `(epic card, repo, pr, head)` of `deploy_gate.candidates`
  and `release_candidates`. Refs: the epic's findings record entries whose
  `repo` is the PR's repository and whose issue is `None` (counted as
  "being filed") or whose live state is `OPEN`. Any entry with an issue whose
  state is unknown this sweep → the gate is left unchanged.
- `targetmerge.consider`: `wait:epic-findings-pending` when the record is
  `pending`, right after the deploy-gate check.
