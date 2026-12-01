"""Advent of Code 2026, day 1: https://adventofcode.com/2026/day/1"""

import operator
from collections import defaultdict
from functools import reduce

from utils import ints


def parse(raw: str):
    data = ints(raw)
    counts = defaultdict(int)
    for number in data:
        counts[int(number)] += 1
    ordered = sorted(counts.items(), key=lambda x: x[1], reverse=True)
    return ordered


def part1(raw: str):
    ordered = parse(raw)
    top3 = [val for val, _ in ordered[:3]]
    return reduce(operator.mul, top3)


def part2(raw: str):
    ordered = parse(raw)
    bot3 = [val for val, _ in ordered[-3:]]
    return reduce(operator.mul, bot3)
