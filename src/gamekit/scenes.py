import pygame

from gamekit.core import Core


class Scene:
    """A screen of the game. Reach the manager through `Core.manager` (or `Ref.manager`)."""

    def update(self) -> None: pass
    def draw(self) -> None: pass
    def reset(self) -> None: pass
    def leave(self) -> None: pass


class SceneManager:
    def __init__(self):
        self.scenes: dict[str, Scene] = {}
        self.current: Scene | None = None
        self.current_name: str | None = None
        self.previous: str | None = None

    def register(self, name: str, scene: Scene) -> None:
        if name == "quit" or name in self.scenes:
            raise ValueError(f"Scene name '{name}' is reserved or already registered")
        self.scenes[name] = scene

    def switch(self, name: str, *, reset: bool = True) -> None:
        """Go to a scene. With reset=False it resumes where it was, e.g. back from a pause or settings screen."""
        if name == "quit":
            pygame.event.post(pygame.event.Event(pygame.QUIT))
            return

        scene = self.scenes[name]
        if Core.inputs is not None:
            Core.inputs.cancel_input_setter()
        if self.current:
            self.current.leave()
        self.previous = self.current_name
        self.current, self.current_name = scene, name
        if reset:
            scene.reset()
