# Decisions: 077 pre-review oversized files

## D1 — Pre-review reviews around an oversized file and may approve (2026-11-16)

**Decision:** when a non-excluded file's patch exceeds the single-file chunk
limit, pre-review reviews every other file, tells the reviewer the file is
absent, reports it, and an approval moves the draft to Ready with a PR
comment naming the file and its exact-path `review.skip_files` glob.

**Why:** `example-co/api#928` stalled on a 220 KB regenerated `admin.pb.go`;
pre-review returned `fail_open` before any call, retried the same head and
held the draft telling the operator to push a commit, which cannot help.
Pre-review is a readiness gate, not approval: the final review still refuses
to approve partial coverage, so nothing unreviewed can merge through Autop.

**Rejected:** holding the draft with `needs-human` after reviewing the rest
(the operator then has two steps to release a draft the final review gates
anyway); failing fast with guidance only (no review of the rest, the coder
gets no findings). Operator chose in chat, 2026-11-16.

## D2 — Optional wire fields, protocol 30 without a claim gate (2026-11-16)

**Decision:** `skip_files` on pre-review packets and `unreviewed_oversized` on
verdict reports are optional; both repositories raise `PROTOCOL_MAX` to 30
and no packet sets `min_protocol` for them.

**Why:** an old runner ignoring `skip_files` and failing on an oversized file
is today's behaviour; an old plane ignoring the report field marks the draft
ready without the comment, and the final review names the file. Gating
claims would stall every pre-review on customers' older runners.

**Rejected:** `min_protocol = 30` on every pre-review packet (stalls pre-review
until each runner upgrades); a single cross-repo story (the job token is per
repository).
