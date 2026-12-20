import asyncio

import pytest

from gamekit import AppConfig, Controls, Core, Scene, run_async, save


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
    return AppConfig(title="Test", app_name="Test", controls=Controls, first_scene="main",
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


def test_setup_sees_saved_settings(saves):
    # Scenes built in setup() (like the settings scene) must show the saved values
    (saves / "settings.json").write_text('{"music_volume": 0.3, "sfx_volume": 0.5}')
    seen = []

    def setup():
        seen.append((Core.audio.music_volume, Core.audio.sfx_volume))
        Core.manager.register("main", Counter([]))

    asyncio.run(run_async(config(), setup, max_frames=1))
    assert seen == [(0.3, 0.5)]


def test_sounds_loaded_in_setup_get_saved_sfx_volume(saves, tmp_path):
    import wave

    from gamekit.assets import load_sound

    path = tmp_path / "beep.wav"
    with wave.open(str(path), "wb") as file:
        file.setnchannels(1)
        file.setsampwidth(2)
        file.setframerate(22050)
        file.writeframes(b"\x00\x00" * 2205)
    (saves / "settings.json").write_text('{"sfx_volume": 0.5}')
    volumes = []

    class Probe(Counter):
        def update(self):
            volumes.append(self.sound.get_volume())

    def setup():
        scene = Probe([])
        scene.sound = load_sound(path, base_volume=0.8)
        Core.manager.register("main", scene)

    asyncio.run(run_async(config(), setup, max_frames=1))
    assert volumes == [pytest.approx(0.4, abs=0.01)]
