"""Choosing an upgrade when the wand is full (gameplay.md).

The child picks one of three: Stronger (each spell pops more bubbles),
Further (spells reach further), and More often (spells are cast more
often). Each can be chosen up to 3 times in a level (the tuning file),
and when all three are full the choice is skipped. Upgrades start fresh
with each new level. The battles use them from Stage 5.

The friend stays quiet at first. After a wait it explains the choices,
and after a longer wait it suggests one (``[friend_help]`` in the tuning
file), which glows on and off, as Help does, so it stands out (RJC,
Stage 4, Prompt 4). The child is never hurried.
"""

from dataclasses import dataclass, field

from wizardcastle.play.questions import pulse

STRONGER = 'stronger'
FURTHER = 'further'
MORE_OFTEN = 'more_often'
KINDS = (STRONGER, FURTHER, MORE_OFTEN)
# Each upgrade's name under its picture, what the friend says about it,
# and how the friend suggests it, from config/script.toml.
STRONGER_LABEL_LINE = 'upgrade.label_stronger'
FURTHER_LABEL_LINE = 'upgrade.label_further'
MORE_OFTEN_LABEL_LINE = 'upgrade.label_more_often'
STRONGER_LINE = 'upgrade.stronger'
FURTHER_LINE = 'upgrade.further'
MORE_OFTEN_LINE = 'upgrade.more_often'
SUGGEST_STRONGER_LINE = 'upgrade.suggest_stronger'
SUGGEST_FURTHER_LINE = 'upgrade.suggest_further'
SUGGEST_MORE_OFTEN_LINE = 'upgrade.suggest_more_often'
LABELS = {
    STRONGER: STRONGER_LABEL_LINE,
    FURTHER: FURTHER_LABEL_LINE,
    MORE_OFTEN: MORE_OFTEN_LABEL_LINE,
}
LINES = {
    STRONGER: STRONGER_LINE,
    FURTHER: FURTHER_LINE,
    MORE_OFTEN: MORE_OFTEN_LINE,
}
SUGGESTIONS = {
    STRONGER: SUGGEST_STRONGER_LINE,
    FURTHER: SUGGEST_FURTHER_LINE,
    MORE_OFTEN: SUGGEST_MORE_OFTEN_LINE,
}
ICONS = {kind: f'icons/icon_upgrade_{kind}' for kind in KINDS}
EXPLAIN = 'explain'
SUGGEST = 'suggest'


@dataclass
class Upgrades:
    """How many times each upgrade has been chosen in this level."""

    limit: int
    chosen: dict[str, int] = field(
        default_factory=lambda: dict.fromkeys(KINDS, 0)
    )

    def times(self, kind: str) -> int:
        return self.chosen.get(kind, 0)

    def full(self, kind: str) -> bool:
        return self.times(kind) >= self.limit

    @property
    def all_full(self) -> bool:
        return all(self.full(kind) for kind in KINDS)

    def available(self) -> list[str]:
        return [kind for kind in KINDS if not self.full(kind)]

    def choose(self, kind: str) -> bool:
        """Choose an upgrade. Returns False if it is already full."""
        if kind not in KINDS or self.full(kind):
            return False
        self.chosen[kind] = self.times(kind) + 1
        return True

    def suggestion(self) -> str | None:
        """The upgrade the friend suggests: one chosen least so far."""
        available = self.available()
        if not available:
            return None
        return min(available, key=self.times)

    def reset(self) -> None:
        """A new level: every upgrade starts fresh."""
        self.chosen = dict.fromkeys(KINDS, 0)

    def to_dict(self) -> dict:
        return dict(self.chosen)

    @classmethod
    def from_dict(cls, data, limit: int) -> 'Upgrades':
        upgrades = cls(limit)
        if isinstance(data, dict):
            for kind in KINDS:
                value = data.get(kind, 0)
                if isinstance(value, int) and not isinstance(value, bool):
                    upgrades.chosen[kind] = max(0, min(limit, value))
        return upgrades


class UpgradeHelp:
    """When the friend helps with the choice.

    Only quiet time counts, after the friend has said "Your wand is
    full! Choose an upgrade." After ``first_wait`` seconds the friend
    explains the three choices, and after ``second_wait`` it suggests
    one, which then glows on and off. Each happens once.
    """

    def __init__(self, first_wait: float, second_wait: float):
        self.first_wait = first_wait
        self.second_wait = second_wait
        self.quiet = 0.0
        self.explained = False
        self.suggested = False
        self._glowing_for = 0.0

    def update(self, dt: float, friend_speaking: bool) -> str | None:
        """Move on. Returns EXPLAIN or SUGGEST at the moment for it."""
        if self.suggested:
            self._glowing_for += dt
            return None
        if friend_speaking:
            return None
        self.quiet += dt
        if not self.explained and self.quiet >= self.first_wait:
            self.explained = True
            return EXPLAIN
        if self.quiet >= self.second_wait:
            self.suggested = True
            return SUGGEST
        return None

    def glow(self, reduce_motion: bool) -> float:
        """How strongly the suggested upgrade glows, from 0 to 1: on and
        off, from the moment it is suggested, or steadily with reduce
        motion on."""
        if not self.suggested:
            return 0.0
        return pulse(self._glowing_for, reduce_motion)
