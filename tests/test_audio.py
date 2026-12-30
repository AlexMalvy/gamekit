import wave

import pygame
import pytest

from gamekit import Core
from gamekit.assets import load_sound
from gamekit.audio import Audio


@pytest.fixture
def sound_file(tmp_path):
    path = tmp_path / "beep.wav"
    with wave.open(str(path), "wb") as file:
        file.setnchannels(1)
        file.setsampwidth(2)
        file.setframerate(22050)
        file.writeframes(b"\x00\x00" * 2205)
    return path


def test_sfx_volume_multiplies_base(sound_file):
    Core.audio = Audio()
    sound = load_sound(sound_file, base_volume=0.5)
    Core.audio.set_sfx_volume(0.5)
    assert sound.get_volume() == pytest.approx(0.25, abs=0.01)


def test_load_sound_without_audio_still_sets_base(sound_file):
    Core.audio = None
    assert load_sound(sound_file, base_volume=0.5).get_volume() == pytest.approx(0.5, abs=0.01)


def test_music_volume_combines_track_and_player(monkeypatch):
    applied = []
    monkeypatch.setattr("pygame.mixer.music.set_volume", applied.append)
    audio = Audio()
    audio.set_track_base_volume(0.5)
    audio.set_music_volume(0.4)
    assert applied[-1] == pytest.approx(0.2)


def test_volumes_are_kept_without_an_audio_device():
    """The saved settings are applied at launch, whether or not there is one."""
    pygame.mixer.quit()
    audio = Audio()
    audio.set_music_volume(0.3)
    audio.set_track_base_volume(0.5)
    audio.set_sfx_volume(0.4)
    assert (audio.music_volume, audio.track_base_volume, audio.sfx_volume) == (0.3, 0.5, 0.4)
