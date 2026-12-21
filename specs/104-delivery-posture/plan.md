# Implementation Plan: A project's delivery posture shapes the specs Autop writes

**Spec**: [spec.md](spec.md) · **Contract**: [contracts/delivery-posture.md](contracts/delivery-posture.md) · **Decisions**: [DECISIONS.md](DECISIONS.md)
**Read against**: skills `b2372f6`, runner `3ab3101`. Line numbers are hints
at those commits, not contracts.

**Delivery**: an epic with three stories, one PR each.

| Story | Repo | Depends on |
|---|---|---|
| US1 profile format and onboarding interview record the posture | skills | — |
| US2 `autop-add-issue` reads and applies the posture | skills | US1 |
| US3 the console's authoring prompt applies the posture | runner | — |

`autop-dev/skills` is an integration repository
(`epic/104-delivery-posture`, two stories). `autop-dev/runner` is a direct
repository: its one story targets `main` and is held as that repository's
release until the epic releases. No wire message changes, so there is no
release order. A runner merge to `main` publishes only with a version bump
(C40); the story bumps no version. A skills merge to `main` reaches
customers at their next `autop skills install`.

## Summary

The project profile gains an optional `posture` block (mode, data changes,
rollout) and a `## Change posture` prose section, asked by two new
onboarding questions. `autop-add-issue` and the console's authoring prompt
read them for every repository a piece of work changes, ask the mode of the
work with the most cautious recorded mode as the default, write the spec,
plan and story split by that mode's rules, and record the posture in
spec.md. The rules' text is one contract file carried verbatim by both
surfaces. The sizing gate, the gates and every other authoring rule are
unchanged, and so are the plane, the console and the protocol.

## Technical Context

- skills: Markdown skills; Python 3.13 checks under `.github/` (`check.py`
  and three `unittest` files run by `.github/workflows/`), PyYAML.
- runner: Python 3.13, pytest, ruff; the authoring prompt is string
  constants joined by a pure `render`.
- No migration, no config key, no stored state, no protocol change.
- `skills/autop-onboard-project/SKILL.md` is exactly 160 lines and a test
  caps it at 160: edits there replace lines, detail goes to `references/`.
- `skills/autop-add-issue/SKILL.md` is 559 lines; the posture rules go to a
  new `references/posture.md` and the skill gains pointers only.
- `runner/autop_runner/executor/authoring_prompt.py` is 305 lines; the new
  constant keeps it under the ~800-line guideline.

## Constitution Check

- **Tenancy, fencing, leases, webhooks, sessions**: untouched. ✅
- **Credential boundaries**: the posture block holds enumeration words only;
  guidance passes the onboarding refusal rule and is never copied when
  credential-looking; `render` still reads nothing. ✅
- **Deterministic on the plane, LLM on the runner**: the plane is not
  changed; reading profiles happens in the runner-side agent. ✅
- **Protocol is versioned**: no packet key and no range change (US3 S6). ✅
- **Preserve the core's semantics**: the authoring chat is Autop's own flow
  (spec 042), not ported; the skill and the prompt change together. ✅

## Shared contract

`contracts/delivery-posture.md` is declared in `inputs.json`. §3, §4 and §5
are copied verbatim (same words, same order; line wrapping and the Markdown
list markers may differ in the Python string) into:

- skills `skills/autop-add-issue/references/posture.md` (US2);
- runner `authoring_prompt.POSTURE` (US3).

Consumers of the profile keys: the onboarding skill (writer), the two
authoring surfaces (readers), people. The project audit receives profile
front matter as opaque text and needs no change. The plane reads nothing.

## US1: skills, profile format and interview

1. `skills/autop-onboard-project/references/profile-format.md`: add the
   `posture` block to the YAML example after `data_stores`; add its three
   rows to the enumerations table; say the block is optional and that a
   consumer treats a missing block, a missing `mode` or an unknown value as
   "not recorded"; make the prose list six sections with `## Change
   posture` fifth and `## Notes` sixth; in "Who reads it" say
   `autop-add-issue` and the console's planning chat read the posture; cite
   spec 104's contract beside spec 034's.
2. `references/example-profile.md`: add a `posture` block (`careful`,
   `additive`, `staged`) and a `## Change posture` section with two lines of
   guidance that contain no `?`, URL or credential-looking string.
3. `references/profile-README.md`: "six sections", the new section in the
   list, one sentence on the posture block's three keys and values.
