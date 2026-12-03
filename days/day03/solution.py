"""Advent of Code 2026, day 3: https://adventofcode.com/2026/day/3"""

import numpy as np
from numpy.core.numeric import number

from utils import matrix  # noqa: F401


def parse(raw: str) -> np.ndarray:
    return matrix(raw)


def isTree(val):
    return val == "#"


def squareTrees(grid):
    return (
        isTree(grid[0, 0]) and isTree(grid[0, -1]) and isTree(grid[-1, 0]) and isTree(grid[-1, -1])
    )


def countRotatedSquareTreesInGrid(grid: np.ndarray):
    size: int = grid.shape[0]
    square_count = 0
    for s in range(1, size):
        if (
            isTree(grid[0, s])
            and isTree(grid[s, -1])
            and isTree(grid[-(s + 1), 0])
            and isTree(grid[-1, -(s + 1)])
        ):
            square_count += 1
    return square_count


def part1(raw: str):
    data = parse(raw)
    M, N = data.shape
    number_of_squares = 0
    for m in range(1, M):
        for (x, y), val in np.ndenumerate(data):
            if (x + m) >= M or (y + m) >= N:
                continue
            sub_grid = data[x : x + m + 1, y : y + m + 1]
            if squareTrees(sub_grid):
                number_of_squares += 1

    return number_of_squares


def part2(raw: str):
    data = parse(raw)
    M, N = data.shape
    number_of_squares = 0
    for m in range(1, M):
        for (x, y), val in np.ndenumerate(data):
            if (x + m) >= M or (y + m) >= N:
                continue
            sub_grid = data[x : x + m + 1, y : y + m + 1]
            number_of_squares += countRotatedSquareTreesInGrid(sub_grid)

    return number_of_squares
