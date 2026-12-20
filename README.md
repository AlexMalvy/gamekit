# gamekit

The shared foundation of pygame-ce games: app loop, scenes, inputs, saving, menus and more. It was extracted from Ping, Crusader's Wrath and Unbroken so new games, including game jams, start from one maintained base instead of a cleaned-up copy of the last project.

For a ready-to-run starting point, use [gamekit-template](https://github.com/AlexMalvy/gamekit-template).

## Install

Pin a released version in your game's `requirements.txt`:

```
gamekit @ git+https://github.com/AlexMalvy/gamekit@v0.1.0
```

Add `[grid]` (`gamekit[grid] @ git+...`) if you use pathfinding.

## A minimal game

```python
import asyncio

import pygame

from gamekit import Action, AppConfig, Controls, Core, Scene, run_async


class GameControls(Controls):
    left = Action("Left", {"azerty": pygame.K_q, "qwerty": pygame.K_a}, fixed=(pygame.K_LEFT,), mode="hold")
    right = Action("Right", {"azerty": pygame.K_d, "qwerty": pygame.K_d}, fixed=(pygame.K_RIGHT,), mode="hold")


class Ref(Core):
    # Game fields go here; engine fields (screen, inputs, deltatime...) come from Core
    player: pygame.FRect = None
    # Type-only: tells your editor which controls the game has (typos get flagged)
    inputs: GameControls


class Game(Scene):
    def reset(self):
        Ref.player = pygame.FRect(100, 100, 40, 40)

    def update(self):
        Ref.player.x += (Ref.inputs.right - Ref.inputs.left) * 300 * Ref.deltatime
        if Ref.inputs.escape:
            Ref.manager.switch("quit")

    def draw(self):
        Ref.screen.fill("black")
        pygame.draw.rect(Ref.screen, "gold", Ref.player)


def setup():
    Ref.manager.register("game", Game())


asyncio.run(run_async(AppConfig("My Game", "MyGame", GameControls, first_scene="game", resolution=(960, 540)), setup))
```

`Ref` works like the `Ref` class in existing games, with one guardrail: a game can't give a `Core`
field a value of its own (it raises at startup), and `Ref.screen = ...` updates `Core.screen`, which
the library reads. A bare annotation of a `Core` field is allowed, to give your editor its real type:
`inputs: GameControls`, `assets: "Assets"`.

Besides your actions, every `Controls` has built-ins: `escape`, `enter`, `debug` (F3),
`toggle_fullscreen` (F11 / Alt+Enter), `left_click`, `left_held` and `right_click`. A UI element that
handled a click can hide it from the rest of the frame with `Ref.inputs.left_click = False` (same for
`right_click`), so a click on a button doesn't also act on the game behind it.

## What's inside

**Core**

| Module | What it does |
|---|---|
| `gamekit.core` | `Core` shared state |
| `gamekit.app` | `AppConfig`, `run_async`, `run`: startup and main loop (desktop and pygbag) |
| `gamekit.scenes` | `Scene`, `SceneManager` (`register`, `switch`, `previous`) |
| `gamekit.inputs` | `Controls`, `Action`: typed press/hold actions, AZERTY/QWERTY, rebinding |
| `gamekit.display` | Fixed render resolution, scaled fullscreen (F11 / Alt+Enter) |
| `gamekit.audio`, `gamekit.assets` | Volumes; `load_image`, `load_sheet`, `load_sound`, `load_font` |
| `gamekit.save` | Settings saved for you; `read_json` / `write_json` for your own files |
| `gamekit.text`, `gamekit.theme`, `gamekit.scaling` | Text cache, UI look and sounds, world scale |
| `gamekit.camera` | World ↔ screen conversion, follow, free scroll |

**Optional**

| Module | What it does |
|---|---|
| `gamekit.ui.widgets`, `gamekit.ui.layout` | Button, toggle, slider, tabs; layout helpers |
| `gamekit.ui.settings` | Drop-in settings scene (fullscreen, controls, audio) |
| `gamekit.ui.typewriter` | Text that types itself out |
| `gamekit.debug` | F3 frame profiler |
| `gamekit.animation`, `gamekit.timers` | Sprite animation, cooldowns with charges |
| `gamekit.grid` | Positions, directions, grid queries; `gamekit.grid.path.find_path` with `[grid]` |

## Web builds (pygbag)

- **Python 3.12:** pygbag runs games in the browser on its own CPython 3.12, so gamekit only uses
  Python 3.12 features (CI enforces it). Keep your game code to 3.12 too if you ship to the web.
- **Import every third-party package your game uses in `main.py`, `pygame` included.** pygbag
  decides what to download by scanning only `main.py`'s imports, and gamekit's own `import pygame`
  isn't seen: without it, the browser gets an empty `pygame` module.
- **gamekit must be copied next to `main.py`**, since pygbag can't install it from GitHub; the
  template's `tools/build_web.py` does it for you.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) and [CHANGELOG.md](CHANGELOG.md). MIT licensed.
