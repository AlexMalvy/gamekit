from gamekit import Core
from gamekit.scaling import scaled, scaled_int, thickness


def test_thickness_never_below_one():
    Core.world_scale = 0.1
    assert thickness(2) == 1


def test_scaled_int_rounds():
    Core.world_scale = 2 / 3
    assert scaled_int(150) == 100


def test_scaled_multiplies():
    Core.world_scale = 0.5
    assert scaled(200) == 100
