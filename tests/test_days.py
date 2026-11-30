"""Every expected answer in days/*/answers.toml becomes a test.

`uv run pytest` checks all days; `uv run pytest -k day07` checks one.
Input cases are skipped when input.txt is missing (e.g. on a fresh clone).
"""

import pytest

from aoc import config, runner

CFG = config.load()


def _cases():
    for day in runner.all_days(CFG):
        for case in runner.collect_cases(CFG, day):
            if case.expected is not None:
                yield pytest.param(case, id=f"day{day:02d}-{case.name.replace(' ', '')}-p{case.part}")


@pytest.mark.parametrize("case", list(_cases()))
def test_answer(case: runner.Case) -> None:
    if not case.path.is_file():
        pytest.skip(f"{case.path.name} missing")
    module = runner.load_solution(CFG, case.day)
    func = getattr(module, f"part{case.part}")
    assert str(func(case.path.read_text(encoding="utf-8"), **case.params)) == case.expected
