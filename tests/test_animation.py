import pygame

from gamekit import Core
from gamekit.animation import Animation


def frames(n=3):
    return [pygame.Surface((4, 4)) for _ in range(n)]


def test_loops():
    anim = Animation(frames(), frame_time=0.1)
    for _ in range(3):
        anim.update(0.1)
    assert anim.index == 0 and not anim.finished


def test_one_shot_holds_last_frame_and_finishes():
    source = frames()
    anim = Animation(source, frame_time=0.1, loop=False)
    for _ in range(5):
        anim.update(0.1)
    assert anim.finished and anim.frame is source[-1]


def test_reset_restarts():
    anim = Animation(frames(), loop=False)
    for _ in range(5):
        anim.update(0.1)
    anim.reset()
    assert anim.index == 0 and not anim.finished


def test_uses_core_deltatime_by_default():
    Core.deltatime = 0.1
    anim = Animation(frames(), frame_time=0.1)
    anim.update()
    assert anim.index == 1


def test_flipped_frame_cached():
    anim = Animation(frames())
    assert anim.get_frame(flip_x=True) is anim.get_frame(flip_x=True)
    assert anim.get_frame() is anim.frame
