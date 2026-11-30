"""Load a day's solution, its examples and expected answers, and run them with timing.

A day lives in days/dayNN/:
    solution.py      part1(raw) and part2(raw), optional keyword params
    answers.toml     expected answers for examples and (once solved) the real input
    examples/1.txt   example inputs, named after their key in answers.toml
    input.txt        your puzzle input (gitignored, fetched by `aoc fetch`)

answers.toml:
    [example.1]
    part1 = 41
    part2 = 6

    [example.2]            # e.g. a second example that only part 2 uses
    part2 = 16
    params = { steps = 6 } # keyword arguments, for puzzles where the example uses other sizes

    [input]
    part1 = 5312           # fill in after you get the star: turns into a regression check
"""

from __future__ import annotations

import importlib.util
import time
import tomllib
import traceback
from dataclasses import dataclass, field
from pathlib import Path
from types import ModuleType
from typing import Any

from aoc import config


@dataclass
class Case:
    day: int
    name: str  # "example 1" or "input"
    path: Path
    part: int
    expected: str | None = None
    params: dict[str, Any] = field(default_factory=dict)

    @property
    def is_example(self) -> bool:
        return self.name != "input"


@dataclass
class Result:
    case: Case
    answer: Any = None
    seconds: float = 0.0
    error: str | None = None

    @property
    def implemented(self) -> bool:
        return self.error is not None or self.answer is not None

    @property
    def passed(self) -> bool | None:
        """True or False when there is an expected answer, None otherwise."""
        if self.error:
            return False
        if self.case.expected is None or self.answer is None:
            return None
        return str(self.answer) == self.case.expected


def load_solution(cfg: config.Config, day: int) -> ModuleType:
    path = cfg.day_dir(day) / "solution.py"
    if not path.is_file():
        raise SystemExit(f"No solution for day {day}: {path} does not exist. Try `aoc new {day}`.")
    spec = importlib.util.spec_from_file_location(f"aoc_day{day:02d}", path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load_answers(cfg: config.Config, day: int) -> dict[str, Any]:
    path = cfg.day_dir(day) / "answers.toml"
    if not path.is_file():
        return {}
    return tomllib.loads(path.read_text(encoding="utf-8"))


def _expected(table: dict[str, Any], part: int) -> str | None:
    value = table.get(f"part{part}")
    return None if value in (None, "") else str(value)


def collect_cases(cfg: config.Config, day: int, parts: tuple[int, ...] = (1, 2)) -> list[Case]:
    """Examples first (only the parts they have answers for), then the real input."""
    answers = load_answers(cfg, day)
    day_dir = cfg.day_dir(day)
    cases: list[Case] = []
    for name, table in answers.get("example", {}).items():
        path = day_dir / "examples" / f"{name}.txt"
        for part in parts:
            expected = _expected(table, part)
            if expected is not None:
                cases.append(Case(day, f"example {name}", path, part, expected, table.get("params", {})))
    inputs = answers.get("input", {})
    for part in parts:
        cases.append(Case(day, "input", day_dir / "input.txt", part, _expected(inputs, part)))
    return cases


def run_case(module: ModuleType, case: Case) -> Result:
    func = getattr(module, f"part{case.part}", None)
    if func is None:
        return Result(case)
    raw = case.path.read_text(encoding="utf-8")
    start = time.perf_counter()
    try:
        answer = func(raw, **case.params)
    except Exception:  # noqa: BLE001 - show the traceback, keep running other cases
        return Result(case, seconds=time.perf_counter() - start, error=traceback.format_exc())
    return Result(case, answer=answer, seconds=time.perf_counter() - start)


def all_days(cfg: config.Config) -> list[int]:
    if not cfg.days_dir.is_dir():
        return []
    return sorted(
        int(p.name[3:])
        for p in cfg.days_dir.iterdir()
        if p.is_dir() and p.name.startswith("day") and p.name[3:].isdigit() and (p / "solution.py").is_file()
    )
