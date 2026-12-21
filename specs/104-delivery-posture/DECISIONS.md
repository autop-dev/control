# Decisions: 104 delivery posture

## 2026-12-21 — owner decisions (asked in the authoring session)

1. **Stored per repository in the project profile.** Rejected: one
   project-wide file (cannot tell an enterprise API from a fast-moving
   landing site in the same project); a field in the console's project
   configuration (needs plane, console and protocol changes, and the CLI
   skill could not read it without a new API).
2. **Presets plus the person's own guidance.** Rejected: presets only (no
   room for project specifics such as "never alter the billing tables
   without a dry run"); free text only (quality depends on what the person
   writes, and the two authoring surfaces could not share fixed rules).
3. **A piece of work may choose another mode**, asked in the survey with the
   profile's mode as the default. Rejected: profile only (an experiment in a
   careful product, or a feature the team is sure of, would need a profile
   edit and a pull request each time).
4. **Spec authoring only in this version.** Rejected: also injecting the
   posture into implement and review prompts (plane and protocol change; the
   pinned spec already carries the consequences to both).

## 2026-12-21 — author decisions

5. **Three modes named `careful`, `lean`, `fast`.** They map to the three
   situations the owner described: an established product in production, an
   unproven feature built as a basic slice first, a startup shipping large
   features. Rejected: `enterprise`/`startup` (they describe a company, not
   how to change a repository, and an experiment happens in both).
6. **Two refinements only: `data_changes` and `rollout`.** The owner named
   database changes and staged deployment. Rejected: a feature-flag key (a
   repository either has a switch mechanism or not; the staged rule uses the
   existing one and never invents one; anything else is guidance text).
7. **The per-work choice changes the mode only.** Data changes and rollout
   stay the repository's. Rejected: overriding everything per work (a
   careful repository's additive-only rule protects running data; relaxing
   it should be a visible profile change).
8. **The most cautious recorded mode is the default across repositories**,
   and a shared contract follows the strictest refinement. Rejected: asking
   every time without a default; taking the source-of-truth repository's.
9. **No mode relaxes the sizing gate or any existing gate.** "Fast" means
   the whole scope at once in parallel stories, not bigger stories.
   Rejected: a larger line limit under fast (the limit exists for review
   quality and job deadlines, which the posture does not change).
10. **Optional block inside `profile: 1`, no version 2.** The format already
    says unknown keys are ignored and additions never rename or remove keys;
    a version bump would make every current reader treat new profiles as
    absent.
11. **Guidance lives in a prose section, not front matter**, so it can hold
    ordinary sentences; the front matter keeps enumeration words only.
    Guidance is treated as data: it adds constraints and cannot override an
    authoring rule.
12. **The rules' text is one contract file carried verbatim** by the skill's
    reference and the runner's prompt, with a literal copy in each
    repository's test. Rejected: a paraphrase per surface (the two would
    drift; neither repository can read the other in CI).
13. **The posture line is recorded in spec.md only.** Issue bodies gain no
    section and no machine line; the plane parses nothing new.
14. **Feature number 104.** `specs/103-forge-seam/` exists uncommitted in
    the control checkout from another session and was left untouched; the
    spec-kit helper was not run so that its `.specify/feature.json`
    selection stays as that session left it.
