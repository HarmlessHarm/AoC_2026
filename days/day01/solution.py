"""Advent of Code 2026, day 1: https://adventofcode.com/2026/day/1"""

from aoc.utils import grid, ints, lines, paragraphs  # noqa: F401
from collections import defaultdict
from functools import reduce
import operator


def parse(raw: str):
    return lines(raw)


def part1(raw: str):
    data = parse(raw)
    counts = defaultdict(int)
    for number in data:
        counts[int(number)] += 1
    ordered = sorted(counts.items(), key=lambda x: x[1], reverse=True)
    top3 = [val for val, _ in ordered[:3]]
    return reduce(operator.mul, top3)


def part2(raw: str):
    data = parse(raw)
    counts = defaultdict(int)
    for number in data:
        counts[int(number)] += 1
    ordered = sorted(counts.items(), key=lambda x: x[1], reverse=False)
    bot3 = [val for val, _ in ordered[:3]]
    return reduce(operator.mul, bot3)
