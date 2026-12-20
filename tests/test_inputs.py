import pygame
import pytest
from pygame.locals import K_LEFT, K_RETURN, K_ESCAPE, K_SPACE, K_a, K_e, K_q, KMOD_ALT

from gamekit import Core
from gamekit.inputs import Action, Controls


class GameControls(Controls):
    left = Action("Left", {"azerty": K_q, "qwerty": K_a}, fixed=(K_LEFT,), mode="hold")
    jump = Action("Jump", {"azerty": K_SPACE, "qwerty": K_SPACE})


def down(key, mod=0):
    return pygame.event.Event(pygame.KEYDOWN, key=key, mod=mod)


def up(key):
    return pygame.event.Event(pygame.KEYUP, key=key, mod=0)


@pytest.fixture
def inputs():
    return GameControls()


def test_press_action_true_one_frame(inputs):
    inputs.handle_event(down(K_SPACE))
    assert inputs.jump
    inputs.refresh()
    assert not inputs.jump


def test_hold_action_until_keyup(inputs):
    inputs.handle_event(down(K_q))
    inputs.refresh()
    assert inputs.left
    inputs.handle_event(up(K_q))
    assert not inputs.left


def test_fixed_key_drives_hold_action(inputs):
    inputs.handle_event(down(K_LEFT))
    assert inputs.left


def test_preset_switch(inputs):
    inputs.use_preset("qwerty")
    assert inputs.key_for("left") == K_a


def test_rebind_consumes_keypress(inputs):
    inputs.activate_input_setter("jump")
    inputs.handle_event(down(K_e))
    assert inputs.key_for("jump") == K_e
    assert not inputs.jump
    assert not inputs.mapping


def test_escape_cancels_rebind(inputs):
    inputs.activate_input_setter("jump")
    inputs.handle_event(down(K_ESCAPE))
    assert not inputs.mapping
    assert inputs.key_for("jump") == K_SPACE
    assert not inputs.escape


def test_rebind_to_used_key_swaps(inputs):
    inputs.activate_input_setter("jump")
    inputs.handle_event(down(K_q))
    assert inputs.key_for("jump") == K_q
    assert inputs.key_for("left") == K_SPACE


def test_alt_enter_toggles_fullscreen_not_enter(inputs):
    inputs.handle_event(down(K_RETURN, KMOD_ALT))
    assert inputs.toggle_fullscreen
    assert not inputs.enter


def test_quit_event_stops_running(inputs):
    Core.running = True
    inputs.handle_event(pygame.event.Event(pygame.QUIT))
    assert Core.running is False


def test_builtin_name_rejected():
    with pytest.raises(ValueError, match="escape"):
        class Bad(Controls):
            escape = Action("Esc", {"azerty": K_e, "qwerty": K_e})


def test_method_name_rejected():
    with pytest.raises(ValueError, match="update"):
        class Bad(Controls):
            update = Action("U", {"azerty": K_e, "qwerty": K_e})


def test_bindings_roundtrip_ignores_garbage(inputs):
    inputs.set_bindings({"jump": "e", "nope": "x", "left": "not a key"})
    assert inputs.key_for("jump") == K_e
    assert inputs.key_for("left") == K_q
    assert inputs.get_bindings() == {"left": "q", "jump": "e"}


def test_unknown_attribute_raises(inputs):
    with pytest.raises(AttributeError):
        inputs.nope


def test_mouse_click_and_held(inputs):
    inputs.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(0, 0)))
    assert inputs.left_click and inputs.left_held
    inputs.refresh()
    assert not inputs.left_click and inputs.left_held
    inputs.handle_event(pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=(0, 0)))
    assert not inputs.left_held


@pytest.mark.parametrize("name", ["target", "mapping", "actions"])
def test_instance_attribute_names_rejected(name):
    with pytest.raises(ValueError, match=name):
        type("Bad", (Controls,), {name: Action("X", {"azerty": K_e, "qwerty": K_e})})


def test_rebind_to_fixed_key_refused(inputs):
    inputs.activate_input_setter("jump")
    inputs.handle_event(down(K_LEFT))
    assert inputs.key_for("jump") == K_SPACE
    assert inputs.mapping


