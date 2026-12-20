"""App startup and the main loop.

A game's main.py looks like this (pygbag needs the module-level asyncio.run):

    asyncio.run(gamekit.run_async(CONFIG, setup))
"""
import asyncio
from collections.abc import Callable
from dataclasses import dataclass

import pygame

from gamekit import save
from gamekit.audio import Audio
from gamekit.camera import Camera
from gamekit.core import Core
from gamekit.debug import FrameProfiler
from gamekit.display import Display
from gamekit.inputs import Controls
from gamekit.platform import IS_WEB
from gamekit.scenes import SceneManager
from gamekit.theme import Theme


@dataclass
class AppConfig:
    title: str
    # Names the save folder on desktop and prefixes saves in the browser; keep it stable
    app_name: str
    # The game's Controls subclass (not an instance): its actions are the game's controls
    controls: type[Controls]
    first_scene: str
    resolution: tuple[int, int] = (1920, 1080)
    fps: int = 60
    # Below 1, the game renders at a reduced resolution; see gamekit.scaling
    world_scale: float = 1.0
    profiler: bool = True


async def run_async(config: AppConfig, setup: Callable[[], None], *, max_frames: int | None = None) -> None:
    """Start the game: create the engine objects, call `setup()`, then run the loop.

    `setup()` loads the game's assets, may replace `Core.theme`, and registers its scenes.
    Saved settings (volumes, keybindings, fullscreen) are already applied when it runs.
    """
    if IS_WEB:
        # In the browser, SDL_mixer's audio callback is pumped from the same
        # single thread as rendering, so any frame hitch starves it and the
        # default (small) buffer underruns audibly. A bigger buffer trades a
        # little latency for a lot of tolerance to those hitches.
        pygame.mixer.pre_init(buffer=4096)
    pygame.init()

    Core.app_name = config.app_name
    # pygbag/Emscripten software-blits every pixel on the CPU, with no JIT, so a
    # full-size canvas is far more expensive there than natively. world_scale < 1
    # renders at a reduced resolution, with every spatial value scaled to match.
    Core.world_scale = config.world_scale

    Core.inputs = config.controls()
    width, height = config.resolution
    Core.display = Display((round(width * config.world_scale), round(height * config.world_scale)))
    # Before the screen exists, so the window opens directly in its saved mode
    save.load_display_settings()
    Core.screen = Core.display.create_screen()
    pygame.display.set_caption(config.title)

    Core.clock = pygame.time.Clock()
    Core.mouse = pygame.Rect(0, 0, 1, 1)
    Core.deltatime = 0.0
    Core.running = True
    Core.audio = Audio()
    Core.theme = Theme()
    Core.font = Core.theme.font
    Core.manager = SceneManager()
    Core.camera = Camera()

    # Before setup, so scenes built there (the settings scene's sliders, say) start from the saved
    # values. Sounds the game loads in setup get the saved sfx volume as they register.
    save.load_settings()
    setup()
    Core.manager.switch(config.first_scene)

    profiler = FrameProfiler() if config.profiler else None
    frames = 0
    while Core.running and (max_frames is None or frames < max_frames):
        if profiler:
            profiler.start()
        Core.inputs.update()
        if Core.inputs.toggle_fullscreen:
            Core.display.toggle_fullscreen()

        Core.manager.current.update()
        if profiler:
            profiler.lap("update")
        Core.manager.current.draw()
        if profiler:
            profiler.lap("draw")
            profiler.update()
            profiler.draw()

        Core.deltatime = Core.clock.tick(config.fps) / 1000
        pygame.display.flip()
        frames += 1

        await asyncio.sleep(0)

    Core.manager.current.leave()
    save.save_settings()
    pygame.quit()


def run(config: AppConfig, setup: Callable[[], None]) -> None:
    asyncio.run(run_async(config, setup))
