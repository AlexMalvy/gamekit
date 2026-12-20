# Branch protection for `main`

Set this once on GitHub: **Settings → Branches → Add branch ruleset** (or classic "branch protection rule") for `main`.

- **Require a pull request before merging:** on.
  - Required approvals: 0 if only Alex merges; 1 if another maintainer joins later.
- **Require status checks to pass:** on, with these checks (they appear after CI has run once on a PR):
  - `test (3.12)`
  - `test (3.14)`
  - `vermin`
  - "Require branches to be up to date before merging": on.
- **Block force pushes:** on.
- **Restrict deletions:** on.
- **Restrict who can push / bypass list:** only Alex (`AlexMalvy`). Collaborators get **Read** or
  **Triage** access, so they can open issues and pull requests from forks but can't merge.

Releases are tags (`vX.Y.Z`) created by Alex after merging; see `CONTRIBUTING.md`.
