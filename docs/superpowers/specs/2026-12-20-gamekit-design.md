# gamekit — design

*2026-12-20 · Alex (decisions) · drafted with Claude*

## 1. Intent

Alex makes pygame-ce games, mostly game jams, solo or in a team (about six developers at the last jam). Today every new project starts by cloning the last one, `git init`, committing everything, then deleting assets and game logic and repurposing the rest. Each project improves the shared foundation in its own copy, so the copies drift apart and improvements get lost or re-done.

**gamekit** is an external Python library holding that foundation, plus a **project template** that replaces clone-and-clean. Two motivations, both from Alex:

- Reuse: start any game, jam or longer project, from one maintained base, and keep old games working.
- Realistic practice: Alex's jam teammates, who can be several developers, treat jams as training for real development work, so the library is consumed like a real third-party dependency: pinned versions, only Alex merges, contributions through pull requests that Alex can filter in or out.

## 2. Source projects

All three are Alex's, on GitHub under `AlexMalvy/` and on his machine under `Desktop/Pygame/`.

| Project | Folder / repo | Dates | Notes |
|---|---|---|---|
| Ping | `Ping` | Apr 2026, 2-day jam | Started from scratch. Ancestor of Crusader's Wrath. |
| Crusader's Wrath | `Dodge_Remake` | Oct–Nov 2026 | First commit = Ping's code. The most mature version of nearly every reusable piece. Desktop (PyInstaller) **and web (pygbag)** builds. |
| Unbroken | `Unbroken` | Jan–Mar 2026 | Separate line, turn-based tactics prototype. Source of grid tools and the free-scrolling camera. |

Unless stated otherwise below, extract from **Crusader's Wrath** (`Dodge_Remake/code/`).

## 3. Goals, non-goals, anti-goals

**Goals**
- A `gamekit` package containing the Core and Optional features listed in §5, decoupled from any specific game.
- A `gamekit-template` repo for starting new games, using gamekit.
- A repo set up like a real maintained dependency (§8).

**Non-goals (for now)**
- Migrating Crusader's Wrath or Unbroken onto gamekit. That's a follow-up. The design should keep it cheap (§4.1 keeps existing `Ref.x` code working), but it isn't part of this work.
- Game-specific systems (§5.3).
- Publishing to PyPI. Install from GitHub tags; PyPI can come later.
- An editor, ECS or any large framework abstraction.

**Anti-goals: things that would make this a failure even if it technically works**
- The library imports, names or assumes anything from a particular game.
- Dependency injection or passing context objects through call chains. Alex explicitly rejects it as too heavy for game code.
- Breaking pygbag web builds.
- Writing a game with gamekit feeling heavier than today's `Ref` style.

## 4. Decisions

### 4.1 Shared state: `Ref` inherits from `gamekit.Core` (chosen)

The library defines `class Core` with class attributes for engine-level things only: `screen`, `display`, `clock`, `deltatime`, `running`, `inputs`, `mouse`, `audio`, `assets`, `manager`, `camera`, fonts, `theme`, `world_scale`, `debug`.

*Builder call:* `settings` and `ui` are deliberately **not** on `Core`. Games already use `Ref.settings` (gameplay constants) and `Ref.ui` (their HUD) for their own objects, and the library doesn't need either: persisted preferences live in `audio`, `inputs` and `display`, and layout helpers are plain functions. To catch accidental clashes, the metaclass raises an error at import time if a game's `Ref` declares a name that `Core` already defines.

Each game writes:

```python
class Ref(gamekit.Core):
    player: "Player" = None
    level: "Level" = None
```

and keeps writing `Ref.screen`, `Ref.inputs`, `Ref.player` exactly as today. Library code only ever reads and writes `Core.<field>`.

A metaclass on `Core` makes writes go to the class that defines the attribute: `Ref.screen = x` sets `Core.screen`, so the library sees it, while `Ref.player = p` sets `Ref.player`. Attributes defined nowhere are set on the class written to. Type hints must keep working in editors.

**Approaches considered**

| | Approach | Trade-off |
|---|---|---|
| A | Two globals: library `Core`, game `Ref` for game things only | No magic, but game code must remember which global holds what |
| **B** | **`Ref(Core)` + write-through metaclass** | **One name, type hints kept, existing code barely changes; one small piece of hidden cleverness** |
| C | Pass dependencies in where used | Most decoupled and testable, but it is the dependency passing Alex rejects, plus a large rewrite |

Alex chose B.

### 4.2 Game-specific resources: `Core.theme`

Library pieces that today reach into game assets, like the button's hover and click sounds (`Ref.assets.sfx_ui["move_bis"]`), fonts and colors, read them from a `Theme` set once at startup: fonts by role, UI sounds (hover, click, back), UI colors and border thickness. Every theme field has a working default, so a game with no theme runs: pygame's default font, no sounds, the current Crusader's Wrath colors.

### 4.3 Distribution: external package, pinned versions (chosen)

