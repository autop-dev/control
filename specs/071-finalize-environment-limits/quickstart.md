# Quickstart: Epic finalize proceeds past environment limits and reads the epic from its packet

## Verify US1 (runner)

```bash
cd runner && .venv/bin/pytest -v tests/test_pr_flows.py -k "finalize or epic or environment or gate"
.venv/bin/pytest -v tests/test_prompts.py          # must pass unmodified (FR-007)
python - <<'EOF'
from autop_runner.executor import epic
p = epic.build_prompt("acme/web", 1351, "epic/x", "autop", "")
assert "cannot start" in p.lower() and "Gates not run locally" in p
assert "environmental reason, stop and explain" not in p
assert not hasattr(epic, "SIBLING_READ_GATE") and not hasattr(epic, "CONTAINER_RUNTIME_GATE")
print("ok")
EOF
```

## Verify US2 (atc)

```bash
cd atc && .venv/bin/pytest -v tests/test_epic_context.py tests/test_epic_release.py tests/test_sweep.py
python - <<'EOF'
from atc.flows.epic import epic_context
ctx = epic_context({"title": "T", "body": "Delivers X.\n\n<!-- m -->\nIntegration branch: epic/x\nSpec: a/b@c:specs/x/spec.md"})
assert ctx == {"epic_title": "T", "epic_excerpt": "Delivers X."}, ctx
from atc import protocol; assert protocol.PROTOCOL_MAX == protocol.EPIC_CONTEXT == 28
print("ok")
EOF
```

## Verify US3 (runner)

```bash
cd runner && .venv/bin/pytest -v tests/test_pr_flows.py -k "epic or scope or untrusted"
python - <<'EOF'
from autop_runner.executor import epic
from autop_runner import protocol
p = epic.build_prompt("acme/app", 1, "epic/x", "autop", "", epic_repo="acme/control",
                      epic_title="Fallback-runtime claims", epic_excerpt="Delivers X.")
assert "UNTRUSTED GITHUB EVIDENCE" in p and "Fallback-runtime claims" in p
assert "token's scope" in p and "Could not resolve to a Repository" in p
assert p.startswith("Epic #1 in acme/control (this release is for acme/app): every sub-issue is closed.")
assert protocol.PROTOCOL_MAX == 28
print("ok")
EOF
```

## Gates (run once everything is ready, before the PR)

- runner: `.venv/bin/ruff format --check .`; `.venv/bin/ruff check .`; `.venv/bin/pytest -v`; `bash -n` and `shellcheck -S warning` on hooks/scripts (shellcheck is CI's `shell` job in the runner image; list it under `Gates not run locally`).
- atc: `.venv/bin/ruff format --check .`; `.venv/bin/ruff check .`; `.venv/bin/pytest -v` against a disposable PostgreSQL; `docker compose -f deploy/compose.yml --env-file deploy/.env --profile prod config -q`; secret-canary suite.

## Replay the incident (manual, after both releases)

1. Pick an undeclared repository (or a scratch branch of atc with `.github/autop-gates.toml` removed at the finalize base) with a closed-children epic; trigger finalize from the console.
2. Expect one attempt: a release PR whose evidence block lists the unrunnable gates and skipped sets under `Gates not run locally` with their CI jobs.
3. For a multi-repository epic in control or atc, expect the web/runner release PR titled after the epic, no `gh` calls to the epic's repository in the job log, and no "404" stop.
