import asyncio

import pytest

from gamekit import AppConfig, Core, Scene, run_async, save


class Counter(Scene):
    def __init__(self, log):
        self.log = log
        self.updates = self.draws = 0

    def reset(self):
        self.log.append("reset")

    def update(self):
        self.updates += 1

    def draw(self):
        self.draws += 1


@pytest.fixture(autouse=True)
def saves(tmp_path, monkeypatch):
    monkeypatch.setattr(save, "save_path", lambda name: tmp_path / name)
    return tmp_path


def config(**kwargs):
    return AppConfig(title="Test", app_name="Test", actions=[], first_scene="main",
                     resolution=(640, 360), **kwargs)


def run(cfg, scene, log, frames=3):
    def setup():
        log.append("setup")
        Core.manager.register("main", scene)
    asyncio.run(run_async(cfg, setup, max_frames=frames))


def test_runs_frames_and_calls_scene():
    log = []
    scene = Counter(log)
    run(config(), scene, log)
    assert (scene.updates, scene.draws) == (3, 3)


def test_setup_runs_before_first_scene_reset():
    log = []
    run(config(), Counter(log), log)
    assert log[:2] == ["setup", "reset"]


def test_settings_saved_on_exit(saves):
    log = []
    run(config(), Counter(log), log)
    assert (saves / "settings.json").exists()


def test_world_scale_shrinks_screen():
    log = []
    sizes = []

    class Sizer(Counter):
        def draw(self):
            sizes.append(Core.screen.get_size())

    run(config(world_scale=0.5), Sizer(log), log, frames=1)
    assert sizes == [(320, 180)]


def test_stops_when_running_false():
    log = []

    class Quitter(Counter):
        def update(self):
            super().update()
            Core.running = False

    scene = Quitter(log)
    run(config(), scene, log, frames=10)
    assert scene.updates == 1
