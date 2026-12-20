from collections.abc import Callable, Iterable

import pygame

from gamekit.grid.position import Direction, Position

IsFree = Callable[[Position], bool] | None


class Grid:
    """Grid geometry. Knows nothing about what stands on it: pass `is_free` to filter occupied cells.

    Queries never return positions outside the grid.
    """

    def __init__(self, width: int, height: int, cell_size: int):
        self.width, self.height, self.cell_size = width, height, cell_size

    def contains(self, pos: Position) -> bool:
        return 0 <= pos.x < self.width and 0 <= pos.y < self.height

    def rect(self, pos: Position) -> pygame.Rect:
        size = self.cell_size
        return pygame.Rect(pos.x * size, pos.y * size, size, size)

    def pos_at(self, point: tuple[float, float]) -> Position | None:
        """The cell under a pixel position, or None outside the grid."""
        pos = Position(int(point[0] // self.cell_size), int(point[1] // self.cell_size))
        return pos if self.contains(pos) else None

    @property
    def pixel_rect(self) -> pygame.Rect:
        return pygame.Rect(0, 0, self.width * self.cell_size, self.height * self.cell_size)

    @staticmethod
    def distance(a: Position, b: Position) -> int:
        """Number of orthogonal steps between two cells."""
        return abs(a.x - b.x) + abs(a.y - b.y)

    @staticmethod
    def direction_to(origin: Position, target: Position) -> Direction | None:
        """Main direction from origin to target; horizontal wins over vertical."""
        diff = target - origin
        if diff.x < 0:
            return Direction.WEST
        if diff.x > 0:
            return Direction.EAST
        if diff.y < 0:
            return Direction.NORTH
        if diff.y > 0:
            return Direction.SOUTH
        return None

    def positions_in_radius(self, center: Position, radius: int, *, include_center: bool = False,
                            is_free: IsFree = None) -> list[Position]:
        """Cells within `radius` orthogonal steps of `center` (a diamond)."""
        positions = []
        for dy in range(-radius, radius + 1):
            span = radius - abs(dy)
            for dx in range(-span, span + 1):
                if dx == 0 and dy == 0 and not include_center:
                    continue
                positions.append(Position(center.x + dx, center.y + dy))
        return self._keep(positions, is_free)

    def positions_in_line(self, start: Position, length: int, direction: Direction | None = None, *,
                          include_start: bool = False, is_free: IsFree = None) -> list[Position]:
        """Cells in a straight line from `start`; all four directions when `direction` is None."""
        directions = [direction] if direction else list(Direction)
        positions = [start] if include_start else []
        for current in directions:
            step = current.delta
            positions += [Position(start.x + step.x * n, start.y + step.y * n) for n in range(1, length + 1)]
        return self._keep(positions, is_free)

    def closest(self, origin: Position, candidates: Iterable[Position]) -> list[Position]:
        """All candidates tied at the shortest distance from origin."""
        candidates = list(candidates)
        if not candidates:
            return []
        best = min(self.distance(origin, pos) for pos in candidates)
        return [pos for pos in candidates if self.distance(origin, pos) == best]

    def _keep(self, positions: list[Position], is_free: IsFree) -> list[Position]:
        return [pos for pos in positions if self.contains(pos) and (is_free is None or is_free(pos))]
