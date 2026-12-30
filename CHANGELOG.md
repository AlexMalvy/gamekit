# Changelog

All notable changes to gamekit. Versions follow [semver](https://semver.org): while on `0.x`, a minor
bump (`0.2.0`) may change behavior and a patch bump (`0.1.1`) only fixes bugs.

## [Unreleased]

### Fixed

- `load_sound` now returns silent playback when the mixer is unavailable.
- Without an audio device, a game crashed from its second launch on (`pygame.error: mixer not
  initialized`), as soon as there were saved volumes to apply. Moving the volume sliders did the same.

## [0.4.0] - 2026-12-20

Input gaps found while moving Unbroken.

### Added

- `right_click` built-in: true on the frame the right mouse button goes down.
- Clicks can be consumed: `Ref.inputs.left_click = False` (or `right_click`) hides the click from the
  rest of the frame, so a UI element that handled it doesn't also trigger the game behind it. Only
  `False` is accepted.
- `find_path(..., blocked=cells)`: the cells that can't be crossed, as a collection (units' cells, say).

### Changed

- `Button` consumes the click it acts on. Before, a click on a menu's button that switched scenes
  (Back, say) also reached the scene that took over in the same frame.
- `right_click` is now a reserved name, so a game action can't be called that.
- `find_path` reuses one pathfinding grid per `Grid` between searches instead of rebuilding it each
  time: a search on a 100×100 map drops from about 20 ms to about 3 ms. Prefer `blocked` over
  `is_blocked` on big maps, since `is_blocked` is still asked of every cell.

## [0.3.0] - 2026-12-20

Editor typing for games, asked for while moving Crusader's Wrath. **Breaking:** controls are declared differently (see below).

### Changed
- **Controls are a class.** Declare `class GameControls(gamekit.Controls)` with one `Action` per attribute, and pass `AppConfig(controls=GameControls)` instead of `actions=[...]`. `Action(label, keys, *, fixed, mode)` takes its name from the attribute (before: `Action(name, label, keys, ...)`). `Inputs` is now `Controls`.
- `Ref.inputs.<action>` is typed `bool` and the built-ins (`escape`, `enter`...) are typed properties. Editors autocomplete the game's actions and flag misspelled ones (with `inputs: "GameControls"` annotated in the game's `Ref`).
- `pressed`, `held`, `key_for` and `activate_input_setter` accept the `Action` (`held(GameControls.up)`) as well as its name.

### Added
- A game's `Ref` can re-annotate a `Core` field without a value to narrow its type, e.g. `assets: "Assets"`. Writes still go to `Core`; giving it a value still raises.
- `py.typed`: type checkers use gamekit's own type hints.
- Engine fields on `Core` (`screen`, `manager`, `audio`...) are typed without `| None`: they're always set before the game's code runs, so editors no longer warn on every `Ref.screen.blit(...)`.

## [0.2.1] - 2026-12-20

### Fixed
- `Typewriter` ignored a rect given with a width but zero height (a zero-height pygame rect is falsy), so the text was drawn at the top-left of the screen without wrapping.
- `Typewriter` without a width: its outline no longer wraps the last word onto a second line.

## [0.2.0] - 2026-12-20

Found while moving Crusader's Wrath onto gamekit.

### Added
- `Inputs.pressed(name)` and `Inputs.held(name)`: read any action either way, whatever its declared mode (e.g. jump on press normally, fly while held during a skill).
- `Button(hover_sound=..., click_sound=...)` overrides the theme's sounds for one button.

### Changed
- A `hold` action stays held until all of its keys are up (before, releasing any one of them released the action).

## [0.1.1] - 2026-12-20

### Fixed
- Saved settings are now loaded before the game's `setup()`, so the settings scene's volume sliders show the saved volumes instead of 100% after a restart (dragging them used to overwrite the saved value).

## [0.1.0] - 2026-12-20

First release, extracted from Ping, Crusader's Wrath and Unbroken.

### Core
- `Core` shared state, subclassed by each game as `Ref(Core)`, with writes routed to the class that declares the field.
- `AppConfig` and `run_async` / `run`: startup and the async main loop (desktop and pygbag).
- Scenes: `Scene` and a registry-based `SceneManager` that remembers the previous scene.
- `Display`: fixed render resolution, scaled fullscreen, F11 / Alt+Enter.
- `Inputs`: declared actions (`press` / `hold`), AZERTY/QWERTY presets, rebinding with key swapping (fixed and built-in keys are refused).
- `SceneManager.switch(name, reset=False)` resumes a scene as it was.
- `Audio` volumes and asset loaders (`load_image`, `load_sheet`, `load_sound`, `load_font`).
- Saves: versioned JSON settings (volumes, keybindings, fullscreen), crash-safe writes, browser localStorage on web.
- `render_text` cache, `Theme`, world-scale helpers, `Camera` with world/screen conversion.

### Optional
- UI: `Button`, `ToggleButton`, `Slider`, `TabBar`, layout helpers, `Typewriter`, drop-in `SettingsScene`.
- `FrameProfiler` (F3), `Animation`, `Cooldown`, camera follow / free scroll.
- Grid tools: `Position`, `Direction`, `Grid`; A* `find_path` with the `grid` extra.
