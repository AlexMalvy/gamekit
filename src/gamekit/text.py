import pygame

CACHE_LIMIT = 512

_cache: dict[tuple, pygame.Surface] = {}


def render_text(font: pygame.Font, text: str, color, *, outline: int = 0, wraplength: int = 0) -> pygame.Surface:
    """Render text once and reuse the surface; rendering every frame is slow, especially on web."""
    color = pygame.Color(color)
    # pygame.Color is unhashable, so the cache key holds its components instead
    key = (id(font), text, tuple(color), outline, wraplength)
    surface = _cache.get(key)
    if surface is None:
        if len(_cache) > CACHE_LIMIT:
            _cache.clear()
        font.outline = outline
        surface = font.render(text, True, color, wraplength=wraplength)
        font.outline = 0
        _cache[key] = surface
    return surface
