"""Shared engine state.

Every game declares its own global as a subclass::

    class Ref(gamekit.Core):
        player: "Player" = None

and keeps writing ``Ref.screen``, ``Ref.inputs`` or ``Ref.player`` as usual.
Engine fields live on ``Core`` so the library can read them without knowing
about the game; game fields stay on ``Ref``.
"""
from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    import pygame

    from gamekit.audio import Audio
    from gamekit.camera import Camera
    from gamekit.display import Display
    from gamekit.scenes import SceneManager
    from gamekit.theme import Theme


try:
    # Imported once: a failing import isn't cached, and retrying it on every Ref write is slow on web
    import annotationlib  # novermin  (Python 3.14+, guarded by the ImportError fallback)
except ImportError:
    annotationlib = None


def _own_annotation_names(klass: type) -> set[str]:
    """Names annotated in the class body itself, without evaluating them.

    From Python 3.14, annotations are lazy (PEP 649) and no longer sit in the
    class __dict__ unless the module uses `from __future__ import annotations`.
    """
    if annotationlib is None:
        return set(vars(klass).get("__annotations__", {}))
    return set(annotationlib.get_annotations(klass, format=annotationlib.Format.FORWARDREF))  # novermin


_core_fields: frozenset[str] | None = None


def _engine_fields() -> frozenset[str]:
    """Core's field names, computed once: they're checked on every Ref write."""
    global _core_fields
    if _core_fields is None:
        _core_fields = frozenset(_own_annotation_names(Core))
    return _core_fields


class CoreMeta(type):
    def __new__(mcs, name, bases, namespace, **kwargs):
        cls = super().__new__(mcs, name, bases, namespace, **kwargs)
        core = globals().get("Core")
        if core is not None:
            # A value would shadow the engine's field. A bare annotation (`assets: "Assets"`) only
            # narrows its type for the game's editor, and is allowed.
            assigned = {key for key in namespace if not key.startswith("__")}
            for field in sorted(assigned & _engine_fields()):
                raise TypeError(f"'{field}' is a gamekit.Core field; pick another name "
                                f"(a bare annotation, without a value, can narrow its type)")
        return cls

    def __setattr__(cls, name, value):
        # Engine fields always live on Core, even when a game re-annotates them for typing
        core = globals().get("Core")
        if core is not None and cls is not core and name in _engine_fields():
            type.__setattr__(core, name, value)
            return
        # Otherwise write to the class that declares the attribute, so a game field stays on Ref
        for klass in cls.__mro__:
            if name in vars(klass) or (isinstance(klass, CoreMeta) and name in _own_annotation_names(klass)):
                type.__setattr__(klass, name, value)
                return
        type.__setattr__(cls, name, value)


class Core(metaclass=CoreMeta):
    # Engine objects are typed without `| None`: run_async creates them all before the game's
    # setup() runs, so game code never sees None, and editors shouldn't warn on every use
    app_name: str = ""

    screen: pygame.Surface = None
    display: Display = None
    clock: pygame.time.Clock = None
    deltatime: float = 0.0
    running: bool = False

    # The game's Controls subclass instance. Typed Any so a game's Ref can narrow it for its
    # editor (`inputs: "GameControls"`) in every type-checking mode, and so games that don't
    # narrow it don't get false errors on their own actions
    inputs: Any = None
    mouse: pygame.Rect = None

    audio: Audio = None
    # The game's own asset container; the library never reads it. Narrow it in the game's Ref
    # with a bare annotation (`assets: "Assets"`) for editor completion
    assets: Any = None

    manager: SceneManager = None
    camera: Camera = None
    theme: Theme = None
    font: pygame.Font = None

    world_scale: float = 1.0
    debug: bool = False
