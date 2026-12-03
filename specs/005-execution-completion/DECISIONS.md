# Execution completion decisions

## 2026-10-02 — Bound inputs and correct completion at flow boundaries

Use optional explicitly declared small UTF-8 inputs from the same pinned control commit, with strict hash/path/size staging, rather than granting product jobs broader repository access or building a binary asset service. Use protocol 7 only after the existing paired protocol-6 work (`autop-dev/atc#6`, `autop-dev/runner#1`) lands; record both as US1 blockers, retaining their actual capability rather than advertising an unimplemented version.

Use existing labels/native/body dependencies for human handoffs and check them before recovery/ready mutations. Correct prompt omissions and plane ownership; reject a broad new agent-result format and title/free-text inference. Change existing paused implement settlement to a blocked human handoff, with WIP retained, instead of completed publication.

Treat ci_fix run.ok as process evidence only: submission success also requires exact changed remote-head proof; submitted work is CI-unverified. Reject the preserved core behavior that calls CLI success green regardless of progress. Keep other flow semantics, counters, fencing and cancellation. These deliberate corrections supersede that narrow ported behavior; no architecture invariant changes.

## Implementation records transferred from ATC PR #27

The following I001–I007 records were authored on 2026-10-05 in the product repository while implementing the old US1 pin. They are preserved here verbatim as evidence, then superseded where necessary by I008 below. They are decision history, not permission to deploy an incomplete epic or retain an oversized cross-repo story.


### 2026-10-05 — I001: declared inputs negotiate protocol 11, not 7

The pinned plan (written against ATC `bedb798`) gives the declared-input
packet protocol 7 above a reserved 6. On this branch's base the range is
already 1–9: 6 is `implementation_blocked` (C9), 7 the Codex retro (C11), 8 is
reserved by spec 004's service information (PR #16, merged into
`epic/004-job-detail-insight`, not yet on this base) and 9 local pre-review
(C12). `main` (both repos) has since given 10 to draft-first publication
(C15, `DRAFT_FIRST`), not yet merged into this epic. Reusing 7 or 10 would let
a runner that stages only the four documents claim a declared-input job. The
closest faithful reading is the next version free everywhere:
`PROTOCOL_MAX = 11`, `SPEC_INPUTS = 11`, and `packet.min_protocol =
max(existing minimum, 11)` when the feature has a manifest. 8 and 10 stay
reserved and unclaimed here; every earlier constant is kept. The spec's
"reserved 6 / MAX 7" maps to "reserved 8 and 10 / MAX 11". When the epic
merges `main`, `DRAFT_FIRST = 10` slots into the reserved number with no
renumbering. Rejected: renumbering existing versions (live runners negotiate
them). Posted on the issue as a spec deviation.

### 2026-10-05 — I002: this job delivers the ATC half only

