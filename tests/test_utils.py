from aoc.utils import (
    DIRS4,
    add,
    digit_array,
    find,
    grid,
    grid_array,
    ints,
    lines,
    manhattan,
    neighbours,
    paragraphs,
    show,
    size,
    windows,
)

RAW = "S.#\n..#\n#..\n"


def test_lines_and_paragraphs():
    assert lines("a\nb\n") == ["a", "b"]
    assert paragraphs("a\nb\n\nc\n") == [["a", "b"], ["c"]]


def test_ints():
    assert ints("x=-3, y=12 and 007") == [-3, 12, 7]


def test_grid_helpers():
    g = grid(RAW)
    assert g[(0, 2)] == "#"
    assert find(g, "S") == (0, 0)
    assert size(g) == (3, 3)
    assert g.get((5, 5)) is None
    assert show(g, marks=[(1, 1)], mark="o") == "S.#\n.o#\n#.."


def test_arrays():
    assert grid_array(RAW).shape == (3, 3)
    assert digit_array("12\n34\n").sum() == 10


def test_moves():
    assert list(neighbours((1, 1))) == [(0, 1), (1, 2), (2, 1), (1, 0)]
    assert len(list(neighbours((1, 1), diagonal=True))) == 8
    assert add((0, 0), DIRS4[1], 3) == (0, 3)
    assert manhattan((0, 0), (2, -3)) == 5


def test_windows():
    assert list(windows([1, 2, 3], 2)) == [(1, 2), (2, 3)]
