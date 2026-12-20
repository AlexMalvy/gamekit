import time

import pygame

from gamekit.core import Core


class FrameProfiler:
    # Measures how long update() and draw() take each frame, independently of
    # the FPS cap, and shows avg/max over a short window. Toggled with F3.
    def __init__(self, window: float = 1.0):
        self.visible = False
        self.window = window

        self.samples: dict[str, list[float]] = {"update": [], "draw": []}
        self.window_start = time.perf_counter()
        self.lines: list[pygame.Surface] = []

        self._mark = 0.0

    def start(self) -> None:
        self._mark = time.perf_counter()

    def lap(self, section: str) -> None:
        now = time.perf_counter()
        self.samples[section].append((now - self._mark) * 1000)
        self._mark = now

    def update(self) -> None:
        if Core.inputs.debug:
            self.visible = not self.visible

        now = time.perf_counter()
        if now - self.window_start < self.window:
            return
        self.window_start = now

        frames = [update + draw for update, draw in zip(self.samples["update"], self.samples["draw"])]
        if not frames:
            return

        text = [f"FPS {Core.clock.get_fps():5.1f}   frames {len(frames)}"]
        for name, values in (*self.samples.items(), ("frame", frames)):
            text.append(f"{name:<7}avg {sum(values) / len(values):5.2f} ms   max {max(values):5.2f} ms")

        for values in self.samples.values():
            values.clear()

        # Text is only rendered once per window so the overlay barely costs anything
        if self.visible:
            self.lines = [Core.theme.font.render(line, True, "white") for line in text]
            # Also goes to the browser console under pygbag
            print(" | ".join(text))

    def draw(self) -> None:
        if not self.visible or not self.lines:
            return

        line_height = self.lines[0].get_height()
        width = max(line.get_width() for line in self.lines)
        background = pygame.Surface((width + 20, line_height * len(self.lines) + 20), pygame.SRCALPHA)
        background.fill((0, 0, 0, 170))
        Core.screen.blit(background, (10, 10))

        for index, line in enumerate(self.lines):
            Core.screen.blit(line, (20, 20 + index * line_height))
