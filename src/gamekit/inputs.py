"""Keyboard and mouse state, with controls declared by each game as a class:

    class GameControls(gamekit.Controls):
        left = Action("Left", {"azerty": K_q, "qwerty": K_a}, fixed=(K_LEFT,), mode="hold")
        jump = Action("Jump", {"azerty": K_SPACE, "qwerty": K_SPACE})

Game code then reads `Ref.inputs.jump` / `Ref.inputs.left` every frame. Because each action is
a class attribute, editors autocomplete the names and flag typos (with `inputs: "GameControls"`
annotated on the game's Ref).
"""
from __future__ import annotations

from typing import Literal, overload

import pygame

from gamekit.core import Core

PRESETS = ("azerty", "qwerty")
BUILTINS = ("escape", "enter", "debug", "toggle_fullscreen", "left_click", "left_held", "right_click")
# Instance attributes of Controls; an action with one of these names would be unreadable
_RESERVED = ("actions", "mapping", "target")
# Keys with a built-in meaning, which no action may be rebound to
_BUILTIN_KEYS = (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_F3, pygame.K_F11)
# Built-ins that are only true on the frame they happen
_BUILTIN_PRESSES = ("escape", "enter", "debug", "toggle_fullscreen", "left_click", "right_click")


class Action:
    """One control, declared as a class attribute of a `Controls` subclass; its name is the attribute's.

    On the class (`GameControls.jump`) it's the Action; on the instance (`Ref.inputs.jump`) it's
    the action's state: pressed this frame for "press" actions, held for "hold" actions.
    """

    def __init__(self, label: str, keys: dict[str, int], *, fixed: tuple[int, ...] = (),
                 mode: Literal["press", "hold"] = "press"):
        self.label = label
        # Default rebindable key for each layout preset
        self.keys = dict(keys)
        # Extra keys that always trigger the action and can't be rebound, like the arrows
        self.fixed = tuple(fixed)
        # "press": true only on the frame the key goes down. "hold": true while it's held.
        self.mode = mode
        self.name = ""

    def __set_name__(self, owner: type, name: str) -> None:
        self.name = name

    @overload
    def __get__(self, controls: None, owner: type | None = None) -> Action: ...
    @overload
    def __get__(self, controls: Controls, owner: type | None = None) -> bool: ...
    def __get__(self, controls, owner=None):
        if controls is None:
            return self
        return controls.held(self) if self.mode == "hold" else controls.pressed(self)

    def __repr__(self) -> str:
        return f"Action({self.name!r}, {self.label!r}, mode={self.mode!r})"


def _name(action: Action | str) -> str:
    return action.name if isinstance(action, Action) else action


class Controls:
    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        for name, value in vars(cls).items():
            if not isinstance(value, Action):
                continue
            taken_by_base = any(name in vars(base) for base in Controls.__mro__)
            if name in BUILTINS or name in _RESERVED or name.startswith("_") or taken_by_base:
                raise ValueError(f"Action name '{name}' is already taken; pick another name")

    @classmethod
    def declared_actions(cls) -> list[Action]:
        """Every Action of the class, parents first, in declaration order."""
        actions: dict[str, Action] = {}
        for klass in reversed(cls.__mro__):
            for name, value in vars(klass).items():
                if isinstance(value, Action):
                    actions[name] = value
        return list(actions.values())

    def __init__(self, preset: str = "azerty"):
        self.actions: list[Action] = self.declared_actions()
        names = [action.name for action in self.actions]
        self._keys: dict[str, int] = {}
        self._state: dict[str, bool] = {name: False for name in BUILTINS}
        # Per action: the bound keys currently down, and whether one went down this frame
        self._down: dict[str, set[int]] = {name: set() for name in names}
        self._pressed: dict[str, bool] = {name: False for name in names}

        # Key rebinding
        self.mapping: bool = False
        self.target: str = ""

        self.use_preset(preset)

    # Built-ins

    @property
    def escape(self) -> bool:
        return self._state["escape"]

    @property
    def enter(self) -> bool:
        return self._state["enter"]

    @property
    def debug(self) -> bool:
        """F3 this frame."""
        return self._state["debug"]

    @property
    def toggle_fullscreen(self) -> bool:
        """F11 or Alt+Enter this frame."""
        return self._state["toggle_fullscreen"]

    @property
    def left_click(self) -> bool:
        """True on the frame the left button went down, until something consumes it."""
        return self._state["left_click"]

    @left_click.setter
    def left_click(self, value: bool) -> None:
        self._consume("left_click", value)

    @property
    def left_held(self) -> bool:
        return self._state["left_held"]

    @property
    def right_click(self) -> bool:
        """True on the frame the right button went down, until something consumes it."""
        return self._state["right_click"]

    @right_click.setter
    def right_click(self, value: bool) -> None:
        self._consume("right_click", value)

    def _consume(self, name: str, value: bool) -> None:
        # Only False is allowed: a UI element that handled a click hides it from the rest of the frame
        if value:
            raise ValueError(f"{name} can only be set to False, to consume the click")
        self._state[name] = False

    def pressed(self, action: Action | str) -> bool:
        """True on the frame one of the action's keys went down, whatever the action's mode."""
        return self._pressed[_name(action)]

    def held(self, action: Action | str) -> bool:
        """True while any of the action's keys is down, whatever the action's mode."""
        return bool(self._down[_name(action)])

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

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:
            self._state["right_click"] = True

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

    def key_for(self, action: Action | str) -> int:
        return self._keys[_name(action)]

    def use_preset(self, preset: str) -> None:
        if preset not in PRESETS:
            raise ValueError(f"Unknown preset '{preset}', expected one of {PRESETS}")
        self._preset = preset
        for action in self.actions:
            self._keys[action.name] = action.keys[preset]
        # A held key may no longer be bound, and its key-up would be missed
        self.release_holds()

    def activate_input_setter(self, action: Action | str) -> None:
        self.mapping = True
        self.target = _name(action)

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
