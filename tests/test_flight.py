"""Tests for the spark that flies from the answer to the shield or the
wand (RJC, Stage 4, Prompt 6)."""

from wizardcastle.ui.flight import FLIGHT_SECONDS, Flight, ease

START = (500, 400)  # the answer's box
END = (1500, 900)  # a spark on the wand


def test_a_spark_flies_from_the_answer_to_where_it_lands():
    flight = Flight(START, END)
    assert flight.position() == START
    assert not flight.done
    flight.update(FLIGHT_SECONDS)
    assert flight.done
    assert flight.position().distance_to(END) < 1e-6


def test_it_rises_in_a_gentle_arc():
    """Over the number pad, rather than straight through it."""
    flight = Flight(START, END)
    flight.update(FLIGHT_SECONDS / 2)
    middle = flight.position()
    assert START[0] < middle.x < END[0]
    straight = (START[1] + END[1]) / 2
    assert middle.y < straight  # higher on the screen
    assert middle.y > min(START[1], END[1]) - 300  # but not far


def test_it_starts_and_lands_softly():
    """It moves less in the first and last tenths than in the middle."""

    def moved(begin, end):
        flight = Flight(START, END)
        flight.update(begin * FLIGHT_SECONDS)
        before = flight.position()
        flight.update((end - begin) * FLIGHT_SECONDS)
        return flight.position().distance_to(before)

    middle = moved(0.45, 0.55)
    assert moved(0.0, 0.1) < middle / 2
    assert moved(0.9, 1.0) < middle / 2


def test_time_is_counted_in_seconds_not_frames():
    one, many = Flight(START, END), Flight(START, END)
    one.update(0.5)
    for _ in range(30):
        many.update(0.5 / 30)
    assert one.position().distance_to(many.position()) < 1e-6


def test_it_fades_in_and_fades_only_into_the_shield():
    wand, shield = Flight(START, END), Flight(START, END, fades_out=True)
    assert wand.strength() == 0 == shield.strength()
    for flight in (wand, shield):
        flight.update(FLIGHT_SECONDS / 2)
    assert wand.strength() == 1 == shield.strength()
    for flight in (wand, shield):
        flight.update(FLIGHT_SECONDS)
    assert wand.strength() == 1  # it becomes the wand's spark
    assert shield.strength() == 0  # it has gone into the shield


def test_it_can_land_at_once():
    flight = Flight(START, END)
    flight.land()
    assert flight.done
    assert flight.position().distance_to(END) < 1e-6


def test_easing_starts_and_ends_in_place():
    assert ease(0) == 0 and ease(1) == 1 and ease(0.5) == 0.5
    assert ease(-1) == 0 and ease(2) == 1
