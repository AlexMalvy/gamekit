from gamekit.timers import Cooldown


def test_trigger_spends_charge():
    cd = Cooldown(1)
    assert cd.trigger() and cd.charges == 0 and not cd.trigger()


def test_not_ready_while_active():
    cd = Cooldown(1, max_charges=2, duration=0.5)
    cd.trigger()
    assert cd.active and not cd.ready
    cd.update(0.6)
    assert not cd.active and cd.ready


def test_recharges_one_per_cooldown_until_full():
    cd = Cooldown(1, max_charges=2)
    cd.trigger()
    cd.trigger()
    cd.update(1.0)
    assert cd.charges == 1
    cd.update(1.0)
    assert cd.charges == 2 and cd.remaining_cd is None


def test_cooldown_paused_while_active():
    cd = Cooldown(1, duration=2)
    cd.trigger()
    cd.update(1.5)
    assert cd.charges == 0 and cd.remaining_cd == 1
