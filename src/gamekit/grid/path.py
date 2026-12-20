from collections.abc import Callable

from gamekit.grid.grid import Grid
from gamekit.grid.position import Position


def find_path(grid: Grid, start: Position, goal: Position, *,
              is_blocked: Callable[[Position], bool] | None = None,
              stop_next_to_blocked_goal: bool = True) -> list[Position]:
    """Shortest orthogonal path (A*), excluding `start`. Empty when there is none, or when
    `start` or `goal` is outside the grid.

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

    def walkable(pos: Position) -> int:
        if pos in (start, goal):
            return 1
        return 0 if is_blocked and is_blocked(pos) else 1

    goal_blocked = bool(is_blocked and is_blocked(goal))
    if goal_blocked and not stop_next_to_blocked_goal:
        return []

    matrix = [[walkable(Position(x, y)) for x in range(grid.width)] for y in range(grid.height)]
    path_grid = PathGrid(matrix=matrix)
    finder = AStarFinder(diagonal_movement=DiagonalMovement.never)
    nodes, _ = finder.find_path(path_grid.node(*start.coordinates), path_grid.node(*goal.coordinates), path_grid)

    path = [Position(node.x, node.y) for node in nodes[1:]]
    if goal_blocked and path:
        path.pop()
    return path
