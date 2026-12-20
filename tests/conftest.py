import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import pygame  # noqa: E402
import pytest  # noqa: E402

from gamekit.core import Core  # noqa: E402

pygame.init()


@pytest.fixture(autouse=True)
def core_reset():
    """Restore every Core attribute after each test, so tests can't leak shared state."""
    # The app loop calls pygame.quit() on exit; make sure every test starts initialised
    pygame.init()
    saved = {name: value for name, value in vars(Core).items() if not name.startswith("__")}
    yield
    for name, value in saved.items():
        type.__setattr__(Core, name, value)


@pytest.fixture
def screen():
    Core.screen = pygame.display.set_mode((800, 600))
    return Core.screen
