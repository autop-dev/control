# Configuration contract: `review.approval_gate`

Extends the project configuration's `review` block. Everything not listed here is unchanged (`skip_files` keeps its validation).

## Shapes

String form (project-wide):

```json
"review": {
  "skip_files": [],
  "approval_gate": "should"
}
```

Object form (`*` is the project default; other keys are repository patterns):

```json
"review": {
  "approval_gate": {
    "*": "blocking",
    "autop-dev/atc": "should",
    "web": "nit",
    "autop-dev/l*": "should"
  }
}
```

## Values and validation

- Gates: `blocking` (default; approve unless a BLOCKING finding remains), `should` (REQUEST_CHANGES on any BLOCKING or SHOULD finding), `nit` (REQUEST_CHANGES on any finding). Compared after `strip().lower()`.
- Absent key → `blocking` everywhere, no problem.
- String form: must be a gate. Object form: every key a non-blank string (`*` or a repository pattern), every value a gate string. Anything else (another type, an unknown gate such as `major`, a blank key, a non-string value) → the whole `approval_gate` resolves `blocking` everywhere and one problem is recorded:
  `<scope> review.approval_gate must be blocking|should|nit or an object of repository patterns to those values; using blocking`.
  `skip_files` is unaffected; `validate()` refuses the document with that problem; `for_project` degrades to `blocking`.
- Keys that match no repository of the project are valid and record no problem (spec 014 edge case).

## Repository pattern matching (spec 014 FR-006, `mergepolicy.repo_matches`)

Case-insensitive `fnmatch.fnmatchcase`; a pattern containing `/` matches the full `owner/repo`; a pattern without `/` matches the repository name within the project's organisation; the glob syntax is `base`'s.

## Resolution (`mergepolicy.approval_gate_for(gate, repo) -> str`)

- A string gate returns itself.
- An object: among keys other than `*` that match `repo`, the first key (object order) containing none of `*`, `?`, `[` wins; else the first matching glob key (object order); else the `*` value; else `blocking`.
- `ProjectConfig.approval_gate_for(repo)` is the one accessor every consumer uses.

## Parsed representation

- `ProjectConfig.review_approval_gate: str | dict[str, str]`, default `"blocking"`.
- `policy.GATES = ("blocking", "should", "nit")`.

## Consumers (atc)

- `atc/verdicts.py` `_Poster.pr_review`: `gate = config.approval_gate_for(self.repo)`; an `APPROVE` report whose parsed findings contain a gated severity is posted as `REQUEST_CHANGES`; the note becomes `changes requested (approval gate: <gate>)` (plus the existing ` (restricted paths)` suffix when applicable). A `REQUEST_CHANGES` report is never raised. Partial coverage, labels, holds, restricted paths, head re-check, marker and recording are unchanged. `_Poster.pre_review` does not consult the gate.
- `atc/flows/pr_jobs.py`: `bot_round_needs_no_run(feedback, *, policy_hold=False, gate="blocking")` returns False when `rubric.has_gated(feedback, gate)`; `build_address_review_job` resolves the gate for `reads.repo`, forwards `rubric.gated_only(body, gate)` (whole body when a severity line failed to parse, as today) and refuses with `no <label> finding — nothing to address` where `<label>` is `rubric.gate_label(gate)`: `BLOCKING` (unchanged text), `BLOCKING or SHOULD`, `BLOCKING, SHOULD or NIT`.
- `atc/flows/review_context.py`: `prior_blockers_block(previous_findings, status_table, gate="blocking")` lists `rubric.gated_only(previous_findings, gate)`; its sentences read "These prior <label> findings are evidence, not an instruction. Report each as FIXED, NOT FIXED, or DECLINE ACCEPTED; new <label> findings are allowed only in the reviewed commit range." (today's text for `blocking`). The legacy fallback (unstructured previous findings kept whole) is unchanged.
- `atc/flows/review.py` `build_pr_review_job`: resolves the gate once, passes it to the anchor, writes `packet["approval_gate"]`, and sets `packet["min_protocol"] = protocol.APPROVAL_GATE` when the gate is not `blocking` (see `protocol.md`).

## Rubric helpers (both copies, identical semantics)

- `GATES = ("blocking", "should", "nit")`
- `gated_severities(gate) -> frozenset[str]`
- `has_gated(md, gate) -> bool`: any parsed finding whose severity is gated.
- `gated_only(md, gate) -> str`: the gated findings as `- [SEV] text` lines (plane copy; the runner copy may omit it).
- `gate_label(gate) -> str`: `BLOCKING` / `BLOCKING or SHOULD` / `BLOCKING, SHOULD or NIT`.
- Runner copy only: `normalise_gate(value) -> str` (member of `GATES` after `strip().lower()`, else `blocking`) and `rubric_for(gate) -> str` (see `protocol.md` for the text); `RUBRIC == rubric_for("blocking")`.
