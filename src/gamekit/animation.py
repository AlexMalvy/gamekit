from collections.abc import Callable, Hashable

import pygame

from gamekit.core import Core

# Transformed frames are built once and reused: transforming every frame is
# slow, and it would also force the RLE-encoded source to be decoded each time.
_variants: dict[tuple, pygame.Surface] = {}


def variant(frame: pygame.Surface, key: Hashable, build: Callable[[pygame.Surface], pygame.Surface]) -> pygame.Surface:
    """A cached transformed copy of `frame`, e.g. `variant(frame, "flip", flip_function)`."""
    cache_key = (frame, key)
    surface = _variants.get(cache_key)
    if surface is None:
        surface = build(frame)
        surface.set_alpha(255, pygame.RLEACCEL)
        _variants[cache_key] = surface
    return surface


def _flip(frame: pygame.Surface) -> pygame.Surface:
    return pygame.transform.flip(frame, flip_x=True, flip_y=False)


class Animation:
    """Cycles through frames. A one-shot animation (loop=False) stops on its last frame and sets `finished`."""

    def __init__(self, frames: list[pygame.Surface], frame_time: float = 0.1, loop: bool = True):
        self.frames = frames
        self.frame_time = frame_time
        self.loop = loop
        self.reset()

    def reset(self) -> None:
        self.index = 0
        self.finished = False
        self._time_left = self.frame_time

    @property
    def frame(self) -> pygame.Surface:
        return self.frames[self.index]

    def update(self, dt: float | None = None) -> None:
        if self.finished:
            return
        self._time_left -= Core.deltatime if dt is None else dt
        while self._time_left <= 0 and not self.finished:
            self._time_left += self.frame_time
            if self.index + 1 < len(self.frames):
                self.index += 1
            elif self.loop:
                self.index = 0
            else:
                self.finished = True

    def get_frame(self, *, flip_x: bool = False) -> pygame.Surface:
        frame = self.frame
        return variant(frame, "flip_x", _flip) if flip_x else frame
