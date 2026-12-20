import pygame
import pytest

from gamekit import Core
from gamekit.inputs import Controls
from gamekit.scenes import Scene, SceneManager


class Recorder(Scene):
    def __init__(self, name, log):
        self.name, self.log = name, log

    def reset(self):
        self.log.append(f"reset {self.name}")

    def leave(self):
        self.log.append(f"leave {self.name}")


@pytest.fixture
def manager():
    Core.inputs = Controls()
    log = []
    manager = SceneManager()
    manager.register("a", Recorder("a", log))
    manager.register("b", Recorder("b", log))
    manager.log = log
    return manager


def test_switch_calls_leave_then_reset(manager):
    manager.switch("a")
    manager.switch("b")
    assert manager.log == ["reset a", "leave a", "reset b"]
    assert manager.current_name == "b"


def test_previous_tracked(manager):
    manager.switch("a")
    manager.switch("b")
    assert manager.previous == "a"


def test_switch_to_quit_posts_event(manager):
    pygame.event.clear()
    manager.switch("quit")
    assert pygame.event.get(pygame.QUIT)


def test_unknown_scene_raises_keyerror(manager):
    with pytest.raises(KeyError):
        manager.switch("nope")


def test_register_rejects_duplicates_and_quit(manager):
    with pytest.raises(ValueError):
        manager.register("a", Scene())
    with pytest.raises(ValueError):
        manager.register("quit", Scene())


def test_switch_cancels_rebinding(manager):
    Core.inputs.activate_input_setter("x")
    manager.switch("a")
    assert not Core.inputs.mapping


def test_switch_without_reset_keeps_scene_state(manager):
    manager.switch("a")
    manager.switch("b")
    manager.switch("a", reset=False)
    assert manager.log == ["reset a", "leave a", "reset b", "leave b"]
