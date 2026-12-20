"""A drop-in settings scene: General (fullscreen), Controls (rebinding) and Audio tabs.

    Core.manager.register("settings", SettingsScene(fallback="main_menu"))

Back, Escape or Enter return to the scene that opened it.
"""
import pygame

from gamekit.core import Core
from gamekit.platform import IS_WEB
from gamekit.save import save_settings
from gamekit.scaling import scaled_int
from gamekit.scenes import Scene
from gamekit.text import render_text
from gamekit.ui.layout import draw_title
from gamekit.ui.widgets import Button, Slider, TabBar, ToggleButton

ROWS_PER_COLUMN = 4
COLUMN_POSITIONS = (0.3, 0.6, 0.9)


class Panel:
    """One tab of the settings scene. Subclass it to add a game's own tab."""

    def update(self) -> None:
        pass

    def draw(self) -> None:
        pass

    @staticmethod
    def row_top(row: int) -> int:
        return int(Core.screen.height * 0.3) + scaled_int(100) * row

    @staticmethod
    def create_label(text: str, control: pygame.Rect) -> tuple[pygame.Surface, pygame.Rect]:
        surface = render_text(Core.theme.font, text, Core.theme.text_color)
        return surface, surface.get_rect(midright=(control.left - scaled_int(10), control.centery))


class GeneralPanel(Panel):
    def __init__(self):
        self.fullscreen_toggle = ToggleButton(value=Core.display.fullscreen, on_toggle=Core.display.set_fullscreen)
        self.fullscreen_toggle.rect.topleft = (int(Core.screen.width * 0.4), self.row_top(0))
        self.labels = [self.create_label("Fullscreen :", self.fullscreen_toggle.rect)]

    def update(self) -> None:
        # F11 / Alt+Enter change the mode outside this panel
        self.fullscreen_toggle.value = Core.display.fullscreen
        self.fullscreen_toggle.update()

    def draw(self) -> None:
        Core.screen.blits(self.labels)
        self.fullscreen_toggle.draw()


class AudioPanel(Panel):
    def __init__(self):
        self.music_slider = Slider(value=Core.audio.music_volume, on_change=Core.audio.set_music_volume)
        self.sfx_slider = Slider(value=Core.audio.sfx_volume, on_change=Core.audio.set_sfx_volume,
                                 on_release=self.play_sfx_sample)
        self.sliders = [self.music_slider, self.sfx_slider]

        self.labels = []
        for row, (label, slider) in enumerate([("Music :", self.music_slider), ("Sound effects :", self.sfx_slider)]):
            slider.rect.topleft = (int(Core.screen.width * 0.4), self.row_top(row))
            self.labels.append(self.create_label(label, slider.rect))

    def play_sfx_sample(self) -> None:
        if Core.theme.click_sound is not None:
            Core.theme.click_sound.play()

    def update(self) -> None:
        for slider in self.sliders:
            slider.update()

    def draw(self) -> None:
        Core.screen.blits(self.labels)
        for slider in self.sliders:
            slider.draw()


class KeybindingsPanel(Panel):
    def __init__(self):
        inputs = Core.inputs
        self.zqsd_button = Button(text="ZQSD", action=inputs.use_preset, args=("azerty",))
        self.wasd_button = Button(text="WASD", action=inputs.use_preset, args=("qwerty",))
        gap, bottom = scaled_int(10), Core.screen.height - scaled_int(20)
        self.zqsd_button.rect.bottomright = (Core.screen.width // 2 - gap, bottom)
        self.wasd_button.rect.bottomleft = (Core.screen.width // 2 + gap, bottom)

        self.key_buttons: dict[str, Button] = {}
        self.labels: list[tuple[pygame.Surface, pygame.Rect]] = []
        self.label_texts: list[tuple[str, pygame.Rect]] = []
        for index, action in enumerate(inputs.actions):
            column, row = divmod(index, ROWS_PER_COLUMN)
            button = Button(action=inputs.activate_input_setter, args=(action.name,))
            button.rect.topleft = (int(Core.screen.width * COLUMN_POSITIONS[min(column, 2)]), self.row_top(row))
            self.key_buttons[action.name] = button
            text = f"{action.label} :"
            label = self.create_label(text, button.rect)
            self.labels.append(label)
            self.label_texts.append((text, label[1]))

        self.buttons = [self.zqsd_button, self.wasd_button, *self.key_buttons.values()]

    def update(self) -> None:
        inputs = Core.inputs
        for name, button in self.key_buttons.items():
            button.text = pygame.key.name(inputs.key_for(name)).upper()
            button.highlighted = name == inputs.target
        for button in self.buttons:
            button.update()

    def draw(self) -> None:
        Core.screen.blits(self.labels)
        for button in self.buttons:
            button.draw()


class SettingsScene(Scene):
    def __init__(self, extra_panels: dict[str, Panel] | None = None, fallback: str | None = None):
        # Where Back goes when nothing opened this scene
        self.fallback = fallback

        self.back_button = Button(text="Back", action=self.back)
        self.back_button.rect.bottomleft = (scaled_int(20), Core.screen.height - scaled_int(20))

        self.panels: dict[str, Panel] = {}
        # Fullscreen is its only content for now, and the browser handles that on web
        if not IS_WEB:
            self.panels["General"] = GeneralPanel()
        self.panels["Controls"] = KeybindingsPanel()
        self.panels["Audio"] = AudioPanel()
        self.panels.update(extra_panels or {})
        self.tab_bar = TabBar(list(self.panels), top=int(Core.screen.height * 0.18), on_select=self.on_tab_select)

    def on_tab_select(self, name: str) -> None:
        # A key rebinding left pending on a hidden tab would catch the next key press
        Core.inputs.cancel_input_setter()

    def back(self) -> None:
        # The previous scene resumes as it was (a pause menu keeps the run); the fallback starts fresh
        if Core.manager.previous:
            Core.manager.switch(Core.manager.previous, reset=False)
        elif self.fallback:
            Core.manager.switch(self.fallback)

    def update(self) -> None:
        self.back_button.update()
        self.tab_bar.update()
        self.panels[self.tab_bar.selected].update()

        if Core.inputs.enter or Core.inputs.escape:
            if Core.theme.back_sound is not None:
                Core.theme.back_sound.play()
            self.back()

    def leave(self) -> None:
        save_settings()

    def draw(self) -> None:
        Core.screen.fill(Core.theme.background_color)
        draw_title("Settings")
        self.tab_bar.draw()
        self.panels[self.tab_bar.selected].draw()
        self.back_button.draw()
