import pygame

from gamekit.platform import IS_WEB


class Display:
    def __init__(self, resolution: tuple[int, int]):
        # Size the game draws at; fullscreen shows it scaled to the screen
        self.resolution: tuple[int, int] = resolution
        self.fullscreen: bool = False

    def create_screen(self) -> pygame.Surface:
        if IS_WEB:
            # The browser already sizes the canvas to the page
            return pygame.display.set_mode(self.resolution)

        # SCALED makes fullscreen stretch the game to the screen, keeping its proportions.
        # RESIZABLE is left out on purpose: with it, SDL only scales by whole factors, so the game
        # disappears in windows smaller than the resolution and stays unscaled in larger ones.
        flags = pygame.SCALED
        if self.fullscreen:
            flags |= pygame.FULLSCREEN
        return pygame.display.set_mode(self.resolution, flags)

    def set_fullscreen(self, fullscreen: bool) -> None:
        if IS_WEB or fullscreen == self.fullscreen:
            return

        pygame.display.toggle_fullscreen()
        self.fullscreen = pygame.display.is_fullscreen()

    def toggle_fullscreen(self) -> None:
        self.set_fullscreen(not self.fullscreen)
