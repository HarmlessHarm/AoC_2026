"""Helpers that come back every year. Positions are (row, col) tuples."""

from __future__ import annotations

import numpy as np

# --- text ---------------------------------------------------------------


def lines(raw: str) -> list[str]:
    """Non-trailing lines, without newline characters."""
    return raw.rstrip("\n").splitlines()


def ints(text: str) -> list[int]:
    """Every integer in the text, negatives included: 'x=-3, y=12' -> [-3, 12]."""
    return [int(m) for m in lines(text)]


def charList(line: str) -> list[str]:
    """Read one line of characters as one list"""
    return list(line.strip())


# --- grid ---------------------------------------------------------------


def grid(raw: str) -> list[list[str]]:
    char_grid: list[list[str]] = []
    for line in lines(raw):
        char_grid.append(list(line.strip()))
    return char_grid


def matrix(raw: str) -> np.ndarray:
    return np.array(grid(raw))
