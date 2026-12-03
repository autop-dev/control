# Decisions: Fallback-runtime claims

## 2026-11-10 — No built-in default fallback; only `fallback_profiles` counts (operator)

The project's configured chain is the only source of fallbacks; `fallback_profiles: []` keeps the core's meaning "no fallback"; no `builtin_fallback` key, no reserved profile names, no change to the resolver, `flow_route` or the starter. Rejected (the authoring proposal): a built-in default on the other implement provider for every dispatched flow when the explicit chain is empty, with `[]` re-read as "none listed" and a new opt-out key — the operator wants fallbacks to be an explicit project choice, and the semantics change to `[]` would have altered every starter-created project's routing silently.

## 2026-11-10 — Plane-side runner selection is the fix; no runner-side error-pattern fallbacks (operator)

A job whose primary runtime no online capable runner offers goes to a runner offering a configured fallback's runtime, in fallback order. Because jobs then only reach runners that offer the runtime, a missing CLI is not a case to detect; the runner only skips chain entries it does not offer (`runner_runtimes`). Rejected (the authoring proposal): runner-side classification of `spawn_failed` "binary not found" and model-rejection evidence (`not_found_error … model`, `unsupported model`) as fallback triggers — new exhaustion-adjacent patterns on untrusted CLI wording for cases the plane rule removes; a rejected model on a runner that does offer the runtime fails the job as today (next entry).

## 2026-11-10 — Runtime is the matching unit, not the model (assumption, Q1)

Runners advertise `runtimes_ready` (`claude`, `codex`, `gemini`, `kimi`), never models; the plane cannot know which models a login can use. "No runner with the model defined as primary" is implemented as "no online capable runner offers the primary runtime". Rejected: a per-runner model inventory (new probe, capability field and protocol step).

## 2026-11-10 — "No runner offers the primary" = no online capable runner; a busy one still blocks (assumption, Q2)

Online = registered, not revoked, not draining, seen within the console's window (`2 × runner_claim_wait_seconds + 15`, now `store.runners.online_window`); capable = the job's repository and the runtime in the stored capability. A busy online primary runner is a runner with the primary, so the job waits for it as today; an offline one cannot take the job and does not block. Rejected: a queue-age threshold (a second knob; switches providers while a primary runner is merely busy); counting offline registered runners (waits for a machine that is off).

## 2026-11-10 — Fallback order is enforced at claim (assumption, Q3)

A runner offering fallback *i* claims only when no online capable runner offers the primary or any fallback before *i* (`WITH ORDINALITY` over `packet.route.fallbacks`). Among runners offering the same entry the first claim wins — claims are runner-initiated long-polls; the plane admits or refuses, it does not pick. Rejected: "any configured fallback, first come" (ignores the configured order).

## 2026-11-10 — `runtime_unavailable` opens no circuit (assumption, Q4)

It is a fact about one runner; the runner records it on the attempt (`provider_attempts[].reason`) and reports no `provider_exhausted`. Rejected: a circuit (would hide the route from runners that do offer it).

## 2026-11-10 — Protocol 27 on both sides; `FALLBACK_CLAIM = 27` gates the plane path (assumption, Q5)

26 is spec 060's (runner main, atc epic branch). The claim's fallback path and the additive `runner_runtimes` key are one protocol step; the gate is on the negotiated version, so a runner below 27 never receives a packet whose primary it cannot run. Rejected: reusing 26 on atc (two meanings for one number); no bump (an older runner would spawn the missing primary and fail).

## 2026-11-10 — `runner_runtimes` is stamped by the plane at claim (assumption, Q6)

The stored capability (policy ∩ reported, minus failed logins) is authoritative and the plane already stamps `open_circuits` at claim (D33). Rejected: the runner reading its own configured `runtimes` (`RuntimeSettings` plumbing; would re-run a primary whose login failed and hit the auth fault the plane already knows about).

## 2026-11-10 — `pre_review`/`fix_route` same-lease conditions are out of scope (assumption, Q7)

A `pre_review` job still requires its fix route's primary on the claiming runner. Rejected: extending the rule to those routes now (three more predicates for a path with no reported case).

## 2026-11-10 — The claim reads fallbacks from the packet; no new column

`packet.route.fallbacks[*].provider` in JSONB inside the existing single claim statement. Rejected: a `jobs.fallback_runtimes` column (migration, backfill of queued jobs, a second place to keep in sync).

## 2026-11-10 — The console shows the configured chain, display only, no marker (operator)

`codex · gpt-6-astra → claude · opus` in the Flows panel; there are no built-ins to mark; no editing. Rejected: no console change (an owner would not see where a job goes when no runner offers the primary).

## 2026-11-10 — One epic in `autop-dev/atc`, three stories, no blockers

atc (claim, stamp, queue, protocol), runner (skip, protocol), web (panel) share the `runner_runtimes` key, protocol 27 and the `runtime_unavailable` reason; the skill's rule makes two or more stories an epic. Integration branch `epic/065-fallback-routes` in atc, runner and web; any release order is safe (plan.md §Rollout). Rejected: three plain issues (shared wire contract across three repositories); merging the runner story into the atc story (a job token covers one repository).
