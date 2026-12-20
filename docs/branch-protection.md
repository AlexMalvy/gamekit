# Protecting `main` (only Alex merges)

`AlexMalvy/gamekit` is a personal-account repository. On those, every collaborator you add gets
write access, which includes merging pull requests (the Read/Triage roles exist only for
organization repos). So the rule that keeps merging to Alex is simple:

**Don't add jam teammates as collaborators.** The repo is public: teammates fork it and open pull
requests from their fork. Alex stays the only account with write access.

Then set a ruleset once, so `main` only changes through green pull requests, even for Alex:
**Settings → Rules → Rulesets → New branch ruleset**, target the default branch (`main`).

- **Restrict deletions:** on.
- **Block force pushes:** on.
- **Require a pull request before merging:** on, with **0 required approvals** (GitHub doesn't
  let you approve your own pull request, and Alex is the only merger anyway).
- **Require status checks to pass:** on, with these checks (they can be picked once CI has run on
  a pull request):
  - `test (3.12)`
  - `test (3.14)`
  - `vermin`
  - Turn on "Require branches to be up to date before merging".
- **Bypass list:** leave empty.

If gamekit ever moves to a GitHub organization, teammates can get the **Triage** role there
(manage issues and pull requests, no merging), and "Restrict who can push" becomes available.

Releases are tags (`vX.Y.Z`) that Alex creates after merging; see `CONTRIBUTING.md`.
