import types

import pygame

from gamekit import Core, debug
from gamekit.debug import FrameProfiler
from gamekit.theme import Theme


def setup_core(debug_pressed):
    Core.inputs = types.SimpleNamespace(debug=debug_pressed)
    Core.clock = pygame.time.Clock()
    Core.theme = Theme()


def test_debug_toggles_visibility():
    setup_core(True)
    profiler = FrameProfiler()
    profiler.update()
    assert profiler.visible
    profiler.update()
    assert not profiler.visible


def test_window_summarises_and_clears_samples(monkeypatch, screen):
    setup_core(False)
    now = [0.0]
    monkeypatch.setattr(debug.time, "perf_counter", lambda: now[0])
    profiler = FrameProfiler(window=1.0)
    profiler.visible = True
    for _ in range(3):
        profiler.start()
        now[0] += 0.002
        profiler.lap("update")
        now[0] += 0.003
        profiler.lap("draw")
    now[0] += 1.0
    profiler.update()
    assert len(profiler.lines) == 4
    assert all(not values for values in profiler.samples.values())
    profiler.draw()
