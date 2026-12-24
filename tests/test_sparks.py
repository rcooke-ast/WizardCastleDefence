"""Tests for the picture of a fact: rows of sparks (Stage 4, Task 1)."""

import pygame
import pytest

from wizardcastle import theme
from wizardcastle.canvas import Canvas
from wizardcastle.ui import fact as facts, round_layout, sparks

TABLES = range(1, 13)


def every_theme():
    return [
        theme.Theme(font=font, text_size=size)
        for font in theme.FONT_FILES
        for size in theme.TEXT_SIZES
    ]


def smallest_picture_area():
    """The smallest picture area on the round screen, at any setting."""
    return min(
        (round_layout.round_layout(t).picture_area, t) for t in every_theme()
    )


@pytest.mark.parametrize('chosen', every_theme(), ids=str)
def test_all_144_facts_fit_the_space_they_are_given(pygame_ready, chosen):
    lay = round_layout.round_layout(chosen)
    area = lay.picture_area
    totals = sparks.totals_width(chosen)
    for rows in TABLES:
        for columns in TABLES:
            picture = sparks.layout_sparks(rows, columns, area, totals)
            assert area.contains(picture.full_rect), (rows, columns)
            # Big enough to see, and never enormous.
            assert sparks.SMALLEST <= picture.size <= sparks.LARGEST
            for row in picture.sparks:
                for spark in row:
                    assert area.contains(spark)


def test_a_fact_is_drawn_as_rows_of_its_second_number():
    area = pygame.FRect(0, 0, 800, 400)
    six_by_seven = sparks.layout_sparks(6, 7, area, 60)
    assert len(six_by_seven.sparks) == 6
    assert all(len(row) == 7 for row in six_by_seven.sparks)
    # The picture follows the fact as written: 7 × 6 is seven rows of
    # six, which is a different picture.
    seven_by_six = sparks.layout_sparks(7, 6, area, 60)
    assert len(seven_by_six.sparks) == 7
    assert all(len(row) == 6 for row in seven_by_six.sparks)


def gaps(places):
    return [round(b - a, 3) for a, b in zip(places, places[1:])]


@pytest.mark.parametrize('count', TABLES)
def test_gaps_fall_after_every_fifth_spark_and_row(count):
    size = 30
    steps = gaps(sparks.offsets(count, size))
    normal = size * (1 + sparks.GAP)
    wider = normal + size * sparks.GROUP_GAP
    for number, step in enumerate(steps, start=1):
        # The gap after spark ``number`` is wider after the 5th and the
        # 10th, and nowhere else.
        expected = wider if number % 5 == 0 else normal
        assert step == pytest.approx(expected), (count, number)


def test_rows_have_the_same_gaps_as_sparks():
    picture = sparks.layout_sparks(12, 12, pygame.FRect(0, 0, 900, 900), 80)
    tops = [row[0].y for row in picture.sparks]
    lefts = [spark.x for spark in picture.sparks[0]]
    assert gaps(tops) == gaps(lefts)
    assert len(set(gaps(tops))) == 2  # the usual gap, and the wider one


@pytest.mark.parametrize('rows', TABLES)
def test_every_running_total_is_right(rows):
    for columns in TABLES:
        totals = sparks.running_totals(rows, columns)
        assert totals == [columns * row for row in range(1, rows + 1)]
        assert totals[-1] == rows * columns
        picture = sparks.layout_sparks(
            rows, columns, pygame.FRect(0, 0, 900, 600), 80
        )
        assert list(picture.totals) == totals


def test_the_totals_have_room_on_the_right_of_each_row():
    picture = sparks.layout_sparks(6, 7, pygame.FRect(10, 20, 800, 500), 70)
    assert len(picture.total_places) == 6
    for row, (x, y) in zip(picture.sparks, picture.total_places):
        assert x > row[-1].right  # to the right of the row
        assert row[0].top < y < row[0].bottom  # level with it
    # The totals are in one straight column.
    assert len({x for x, _ in picture.total_places}) == 1


def test_small_facts_do_not_look_enormous():
    huge_area = pygame.FRect(0, 0, 1800, 1100)
    assert sparks.layout_sparks(1, 1, huge_area, 80).size == sparks.LARGEST


def test_the_running_totals_never_touch(pygame_ready):
    for chosen in every_theme():
        area = round_layout.round_layout(chosen).picture_area
        picture = sparks.layout_sparks(
            12, 12, area, sparks.totals_width(chosen)
        )
        # Digits are about 0.7 of the text size tall.
        assert 0.7 * sparks.totals_text_px(chosen, picture) < picture.pitch


def test_the_written_fact_uses_the_real_sign():
    assert facts.question_parts(6, 7) == ['6', '×', '7', '=']
    assert 'x' not in facts.question_parts(6, 7)


def test_the_picture_draws_lit_and_unlit_rows(pygame_ready):
    from wizardcastle.assets import Assets

    surface = pygame.Surface((960, 600))
    canvas = Canvas(surface, 0.5)
    chosen = theme.Theme()
    picture = sparks.layout_sparks(
        6, 7, pygame.FRect(40, 40, 800, 500), sparks.totals_width(chosen)
    )
    assets = Assets()
    surface.fill((0, 0, 0))
    sparks.draw_sparks(canvas, chosen, assets, picture)
    all_lit = pygame.transform.average_color(surface)
    surface.fill((0, 0, 0))
    sparks.draw_sparks(canvas, chosen, assets, picture, lit_rows=0)
    none_lit = pygame.transform.average_color(surface)
    # Unlit rows are faint, waiting to be counted.
    assert sum(none_lit[:3]) < sum(all_lit[:3])
    surface.fill((0, 0, 0))
    sparks.draw_sparks(
        canvas, chosen, assets, picture, lit_rows=3, pop_row=2, pop=1.0
    )
