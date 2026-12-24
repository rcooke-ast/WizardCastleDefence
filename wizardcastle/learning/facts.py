"""The times tables facts, the heatmap's places, and each level's facts.

There are 144 facts, from 1 × 1 to 12 × 12. A fact and its turn-around
(3 × 4 and 4 × 3) are the same fact to learn, so they share one place on
the heatmap: there are 78 places.
"""

from dataclasses import dataclass

TABLES = tuple(range(1, 13))

# A place on the heatmap: its two numbers, smallest first, like (3, 4).
Place = tuple[int, int]


@dataclass(frozen=True, order=True)
class Fact:
    """A fact as it is written, such as 6 × 7 (which is not 7 × 6)."""

    first: int
    second: int

    @property
    def answer(self) -> int:
        return self.first * self.second

    @property
    def place(self) -> Place:
        """Its place on the heatmap, shared with its turn-around."""
        return (min(self.first, self.second), max(self.first, self.second))

    def turned_around(self) -> 'Fact':
        return Fact(self.second, self.first)

    def __str__(self) -> str:
        return f'{self.first} × {self.second}'


def all_places() -> list[Place]:
    """The 78 places on the heatmap."""
    return [(a, b) for a in TABLES for b in TABLES if a <= b]


def table_facts(table: int) -> list[Fact]:
    """A table's facts, table first (6 × 1 to 6 × 12)."""
    return [Fact(table, number) for number in TABLES]


def level_table(level: int, level_order: tuple[int, ...]) -> int:
    """The times table of a level, numbered from 1."""
    return level_order[level - 1]


def first_level(place: Place, level_order: tuple[int, ...]) -> int:
    """The level that teaches a place: the first level whose table has
    either of its numbers."""
    return 1 + min(level_order.index(number) for number in place)


def level_facts(
    level: int, level_order: tuple[int, ...]
) -> tuple[list[Fact], list[Fact]]:
    """A level's new facts, and the facts it already knows from earlier
    levels, written with the level's table first."""
    new, known = [], []
    for fact in table_facts(level_table(level, level_order)):
        if first_level(fact.place, level_order) == level:
            new.append(fact)
        else:
            known.append(fact)
    return new, known


def look_alike(first: int, second: int) -> bool:
    """Whether two answers have the same digits in a different order.

    Children easily mix up answers like 24 and 42.
    """
    return first != second and sorted(str(first)) == sorted(str(second))


def look_alike_places() -> dict[Place, set[Place]]:
    """For each place, the places whose answers look like its answer."""
    places = all_places()
    return {
        place: {
            other
            for other in places
            if look_alike(place[0] * place[1], other[0] * other[1])
        }
        for place in places
    }


LOOK_ALIKES = look_alike_places()
