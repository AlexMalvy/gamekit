from gamekit.core import Core


class Cooldown:
    """Charges that regenerate one per `cooldown` seconds, with an optional active `duration`.

    The recharge timer is paused while the effect is active.
    """

    def __init__(self, cooldown: float, max_charges: int = 1, duration: float = 0):
        self.cooldown = cooldown
        self.max_charges = max_charges
        self.duration = duration

        self.charges = max_charges
        self.active = False
        self.remaining_cd: float | None = None
        self.remaining_duration: float | None = None

    @property
    def ready(self) -> bool:
        return self.charges > 0 and not self.active

    def trigger(self) -> bool:
        """Spend a charge if ready; returns whether it fired."""
        if not self.ready:
            return False
        self.charges -= 1
        if self.duration > 0:
            self.active = True
            self.remaining_duration = self.duration
        if self.remaining_cd is None:
            self.remaining_cd = self.cooldown
        return True

    def update(self, dt: float | None = None) -> None:
        dt = Core.deltatime if dt is None else dt

        if self.remaining_cd is not None and not self.active:
            self.remaining_cd -= dt
            if self.remaining_cd <= 0:
                self.charges = min(self.max_charges, self.charges + 1)
                self.remaining_cd = self.cooldown if self.charges < self.max_charges else None

        if self.active:
            self.remaining_duration -= dt
            if self.remaining_duration <= 0:
                self.active = False
                self.remaining_duration = None
