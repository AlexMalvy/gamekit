"""World scale: render at a reduced resolution and scale every spatial value to match.

A performance fallback, mainly for web builds where pygbag blits on the CPU.
"""
from gamekit.core import Core


def scaled(value: float) -> float:
    return value * Core.world_scale


def scaled_int(value: float) -> int:
    return round(value * Core.world_scale)


def thickness(value: int) -> int:
    """Scale a line or border thickness, never letting it vanish."""
    return max(1, round(value * Core.world_scale))
