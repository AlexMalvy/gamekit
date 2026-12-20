import pygame

from gamekit import text
from gamekit.text import render_text


def test_render_text_is_cached():
    font = pygame.Font(size=20)
    assert render_text(font, "hi", "white") is render_text(font, "hi", "white")


def test_render_text_outline_restored():
    font = pygame.Font(size=20)
    render_text(font, "a", "white", outline=3)
    assert font.outline == 0


def test_cache_clears_after_cap():
    font = pygame.Font(size=10)
    text._cache.clear()
    for i in range(513):
        render_text(font, str(i), "white")
    assert len(text._cache) == 513
    render_text(font, "one more", "white")
    assert len(text._cache) == 1
