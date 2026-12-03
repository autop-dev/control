# Data model — 027 git commit identity

No new table or column. One new key in the existing `projects.config` JSONB,
one new plane setting, one new claim-reply field.

## `projects.config.git_identity` (optional)

```json
{ "git_identity": { "name": "Acme Autopilot", "email": "autopilot@acme.example" } }
```

| Field | Type | Rules |
|---|---|---|
| `name` | string | non-empty after trimming; no `\n` or `\r`; ≤ 100 characters |
| `email` | string | non-empty; exactly one `@` with non-empty sides; no whitespace or newline; ≤ 200 characters |

No other keys. Absence means "the Autop Coder bot". Validation problems are
reported as `config:git_identity …; ignored` messages by `parse` and refused
by `validate` (HTTP 422 from the project patch). Saving bumps
`config_version` like any other configuration change (existing behaviour).

## Plane setting `ATC_CODER_BOT_USER_ID`

Positive integer: the GitHub user id of the Coder App's bot account
(`334160847` for `autop-coder[bot]`). Required whenever the Coder App is
configured; missing → startup `ValueError` naming the variable. Held on
`AppSettings.bot_user_id` for the `coder` App only.

## Claim reply field `git_identity` (protocol ≥ 16)

```json
"git_identity": { "name": "autop-coder[bot]", "email": "334160847+autop-coder[bot]@users.noreply.github.com" }
```

Always present at protocol 16. Resolved at claim time:
configured pair if valid, else the bot identity from the Coder App's slug and
bot user id. Used by the runner for both author and committer. Not a secret;
not logged.

## Runner-side

No stored state. The four git environment variables exist only inside a
job's subprocess environment. The container layout loses `Spot.gitconfig`;
a leftover `<state>/gitconfig` from an earlier release is removed on the
next setup run.
