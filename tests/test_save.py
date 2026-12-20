import types

import pytest
from pygame.locals import K_SPACE, K_e

from gamekit import Core, save
from gamekit.audio import Audio
from gamekit.display import Display
from gamekit.inputs import Action, Controls


class JumpControls(Controls):
    jump = Action("Jump", {"azerty": K_SPACE, "qwerty": K_SPACE})


@pytest.fixture(autouse=True)
def setup(tmp_path, monkeypatch):
    monkeypatch.setattr(save, "save_path", lambda name: tmp_path / name)
    Core.app_name = "MyGame"
    Core.audio = Audio()
    Core.inputs = JumpControls()
    Core.display = Display((320, 180))


def reset():
    Core.audio = Audio()
    Core.inputs = JumpControls()


def test_settings_roundtrip():
    Core.audio.music_volume, Core.audio.sfx_volume = 0.3, 0.7
    Core.inputs.set_bindings({"jump": "e"})
    save.save_settings()
    reset()
    save.load_settings()
    assert (Core.audio.music_volume, Core.audio.sfx_volume) == (0.3, 0.7)
    assert Core.inputs.key_for("jump") == K_e


def test_corrupted_json_keeps_defaults(tmp_path):
    (tmp_path / "settings.json").write_text("{oops")
    save.load_settings()
    assert Core.audio.music_volume == 1.0


def test_wrong_types_ignored(tmp_path):
    (tmp_path / "settings.json").write_text('{"music_volume": "loud", "sfx_volume": true, "keybindings": [1]}')
    save.load_settings()
    assert (Core.audio.music_volume, Core.audio.sfx_volume) == (1.0, 1.0)


def test_not_an_object_ignored(tmp_path):
    (tmp_path / "settings.json").write_text("[1, 2]")
    save.load_settings()
    assert Core.audio.music_volume == 1.0


def test_volume_clamped(tmp_path):
    (tmp_path / "settings.json").write_text('{"music_volume": 5, "sfx_volume": -1}')
    save.load_settings()
    assert (Core.audio.music_volume, Core.audio.sfx_volume) == (1.0, 0.0)


def test_fullscreen_loaded_before_window(tmp_path):
    (tmp_path / "settings.json").write_text('{"fullscreen": true}')
    save.load_display_settings()
    assert Core.display.fullscreen is True


def test_atomic_write_leaves_no_tmp(tmp_path):
    save.write_json("progress.json", {"a": 1})
    assert save.read_json("progress.json") == {"a": 1}
    assert not list(tmp_path.glob("*.tmp"))


def test_missing_file_is_none():
    assert save.read_json("nothing.json") is None


def test_web_keys_prefixed(monkeypatch):
    storage = {}
    window = types.SimpleNamespace(localStorage=types.SimpleNamespace(
        setItem=storage.__setitem__, getItem=storage.get))
    monkeypatch.setattr(save, "IS_WEB", True)
    monkeypatch.setitem(__import__("sys").modules, "platform", types.SimpleNamespace(window=window))
    save.write_save("settings.json", "x")
    assert storage == {"MyGame/settings.json": "x"}
    assert save.read_save("settings.json") == "x"


def test_non_utf8_file_keeps_defaults(tmp_path):
    (tmp_path / "settings.json").write_bytes(b"\xff\xfe\x00garbage")
    save.load_display_settings()
    save.load_settings()
    assert Core.audio.music_volume == 1.0


def test_nan_volume_ignored(tmp_path):
    (tmp_path / "settings.json").write_text('{"music_volume": NaN, "sfx_volume": Infinity}')
    save.load_settings()
    assert (Core.audio.music_volume, Core.audio.sfx_volume) == (1.0, 1.0)


def test_deeply_nested_json_keeps_defaults(tmp_path):
    (tmp_path / "settings.json").write_text("[" * 100000 + "]" * 100000)
    save.load_settings()
    assert Core.audio.music_volume == 1.0
