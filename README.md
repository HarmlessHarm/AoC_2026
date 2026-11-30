# Advent of Code 2026

Solutions in Python, plus a small `aoc` runner that lives in `src/aoc`.

## Setup (once)

```bash
uv sync
echo "<your session cookie>" > .session   # browser devtools > Application > Cookies > session
```

The cookie can also come from the `AOC_SESSION` environment variable. `.session` and all `input.txt` files are gitignored.

## Daily routine

```bash
uv run aoc new            # creates days/dayNN/ for today and fetches the input
# paste the example into days/dayNN/examples/1.txt
# put its expected answer in days/dayNN/answers.toml
uv run aoc                # runs today: examples first, then the real input
```

The real input only runs for a part once its examples pass (`--force` overrides). After you get a star, put the answer under `[input]` in `answers.toml`. From then on it is a regression check, so refactoring day 3 on day 9 is safe.

## Commands

| Command | What it does |
|---|---|
| `aoc new [DAY]` | Scaffold `days/dayNN/` and fetch the input. Never overwrites. |
| `aoc fetch [DAY] [--force]` | Download the input (cached; refuses before the puzzle unlocks). |
| `aoc [run] [DAY] [-p 1\|2] [-e\|-i] [--force]` | Examples, then the input, with timings. `-e` examples only, `-i` input only. |
| `aoc test [DAY]` | Every known answer, all days by default. Exit code 1 on failure. |
| `aoc all` | Every day on its real input, with a timing table. |
| `uv run pytest` | Same checks as `aoc test`, plus tests for the utils. |

`DAY` defaults to today's puzzle during the event.

## A day

```
days/day07/
  solution.py      part1(raw) and part2(raw); return None for "not done yet"
  answers.toml     expected answers for examples and the real input
  examples/1.txt   example inputs, one file per [example.<name>] table
  input.txt        your input (gitignored)
```

```toml
[example.1]
part1 = 41
part2 = 6

[example.2]
part2 = 16
params = { steps = 6 }   # passed as keyword args: def part2(raw, steps=64)

[input]
part1 = 5312
```

`params` covers puzzles where the example uses a smaller size or step count than the real input: give the function a keyword argument with the real value as default.

## Utils

`from aoc.utils import ...`: `lines`, `paragraphs`, `ints`, `grid` (dict of `(row, col) -> char`), `grid_array`, `digit_array`, `find`, `find_all`, `neighbours`, `add`, `DIRS4`/`DIRS8`, `manhattan`, `size`, `show`, `windows`.

## Note on publishing

Examples come from the puzzle text. Fine in a private repo; if this repo ever goes public, gitignore `days/*/examples/` too.
