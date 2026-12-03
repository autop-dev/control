# Wire contract: `pr_review` packet `approval_gate` (protocol 13)

## Range

- `atc/atc/protocol.py`: `PROTOCOL_MAX = 13`; new constant `APPROVAL_GATE = 13` with the history line `# 13 — pr_review packets carry the repository's approval gate (control spec 018)`.
- `runner/autop_runner/protocol.py`: `PROTOCOL_MAX = 13` with the matching history line.
- Both change in the same epic; the atc story merges first (a plane at 13 negotiates 12 with a runner at 12).

## Packet (plane → runner)

```json
{
  "pr": {"number": 42, "head_sha": "…", "branch": "feat/x", "base": "main"},
  "pr_class": "feature",
  "files": ["…"], "anchors": ["…"], "skip_files": [], "limits": {"…": 0},
  "route": {"…": 0}, "prompt_append": "", "continuity": null,
  "approval_gate": "should",
  "min_protocol": 13
}
```

- `approval_gate`: string, one of `blocking` | `should` | `nit`; always present at 13.
- `min_protocol`: `13` only when `approval_gate` is not `blocking`; absent otherwise (default-gate reviews stay claimable by a protocol-12 runner, which ignores the unknown field).
- The terminal report (`detail.verdict`) is unchanged; the plane revalidates it against the gate.

## Runner behaviour

- `compute_verdict`: `gate = rubric.normalise_gate(packet.get("approval_gate"))`; an absent or unrecognised value is `blocking`.
- Every reviewer call passes `gate=gate`; `reviewer_prompt(context, kind="feature", append=…, gate=gate)` builds the head with `review_instructions(gate)`; the `kind="promotion"` and `kind="pre_review"` head texts are unchanged by the gate. The per-chunk check below and the plane's revalidation still apply to any parsed findings of a promotion review; pre_review never reaches `compute_verdict` with a gate.
- After each chunk's first-line verdict is parsed (including the reformat retry), `APPROVE` becomes `REQUEST_CHANGES` when `rubric.has_gated(body, gate)`; the sanitized body is appended as today, so the aggregation keeps it.

## Prompt text (`rubric_for(gate)`)

The rubric is today's text with two sentences parametrised by `L = gate_label(gate)`:

- `blocking` (byte-identical to today): "APPROVE when no BLOCKING finding remains; list SHOULD and NIT items for the human." … "The verdict is REQUEST_CHANGES if and only if at least one finding is BLOCKING."
- `should`: "APPROVE when no BLOCKING or SHOULD finding remains; list NIT items for the human." … "The verdict is REQUEST_CHANGES if and only if at least one finding is BLOCKING or SHOULD."
- `nit`: "APPROVE only when no finding remains." … "The verdict is REQUEST_CHANGES if and only if at least one finding is BLOCKING, SHOULD or NIT."

`review_instructions(gate)` likewise formats "report each prior BLOCKING finding as FIXED, NOT FIXED, or DECLINE ACCEPTED, and raise new BLOCKING findings only for lines changed" with `L` in both places (unchanged for `blocking`). The severity definitions, the finding line shape and every other sentence are unchanged. `PRE_REVIEW_INSTRUCTIONS` keeps `rubric.RUBRIC`.
