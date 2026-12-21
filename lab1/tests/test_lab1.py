"""Self-checks for Lab 1.

Run them from your Lab 1 folder, with the course environment active:

    pytest

"""

import math

import pytest
from conftest import need

# ---------------------------------------------------------------- section 6


def test_circle_area_safe_rejects_a_negative_radius(lab, capsys):
    """6d: prints a message and returns None rather than a nonsense area."""
    circle_area_safe = need(lab, "circle_area_safe")
    capsys.readouterr()

    assert circle_area_safe(-1) is None, "a negative radius should give None"
    assert capsys.readouterr().out.strip(), "it should also say something on screen"


def test_circle_area_safe_computes_the_area(lab):
    circle_area_safe = need(lab, "circle_area_safe")
    assert circle_area_safe(10) == pytest.approx(math.pi * 100)


def test_circle_area_safer_raises_instead_of_returning_none(lab):
    """6e: the same check, but signalled as an error the caller cannot ignore."""
    circle_area_safer = need(lab, "circle_area_safer")

    assert circle_area_safer(2) == pytest.approx(math.pi * 4)
    with pytest.raises(ValueError):
        circle_area_safer(-1)


# ---------------------------------------------------------------- section 7


def test_pi_simulation_runs_a_simulation_and_then_quits(lab, notebook_input, capsys):
    """7c: prompts, reports an estimate, and keeps asking until told to quit."""
    pi_simulation = need(lab, "pi_simulation")

    notebook_input.script("1000", "q")
    capsys.readouterr()
    pi_simulation()
    printed = capsys.readouterr().out

    assert notebook_input.prompts, "it should prompt the user for a number of points"
    assert printed.strip(), "it should print the result of the simulation"
    assert not notebook_input.queue, "it should keep asking until the user quits"


def test_pi_simulation_estimate_is_in_the_right_neighbourhood(
    lab, notebook_input, capsys
):
    pi_simulation = need(lab, "pi_simulation")

    notebook_input.script("20000", "q")
    capsys.readouterr()
    pi_simulation()
    printed = capsys.readouterr().out

    numbers = [
        float(word.strip(".,:;()"))
        for word in printed.replace("\n", " ").split()
        if _looks_numeric(word)
    ]
    near_pi = [value for value in numbers if abs(value - math.pi) < 0.15]
    assert near_pi, "no printed number was anywhere near pi. Printed:\n" + printed


def _looks_numeric(word: str) -> bool:
    try:
        float(word.strip(".,:;()"))
    except ValueError:
        return False
    return True


# ---------------------------------------------------------------- section 8


def test_sum_squares(lab):
    """8: the docstring says 0^2 + ... + n^2, so n itself is included."""
    sum_squares = need(lab, "sum_squares")

    assert sum_squares(0) == 0
    assert sum_squares(1) == 1, "0^2 + 1^2"
    assert sum_squares(3) == 14, "0 + 1 + 4 + 9"
    for n in (5, 10, 50):
        assert sum_squares(n) == n * (n + 1) * (2 * n + 1) // 6


# ---------------------------------------------------------------- section 9


def test_my_sum(lab):
    """9a: adds up a sequence, using reduce rather than a loop."""
    my_sum = need(lab, "my_sum")

    assert my_sum((4, 7, 1)) == 12
    assert my_sum([2.5, 2.5]) == pytest.approx(5.0)
    assert my_sum(range(1, 101)) == 5050


def test_my_length(lab):
    """9b: counts a sequence without len()."""
    my_length = need(lab, "my_length")

    assert my_length([]) == 0
    assert my_length((4, 7, 1)) == 3
    assert my_length(range(17)) == 17
    # Length does not care what is in the sequence, only how much of it there is.
    assert my_length(["a", None, 0, False]) == 4


def test_compose(lab):
    """9c: compose(f, g)(x) is f(g(x)), not g(f(x))."""
    compose = need(lab, "compose")

    add_one = compose(lambda x: x + 1, lambda x: x)
    assert add_one(1) == 2

    # Order matters, so use two operations that do not commute.
    double_then_increment = compose(lambda x: x + 1, lambda x: x * 2)
    assert double_then_increment(5) == 11, "f(g(x)) = (5*2)+1, not (5+1)*2"


def test_compose_standardises_the_lab_example(lab):
    compose = need(lab, "compose")
    myscale = need(lab, "myscale")
    myshift = need(lab, "myshift")

    standardize = compose(myscale, myshift)
    result = list(standardize(range(-3, 8)))

    assert len(result) == 11
    assert sum(result) == pytest.approx(0.0, abs=1e-9), "shifted to mean zero"


# --------------------------------------------------------------- section 10


def test_coord_is_a_named_tuple(lab):
    """10a: fields reachable by name, and still a tuple underneath."""
    coord = need(lab, "coord")

    point = coord(5, 3)
    assert point.x == 5
    assert point.y == 3
    assert tuple(point) == (5, 3), "a namedtuple is still a tuple"
    x, y = point
    assert (x, y) == (5, 3), "it should unpack like a tuple too"


def test_sorted_by_distance_returns_a_function(lab):
    """10e: a function that builds a sorting function for a chosen origin."""
    coord = need(lab, "coord")
    sorted_by_distance = need(lab, "sorted_by_distance")

    points = (coord(0, 0), coord(10, 10), coord(1, 1), coord(5, 5))

    near_origin = sorted_by_distance(coord(0, 0))
    assert callable(near_origin), "it should return a function, not a sorted sequence"
    assert tuple(near_origin(points)) == (
        coord(0, 0),
        coord(1, 1),
        coord(5, 5),
        coord(10, 10),
    )

    # A different origin has to give a different order, or the origin is unused.
    near_ten = sorted_by_distance(coord(10, 10))
    assert tuple(near_ten(points))[0] == coord(10, 10)


def test_sorted_by_distance_does_not_disturb_its_input(lab):
    coord = need(lab, "coord")
    sorted_by_distance = need(lab, "sorted_by_distance")

    points = (coord(3, 4), coord(0, 0), coord(1, 1))
    before = tuple(points)
    sorted_by_distance(coord(0, 0))(points)

    assert tuple(points) == before, "sorting should return a new sequence, not mutate"


# --------------------------------------------------------------- section 11


def test_make_counter_counts_up(lab):
    """11a: each call returns the next value."""
    make_counter = need(lab, "make_counter")

    counter = make_counter(0)
    assert callable(counter), "make_counter should return a function"
    assert [counter(), counter(), counter()] == [1, 2, 3]


def test_counters_keep_separate_state(lab):
    """11a: the point of a closure -- two counters must not share a variable."""
    make_counter = need(lab, "make_counter")

    counter_a = make_counter(0)
    counter_b = make_counter(15)

    assert counter_a() == 1
    assert counter_a() == 2
    assert counter_b() == 16, "counter_b started at 15 and is independent"
    assert counter_a() == 3, "counter_b's calls must not have advanced counter_a"
