import pytest

from gamekit import Core
from gamekit.theme import Theme
from gamekit.ui.typewriter import Typewriter


@pytest.fixture(autouse=True)
def theme(screen):
    Core.theme = Theme()


def test_types_at_speed():
    Core.deltatime = 0.1
    writer = Typewriter("Hello world", speed=30)
    writer.update()
    assert int(writer.character) == 3
    writer.draw()


def test_skip_completes():
    writer = Typewriter("Hello")
    writer.skip()
    assert writer.complete


def test_hides_after_timeout():
    Core.deltatime = 0.6
    writer = Typewriter("Hi", timeout=1)
    writer.skip()
    for _ in range(3):
        writer.update()
    assert not writer.visible


def test_zero_timeout_never_hides():
    Core.deltatime = 10
    writer = Typewriter("Hi")
    for _ in range(5):
        writer.update()
    assert writer.visible


def test_draw_does_not_advance_text():
    Core.deltatime = 1
    writer = Typewriter("Hello")
    writer.draw()
    assert writer.character == 0
