import pygame

from gamekit.core import Core
from gamekit.scaling import thickness


class Typewriter:
    """Text that types itself out, optionally hiding itself `timeout` seconds after it's complete.

    The owner calls `update()` and `draw()` each frame.
    """

    def __init__(self, text: str, rect: pygame.FRect | None = None, *, font: pygame.Font | None = None,
                 color=None, outline_color="black", speed: float = 30, timeout: float = 0):
        self.text = text
        self.font = font or Core.theme.font
        self.color = pygame.Color(color if color is not None else Core.theme.text_color)
        self.outline_color = pygame.Color(outline_color)
        self.speed = speed
        self.timeout = timeout

        # `is None`, not `or`: a rect with a width but no height yet is falsy in pygame
        self.rect = rect if rect is not None else pygame.FRect(0, 0, 0, 0)
        if self.rect.width == 0:
            # One line, with room for the outline, which is wider than the text itself
            self.rect.width = self.font.size(text)[0] + 2 * thickness(3)

        self.character: float = 0
        self.remaining_timeout: float | None = None
        self.visible: bool = True

        self._rendered: tuple[pygame.Surface, pygame.Surface] | None = None
        self._rendered_count = -1

    @property
    def complete(self) -> bool:
        return len(self.text) < self.character

    def skip(self) -> None:
        self.character = len(self.text) + 10

    def update(self) -> None:
        if not self.complete:
            self.character += self.speed * Core.deltatime
        elif self.timeout and self.visible:
            if self.remaining_timeout is None:
                self.remaining_timeout = self.timeout
            self.remaining_timeout -= Core.deltatime
            if self.remaining_timeout <= 0:
                self.visible = False

    def draw(self) -> None:
        if not self.visible:
            return

        # Only re-render when another character appeared
        count = int(self.character)
        if count != self._rendered_count:
            shown, width = self.text[:count], int(self.rect.width)
            self.font.outline = thickness(3)
            outline = self.font.render(shown, True, self.outline_color, wraplength=width)
            self.font.outline = 0
            text = self.font.render(shown, True, self.color, wraplength=width)
            self._rendered, self._rendered_count = (outline, text), count

        Core.screen.blits([(surface, self.rect.topleft) for surface in self._rendered])
