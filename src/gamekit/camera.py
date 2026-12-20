import pygame

from gamekit.core import Core


class Camera:
    """The visible part of the world. `offset` turns world rects into screen rects.

    Optional behaviors, run by `update()`:
    - `follow(target)`: keep a target centred.
    - `free_scroll()`: move with directional actions or with the mouse at a screen edge.
    """

    def __init__(self):
        self.rect = pygame.FRect(Core.screen.get_rect())
        self._behavior = None
        self._bounds: pygame.Rect | None = None

        self._target = None

        self._speed = 200.0
        self._edge = 50
        self._actions = ("left", "right", "up", "down")

    def offset(self, rect):
        """World → screen."""
        return rect.move(-self.rect.x, -self.rect.y)

    def convert(self, rect):
        """Screen → world."""
        return rect.move(self.rect.x, self.rect.y)

    def center_on(self, pos: tuple[float, float]) -> None:
        self.rect.center = pos
        self._clamp()

    def follow(self, target, *, bounds: pygame.Rect | None = None) -> None:
        """Keep `target` (anything with a `.rect`, or a rect) centred."""
        self._behavior, self._target, self._bounds = self._follow, target, bounds

    def free_scroll(self, *, speed: float = 200, edge: int = 50, bounds: pygame.Rect | None = None,
                    left: str = "left", right: str = "right", up: str = "up", down: str = "down") -> None:
        """Scroll with the given input actions, or with the mouse within `edge` pixels of the screen border."""
        self._behavior, self._bounds = self._free_scroll, bounds
        self._speed, self._edge, self._actions = speed, edge, (left, right, up, down)

    def stop(self) -> None:
        self._behavior = None

    def update(self) -> None:
        if self._behavior:
            self._behavior()

    def _clamp(self) -> None:
        if self._bounds is not None:
            self.rect = self.rect.clamp(self._bounds)

    def _follow(self) -> None:
        target = getattr(self._target, "rect", self._target)
        self.center_on(target.center)

    def _free_scroll(self) -> None:
        left, right, up, down = (bool(getattr(Core.inputs, name, False)) for name in self._actions)
        mouse, edge = Core.mouse, self._edge
        if mouse is not None:
            # The mouse is in screen coordinates
            left |= 0 <= mouse.x < edge
            right |= self.rect.width - edge <= mouse.x < self.rect.width
            up |= 0 <= mouse.y < edge
            down |= self.rect.height - edge <= mouse.y < self.rect.height

        step = self._speed * Core.deltatime
        self.rect.x += (right - left) * step
        self.rect.y += (down - up) * step
        self._clamp()
