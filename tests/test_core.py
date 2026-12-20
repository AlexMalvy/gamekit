import pytest

from gamekit import Core


def test_engine_write_through_subclass_reaches_core():
    class Ref(Core):
        player: object = None

    Ref.deltatime = 0.5
    assert Core.deltatime == 0.5
    assert "deltatime" not in vars(Ref)


def test_game_field_stays_on_subclass():
    class Ref(Core):
        player: object = None

    Ref.player = "p"
    assert Ref.player == "p"
    assert not hasattr(Core, "player")


def test_undeclared_attribute_lands_on_written_class():
    class Ref(Core):
        pass

    Ref.level = 3
    assert vars(Ref)["level"] == 3
    assert not hasattr(Core, "level")


def test_redeclaring_core_field_raises():
    with pytest.raises(TypeError, match="screen"):
        class Ref(Core):
            screen = None


def test_redeclaring_by_annotation_only_raises():
    with pytest.raises(TypeError, match="inputs"):
        class Ref(Core):
            inputs: object


def test_settings_and_ui_are_free_for_games():
    class Ref(Core):
        settings: object = None
        ui: object = None

    assert not hasattr(Core, "settings")
    assert not hasattr(Core, "ui")


def test_annotation_only_game_field_with_unresolved_name():
    class Ref(Core):
        player: "NotImportedHere"  # noqa: F821  (a TYPE_CHECKING-only import in real games)

    Ref.player = 1
    assert vars(Ref)["player"] == 1
    assert not hasattr(Core, "player")


def test_core_field_write_does_not_reimport(monkeypatch):
    import builtins

    class Ref(Core):
        pass

    real_import, calls = builtins.__import__, []

    def counting_import(name, *args, **kwargs):
        calls.append(name)
        return real_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", counting_import)
    Ref.deltatime = 0.1
    Ref.undeclared = 1
    assert calls == []
