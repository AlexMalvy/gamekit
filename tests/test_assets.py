import pygame
import pytest

from gamekit import Core
from gamekit.assets import load_image, load_sheet


@pytest.fixture(autouse=True)
def video(screen):
    """convert_alpha() needs a display mode."""


def save(tmp_path, size, name="img.png", left_red=False):
    surface = pygame.Surface(size, pygame.SRCALPHA)
    if left_red:
        surface.fill("red", pygame.Rect(0, 0, 1, size[1]))
    path = tmp_path / name
    pygame.image.save(surface, path)
    return path


def test_load_sheet_splits_square_frames(tmp_path):
    frames = load_sheet(save(tmp_path, (96, 32)))
    assert [frame.get_size() for frame in frames] == [(32, 32)] * 3


def test_load_sheet_frame_count(tmp_path):
    assert len(load_sheet(save(tmp_path, (100, 20)), frame_count=4)) == 4


def test_world_scale_applies(tmp_path):
    Core.world_scale = 0.5
    assert load_image(save(tmp_path, (32, 32))).get_size() == (16, 16)


def test_flip_x(tmp_path):
    image = load_image(save(tmp_path, (4, 4), left_red=True), flip_x=True)
    assert image.get_at((3, 0))[:3] == (255, 0, 0)
