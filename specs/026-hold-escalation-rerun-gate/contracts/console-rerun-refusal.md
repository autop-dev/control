# Contract: implement build refusal for a held issue (US2)

`implement.build_job` raises `Rejected(reason)` before any packet is built. Existing callers already handle `Rejected`:

| Caller | Surface | Effect |
|---|---|---|
| `POST /api/v1/workspaces/{ws}/jobs/{id}/rerun` | console | HTTP 422 `{"detail": "<reason>"}`; no job row |
| board sweep pick (`sweep._job`) | sweep report | note `implement <n> refused: <reason>`; card already In Progress is left to the next sweep as today |
| intake P0 / question resume (`Work.job`) | intake notes | note `implement refused: <reason>` |

Reasons (exact prefixes; `#N`, `<label>`, `<ref>` substituted):

- `#N carries the <label> label — remove it and return the card to Todo before re-running` for `needs-human`, `human-task`, `blocked-on-question` (first match in that order).
- `#N belongs to human-task epic <ref> — no new implement run` for a root epic labelled `human-task`.
- `could not verify the holds on #N (issue unreadable); no new implement run` when the issue cannot be read.
- `could not verify the holds on #N (parent lookup failed); no new implement run` when the parent chain cannot be read.

Order of refusals in the builder: repo outside project → pending exact-SHA recovery → pull-request number → **holds (new)** → spec/epic resolution. Exact-SHA recovery builds skip the holds step.

Unchanged: idempotency key `implement:<repo_id>#<N>`, packet shape, `min_protocol`, the runner protocol and the console response for a successful re-run.
