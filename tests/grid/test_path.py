import sys

import pytest

from gamekit.grid import Grid, Position
from gamekit.grid.path import find_path

P = Position


def test_straight_path():
    assert find_path(Grid(5, 5, 10), P(0, 0), P(3, 0)) == [P(1, 0), P(2, 0), P(3, 0)]


def test_routes_around_wall():
    wall = {P(1, 0), P(1, 1), P(1, 2)}
    path = find_path(Grid(5, 5, 10), P(0, 0), P(2, 0), is_blocked=wall.__contains__)
    assert path[-1] == P(2, 0) and not set(path) & wall
    assert len(path) == 8


def test_blocked_goal_stops_adjacent():
    path = find_path(Grid(5, 5, 10), P(0, 0), P(3, 0), is_blocked=lambda pos: pos == P(3, 0))
    assert path == [P(1, 0), P(2, 0)]


def test_blocked_goal_can_be_reached_when_asked():
    path = find_path(Grid(5, 5, 10), P(0, 0), P(2, 0), is_blocked=lambda pos: pos == P(2, 0),
                     stop_next_to_blocked_goal=False)
    assert path == []


def test_no_path_returns_empty():
    wall = {P(1, y) for y in range(5)}
    assert find_path(Grid(5, 5, 10), P(0, 0), P(4, 0), is_blocked=wall.__contains__) == []


def test_non_square_grid():
    assert find_path(Grid(6, 2, 10), P(0, 1), P(5, 1))[-1] == P(5, 1)


def test_missing_dependency_message(monkeypatch):
    for name in [m for m in sys.modules if m.startswith("pathfinding")]:
        monkeypatch.delitem(sys.modules, name)
    monkeypatch.setitem(sys.modules, "pathfinding", None)
    with pytest.raises(ImportError, match=r"gamekit\[grid\]"):
        find_path(Grid(2, 2, 10), P(0, 0), P(1, 1))


@pytest.mark.parametrize("start, goal", [(P(0, 0), P(5, 0)), (P(0, 0), P(-1, 0)), (P(-1, 0), P(2, 0))])
def test_positions_outside_grid_have_no_path(start, goal):
    assert find_path(Grid(5, 4, 10), start, goal) == []


WALL = {P(1, 0), P(1, 1), P(1, 2)}


def test_blocked_cells_route_around():
    assert find_path(Grid(5, 5, 10), P(0, 0), P(2, 0), blocked=WALL) == \
        find_path(Grid(5, 5, 10), P(0, 0), P(2, 0), is_blocked=WALL.__contains__)


def test_blocked_goal_stops_adjacent_with_blocked_cells():
    assert find_path(Grid(5, 5, 10), P(0, 0), P(3, 0), blocked=[P(3, 0)]) == [P(1, 0), P(2, 0)]


def test_blocked_start_still_moves():
    # The unit looking for a path stands on a blocked cell itself
    assert find_path(Grid(5, 5, 10), P(0, 0), P(2, 0), blocked=[P(0, 0)]) == [P(1, 0), P(2, 0)]


def test_blocked_cells_dont_stick_between_searches():
    grid = Grid(5, 5, 10)
    find_path(grid, P(0, 0), P(2, 0), blocked=WALL)
    assert find_path(grid, P(0, 0), P(2, 0)) == [P(1, 0), P(2, 0)]
    assert find_path(grid, P(0, 0), P(2, 0), blocked=[]) == [P(1, 0), P(2, 0)]


def test_blocked_cells_outside_the_grid_are_ignored():
    assert find_path(Grid(3, 1, 10), P(0, 0), P(2, 0), blocked=[P(-1, 0), P(9, 9)]) == [P(1, 0), P(2, 0)]


def test_blocked_and_is_blocked_combine():
    path = find_path(Grid(5, 5, 10), P(0, 0), P(2, 0), blocked={P(1, 0)},
                     is_blocked=lambda pos: pos in {P(1, 1), P(1, 2)})
    assert path == find_path(Grid(5, 5, 10), P(0, 0), P(2, 0), blocked=WALL)


def test_resized_grid_finds_new_cells():
    grid = Grid(3, 1, 10)
    find_path(grid, P(0, 0), P(2, 0), blocked=[])
    grid.width = 6
    assert find_path(grid, P(0, 0), P(5, 0), blocked=[])[-1] == P(5, 0)
