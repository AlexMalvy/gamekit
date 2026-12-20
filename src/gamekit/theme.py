from dataclasses import dataclass

import pygame

from gamekit.scaling import scaled_int


@dataclass
class Theme:
    """Look and sound of the library's UI. Every field has a working default."""

    font: pygame.Font | None = None
    title_font: pygame.Font | None = None

    text_color: object = "white"
    background_color: object = "black"
    border_color: object = "white"
    highlight_color: object = "gold"
    fill_color: object = "white"
    border_thickness: int = 2

    hover_sound: pygame.Sound | None = None
    click_sound: pygame.Sound | None = None
    back_sound: pygame.Sound | None = None

    # Unscaled sizes; widgets scale them with world_scale when they use them
    button_size: tuple[int, int] = (150, 40)
    button_padding: int = 20
    slider_size: tuple[int, int] = (300, 40)
    knob_width: int = 12

    def __post_init__(self):
        if self.font is None:
            self.font = pygame.Font(size=scaled_int(30))
        if self.title_font is None:
            self.title_font = pygame.Font(size=scaled_int(50))
