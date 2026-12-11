# Quickstart — validating 101 pre-review built-in review

## Automated (each story's PR)

- atc: `.venv/bin/pytest -v` with `ATC_TEST_DATABASE_URL` set; US1 scenarios
  cover save-time validation, the packet's route effort and missing cheap
  tier, and `min_protocol` 37.
- runner: `.venv/bin/pytest -v`; fake Claude and Codex CLIs assert argv for
  every effort, the switch, both built-in paths and every fallback.

## Manual, by the operator, after the runner and plane releases

1. Upgrade one runner to the release that advertises protocol 37
   (`autop runner status` shows the version).
2. In the console's project settings JSON, set
   `"agents": {"flows": {"pre_review": {"runtime": "claude", "model": "<not the implement model>", "effort": "high"}}}`.
3. Let Autop open a draft PR. In the job details of its pre-review, the
   outcome shows `pre_review.engine.path = "session"`, `effort = "high"`,
   `native = "high"` and the Claude CLI version.
4. Set `AUTOP_PRE_REVIEW_BUILTIN=0` in that runner's service environment,
   restart it, trigger another pre-review: `path = "custom"`,
   `reason = "disabled on runner"`. Remove the variable afterwards.
5. With a Codex pre-review route, a pre-review shows `path = "two_run"`; with
   `effort = "max"`, `native = "xhigh"`.

## SC-003 replay (before recommending the change broadly)

Pick 10–20 past drafts whose pre-review outcome and later review history are
known. For each, run the pre-review at its original head on both a runner with
`AUTOP_PRE_REVIEW_BUILTIN=0` and one without, and count BLOCKING findings
confirmed as real by the later history. Built-in should find at least as many.
