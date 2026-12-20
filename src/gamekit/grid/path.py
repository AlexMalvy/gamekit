from collections.abc import Callable, Iterable
from weakref import WeakKeyDictionary

from gamekit.grid.grid import Grid
from gamekit.grid.position import Position

# One pathfinding grid per Grid, reused between searches: building its nodes is most of a search's cost
_path_grids: WeakKeyDictionary = WeakKeyDictionary()


def find_path(grid: Grid, start: Position, goal: Position, *,
              blocked: Iterable[Position] | None = None,
              is_blocked: Callable[[Position], bool] | None = None,
              stop_next_to_blocked_goal: bool = True) -> list[Position]:
    """Shortest orthogonal path (A*), excluding `start`. Empty when there is none, or when
    `start` or `goal` is outside the grid.

    Cells can't be crossed when they're in `blocked` (fast: units' cells, say) or when
    `is_blocked(pos)` is true (any rule, but asked of every cell on every search).
    When the goal itself is blocked (another unit stands there, say) and
    `stop_next_to_blocked_goal` is set, the path ends on the cell next to it.
    """
    try:
        from pathfinding.core.diagonal_movement import DiagonalMovement
        from pathfinding.core.grid import Grid as PathGrid
        from pathfinding.finder.a_star import AStarFinder
    except ImportError as error:
        raise ImportError("find_path needs the grid extra: pip install 'gamekit[grid]'") from error

    if not (grid.contains(start) and grid.contains(goal)):
        return []

    walls = {pos for pos in blocked or () if grid.contains(pos)}
    if is_blocked is not None:
        walls |= {Position(x, y) for y in range(grid.height) for x in range(grid.width) if is_blocked(Position(x, y))}

    goal_blocked = goal in walls
    if goal_blocked and not stop_next_to_blocked_goal:
        return []
    walls -= {start, goal}

    cached = _path_grids.get(grid)
    if cached is None or (cached.width, cached.height) != (grid.width, grid.height):
        cached = PathGrid(width=grid.width, height=grid.height)
        _path_grids[grid] = cached
    cached.cleanup()
    for pos in walls:
        cached.node(pos.x, pos.y).walkable = False
    try:
        finder = AStarFinder(diagonal_movement=DiagonalMovement.never)
        nodes, _ = finder.find_path(cached.node(*start.coordinates), cached.node(*goal.coordinates), cached)
    finally:
        # The grid is shared by later searches
        for pos in walls:
            cached.node(pos.x, pos.y).walkable = True

    path = [Position(node.x, node.y) for node in nodes[1:]]
    if goal_blocked and path:
        path.pop()
    return path
