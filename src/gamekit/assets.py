"""Loading helpers. Which assets to load stays in each game."""
from pathlib import Path

import pygame

from gamekit.core import Core
from gamekit.scaling import scaled_int


def rle(surface: pygame.Surface) -> pygame.Surface:
    # RLE blits skip transparent runs and copy opaque ones instead of
    # alpha-blending every pixel, which matters most on the web build.
    surface.set_alpha(255, pygame.RLEACCEL)
    return surface


def _transform(image: pygame.Surface, scale: float, flip_x: bool) -> pygame.Surface:
    scale *= Core.world_scale
    if scale != 1:
        image = pygame.transform.scale_by(image, scale)
    if flip_x:
        image = pygame.transform.flip(image, flip_x=True, flip_y=False)
    return image


def load_image(path: str | Path, *, scale: float = 1, flip_x: bool = False,
               size: tuple[int, int] | None = None, opaque: bool = False) -> pygame.Surface:
    """Load an image, scaled by `scale` times the world scale; `size` forces exact final dimensions."""
    image = pygame.image.load(path)
    image = image.convert() if opaque else image.convert_alpha()
    image = _transform(image, scale, flip_x)
    if size:
        image = pygame.transform.scale(image, size)
    return image if opaque else rle(image)


def load_sheet(path: str | Path, *, scale: float = 1, flip_x: bool = False,
               frame_width: int = 0, frame_count: int = 0) -> list[pygame.Surface]:
    """Split a horizontal sprite sheet into frames; frames are square by default."""
    sheet = pygame.image.load(path).convert_alpha()
    step = frame_width or sheet.get_height()
    if frame_count:
        step = sheet.get_width() // frame_count
    frames = []
    for index in range(sheet.get_width() // step):
        frame = sheet.subsurface(step * index, 0, step, sheet.get_height()).convert_alpha()
        frames.append(rle(_transform(frame, scale, flip_x)))
    return frames


class _SilentSound:
    """Playback fallback for games running without a mixer."""

    def play(self, loops: int = 0, maxtime: int = 0, fade_ms: int = 0) -> None:
        return None

    def stop(self) -> None:
        pass

    def set_volume(self, volume: float) -> None:
        pass


def load_sound(path: str | Path, *, base_volume: float = 1) -> pygame.Sound | _SilentSound:
    """Load a sound with its base volume, or return silent playback without a mixer."""
    if pygame.mixer.get_init() is None:
        return _SilentSound()

    sound = pygame.Sound(file=path)
    sound.set_volume(base_volume)
    if Core.audio is not None:
        Core.audio.register(sound, base_volume)
    return sound


def load_font(path: str | Path, size: int) -> pygame.Font:
    return pygame.Font(path, scaled_int(size))
