"""Save files: the library's own settings, plus JSON helpers for each game's data.

On desktop, files go to the OS preference folder for `Core.app_name`. On web, they go to
the browser's localStorage under `<app_name>/<file>`, because every game hosted on the same
site (itch.io, for example) shares one localStorage.
"""
import json
import math
from pathlib import Path

import pygame

from gamekit.core import Core
from gamekit.platform import IS_WEB

SETTINGS_FILE = "settings.json"
# Bump when a field is renamed or restructured, and convert older files in load_settings
SETTINGS_VERSION = 1


# Library settings

def save_settings() -> None:
    data = {
        "version": SETTINGS_VERSION,
        "music_volume": Core.audio.music_volume,
        "sfx_volume": Core.audio.sfx_volume,
        "keybindings": Core.inputs.get_bindings(),
    }
    if not IS_WEB:
        data["fullscreen"] = Core.display.fullscreen
    write_json(SETTINGS_FILE, data)


def load_display_settings() -> None:
    """Apply the saved display mode; split from load_settings as it must run before the window is created."""
    data = read_json(SETTINGS_FILE)
    if data is None or IS_WEB:
        return

    fullscreen = data.get("fullscreen")
    if isinstance(fullscreen, bool):
        Core.display.fullscreen = fullscreen


def load_settings() -> None:
    """Apply the saved settings; any missing or invalid value keeps its default."""
    data = read_json(SETTINGS_FILE)
    if data is None:
        return

    music_volume = data.get("music_volume")
    if is_number(music_volume):
        Core.audio.set_music_volume(pygame.math.clamp(music_volume, 0, 1))

    sfx_volume = data.get("sfx_volume")
    if is_number(sfx_volume):
        Core.audio.set_sfx_volume(pygame.math.clamp(sfx_volume, 0, 1))

    keybindings = data.get("keybindings")
    if isinstance(keybindings, dict):
        Core.inputs.set_bindings(keybindings)


# JSON helpers, also used by games for their own files

def is_number(value) -> bool:
    # bool is a subclass of int, but true/false is not a valid number here; JSON also allows NaN and Infinity
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def read_json(file_name: str) -> dict | None:
    text = read_save(file_name)
    if not text:
        return None

    try:
        data = json.loads(text)
    except (ValueError, RecursionError):  # JSONDecodeError is a ValueError; absurd nesting recurses
        print(f"Ignoring corrupted {file_name}")
        return None
    if not isinstance(data, dict):
        print(f"Ignoring {file_name}: not a JSON object")
        return None
    return data


def write_json(file_name: str, data: dict) -> None:
    write_save(file_name, json.dumps(data, indent=4))


# Storage

def save_path(file_name: str) -> Path:
    return Path(pygame.system.get_pref_path("", Core.app_name)) / file_name


def _web_storage():
    # pygbag replaces the platform module with one exposing the browser's window object
    import platform
    return platform.window.localStorage


def _web_key(file_name: str) -> str:
    return f"{Core.app_name}/{file_name}"


def read_save(file_name: str) -> str | None:
    try:
        if IS_WEB:
            return _web_storage().getItem(_web_key(file_name))
        return save_path(file_name).read_text(encoding="utf-8")
    except FileNotFoundError:
        return None
    except (OSError, ValueError, pygame.error) as error:  # ValueError: not valid UTF-8
        print(f"Could not read {file_name}: {error}")
        return None


def write_save(file_name: str, text: str) -> None:
    try:
        if IS_WEB:
            _web_storage().setItem(_web_key(file_name), text)
            return
        path = save_path(file_name)
        # Written aside then swapped in, so a crash mid-write can't leave a truncated save
        temporary_path = path.with_suffix(".tmp")
        temporary_path.write_text(text, encoding="utf-8")
        temporary_path.replace(path)
    except (OSError, pygame.error) as error:
        print(f"Could not write {file_name}: {error}")
