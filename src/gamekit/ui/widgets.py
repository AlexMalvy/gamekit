"""Menu widgets. Their look and sounds come from `Core.theme`."""
from collections.abc import Callable
from dataclasses import dataclass, field

import pygame

from gamekit.core import Core
from gamekit.scaling import scaled_int
from gamekit.text import render_text
from gamekit.ui import layout


def _button_rect() -> pygame.Rect:
    width, height = Core.theme.button_size
    return pygame.Rect(0, 0, scaled_int(width), scaled_int(height))


def _play(sound) -> None:
    if sound is not None:
        sound.play()


@dataclass
class Button:
    text: str = ""
    rect: pygame.Rect = field(default_factory=_button_rect)
    action: Callable | None = None
    args: tuple = ()
    highlighted: bool = False
    hovered: bool = False
    # Override the theme's sounds for this button; None uses the theme's
    hover_sound: pygame.Sound | None = None
    click_sound: pygame.Sound | None = None

    def update(self) -> None:
        was_hovered = self.hovered
        self.hovered = self.rect.colliderect(Core.mouse)
        if not self.hovered:
            return
        if not was_hovered:
            _play(self.hover_sound or Core.theme.hover_sound)
        if Core.inputs.left_click and self.action:
            # Consumed first: the action may switch scenes, and the next scene runs this same frame
            Core.inputs.left_click = False
            _play(self.click_sound or Core.theme.click_sound)
            self.action(*self.args)

    def draw(self) -> None:
        theme = Core.theme
        border_color = pygame.Color(theme.highlight_color if self.highlighted else theme.border_color)
        layout.draw_border(self.rect, color=border_color)
        background = pygame.Color(theme.background_color)
        pygame.draw.rect(Core.screen, background.lerp(border_color, 0.5) if self.hovered else background, self.rect)
        text = render_text(theme.font, self.text, theme.text_color)
        Core.screen.blit(text, text.get_rect(center=self.rect.center))

    def center_x(self) -> None:
        self.rect.x = layout.screen_center_x(self.rect)

    def center_y(self) -> None:
        self.rect.y = layout.screen_center_y(self.rect)

    def center(self) -> None:
        self.center_x()
        self.center_y()


@dataclass
class ToggleButton(Button):
    value: bool = False
    on_toggle: Callable[[bool], None] | None = None

    def __post_init__(self):
        self.action = self.toggle

    def toggle(self) -> None:
        self.value = not self.value
        if self.on_toggle:
            self.on_toggle(self.value)

    def draw(self) -> None:
        self.text = "On" if self.value else "Off"
        super().draw()


def _slider_rect() -> pygame.Rect:
    width, height = Core.theme.slider_size
    return pygame.Rect(0, 0, scaled_int(width), scaled_int(height))


@dataclass
class Slider:
    value: float = 1.0
    # Clickable area; the track is drawn as a thinner bar centered in it
    rect: pygame.Rect = field(default_factory=_slider_rect)
    on_change: Callable[[float], None] | None = None
    on_release: Callable[[], None] | None = None
    dragging: bool = False

    def update(self) -> None:
        if Core.inputs.left_click and self.rect.colliderect(Core.mouse):
            self.dragging = True

        if not self.dragging:
            return

        if not Core.inputs.left_held:
            self.dragging = False
            if self.on_release:
                self.on_release()
            return

        value = pygame.math.clamp((Core.mouse.x - self.rect.left) / self.rect.width, 0, 1)
        if value != self.value:
            self.value = value
            if self.on_change:
                self.on_change(value)

    def draw(self) -> None:
        theme = Core.theme
        # Positions are computed here since the owner can move self.rect after construction
        track = pygame.Rect(0, 0, self.rect.width, self.rect.height // 4)
        track.center = self.rect.center
        layout.draw_border(track)
        pygame.draw.rect(Core.screen, theme.background_color, track)

        filled = pygame.Rect(track.left, track.top, int(track.width * self.value), track.height)
        pygame.draw.rect(Core.screen, theme.fill_color, filled)

        knob = pygame.Rect(0, 0, scaled_int(theme.knob_width), self.rect.height)
        knob.center = (filled.right, self.rect.centery)
        layout.draw_border(knob)
        pygame.draw.rect(Core.screen, theme.fill_color if self.dragging else theme.background_color, knob)

        value_text = render_text(theme.font, f"{round(self.value * 100)}%", theme.text_color)
        Core.screen.blit(value_text, value_text.get_rect(midleft=(self.rect.right + scaled_int(20), self.rect.centery)))


class TabBar:
    def __init__(self, names: list[str], *, top: int, spacing: int = 20, on_select: Callable[[str], None] | None = None):
        self.selected: str = names[0]
        self.on_select = on_select
        self.buttons: dict[str, Button] = {name: Button(text=name, action=self.select, args=(name,)) for name in names}

        width = _button_rect().width
        spacing = scaled_int(spacing)
        total_width = len(names) * width + (len(names) - 1) * spacing
        left = Core.screen.width // 2 - total_width // 2
        for index, button in enumerate(self.buttons.values()):
            button.rect.topleft = (left + index * (width + spacing), top)

    def select(self, name: str) -> None:
        if name == self.selected:
            return
        self.selected = name
        if self.on_select:
            self.on_select(name)

    def update(self) -> None:
        for name, button in self.buttons.items():
            button.update()
            button.highlighted = name == self.selected

    def draw(self) -> None:
        for button in self.buttons.values():
            button.draw()
