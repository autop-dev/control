# Decisions: Declared gates

## 2026-10-23 — Narrow 059 to declared gates; defer capabilities, routing and the sidecar

Operator chose "Advance 059" after the web#1351 analysis. P2 (gate declaration) and a narrowed P3 (one policy in every flow) solve the incidents that keep recurring; P1 (probed capabilities), P4 (capability routing, typed `capability_missing`) and P5 (container-runtime sidecar) add a wire change, a scheduler change and a sandbox widening for a benefit the declaration already captures for one-runner customers. Rejected: building P1–P5 together (three repositories' wire and scheduler changes before the first stalled epic is unblocked); P5 now (privileged DinD or a user-namespace profile is a security decision the operator has not taken).

## 2026-10-23 — The declaration is `.github/autop-gates.toml`

Neither side parses `AGENTS.md`, and front matter in a prose file breaks silently under edits; `.autop/` is the runner's worktree scratch; `.github/` sits next to the workflows that `ci_check` names refer to. TOML because both sides already have stdlib `tomllib` (runner R033). Rejected: `AGENTS.md` front matter (operator's option 1), `.autop/gates.yml` (scratch collision, YAML dependency).

## 2026-10-23 — Read the base branch's copy, never the head's

A job or PR must not be able to relax its own gates; a gate moved to `ci` takes effect after that change merges through review. Both the runner (`origin/<base>`) and the plane (`repo_file` at the base ref) read the tip of the base. Rejected: the worktree/head copy (self-relaxing), a plane-sent copy in the job packet (an extra wire field for the same bytes; the runner can read the base itself).

## 2026-10-23 — No declaration means today's behaviour, not a lighter default

Since C80 web CI runs no browser, so a default of "lint + unit locally, the rest in CI" would leave Playwright verified by nobody. Declaring is opt-in; R031/R037 stay in finalize for undeclared repositories. Rejected: a static+unit default (unverified gates), requiring a declaration at onboarding (blocks repositories that work today).

## 2026-10-23 — The plane verifies the declared check ran; reviewer timing unchanged

autop repositories have no branch protection (C80) and the plane reads no required-check settings, so "CI will run it" must be checked: `mergepolicy.evaluate` adds `declared-check-missing:<ci_check>` until the named check is present and successful on the head, `SKIPPED`/`NEUTRAL` counting as missing. A complete rollup with the check still absent escalates once per head. C15 stays: review is dispatched before CI, CI gates the merge. Rejected: trusting the PR body's `Gates not run locally` list (agent-written, not a check), reading branch protection (absent on autop repositories, customer-specific elsewhere), making the reviewer wait for CI (the operator's tension 5; it delays every review to cover what the merge guard already covers).

## 2026-10-23 — A `ci` gate is never a stop; a `local` gate that cannot run is

The declaration, not the agent, decides what is environmental. A local gate that cannot start means the declaration or the machine is wrong; stopping with a named gate (and the cap now quoting it) sends that to a human. Rejected: letting the agent reclassify a local gate as environmental (the improvisation 059 set out to remove).

## 2026-10-23 — US1 and US2 ship outside the epic

Quoting the last failure at every cap and preserving stopped work are independent of the declaration and are what made web#1351 opaque and fragile; holding them for the epic release delays the cheapest fixes. They are single-story features, each one PR to `main`. Rejected: putting them in the epic (delay), one cross-repo story (a job token covers one repository).

## 2026-10-23 — Two copies of the parser, one contract

atc and runner share no code by design (separate releases and trust). `contracts/gates-declaration.md` fixes rules and messages, and both repositories carry the same V1–V13 table. Rejected: a shared package (a third release train for 150 lines), having only the plane parse and send results to the runner (a wire change; the runner already reads the base).
