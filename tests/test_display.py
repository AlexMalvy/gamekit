import pygame

from gamekit.display import Display


def test_create_screen_uses_resolution():
    assert Display((320, 180)).create_screen().get_size() == (320, 180)


def test_set_fullscreen_same_value_is_noop(monkeypatch):
    calls = []
    monkeypatch.setattr(pygame.display, "toggle_fullscreen", lambda: calls.append(1))
    display = Display((320, 180))
    display.set_fullscreen(False)
    assert calls == []
    assert display.fullscreen is False


def test_toggle_calls_pygame_toggle(monkeypatch):
    calls = []
    monkeypatch.setattr(pygame.display, "toggle_fullscreen", lambda: calls.append(1))
    monkeypatch.setattr(pygame.display, "is_fullscreen", lambda: True)
    display = Display((320, 180))
    display.toggle_fullscreen()
    assert calls == [1] and display.fullscreen is True
