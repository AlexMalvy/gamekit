import types

import pygame
import pytest

from gamekit import Core
from gamekit.camera import Camera


@pytest.fixture
def camera(screen):
    Core.mouse = pygame.Rect(400, 300, 1, 1)  # screen centre: no edge scrolling
    Core.inputs = types.SimpleNamespace()
    return Camera()


def test_offset_convert_inverse(camera):
    camera.rect.topleft = (100, 50)
    rect = pygame.Rect(150, 80, 10, 10)
    assert camera.convert(camera.offset(rect)) == rect
    assert camera.offset(rect).topleft == (50, 30)


def test_follow_centers_and_clamps(camera):
    bounds = pygame.Rect(0, 0, 2000, 2000)
    target = types.SimpleNamespace(rect=pygame.Rect(1000, 1000, 10, 10))
    camera.follow(target, bounds=bounds)
    camera.update()
    assert camera.rect.center == target.rect.center
    target.rect.topleft = (5, 5)
    camera.update()
    assert camera.rect.topleft == (0, 0)


def test_free_scroll_moves_by_speed_times_dt(camera):
    Core.inputs.right = True
    Core.deltatime = 0.5
    camera.free_scroll(speed=200)
    camera.update()
    assert camera.rect.x == 100


def test_edge_scroll_with_mouse_at_left_edge(camera):
    camera.rect.x = 500
    Core.mouse.x = 10  # screen coordinates
    Core.deltatime = 0.5
    camera.free_scroll(speed=200, edge=50)
    camera.update()
    assert camera.rect.x == 400


def test_free_scroll_clamped_to_bounds(camera):
    Core.inputs.left = True
    Core.deltatime = 1
    camera.free_scroll(bounds=pygame.Rect(0, 0, 2000, 2000))
    camera.update()
    assert camera.rect.x == 0


def test_missing_action_names_are_false(camera):
    Core.deltatime = 1
    camera.free_scroll()
    camera.update()
    assert camera.rect.topleft == (0, 0)


def test_stop_disables_behavior(camera):
    Core.inputs.right = True
    Core.deltatime = 1
    camera.free_scroll()
    camera.stop()
    camera.update()
    assert camera.rect.x == 0
