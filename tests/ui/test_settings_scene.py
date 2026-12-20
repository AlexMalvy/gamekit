import pygame
import pytest
from pygame.locals import K_SPACE, K_a, K_d, K_e, K_q

from gamekit import Action, Core, Scene
from gamekit.audio import Audio
from gamekit.display import Display
from gamekit.inputs import Controls
from gamekit.scenes import SceneManager
from gamekit.theme import Theme
from gamekit.ui import settings
from gamekit.ui.settings import Panel, SettingsScene

class GameControls(Controls):
    left = Action("Left", {"azerty": K_q, "qwerty": K_a}, mode="hold")
    right = Action("Right", {"azerty": K_d, "qwerty": K_d}, mode="hold")
    jump = Action("Jump", {"azerty": K_SPACE, "qwerty": K_SPACE})


@pytest.fixture(autouse=True)
def core(screen, monkeypatch):
    Core.theme = Theme()
    Core.mouse = pygame.Rect(-100, -100, 1, 1)
    Core.inputs = GameControls()
    Core.audio = Audio()
    Core.display = Display((800, 600))
    Core.manager = SceneManager()
    saved = []
    monkeypatch.setattr(settings, "save_settings", lambda: saved.append(1))
    return saved


def test_back_returns_to_previous_scene():
    for name in ("menu", "pause"):
        Core.manager.register(name, Scene())
    Core.manager.register("settings", SettingsScene())
    Core.manager.switch("pause")
    Core.manager.switch("settings")
    Core.inputs.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE, mod=0))
    Core.manager.current.update()
    assert Core.manager.current_name == "pause"


def test_back_without_previous_uses_fallback():
    Core.manager.register("menu", Scene())
    Core.manager.register("settings", SettingsScene(fallback="menu"))
    Core.manager.switch("settings")
    Core.inputs.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, mod=0))
    Core.manager.current.update()
    assert Core.manager.current_name == "menu"


def test_keybinding_rows_follow_actions():
    panel = settings.KeybindingsPanel()
    assert list(panel.key_buttons) == ["left", "right", "jump"]
    assert [label for label, _ in panel.label_texts] == ["Left :", "Right :", "Jump :"]


def test_extra_panel_tab_added():
    scene = SettingsScene(extra_panels={"Gameplay": Panel()})
    assert list(scene.tab_bar.buttons)[-1] == "Gameplay"
    scene.draw()


def test_leave_saves_settings(core):
    SettingsScene().leave()
    assert core == [1]


def test_back_does_not_reset_previous_scene():
    resets = []

    class Pause(Scene):
        def reset(self):
            resets.append(1)

    Core.manager.register("pause", Pause())
    Core.manager.register("settings", SettingsScene())
    Core.manager.switch("pause")
    Core.manager.switch("settings")
    Core.manager.current.back()
    assert Core.manager.current_name == "pause" and resets == [1]