@pytest.mark.parametrize("key", [K_RETURN, pygame.K_KP_ENTER, pygame.K_F3])
def test_rebind_to_builtin_key_refused(inputs, key):
    inputs.activate_input_setter("jump")
    inputs.handle_event(down(key))
    assert inputs.key_for("jump") == K_SPACE
    assert inputs.mapping and not inputs.enter


def test_loaded_duplicate_bindings_fall_back_to_defaults(inputs):
    inputs.set_bindings({"left": "x", "jump": "x"})
    assert inputs.key_for("left") == K_q and inputs.key_for("jump") == K_SPACE


def test_focus_loss_releases_hold_actions(inputs):
    inputs.handle_event(down(K_q))
    inputs.handle_event(pygame.event.Event(pygame.WINDOWFOCUSLOST))
    assert not inputs.left


def test_preset_change_releases_hold_actions(inputs):
    inputs.handle_event(down(K_q))
    inputs.use_preset("qwerty")
    assert not inputs.left


def test_press_action_can_be_read_as_held(inputs):
    inputs.handle_event(down(K_SPACE))
    inputs.refresh()
    assert not inputs.pressed("jump") and inputs.held("jump")
    assert not inputs.jump  # its declared mode is still "press"


def test_hold_action_can_be_read_as_pressed(inputs):
    inputs.handle_event(down(K_q))
    assert inputs.pressed("left") and inputs.held("left")
    inputs.refresh()
    assert not inputs.pressed("left") and inputs.held("left")
    inputs.handle_event(up(K_q))
    assert not inputs.held("left")


def test_held_until_every_bound_key_is_up(inputs):
    inputs.handle_event(down(K_q))
    inputs.handle_event(down(K_LEFT))
    inputs.handle_event(up(K_q))
    assert inputs.held("left") and inputs.left
    inputs.handle_event(up(K_LEFT))
    assert not inputs.held("left") and not inputs.left


def test_focus_loss_clears_held_for_press_actions(inputs):
    inputs.handle_event(down(K_SPACE))
    inputs.handle_event(pygame.event.Event(pygame.WINDOWFOCUSLOST))
    assert not inputs.held("jump")


def test_pressed_unknown_action_raises_keyerror(inputs):
    with pytest.raises(KeyError):
        inputs.pressed("nope")
    with pytest.raises(KeyError):
        inputs.held("nope")



def test_actions_in_declaration_order_and_named_by_attribute(inputs):
    assert [action.name for action in inputs.actions] == ["left", "jump"]
    assert GameControls.jump.label == "Jump"


def test_class_attribute_is_the_action_instance_attribute_is_its_state(inputs):
    assert isinstance(GameControls.jump, Action)
    assert inputs.jump is False


def test_pressed_and_held_accept_the_action(inputs):
    inputs.handle_event(down(K_SPACE))
    assert inputs.pressed(GameControls.jump) and inputs.held(GameControls.jump)
    assert inputs.key_for(GameControls.jump) == K_SPACE


def test_subclass_adds_actions_after_its_parent():
    class More(GameControls):
        dash = Action("Dash", {"azerty": K_e, "qwerty": K_e})

    assert [action.name for action in More().actions] == ["left", "jump", "dash"]


def test_controls_without_actions():
    controls = Controls()
    assert controls.actions == [] and controls.escape is False


def click(button):
    return pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=button, pos=(0, 0))


def test_right_click_pressed_one_frame(inputs):
    inputs.handle_event(click(3))
    assert inputs.right_click and not inputs.left_click
    inputs.refresh()
    assert not inputs.right_click


def test_click_can_be_consumed(inputs):
    inputs.handle_event(click(1))
    inputs.handle_event(click(3))
    inputs.left_click = False
    inputs.right_click = False
    assert not inputs.left_click and not inputs.right_click
    # Consuming the click doesn't release the button
    assert inputs.left_held


@pytest.mark.parametrize("name", ["left_click", "right_click"])
def test_click_cannot_be_forced_true(inputs, name):
    with pytest.raises(ValueError):
        setattr(inputs, name, True)


def test_right_click_name_is_reserved():
    with pytest.raises(ValueError, match="right_click"):
        class Bad(Controls):
            right_click = Action("R", {"azerty": K_e, "qwerty": K_e})
