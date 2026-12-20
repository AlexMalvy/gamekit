from dataclasses import dataclass
from enum import Enum


@dataclass(frozen=True)
class Position:
    """A cell on a grid, in cell units."""

    x: int
    y: int

    @property
    def coordinates(self) -> tuple[int, int]:
        return (self.x, self.y)

    def __add__(self, other: "Position") -> "Position":
        return Position(self.x + other.x, self.y + other.y)

    def __sub__(self, other: "Position") -> "Position":
        return Position(self.x - other.x, self.y - other.y)


class Direction(Enum):
    NORTH = 0
    EAST = 1
    SOUTH = 2
    WEST = 3

    def rotate_left(self) -> "Direction":
        return Direction((self.value - 1) % 4)

    def rotate_right(self) -> "Direction":
        return Direction((self.value + 1) % 4)

    def turn_around(self) -> "Direction":
        return Direction((self.value + 2) % 4)

    @property
    def delta(self) -> Position:
        return _DELTAS[self]


_DELTAS = {
    Direction.NORTH: Position(0, -1),
    Direction.EAST: Position(1, 0),
    Direction.SOUTH: Position(0, 1),
    Direction.WEST: Position(-1, 0),
}
