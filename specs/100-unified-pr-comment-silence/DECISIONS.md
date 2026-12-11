# Decisions: 100 unified PR comment silence

## U100-1 (2026-12-11): pull requests skip the native-parent hold

The unified-comment guard does not read a native parent for a pull-request
target. GitHub pull requests cannot be native sub-issues, and before atc #15
the same read returned 404 ("no parent") for every pull request. Since #15 the
read uses an issues-only credential that GitHub refuses on pull requests, which
made every unified request on a pull request loop silently.

Rejected: minting the relationship credential with `pull_requests: read` as
well. It widens a credential spec 096 deliberately limited, to keep a read that
can never find a parent.

## U100-2 (2026-12-11): unavailable validation is answered after 30 minutes

Operator decision. A unified request whose policy cannot be read keeps the
30-second retries for 30 minutes from its creation, then is refused with the
existing `policy_unavailable` reply, once.

Rejected: an immediate "still checking" notice with unbounded retries (noise on
every transient GitHub error, and still no end state); a 5-minute bound (too
short to ride out a GitHub incident or a plane release).

## U100-3 (2026-12-11): only the source read's 404 supersedes

A 404 means "the request's source is gone" only when it comes from reading the
source comment or review. Any other 404 during validation is "policy
unavailable" and falls under U100-2. The spec 096 hidden-parent refusal keeps
its current result.

Rejected: keeping every 404 as superseded (a silent end for unrelated reads).
