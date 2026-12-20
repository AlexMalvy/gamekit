import pygame

from gamekit.grid import Direction, Grid, Position

P = Position


def test_radius_is_manhattan_diamond():
    grid = Grid(11, 11, 10)
    assert len(grid.positions_in_radius(P(5, 5), 1)) == 4
    assert len(grid.positions_in_radius(P(5, 5), 2)) == 12
    assert P(5, 5) in grid.positions_in_radius(P(5, 5), 1, include_center=True)


def test_radius_clipped_at_corner():
    assert set(Grid(5, 5, 10).positions_in_radius(P(0, 0), 1)) == {P(1, 0), P(0, 1)}


def test_line_east_respects_width():
    assert Grid(5, 5, 10).positions_in_line(P(3, 2), 3, Direction.EAST) == [P(4, 2)]


def test_line_south_stops_at_last_row():
    assert Grid(5, 5, 10).positions_in_line(P(0, 3), 3, Direction.SOUTH) == [P(0, 4)]


def test_line_all_directions_with_start():
    line = Grid(5, 5, 10).positions_in_line(P(2, 2), 1, include_start=True)
    assert set(line) == {P(2, 2), P(2, 1), P(2, 3), P(1, 2), P(3, 2)}


def test_contains_rejects_width_and_height():
    grid = Grid(5, 4, 10)
    assert not grid.contains(P(5, 0)) and not grid.contains(P(0, 4)) and not grid.contains(P(-1, 0))
    assert grid.contains(P(4, 3))


def test_is_free_filters():
    grid = Grid(5, 5, 10)
    result = grid.positions_in_radius(P(2, 2), 1, is_free=lambda pos: pos != P(1, 2))
    assert P(1, 2) not in result and len(result) == 3


def test_pos_at_and_rect():
    grid = Grid(5, 5, 10)
    assert grid.pos_at((25, 41)) == P(2, 4)
    assert grid.pos_at((50, 0)) is None and grid.pos_at((-1, 0)) is None
    assert grid.rect(P(2, 4)) == pygame.Rect(20, 40, 10, 10)
    assert grid.pixel_rect == pygame.Rect(0, 0, 50, 50)


def test_direction_rotations_and_to():
    assert Direction.NORTH.rotate_right() is Direction.EAST
    assert Direction.NORTH.rotate_left() is Direction.WEST
    assert Direction.EAST.turn_around() is Direction.WEST
    assert Direction.SOUTH.delta == P(0, 1)
    grid = Grid(5, 5, 10)
    assert grid.direction_to(P(2, 2), P(0, 0)) is Direction.WEST
    assert grid.direction_to(P(2, 2), P(2, 2)) is None


def test_distance_and_closest():
    grid = Grid(9, 9, 10)
    assert grid.distance(P(0, 0), P(2, 3)) == 5
    assert grid.closest(P(0, 0), [P(1, 1), P(2, 0), P(0, 2), P(5, 5)]) == [P(1, 1), P(2, 0), P(0, 2)]


def test_position_math_and_hash():
    assert P(1, 2) + P(3, 4) == P(4, 6) and P(1, 2) - P(1, 1) == P(0, 1)
    assert P(1, 2).coordinates == (1, 2)
    assert len({P(1, 2), P(1, 2)}) == 1
