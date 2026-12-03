# Quickstart: verifying feature 014

```bash
cd atc
python3.13 -m venv .venv && .venv/bin/pip install -q -r requirements.txt -r requirements-dev.txt
docker compose -f deploy/compose.yml --env-file deploy/.env --profile dev up -d postgres-dev
.venv/bin/ruff format --check . && .venv/bin/ruff check .
.venv/bin/pytest -v
```

Manual check of the contract with a throwaway configuration in the console's project settings:

```json
"automerge": {
  "target": [
    {"base": "main", "repos": ["atc", "web"], "bot_reviewer_approve_needed": true,
     "human_reviewer_approve_needed": true, "human_reviewer": "example-user"},
    {"base": "main", "bot_reviewer_approve_needed": true},
    {"base": "epic/*", "bot_reviewer_approve_needed": true}
  ],
  "restricted_paths": {"*": [".env*", "deploy/**"], "atc": ["db/migrations/**"]}
}
```

Expected: no parser problems; a landing PR into `main` merges on bot approval alone; an atc PR into `main` waits for `example-user`; a migration change restricts only atc PRs.
