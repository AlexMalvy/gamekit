"""Layout and drawing helpers for UI built from rects."""
import pygame

from gamekit.core import Core
from gamekit.scaling import scaled_int
from gamekit.text import render_text

Rects = pygame.Rect | pygame.FRect


def place_in_row(container: Rects, elements: list[Rects | None], *, padding: float = 5, spacing: float = 0) -> None:
    """Lay elements left to right inside `container`; each None is a gap sharing the leftover width."""
    available_width = container.width - padding * 2 - len(elements) * spacing
    fillers = _fillers(available_width, elements)

    previous_right = container.x + padding
    for item in elements:
        if item is None:
            if not fillers:
                continue
            item = fillers.pop()
        item.left = previous_right + spacing
        previous_right = item.right


def _fillers(width: float, elements: list[Rects | None]) -> list[pygame.FRect]:
    without_filler = [rect for rect in elements if rect is not None]
    filler_number = len(elements) - len(without_filler)
    fill_width = width - sum(rect.width for rect in without_filler)
    if not filler_number or fill_width <= 0:
        return []
    return [pygame.FRect(0, 0, fill_width / filler_number, 1) for _ in range(filler_number)]


def _each(elements):
    return elements if isinstance(elements, list) else [elements]


def align_center_x(reference: Rects, elements: Rects | list[Rects]) -> None:
    for element in _each(elements):
        element.centerx = reference.centerx


def align_center_y(reference: Rects, elements: Rects | list[Rects]) -> None:
    for element in _each(elements):
        element.centery = reference.centery


def align_center(reference: Rects, elements: Rects | list[Rects]) -> None:
    for element in _each(elements):
        element.center = reference.center


def screen_center_x(reference: float | Rects | pygame.Surface) -> int:
    """Left x that centres something of this width on the screen."""
    if isinstance(reference, (pygame.Rect, pygame.FRect, pygame.Surface)):
        reference = reference.width
    return int(Core.screen.width // 2 - reference // 2)


def screen_center_y(reference: float | Rects | pygame.Surface) -> int:
    if isinstance(reference, (pygame.Rect, pygame.FRect, pygame.Surface)):
        reference = reference.height
    return int(Core.screen.height // 2 - reference // 2)


def screen_center(reference: Rects | pygame.Surface) -> tuple[int, int]:
    return screen_center_x(reference), screen_center_y(reference)


def draw_border(rect: Rects, *, color=None, thickness: int | None = None) -> None:
    """Draw a frame around `rect` (a slightly larger rect behind it)."""
    theme = Core.theme
    color = theme.border_color if color is None else color
    thickness = theme.border_thickness if thickness is None else thickness
    pygame.draw.rect(Core.screen, color, rect.inflate(thickness, thickness))


def draw_title(title: str, *, font: pygame.Font | None = None) -> None:
    surface = render_text(font or Core.theme.title_font, title, Core.theme.text_color)
    Core.screen.blit(surface, (screen_center_x(surface), scaled_int(100)))