- `gamekit` lives in its own public GitHub repo, `AlexMalvy/gamekit`, MIT license. Only Alex can merge to `main`, enforced with branch protection.
- Games pin an exact tag: `gamekit @ git+https://github.com/AlexMalvy/gamekit@vX.Y.Z` in `requirements.txt`. Teammates install it and never edit it.
- Contributions: issue or PR on the gamekit repo → Alex reviews (this is the filter) → merge → tag a release → PR in the game bumping the pin. Mid-jam, teammates work around problems in game code, for example by subclassing or overriding.
- Alex develops the library with an editable install in his own setup only. Games always run a released version, so old games never break.
- **Web builds:** pygbag can't install a private or git dependency, so the template's web build script copies the installed `gamekit` package (located via `importlib`), plus any pure-Python extras in use such as `pathfinding`, next to `main.py` in a build staging folder, then runs pygbag on that folder. The game's source tree stays clean.
- *Builder call:* pin a pygame-ce version that has wheels for both 3.12 and 3.14.
- Versioning: semver from `0.1.0`. While on `0.x`, a minor bump may change behavior and a patch bump is fixes only. `CHANGELOG.md` is updated in every PR.

**Approaches considered**

| | Approach | Trade-off |
|---|---|---|
| **A** | **Installed, pinned package, with a web vendoring script** | **Real-world dependency workflow and PR filtering; mid-jam library fixes go through a release** |
| B | Copy in each game via `git subtree` | Frictionless for jams, but anyone edits the library in place, which is the opposite of the training goal |
| C | Git submodule | Fiddly clones, poor pygbag behavior |

Alex first leaned towards B, then chose A once the team-training goal and the need to filter contributions came up.

### 4.4 Python versions

- **The library must stay compatible with Python 3.12 syntax and standard library**, because pygbag runs games on its own CPython 3.12 (3.13 is only a transition build). CI enforces this (§8).
- CI also tests on 3.14, Alex's target desktop version. Upgrading his desktop setup to 3.14 is separate from this work.

### 4.5 World scale kept

`world_scale` (render at a reduced resolution and scale every spatial constant to match) stays in the library as a performance fallback. Today it lives in Crusader's Wrath's `Settings.apply_world_scale` and `scale_thickness`. In gamekit it's a core value, set from the app config, with a helper to scale lengths and thicknesses. Game constants that depend on it stay in the game.

## 5. Scope

### 5.1 Core: always available
| # | Feature | Source | Notes |
|---|---|---|---|
| 1 | App startup and main loop | CW `main.py` | async loop (pygbag), `IS_WEB`, web mixer buffer, delta time, FPS cap, profiler hooks, settings saved on quit. The game provides a config (title, app/save name, base resolution, FPS, world scale), its theme, its setup and its first scene. |
| 2 | Scenes | CW `scenes/manager.py`, `state.py` | Base scene with `update / draw / reset / leave`; a manager the game registers scenes with (no hardcoded list); `switch(name)`; `"quit"`. Cancels any key rebinding on switch, as today. |
| 3 | Display | CW `display.py` | Fixed render resolution, SCALED fullscreen, toggle, web-safe. |
| 4 | Inputs | CW `inputs.py` | See §6.1. |
| 5 | Saving | CW `save.py` | Versioned JSON, atomic write, desktop pref path from the app name, browser `localStorage` on web, validation helpers. The library saves and loads its own settings: volumes, keybindings, fullscreen. Games add their own data, such as progress, through the same read/write helpers. See §6.2. |
| 6 | Asset helpers | CW `assets_constant.py` | `load_image`, `load_sheet` (scale, flip, frame count/width, RLE), `load_sound` (registers base volume), font loading. Which assets to load stays in the game. |
| 7 | Audio | CW `audio.py` | Music and SFX volume multiplied with per-track and per-sound base volume. |
| 8 | Text | CW `Ui.render_text` | Cached rendering with outline and wraplength. |
| 9 | Camera, base | CW/Ping/Unbroken `camera.py` | `offset(rect)` world→screen, `convert(rect)` screen→world. |
| 10 | World scale | CW `settings.py` | §4.5. |

### 5.2 Optional: opt in per game (still in the one package)
| # | Feature | Source | Notes |
|---|---|---|---|
| 11 | Widgets: Button, ToggleButton, Slider, TabBar | CW `components/` | Read the theme instead of game assets. |
| 12 | Settings scene | CW `scenes/settings.py`, `scenes/panels/` | Drop-in scene with General (fullscreen), Audio and Keybindings tabs, built from the Panel layout helpers. Games can add their own panels and tabs. *Builder call:* Back returns to the scene it was opened from, instead of the hardcoded `"main_menu"`. |
| 13 | Layout helpers | CW `Ui` static methods | Row layout with filler gaps, align/center, screen-center, border, title. |
| 14 | Typewriter text | CW `components/floating_text.py` | Typing speed, timeout, skip, complete. |
| 15 | F3 frame profiler | CW `frame_profiler.py` | |
| 16 | Camera behaviors | Ping (follow), Unbroken (free scroll) | Follow a target with optional bounds clamp; scroll with directional input and screen edges within bounds. |
| 17 | Sprite animation | CW `Unit.draw`, `_variant` cache | Frame list + frame time, looping or one-shot (with a "finished" signal), flipped/transformed frames cached. Not tied to any Unit class. |
| 18 | Grid tools | Unbroken `map.py`, `position.py` | `Position`, grid ↔ pixel, radius and line queries, `Direction` with rotations, A* path. Pathfinding needs the `pathfinding` package, so it's an extra: `gamekit[grid]`. Nothing else in gamekit may need it. |
| 19 | Cooldown helper | CW `skill.py` | Cooldown with charges and active duration, ticked with delta time. The skills stay in the games. |

