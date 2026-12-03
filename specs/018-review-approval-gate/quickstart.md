# Quickstart: verifying feature 018

```bash
cd atc
python3.13 -m venv .venv && .venv/bin/pip install -q -r requirements.txt -r requirements-dev.txt
docker compose -f deploy/compose.yml --env-file deploy/.env --profile dev up -d postgres-dev
.venv/bin/ruff format --check . && .venv/bin/ruff check .
.venv/bin/pytest -v

cd ../runner
python3.13 -m venv .venv && .venv/bin/pip install -q -e ".[dev]"
.venv/bin/ruff format --check . && .venv/bin/ruff check .
.venv/bin/pytest -v
.venv/bin/autop --version   # prints protocol 1..13 once US2 is merged
```

Manual check of the contract with a throwaway configuration in the console's project settings:

```json
"review": {
  "skip_files": [],
  "approval_gate": {"*": "blocking", "atc": "should", "web": "nit"}
}
```

Expected: no parser problems; a landing PR whose review lists only SHOULD findings is approved as today; an atc PR with a SHOULD finding gets `REQUEST_CHANGES` and an address_review run that forwards that finding; a web PR with a NIT finding gets `REQUEST_CHANGES`; the job's note reads `changes requested (approval gate: should)` / `(approval gate: nit)`. With `"approval_gate": "major"` the console refuses the save with `review.approval_gate must be blocking|should|nit …`.

Rollout check: with atc at protocol 13 and a runner still at 12, a default-gate review runs; an atc review waits and the pending-queue explanation names "a runner at protocol 13 or later (upgrade autop)".
