# Contributing to gamekit

gamekit is used like any third-party library: games pin a released version, and changes reach it
through pull requests that the maintainer (Alex) reviews.

## The flow

1. **Open an issue** describing the bug or the feature, and which game needs it.
2. **Open a pull request** from your fork (teammates aren't added as collaborators, see `docs/branch-protection.md`). Include tests and a line under
   `## [Unreleased]` in `CHANGELOG.md`. CI must pass: tests on Python 3.12 and 3.14, and the
   `vermin` check.
3. **Review.** The maintainer merges, asks for changes, or declines things that are too specific to
   one game. That's normal: it's what keeps the library useful for every game.
4. **Release.** The maintainer moves the Unreleased entries under a new version, bumps `version` in
   `pyproject.toml`, and tags it `vX.Y.Z`.
5. **Upgrade a game** with a pull request in the game's repo that changes the pinned tag in its
   `requirements.txt`.

## Need a fix during a jam?

Don't edit the installed library. Work around it in the game: subclass the class, override the
method, or copy the function into the game for now. Then open the issue or pull request, so the
fix comes back in the next release.

## Rules for library code

- **Python 3.12 compatible.** Web builds run on pygbag's CPython 3.12. CI checks it with
  `vermin --target=3.12- --violations --eval-annotations --no-tips src/`.
- **Nothing game-specific.** No asset names, no game classes, no gameplay constants. Things a game
  must provide (sounds, fonts, colors) come from `Core.theme` or from arguments.
- **No dependency passing.** Read shared state from `Core`, like games do with `Ref`.
- **Tests run headless.** Set `SDL_VIDEODRIVER=dummy` and `SDL_AUDIODRIVER=dummy` (the test suite does it for you).

## Versions

While on `0.x`: a minor bump (`0.2.0`) may change behavior, a patch bump (`0.1.1`) only fixes bugs.

## Local setup

```bash
python -m venv .venv
.venv/bin/pip install -e ".[grid,dev]"
.venv/bin/pytest
```
