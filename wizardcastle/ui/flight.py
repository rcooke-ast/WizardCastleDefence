"""A spark that flies from the answer to what it charges (RJC, Stage 4,
Prompt 6).

After a right answer, a spark leaves the answer's box and flies in a
gentle arc: a blue spark to the shield, or a gold spark to the next
empty spark on the wand. The shield grows, or the wand's spark fills,
only when it arrives, so the child sees their answer charge it.

The flight is short, it starts and lands softly, and it happens while
the friend cheers, so it never adds to the wait. With reduce motion on,
nothing flies, and the shield and the wand change at once (the
motion-design skill).

The flight is plain logic, so it can be tested without drawing it. The
round screen draws the spark where ``position`` says, as strongly as
``strength`` says.
"""

import pygame

FLIGHT_SECONDS = 0.9  # how long a spark takes to arrive
ARC = 0.2  # how high the arc rises, as a share of the distance
APPEAR = 0.15  # the share of the flight spent fading in
FADE = 0.25  # the share spent fading into the shield, at the end
SETTLE = 0.3  # the share spent settling into the wand's spark


def ease(share: float) -> float:
    """Slow to start, quicker in the middle, and slow to land."""
    share = max(0.0, min(1.0, share))
    return share * share * (3 - 2 * share)


class Flight:
    """One spark's flight from ``start`` to ``end``, in logical units.

    The spark rises in a gentle arc, so it travels over the number pad
    rather than through it. With ``fades_out``, it fades as it arrives,
    as if it goes into the shield. Without, it arrives at full strength
    and becomes the spark it fills.
    """

    def __init__(
        self,
        start,
        end,
        seconds: float = FLIGHT_SECONDS,
        fades_out: bool = False,
    ):
        self.start = pygame.Vector2(start)
        self.end = pygame.Vector2(end)
        self.seconds = seconds
        self.fades_out = fades_out
        self.time = 0.0
        # The arc bends towards a point above the middle of the way.
        middle = self.start.lerp(self.end, 0.5)
        rise = self.start.distance_to(self.end) * ARC
        self.bend = middle - pygame.Vector2(0, rise)

    @property
    def progress(self) -> float:
        """How far through its time the flight is, from 0 to 1."""
        if self.seconds <= 0:
            return 1.0
        return min(1.0, self.time / self.seconds)

    @property
    def done(self) -> bool:
        return self.progress >= 1.0

    def update(self, dt: float) -> None:
        self.time = min(self.seconds, self.time + dt)

    def land(self) -> None:
        """Arrive at once, such as when reduce motion is turned on."""
        self.time = self.seconds

    def position(self) -> pygame.Vector2:
        """Where the spark is now: on a curve from the start, bending
        towards the point above the middle, to the end."""
        share = ease(self.progress)
        first = self.start.lerp(self.bend, share)
        second = self.bend.lerp(self.end, share)
        return first.lerp(second, share)

    def settling(self) -> float:
        """How far the spark has settled into its place, from 0 to 1:
        nothing until the last part of the flight, then gently to 1
        as it arrives. A spark for the wand shrinks to the wand's size
        as it settles, and its glow fades."""
        return ease((self.progress - (1.0 - SETTLE)) / SETTLE)

    def strength(self) -> float:
        """How strongly the spark shows, from 0 to 1. It fades in as it
        leaves the answer, and, with ``fades_out``, fades into the
        shield as it arrives."""
        progress = self.progress
        strength = min(1.0, progress / APPEAR)
        if self.fades_out:
            strength = min(strength, (1.0 - progress) / FADE)
        return max(0.0, min(1.0, strength))
