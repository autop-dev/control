# Quickstart: verifying feature 017

```bash
cd atc
python3.13 -m venv .venv && .venv/bin/pip install -q -r requirements.txt -r requirements-dev.txt
docker run -d --rm --name atc-test-pg -e POSTGRES_USER=atc -e POSTGRES_PASSWORD=atc \
  -e POSTGRES_DB=atc_test -p 127.0.0.1:5434:5432 postgres:17 -c max_connections=200
.venv/bin/ruff format --check . && .venv/bin/ruff check .
ATC_TEST_DATABASE_URL=postgresql://atc:atc@127.0.0.1:5434/atc_test .venv/bin/pytest -v
```

Manual check against a local plane: dispatch a `pre_review` on a coder draft whose reviewer returns `REQUEST_CHANGES`. Expected after the run: the console's job detail shows state `succeeded` with the status note `pre-review requested changes; still draft` (or the repair-pushed / repair-declined note), the attempt badge is `succeeded`, the PR is still a draft without the `autop` label, and the `pre_review` commit status on the reviewed head is `failure` (or `pending` after a pushed repair). A reviewer crash or an incomplete repair still shows `failed`.
