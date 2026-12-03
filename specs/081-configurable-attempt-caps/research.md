# Research: The per-head pre-review and review attempt caps become project limits

Inspected atc `main` at `8e99882fe3075c587cb368dd99c6a197886c4a54`.

## R1 — Extend `LIMIT_DEFAULTS`; no validator change

- **Decision**: add the three keys to `LIMIT_DEFAULTS` in `atc/projectconfig/policy.py`. `limits()` iterates the table for known keys, reports unknown keys against it, and defaults an absent key silently and a `null` or invalid value with `limits.<key> must be an integer 1-50; using <default>`; `ProjectConfig.limits`, `limits_of()` and the API payload copy the whole dict.
- **Rationale**: every spec 068 behaviour (validation, 422, payload, `_help`) then covers the new keys with no new code path, which is what FR-002 and FR-005 require.
- **Alternatives considered**: a separate `attempts` block (a second validator and a second payload field for the same concept); per-key range or default tables (all six share 1–50; defaults differ only by value).

## R2 — Constants stay as aliases

- **Decision**: `MAX_PRE_REVIEW_ATTEMPTS` and `MAX_REVIEW_ATTEMPTS` (outcomes) and `MAX_REVIEW_ATTEMPTS` (review_context) alias `LIMIT_DEFAULTS["pre_review_attempts"]`, `["review_attempts"]` and `["reviewer_rounds"]`.
- **Rationale**: spec 068 R1; `tests/test_comment_review.py` and other tests import the constants; the import direction (flows → projectconfig) holds.
- **Alternatives considered**: deleting the constants (touches tests for no behavioural gain).

## R3 — Where each site reads the project's value

- **Decision**: `gates._pre_review` uses the `limits` that `gates.check` already passes; `comment_review._preserve_terminal_and_caps` uses the `limits` it already computes; `outcomes.review_key` reads `limits_of(job.config)` (raw config on `Job`); `review.build_pr_review_job` reads `config.limits` from the `ProjectConfig` it already parsed; both `comment_guard` sites call `limits_of(project.config)` on the project they already hold.
- **Rationale**: no site needs a new query or a full parse it does not already do (spec 068 decision "the gate reads the block with `limits_of`").
- **Alternatives considered**: threading a `limits` argument through `review_key`'s callers (`outcomes_pr.py` uses only the key, so changing the signature touches an unrelated caller).

## R4 — Two different `MAX_REVIEW_ATTEMPTS`

- **Decision**: two keys. `review_attempts` = coder `address_review` rounds on a bot review (counter `review:<repo>#<n>`); `reviewer_rounds` = Reviewer App reviews already on the PR (`reviewer_review_count`).
- **Rationale**: same name, different counters and different consequences (needs-human escalation vs. a refusal waiting for a forced re-review); the operator chose to expose both separately.
- **Alternatives considered**: one shared key (raising coder retries would silently raise automatic review rounds).
