# Decisions: Spec pin resolves against the project's control repo by id

## 2026-10-22 — The pin's authority is commit and path; the repository is project-scoped

The `Spec:` line's repository part duplicates what the project already fixes: exactly one control repository, in the organisation the project is bound to. The plane therefore accepts `Spec: @<sha>:<path>#user-story-<n>` and resolves it against the project's configured control repository, and treats a full `owner/repo@…` as an assertion: it matches when it names the control repository by its current name, or when a single read of the named repository with the plane's installation token yields GitHub's numeric repository id equal to `projects.control_repo_id`. Files are always read from the configured control repository under its current name, and the packet's `ref_line` is canonicalised to it.

This changes how the core's guard recognises the control repository, not the guard itself ("the spec is read only from the project's own control repo; any other repo is a `spec_error`, never a fetch" stays). The 27 shop-api issues pinned to the control repository's former owner before its transfer are the evidence that a name string is the wrong identity for a repository GitHub itself identifies by id.

Rejected:
- Storing the pin in a hidden HTML marker or a Projects v2 field instead of a visible body line: invisible and unreviewable for humans, and every existing issue would need migration.
- Following GitHub's redirect by name string (making the client follow 301s and comparing the landing name): a global client behaviour change for one read, and still a comparison of names, which a later rename would break again.
- Dropping the full form in favour of the short one: breaks every existing issue, the `autop issue add --spec` CLI and the console chat's filing, all of which write the full form.
- Rewriting existing issue bodies to the new name: a GitHub write per issue, racing with humans editing bodies, and the next transfer would need it again.

## 2026-10-22 — The repository read fails closed and never follows a redirect

`queries.repository_id` reads `GET /repos/{owner}/{repo}` with `ok=(200, 301)`: a 200 body's `id`, or the `/repositories/<id>` target of a 301, is the answer; a 404 means "not a repository this installation can see" and refuses with the existing message; a 200 or 301 without a parsable id, or any other refusal, is "could not verify" with the HTTP status; a GitHub outage propagates so the job is not built and the caller retries (the pattern the declared-inputs read already follows). The read happens only for a full form whose name differs from the control repository's current name, so the common cases (short form, current name) cost nothing. Rejected: caching the lookup across builds in `plane_facts` (a transfer changes the answer; a build already reads several files, one more request is not the cost), and treating any 301 as a match without reading its target (a redirect to a different repository would pass).

## 2026-10-22 — Callers pass the id explicitly

`resolve_spec` and `followup_spec` take `control_repo_id`, and every caller (implement build, the follow-up jobs' spec, the reviewer's anchor, the `address_issue_comment` builder, the post-release context) passes `project.control_repo_id`. A caller that passes none keeps today's name-only refusal, never a permissive default. Rejected: looking the id up from `github_repos` by the control repository's name inside `resolve_spec` (an indirection through a name that is exactly what this change stops trusting, and a second row with a stale name could answer).
