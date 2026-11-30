"""Helpers that come back every year. Positions are (row, col) tuples."""

from __future__ import annotations

import re
from collections.abc import Iterable, Iterator

import numpy as np

Pos = tuple[int, int]

UP, DOWN, LEFT, RIGHT = (-1, 0), (1, 0), (0, -1), (0, 1)
DIRS4: tuple[Pos, ...] = (UP, RIGHT, DOWN, LEFT)  # clockwise, so turning right is index + 1
DIRS8: tuple[Pos, ...] = (UP, (-1, 1), RIGHT, (1, 1), DOWN, (1, -1), LEFT, (-1, -1))

_INT = re.compile(r"-?\d+")


# --- text ---------------------------------------------------------------

def lines(raw: str) -> list[str]:
    """Non-trailing lines, without newline characters."""
    return raw.rstrip("\n").splitlines()


def paragraphs(raw: str) -> list[list[str]]:
    """Blocks separated by blank lines, each as a list of lines."""
    return [block.splitlines() for block in raw.strip("\n").split("\n\n")]


def ints(text: str) -> list[int]:
    """Every integer in the text, negatives included: 'x=-3, y=12' -> [-3, 12]."""
    return [int(m) for m in _INT.findall(text)]


# --- grids --------------------------------------------------------------

def grid(raw: str) -> dict[Pos, str]:
    """{(row, col): char}. Missing keys are out of bounds, so g.get(p) handles edges."""
    return {(r, c): ch for r, line in enumerate(lines(raw)) for c, ch in enumerate(line)}


def grid_array(raw: str) -> np.ndarray:
    """2D numpy array of single characters."""
    return np.array([list(line) for line in lines(raw)])


def digit_array(raw: str) -> np.ndarray:
    """2D numpy int array for grids of digits."""
    return np.array([[int(ch) for ch in line] for line in lines(raw)], dtype=np.int64)


def find(g: dict[Pos, str], ch: str) -> Pos:
    """Position of the first cell equal to ch (e.g. the 'S' start)."""
    return next(p for p, v in g.items() if v == ch)


def find_all(g: dict[Pos, str], ch: str) -> list[Pos]:
    return [p for p, v in g.items() if v == ch]


def add(p: Pos, d: Pos, n: int = 1) -> Pos:
    return (p[0] + d[0] * n, p[1] + d[1] * n)


def neighbours(p: Pos, diagonal: bool = False) -> Iterator[Pos]:
    for d in DIRS8 if diagonal else DIRS4:
        yield (p[0] + d[0], p[1] + d[1])


def manhattan(a: Pos, b: Pos) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def size(g: dict[Pos, str]) -> tuple[int, int]:
    """(rows, cols) of a rectangular grid dict."""
    return max(r for r, _ in g) + 1, max(c for _, c in g) + 1


def show(g: dict[Pos, str], marks: Iterable[Pos] = (), mark: str = "#") -> str:
    """Render a grid dict back to text, optionally marking positions. For debugging."""
    marked = set(marks)
    rows, cols = size(g)
    return "\n".join(
        "".join(mark if (r, c) in marked else g.get((r, c), " ") for c in range(cols)) for r in range(rows)
    )


# --- misc ---------------------------------------------------------------

def windows[T](items: list[T], n: int) -> Iterator[tuple[T, ...]]:
    """Sliding windows: windows([1, 2, 3], 2) -> (1, 2), (2, 3)."""
    return zip(*(items[i:] for i in range(n)))
