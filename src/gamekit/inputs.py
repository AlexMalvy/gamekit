"""Keyboard and mouse state, with actions declared by each game.

    Action("jump", "Jump", {"azerty": K_SPACE, "qwerty": K_SPACE})
    Action("left", "Left", {"azerty": K_q, "qwerty": K_a}, fixed=(K_LEFT,), mode="hold")

Game code then reads `Ref.inputs.jump` / `Ref.inputs.left` every frame.
"""
from dataclasses import dataclass
from typing import Literal

import pygame

from gamekit.core import Core

PRESETS = ("azerty", "qwerty")
BUILTINS = ("escape", "enter", "debug", "toggle_fullscreen", "left_click", "left_held")
# Instance attributes of Inputs; an action with one of these names would be unreadable
_RESERVED = ("actions", "mapping", "target")
# Keys with a built-in meaning, which no action may be rebound to
_BUILTIN_KEYS = (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_F3, pygame.K_F11)
# Built-ins that are only true on the frame they happen
_BUILTIN_PRESSES = ("escape", "enter", "debug", "toggle_fullscreen", "left_click")


@dataclass(frozen=True)
class Action:
    name: str
    label: str
    # Default rebindable key for each layout preset
    keys: dict[str, int]
    # Extra keys that always trigger the action and can't be rebound, like the arrows
    fixed: tuple[int, ...] = ()
    # "press": true only on the frame the key goes down. "hold": true while it's held.
    mode: Literal["press", "hold"] = "press"


class Inputs:
    def __init__(self, actions: list[Action], preset: str = "azerty"):
        names = set()
        for action in actions:
            if action.name in BUILTINS or action.name in _RESERVED or action.name in names or hasattr(Inputs, action.name) or action.name.startswith("_"):
                raise ValueError(f"Action name '{action.name}' is already taken; pick another name")
            names.add(action.name)

        self.actions: list[Action] = list(actions)
        self._by_name: dict[str, Action] = {action.name: action for action in actions}
        self._keys: dict[str, int] = {}
        self._state: dict[str, bool] = {name: False for name in BUILTINS}
        # Per action: the bound keys currently down, and whether one went down this frame
        self._down: dict[str, set[int]] = {name: set() for name in names}
        self._pressed: dict[str, bool] = {name: False for name in names}

        # Key rebinding
        self.mapping: bool = False
        self.target: str = ""

        self.use_preset(preset)

    def __getattr__(self, name: str) -> bool:
        # Only called for names that aren't regular attributes
        state = self.__dict__.get("_state")
        if state is not None and name in state:
            return state[name]
        actions = self.__dict__.get("_by_name")
        if actions is not None and name in actions:
            return self.held(name) if actions[name].mode == "hold" else self.pressed(name)
        raise AttributeError(name)

    def pressed(self, name: str) -> bool:
        """True on the frame one of the action's keys went down, whatever the action's mode."""
        return self._pressed[name]

    def held(self, name: str) -> bool:
        """True while any of the action's keys is down, whatever the action's mode."""
        return bool(self._down[name])

    # Frame update

    def update(self) -> None:
        self.refresh()
        if Core.mouse is not None:
            Core.mouse.x, Core.mouse.y = pygame.mouse.get_pos()
        for event in pygame.event.get():
            self.handle_event(event)

    def refresh(self) -> None:
        """Reset everything that is only true on the frame it happened."""
        for name in _BUILTIN_PRESSES:
            self._state[name] = False
        for name in self._pressed:
            self._pressed[name] = False

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.QUIT:
            Core.running = False

        elif event.type == pygame.WINDOWFOCUSLOST:
            # The key-up events of keys released elsewhere never arrive
            self.release_holds()

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self._state["left_click"] = True
            self._state["left_held"] = True

        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self._state["left_held"] = False

        elif event.type == pygame.KEYDOWN:
            self._key_down(event)

        elif event.type == pygame.KEYUP:
            for action in self.actions:
                self._down[action.name].discard(event.key)

    def _key_down(self, event: pygame.event.Event) -> None:
        # Global shortcut, checked first so it works mid-rebind and Alt+Enter doesn't count as Enter
        is_return = event.key in (pygame.K_RETURN, pygame.K_KP_ENTER)
        if event.key == pygame.K_F11 or (is_return and event.mod & pygame.KMOD_ALT):
            self._state["toggle_fullscreen"] = True
            return

        # While rebinding, the key press only goes to the rebind, so it can't also
        # trigger a scene shortcut (Enter leaving settings, Space starting the game...)
        if self.mapping:
            if event.key == pygame.K_ESCAPE:
                self.cancel_input_setter()
            else:
                self._rebind(self.target, event.key)
            return

        if event.key == pygame.K_ESCAPE:
            self._state["escape"] = True
        if is_return:
            self._state["enter"] = True
        if event.key == pygame.K_F3:
            self._state["debug"] = True

        for action in self.actions:
            if self._matches(action, event.key):
                self._down[action.name].add(event.key)
                self._pressed[action.name] = True

    def release_holds(self) -> None:
        """Forget every key held down, e.g. when key-up events may be missed."""
        for keys in self._down.values():
            keys.clear()

    def _matches(self, action: Action, key: int) -> bool:
        return key == self._keys[action.name] or key in action.fixed

    # Bindings

    def key_for(self, name: str) -> int:
        return self._keys[name]

    def use_preset(self, preset: str) -> None:
        if preset not in PRESETS:
            raise ValueError(f"Unknown preset '{preset}', expected one of {PRESETS}")
        self._preset = preset
        for action in self.actions:
            self._keys[action.name] = action.keys[preset]
        # A held key may no longer be bound, and its key-up would be missed
        self.release_holds()

    def activate_input_setter(self, name: str) -> None:
        self.mapping = True
        self.target = name

    def cancel_input_setter(self) -> None:
        self.mapping = False
        self.target = ""

    def _rebind(self, name: str, key: int) -> None:
        """Bind `key` to `name`. Keys with a fixed meaning are refused and rebinding stays active."""
        fixed_keys = {fixed for action in self.actions for fixed in action.fixed}
        if key in _BUILTIN_KEYS or key in fixed_keys:
            return
        if name in self._keys:
            # A key drives a single action: whoever had it takes this action's old key
            for other, other_key in self._keys.items():
                if other != name and other_key == key:
                    self._keys[other] = self._keys[name]
            self._keys[name] = key
        self.release_holds()
        self.cancel_input_setter()

    def get_bindings(self) -> dict[str, str]:
        """Bindings by key name rather than code, so save files stay readable."""
        return {name: pygame.key.name(key) for name, key in self._keys.items()}

    def set_bindings(self, bindings: dict[str, str]) -> None:
        """Apply saved bindings; unknown actions and invalid key names are ignored."""
        for name, key_name in bindings.items():
            if name not in self._keys or not isinstance(key_name, str):
                continue
            try:
                self._keys[name] = pygame.key.key_code(key_name)
            except ValueError:
                continue

        # A hand-edited or corrupted file can give two actions the same key: those go back to defaults
        defaults = {action.name: action.keys[self._preset] for action in self.actions}
        keys = list(self._keys.values())
        for name, key in self._keys.items():
            if keys.count(key) > 1:
                self._keys[name] = defaults[name]