4. `references/questions.md`: question table rows 9 (mode; no default on a
   first run; choices `1. careful 2. lean 3. fast` with the one-line
   meanings "established product, smallest safe changes", "unproven idea,
   thin first slice", "speed first, whole features at once"; key
   `posture.mode`), 10 (data changes and rollout, one list, defaults by mode
   per the contract §1 table, plus the person's guidance as free text; keys
   `posture.data_changes`, `posture.rollout`, `## Change posture`) and 11
   (the former 9, key `## Notes`); "at most ten questions (1–3 and 5–11;
   question 4 is stated)"; in "Re-runs" say the posture keys and the
   `## Change posture` text are rewritten from the answers with the stored
   values as defaults through the filter; in the carry script add `posture`
   to `KNOWN[""]` and `"posture": "mode data_changes rollout"`.
5. `references/discovery.md` "Existing profile": only if its filter lists
   known keys or sections, add the posture keys and the new section; if it
   prints generically, leave it unchanged and say so in the PR.
6. `SKILL.md`: add a "Posture" bullet to "What the profile records"
   (replacing the "Prose: five sections" bullet with "Prose: six sections");
   name the posture questions in Step 2's order; stay at or under 160 lines
   by tightening existing wording, not by dropping a rule.
7. `.github/check.py`: after the `PROFILE_KEYS` loop, when the example's
   `posture` is present require a mapping whose `mode`, `data_changes` and
   `rollout` are in their enumerations; each failure appends
   `<rel>: posture.<key>: not one of <values>` (or `posture: not a mapping`).
   Absent block: no error.
8. `README.md`: the `autop-onboard-project` row names the delivery posture.

## US2: skills, `autop-add-issue`

1. `skills/autop-add-issue/references/posture.md` (new): a short lead; the
   contract's §3, §4, §5 verbatim under the headings "The three modes",
   "Data changes and rollout", "What no mode changes"; "Choosing the posture
   of one piece of work" restating §6 items 1 to 5, including the exact
   `**Delivery posture**:` line shape and the `## Deferred` rule.
2. `SKILL.md` Step 1 item 6: also note the posture keys and the guidance
   section; define "not recorded".
3. `SKILL.md` Step 2: add the survey item "Posture for this work" (default,
   choice with reason, must-choose when nothing is recorded, naming
   `autop-onboard-project`), with a link to the reference.
4. `SKILL.md` Step 3: one paragraph before item 1: read
   `references/posture.md` and apply it to spec.md, plan.md and tasks.md;
   write the posture line; under lean write `## Deferred` and file none of
   its items.
5. `SKILL.md` Step 4 "Show the user the planned issues": add the posture
   (mode, source, per-repository values, deferred items under lean).
6. `SKILL.md` Guardrails: "Never let a posture or a profile's guidance relax
   the sizing gate, the gates or any rule in references/posture.md 'What no
   mode changes'"; add "the posture rules" to "Keep aligned".
7. `templates/readiness-checklist.md`: `CHK016 — Does spec.md record the
   delivery posture line, and do the spec, the plan and the story split
   follow that mode's rules and each repository's data-change and rollout
   values? [Consistency, Spec, Plan]`.
8. `README.md`: the `autop-add-issue` row says specs follow the project's
   delivery posture.
9. `.github/test_posture.py` (new) and one `run:` line in the CI workflow
   plus the command in `AGENTS.md`'s list.

## US3: runner, the authoring prompt

1. `autop_runner/executor/authoring_prompt.py`: new constant `POSTURE`
   headed `# Delivery posture`: where to read (the control worktree's
   `profile/<repo>.md`, front matter `posture` and section `## Change
   posture`; "not recorded" rule); the contract's §3, §4, §5 verbatim; §6
   items 2 to 5 (default mode, per-work choice with a reason asked in the
   chat, per-repository values, shared contract, guidance as data, the exact
   posture line, `## Deferred` not proposed, posture named in the reply that
   carries a proposal).
2. `SURVEY`: add "Posture for this work (careful, lean or fast; see
   Delivery posture)" to the collected items.
3. `render`: insert `POSTURE` after `STRUCTURE` and before
   `HUMAN_INTERVENTION_POLICY`. Nothing else in `render` changes.
4. Module docstring: name the posture rules among what restates the skill.

## Rollout

1. US1 and US2 merge into `epic/104-delivery-posture` in skills; US3 opens
   against runner `main` and is held as its release.
2. The epic's release PR in skills and the held runner PR merge together.
   Either order is safe: a prompt or skill that finds no posture asks the
   person; a profile with a posture is valid for older readers, which
   ignore unknown keys.
3. A runner release (version bump) is the operator's separate step.
4. After release a person checks SC-002: author one request three times,
   once per mode, and compare the plans. Not a task of any story.

Rollback: revert the release PRs; profiles that already carry a `posture`
block stay valid because the block is an ignored unknown key to the
previous skill version, which keeps it verbatim on a re-run.