### 5.3 Too specific: stays in games
- Crusader's Wrath: player, enemies and enemy manager, allies, health packs, skills, level/lava/backgrounds, arena, HUD, oracle dialogs, progress, the content of the intro/controls/end scenes, gameplay constants, the `Unit` class.
- Unbroken: battle manager, squads and orders, saved actions, unit AI, skill range/AoE, Cleave, its UI.
- Ping: pulse, tag, player, enemies.
- `Ref.units()` and similar game queries.

## 6. Notable details

### 6.1 Inputs
Today's `Inputs` hardcodes its actions (`left`, `space`, `action`, ...) plus a Crusader's Wrath rule (`vertical_move`). In gamekit:
- The game declares its actions at startup: name, display label (shown in the Keybindings panel), one rebindable key with a default per layout preset (AZERTY, QWERTY), extra fixed keys that aren't rebindable (arrows), and **mode**: `press` (true only on the frame it's pressed, like today's `space`) or `hold` (true while held, like today's `left`).
- Game code reads actions as attributes, `Ref.inputs.jump`, the same style as today.
- Built-in and not rebindable: quit, Escape, Enter, F11 / Alt+Enter fullscreen, F3 debug, left click / left held, mouse position into `Core.mouse`.
- Rebinding mode, cancelling it, and layout presets keep their current behavior, including "while rebinding, a key press only goes to the rebind".
- Keybindings are saved by key name, as today.
- `vertical_move` is not in the library; a game can get the same behavior by declaring those actions as `press`.

### 6.2 Saving
- The app name for the save folder comes from the app config. Today it's hardcoded as `"CrusadersWrath"`.
- Library settings (volumes, keybindings, fullscreen) are saved under their own keys with their own version. Game settings and progress use the same helpers in their own files, or a game section of the settings file. The builder chooses which.
- Display settings still load before the window is created.

## 7. Project template (`gamekit-template`)
A GitHub template repository that gives a running game on day one:
- `main.py` with config, theme, actions and scene registration; a main menu → game → settings flow using gamekit widgets and the settings scene; a placeholder game scene.
- `requirements.txt` pinning the current gamekit release and pygame-ce.
- `.gitignore`, a PyInstaller spec, and the web build script from §4.3.
- An `assets/` folder layout and a short README: run, build desktop, build web, bump gamekit.

## 8. Repository setup (gamekit)
- `pyproject.toml` (pygame-ce dependency, `grid` extra), MIT `LICENSE`, `README.md`, `CHANGELOG.md`, PR template, `CONTRIBUTING.md` describing the issue → PR → release flow.
- Tests with pytest, running headless (`SDL_VIDEODRIVER=dummy`, `SDL_AUDIODRIVER=dummy`).
- GitHub Actions on every PR: tests on 3.12 and 3.14, plus a check that the code needs nothing newer than 3.12 (for example `vermin --target=3.12`).
- Branch protection on `main`: PR required, CI must pass. Alex sets this up on GitHub; the builder documents the exact settings.
- Release = git tag `vX.Y.Z` + changelog entry. First release `v0.1.0`.

## 9. Bootstrapping the first release
Alex decided this:
1. Alex creates the empty `AlexMalvy/gamekit` and `AlexMalvy/gamekit-template` repos on GitHub (public, MIT).
2. The builder pushes the complete first version of gamekit to a branch and opens a PR. Alex reviews, merges and tags `v0.1.0`.
3. The builder then pushes the template to a branch of `gamekit-template`, pinning `v0.1.0`, and opens a PR. Alex merges it and marks the repo as a GitHub template.
4. From then on, every change follows §4.3.

## 10. Done when
- `gamekit` v0.1.0 is tagged, CI is green, and every §5.1 and §5.2 item is present with tests where behavior is testable without a screen.
- A new game created from the template runs on desktop, builds with PyInstaller, and builds and runs with pygbag. The main menu, settings (rebinding, volumes, fullscreen) and saved settings all work.

## 11. Left to the builder
- Internal module and class names, file layout inside the package.
- Exact config/setup API shape for the app entry point, within §5.1 #1.
- How much behavior to cover with tests beyond "testable without a screen".
- Small cleanups while extracting (the `componants` typo, dead code) as long as behavior is preserved.
