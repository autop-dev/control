# Quickstart: trying the feature locally (after the epic is integrated)

```sh
# plane + disposable database (atc checkout)
docker compose -f deploy/compose.yml --env-file deploy/.env --profile dev up -d postgres-dev
ATC_DATABASE_URL=postgresql://atc:atc@127.0.0.1:5433/atc ATC_SIGNUP_ALLOWLIST=example-user \
ATC_PUBLIC_URL=http://127.0.0.1:8000 ATC_WEB_ORIGIN=http://127.0.0.1:5173 \
  .venv/bin/uvicorn atc.app:app --host 127.0.0.1 --port 8000
```

OAuth cannot complete locally; `scripts/dev_session.py` seeds a signed-in tenant.
Seed it as `example-user` to see the Waitlist page, insert a `waitlist` row by SQL, and:

1. `GET /api/v1/me` → `platform_admin: true`; `GET /api/v1/admin/waitlist` lists the row.
2. `POST /api/v1/admin/waitlist/<id>/grant` (CSRF header from `/me`) → tenant created, row gone, `audit_log` has `waitlist.admitted`.
3. `GET /api/v1/workspaces/<ws>/projects/<p>/members` → the admitted account is a candidate; `POST` with its `github_user_id` → member.
4. Seed a second session for that tenant (`dev_session.py`) and read `/api/v1/me`: the owner's workspace appears with `role: member`; `/projects` lists only the project; `/runners` is 403; another project's id is 404.

Console: `cd web && VITE_API_URL=http://127.0.0.1:8000 npm run dev`; the Waitlist item appears for `example-user`, the Members section under the project's Settings, and the member's session shows the project tabs without Runners or Organisations.

Tests only need the fakes: atc `ATC_TEST_DATABASE_URL=… .venv/bin/pytest -v tests/test_project_members.py tests/test_admin_waitlist.py tests/test_member_api.py tests/test_project_members_api.py`; web `npm test -- admin-waitlist member-role project-members`.

## Attached member runner (after US8–US11)

1. As `carol` (member of A), enroll a runner in her own workspace (`autop runner setup`), policy repositories left empty.
2. On project A's About tab, "Attach a runner" → `macmini` → Attach: `POST /api/v1/workspaces/<example-user ws>/projects/A/runners {workspace_id: <carol ws>, runner_id}` → the owner's `/runners` now lists `carol/macmini` marked attached.
3. The runner's next register plans `prepare_repo` jobs for A's repositories in `example-user`'s workspace; it claims them with its own credential, clones with read-only tokens, then takes A's queued jobs and never B's. Job rows attribute `carol/macmini`.
4. Detach from the project page (owner or carol), or remove carol from the project: the shadow disappears and the runner goes back to idling in its own workspace.
