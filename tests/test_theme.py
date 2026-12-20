import pygame

from gamekit.theme import Theme


def test_theme_defaults_build_fonts():
    theme = Theme()
    assert isinstance(theme.font, pygame.Font)
    assert isinstance(theme.title_font, pygame.Font)
    assert theme.hover_sound is None and theme.click_sound is None and theme.back_sound is None


def test_theme_keeps_given_font():
    font = pygame.Font(size=12)
    assert Theme(font=font).font is font
