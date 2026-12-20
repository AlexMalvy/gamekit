import pygame

from gamekit import Core
from gamekit.theme import Theme
from gamekit.ui import layout


def test_place_in_row_fillers_share_space():
    a, b = pygame.Rect(0, 0, 100, 10), pygame.Rect(0, 0, 100, 10)
    layout.place_in_row(pygame.Rect(0, 0, 500, 10), [a, None, b], padding=0)
    assert (a.left, b.left) == (0, 400)


def test_place_in_row_padding_and_spacing():
    a, b = pygame.Rect(0, 0, 10, 10), pygame.Rect(0, 0, 10, 10)
    layout.place_in_row(pygame.Rect(100, 0, 500, 10), [a, b], padding=5, spacing=3)
    assert (a.left, b.left) == (108, 121)


def test_screen_center_x(screen):
    assert layout.screen_center_x(pygame.Rect(0, 0, 100, 10)) == 350


def test_align_center_single_and_list():
    ref = pygame.Rect(0, 0, 100, 100)
    single, many = pygame.Rect(0, 0, 10, 10), [pygame.Rect(0, 0, 10, 10)]
    layout.align_center(ref, single)
    layout.align_center(ref, many)
    assert single.center == many[0].center == (50, 50)


def test_draw_title_and_border_with_theme(screen):
    Core.theme = Theme()
    layout.draw_title("Settings")
    layout.draw_border(pygame.Rect(10, 10, 20, 20))