As for #12 (C001), the job's credential cannot reach `autop-dev/runner`
(`git ls-remote` and `gh api repos/autop-dev/runner` both answer not found;
`gh api installation/repositories` lists only `autop-dev/atc` — the per-job
token is narrowed to the worked repository, D33, whatever the App's install).
Delivered: T001, the ATC part of T003, T004, the ATC part of T006 and T007.
Not delivered, tracked by human task #26: T002, T005, the runner parts of T003
and T006 (runner protocol mirror, `test_intake_requires_self_contained_private_inputs`
and the public `autop-add-issue` skill from `autop-dev/skills`). The plane half is safe alone: a
legacy feature (no `inputs.json`) builds the same packet as before, and a
declared-input job is offered only to protocol-11 runners, so no current
runner (MAX 9 on this epic, 10 on `main`) claims it; it waits in the queue
with "a runner at protocol 11 or later" as its reason. This breaks the "both
repos in one change set" rule for one version: the plane advertises 11 before
any runner does, which is harmless under highest-common negotiation. Release
order: this plane first (compatible with every runner), then the runner
advertising 11. The task's `test_declared_input_jobs_require_protocol_7` is
named `..._protocol_11` here for the same reason as I001.

### 2026-10-05 — I003: rules the plan leaves to the implementation

- `inputs.json` must have exactly the keys `version` (the integer 1, not a
  boolean) and `files` (a nonempty list of at most 16 objects with exactly
  `path` and `sha256`). Extra keys are a schema error.
- A manifest that repeats a JSON key is refused (`json` would keep the last
  one silently; a reader may see the first).
- Paths are also refused when they contain a control, format (bidi override)
  or line/paragraph-separator, private-use or unassigned character (Unicode
  Cc/Cf/Zl/Zp/Co/Cn), a lone surrogate, a component over 255 UTF-8 bytes (the
  runner disk's NAME_MAX) or a `.git` component in any case (a staged
  directory must not become a repository), and duplicates
  are compared canonical-caseless (NFD, case-folded, NFD) and as
  file-versus-directory (`inputs/a` with `inputs/a/b.svg`), so every accepted
  set stages to distinct files on a normalisation- or case-insensitive runner
  disk (APFS). Folding can refuse two names that differ only by folding (`ß`,
  `ss`): fail closed.
- A declared file containing NUL is refused: it is valid UTF-8, but the packet
  is `jsonb`, which cannot hold U+0000, and the job insert would fail.
- The 256 KiB total counts the declared files, not the manifest. Every read
  is bounded: `GitHubClient.get_capped` streams the raw body and stops one
  byte past the cap (16 KiB manifest; per file 64 KiB or what the 256 KiB
  total still allows, if less), so an oversized file is refused without being
  downloaded, and a whole set reads at most the total plus a few bytes.
- Documents and inputs share one contents URL encoding (`quote(path,
  safe="/")`), so a feature directory with `%`, `?` or a space names the same
  directory for `spec.md` and `inputs.json`. For ordinary paths the request is
  byte-for-byte unchanged; a `Spec:` path holding a literal percent-escape
  (`my%20x`) now names that literal directory rather than its decoding.
- A confirmed 404 of `inputs.json` is legacy mode; a 404 of a declared file is
  "missing at the pin"; any other 4xx is "`<path>` is unreadable (status)"; a
  429 (mapped in `queries.repo_bytes`), a 5xx or a transport failure raises,
  so no job is created and a later tick builds it. A 403 (forbidden or a secondary rate limit, which the client
  cannot tell apart) stays a spec error, as it already is for `spec.md`.
- The exact-SHA credential recovery (`recover=`, D78) does not read inputs at
  all and keeps its own minimum: it starts no agent and stages nothing.
- A `Spec:` path with an empty, `.` or `..` segment is a spec error. It was
  read as is before; the request URL resolves `..` past `contents/`, so
  `specs/x/../../../../<repo>/contents/...` read another repository of the
  organisation with the ATC token. Now that the feature directory also
  locates `inputs.json` and the declared files, it must be a plain path. The
  shared contents-URL builder refuses such a path too (`queries.plain_path`),
  whoever the caller. `get_capped` asks for identity encoding and refuses
  (as a `GitHubError`, not an outage) a body the server compressed anyway,
  so the cap is never measured after inflation.
- The review anchor (`review.py`) does not read inputs: `resolve_spec` reads
  them only with `with_inputs=True` (implement), so a bad manifest cannot
  unanchor a review.

### 2026-10-05 — I004: review findings left as they are

- The plane advertises 11 without the runner mirror (I002).
- Every `build_job` rereads the manifest and declared files (up to 17 reads),
  also when the job already exists, as it rereads the four documents. Inputs
  are immutable at a pin, so a cache keyed by (repo, SHA, feature) is the
  natural follow-up if rate limits show it; it is not needed for correctness.
- Implement jobs queued by an earlier plane carry no inputs and no protocol
  gate, and idempotency keeps them. No feature declares inputs before this
  release (the intake rule ships with the runner half, #26), so none exists.
- `get_capped` bounds bytes, not wall time: like every other GitHub read it
  has the client's 20 s per-read timeout, so a body trickling in tiny pieces
  could hold a build longer. GitHub is the trusted transport here.
- `repo_file` keeps its own `request` (any refusal is None, text decode);
  only the URL builder is shared with the capped `repo_bytes`.
- A declared path that is a symlink in the control repo is served by the
  contents API as its target. Not refused: the manifest, the symlink and the
  target are all committed by control-repo writers at the pin, and the hash
  pins the bytes, so it grants nothing a copy would not. The runner's own
  staging refuses symlinks on its disk (#26).
- A 429 or 5xx on an input read escapes `build_job` as `GitHubUnavailable`,
  which the sweep does not catch per pick; the same already holds for the
  issue and the four documents, and a crashed sweep is retried after its
  lease. A 403 secondary rate limit stays a spec error (the client does not
  read rate-limit headers); a token mint refused mid-build reads as an
  unreadable input, as it already reads as an unreachable `spec.md`.
- With `PROTOCOL_MAX = 11`, a runner from `main` (MAX 10, draft-first) now
  negotiates 10 with this epic's plane, which reserves but does not implement
  10 — as this base already reserves 8 under MAX 9. The epic plane is never
  deployed on its own (D90 deploys `main`); the epic's final release merges
  `main`, where 10 is implemented.
- A declared path that is a directory at the pin answers a JSON listing and
  is refused as a sha256 mismatch, not as "not a file": fail-closed, and the
  path is named.
- Diagnostics name declared paths, as the plan requires; the paths are
  control-repo content, written by the same people who write the spec.
- `packet.min_protocol` for configured pre-review still overwrites an earlier
  minimum (`RECOVER` with `LOCAL_PRE_REVIEW`); that predates this story. The
  inputs gate itself takes the maximum.

### 2026-10-05 — I005: the ATC half's production line count

Added plus deleted nonblank production lines, without comments and
docstrings, against `epic/005-execution-completion`: `flows/spec_inputs.py`
119, `flows/implement.py` 44, `github/queries.py` 36, `github/client.py` 43,
`protocol.py` 3. That is 245 in total, against an ATC share of the plan's
estimate of about 103–153.
- `implement.py` is over its 12–22 because of the reader closure, its error
  mapping and the plain-path guard.
- `queries.py` is over its 12–22 because of the shared URL builder, its
  dot-segment guard and the 429 mapping.
- `client.py` is not in the plan: the streaming `get_capped` is what makes
  the read actually bounded, as T004 requires.
- `spec_inputs.py` is over its 75–105 because of the review-driven name
  hardening (I003).

That leaves 55 lines for the runner half (#26) under the story's 300
combined bound, below its plan estimate of 78–146. So the combined bound is
not credible as pinned. As the issue's size budget says, the runner half is
re-pinned or split there (its own child story with its own bound), not
compressed to fit.

### 2026-10-05 — I006: final review findings left as they are

- A spec-unresolvable escalation keeps the core's fixed reason text. The
  precise, bounded `spec_error` stays in the job's packet and in the runner's
  report shown on the job detail.
- A declared-input packet carries up to ~272 KiB of text, as the plan
  requires (`spec.files`). Claim polls and the console job list read it while
  such a job waits for a protocol-11 runner. The volume is bounded by the
  limits.
- A P0 webhook builds the implement job synchronously, now with up to 17
  more capped reads. This is the existing intake design.
- `.gitattributes` and `.gitignore` names are allowed. Under the excluded
  `.autop/spec/` they apply only to that subtree.
- Uppercase hex digests are refused: the plan specifies lowercase.

### 2026-10-05 — I007: a gated declared-input job holds its slot while it waits

`/code-review high` noted that a queued declared-input job, unclaimable until
a protocol-11 runner exists, still counts against `max_agents`
(`sweep.slots()`) and holds its epic's lock (`sweep.working()`). That is the
existing rule for every `packet.min_protocol` job (a pre-review job waiting
for a protocol-9 runner behaves the same), and the pending queue names the
reason ("a runner at protocol 11 or later"). Not changed here: the sweep's
slot rule is outside this story. It makes the release order binding: the
runner half (#26) ships before any feature declares inputs. Nothing declares
them before then, because the intake readiness rule that writes `inputs.json`
ships with that same runner half. Until then a job built from a hand-written
manifest waits visibly and can be cancelled from the console.

## 2026-10-05 — I008: split and re-pin declared inputs by repository

Resolve ATC #26 and PR #27 by preserving US1's existing anchor for ATC-only delivery, leaving US2/US3 and their anchors/tasks unchanged, and adding one runner-only US4 for strict validation, safe installation, execution integration, protocol mirror and bundled intake readiness. US4 is blocked by ATC #10. Each child has a credible <=300 added+deleted nonblank production-line bound and <=12 tasks. ATC PR #27 measured 245 lines, leaving only 55 for the old combined runner share. Reject widening the repository-scoped job token, publishing runner code from an ATC-only job or compressing safety code to pretend partial delivery satisfies the old pin.

Initially considered separate pure-validator and staging stories; reject that extra split after implementation inspection measured validator 126 and descriptor-safe staging 90, with complete replacement/integration/protocol/CI changes credibly bounded at 239–293. One companion runner issue/PR now covers an independently verifiable complete outcome, matching the operator’s requested repair. The unpublished provisional extra story never acquired a public pin or issue; existing US1/US2/US3 anchors remain intact.

Protocol 11 replaces old protocol 7;6/7/9 have current meanings, 8/10 retain service-info/draft-first assignments. Remove obsolete protocol 6 prerequisite links. US1+US4 are one coordinated epic change set; final release integrates both consumers and preserves actual earlier handlers from its release/main bases. Highest-common negotiation permits compatible plane-first release, but operational manifests wait for an upgraded runner because gated jobs hold slots/epic locks (I007). Reject renumbering or deploying the isolated epic without its required handlers. Active upgrades and other restricted runtime actions keep existing operator boundaries.

Expanded packets require exactly four core string docs plus manifest/declarations. Legacy mode fills absent cores with empty bytes but refuses unknown keys/non-string/invalid UTF-8/NUL. Declared caps stay explicit; core size behavior stays unchanged. Validation is pure; installation owns full-set replacement, descriptor-safe parent/symlink/special-file checks and rollback. Any validation/write/install/rollback failure prevents agent/publication; failed rollback retains the backup for recovery. Reject silently discarding undeclared paths or launching against intermediate/partial sets.

Both CI workflows previously selected only main-target PRs. US1 and US4 include two added+deleted production YAML lines each to admit `epic/**` PR CI while preserving main push/deployment conditions. Reject skipping remote CI for the required integration branch.

Move only I001–I007 from ATC’s product decision log into this control feature; preserve unrelated decisions. Re-pin every affected issue/PR to the newly published control commit, including the epic, unchanged stories and human tracking issue. GitHub writes use the operator-approved resolution, with no redundant intake confirmation.
