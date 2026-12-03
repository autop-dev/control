# Document-review validation: subscription rotation feasibility

These are manual acceptance tests of the delivered report, not live provider/CLI tests. Output under review: `docs/research/subscription-rotation-feasibility.md`. Reviewer records PASS/FAIL with a report section reference for each; any failure requires a documentation fix before publication.

| Named test | Scenario | Pass condition |
| --- | --- | --- |
| R1_provider_permission_scope | 1 / FR-001 | Exactly Claude and Codex have dated permission verdicts and applicable official evidence; ownership, technical login support and quota-extension permission are distinguished. |
| R2_missing_evidence_fails_closed | 2 / FR-002 | Missing/conflicting/non-specific evidence yields Unverified/no-go with exact unsent questions; no provider reply is required for story completion. |
| R3_technical_risk_labels | 3 / FR-003 | All six named technical areas have documented/inferred/untested labels, provenance and proposed pass/fail checks; no checks are falsely reported as executed. |
| R4_supported_alternatives | 4 / FR-004 | At least one officially supported exhaustion alternative per provider has a citation, plan qualification and tradeoff; no purchase or unsupported pooling recommendation. |
| R5_documentation_boundary | 5 / FR-005 | Diff changes prose documentation only and report explicitly records zero live/credential/message/runtime/activation actions; no secret/account data appears. |
| R6_separate_implementation_gate | 6 / FR-006 | Per-provider planning go/no-go names remaining blockers, the provisional ownership assumption, and separate implementation-spec/security approval. |

After the complete report and self-review fixes, run the full control gates from AGENTS.md: `python3 -m unittest discover -s tests -v`; `bash -n` on every tracked shell script; CI-pinned ShellCheck 0.11.0 with `shellcheck -S warning` on every tracked shell script; input hash verification; `git diff --check`. Record timings in the report or PR. Dispatched jobs wrap commands with `autop-tool-output` and keep progress output visible. Do not add new automated tests for this prose-only story or run provider probes to satisfy a review test.
