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


def test_given_rect_with_zero_height_is_kept():
    # Callers give a position and a width; the height follows the text. A zero-height pygame
    # rect is falsy, which must not make the typewriter drop it.
    import pygame

    rect = pygame.FRect(100, 400, 300, 0)
    writer = Typewriter("In a distant future, humanity has moved on", rect)
    assert writer.rect is rect


def test_auto_width_keeps_outline_on_the_same_lines():
    # Without a width, the text gets one line: its outline, which is wider, must not wrap
    writer = Typewriter("Take up your blade; I walk beside you.")
    writer.skip()
    writer.draw()
    outline, text = writer._rendered
    assert outline.get_height() <= text.get_height() + 2 * 3
