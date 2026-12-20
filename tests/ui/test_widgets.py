import types

import pygame
import pytest

from gamekit import Core
from gamekit.theme import Theme
from gamekit.ui.widgets import Button, Slider, TabBar, ToggleButton


class FakeSound:
    def __init__(self):
        self.plays = 0

    def play(self):
        self.plays += 1


@pytest.fixture(autouse=True)
def ui(screen):
    Core.theme = Theme()
    Core.mouse = pygame.Rect(-100, -100, 1, 1)
    Core.inputs = types.SimpleNamespace(left_click=False, left_held=False)


def hover(rect):
    Core.mouse.center = rect.center


def test_button_click_calls_action_once():
    calls = []
    button = Button("Go", action=calls.append, args=("x",))
    hover(button.rect)
    Core.inputs.left_click = True
    button.update()
    assert calls == ["x"]


def test_button_hover_sound_plays_on_enter_only():
    Core.theme.hover_sound = FakeSound()
    button = Button("Go")
    hover(button.rect)
    button.update()
    button.update()
    assert Core.theme.hover_sound.plays == 1


def test_button_without_theme_sounds_ok():
    button = Button("Go", action=lambda: None)
    hover(button.rect)
    Core.inputs.left_click = True
    button.update()
    button.draw()


def test_slider_drag_sets_value_and_release_callback():
    changes, releases = [], []
    slider = Slider(value=0.0, on_change=changes.append, on_release=lambda: releases.append(1))
    Core.mouse.center = (slider.rect.left + slider.rect.width // 2, slider.rect.centery)
    Core.inputs.left_click = Core.inputs.left_held = True
    slider.update()
    assert slider.value == pytest.approx(0.5, abs=0.01)
    Core.inputs.left_click = Core.inputs.left_held = False
    slider.update()
    assert releases == [1] and len(changes) == 1
    slider.draw()


def test_toggle_flips_value_and_calls_back():
    seen = []
    toggle = ToggleButton(value=False, on_toggle=seen.append)
    hover(toggle.rect)
    Core.inputs.left_click = True
    toggle.update()
    assert toggle.value is True and seen == [True]
    toggle.draw()
    assert toggle.text == "On"


def test_tabbar_select_calls_back_only_on_change():
    seen = []
    tabs = TabBar(["A", "B"], top=10, on_select=seen.append)
    tabs.select("A")
    tabs.select("B")
    assert seen == ["B"] and tabs.selected == "B"
    tabs.update()
    assert tabs.buttons["B"].highlighted and not tabs.buttons["A"].highlighted


def test_button_click_sound_overrides_theme():
    Core.theme.click_sound = FakeSound()
    own = FakeSound()
    button = Button("Back", action=lambda: None, click_sound=own)
    hover(button.rect)
    Core.inputs.left_click = True
    button.update()
    assert own.plays == 1 and Core.theme.click_sound.plays == 0


def test_button_hover_sound_overrides_theme():
    Core.theme.hover_sound = FakeSound()
    own = FakeSound()
    button = Button("Back", hover_sound=own)
    hover(button.rect)
    button.update()
    assert own.plays == 1 and Core.theme.hover_sound.plays == 0


def test_button_without_override_uses_theme():
    Core.theme.click_sound = FakeSound()
    button = Button("Go", action=lambda: None)
    hover(button.rect)
    Core.inputs.left_click = True
    button.update()
    assert Core.theme.click_sound.plays == 1


def test_button_click_is_consumed():
    # Whatever runs after the button this frame (the game behind a menu) doesn't see the click
    button = Button("Go", action=lambda: None)
    hover(button.rect)
    Core.inputs.left_click = True
    button.update()
    assert Core.inputs.left_click is False


def test_button_without_action_leaves_the_click():
    button = Button("Label")
    hover(button.rect)
    Core.inputs.left_click = True
    button.update()
    assert Core.inputs.left_click is True
