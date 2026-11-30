# Advent of Code 2026

My solutions, run with [harmless-aoc](https://github.com/HarmlessHarm/harmless-aoc).

```bash
uv sync
echo "<session cookie>" > .session
aoc new      # today's day + input
aoc          # examples first, then the input
aoc test     # every known answer
```

- `utils.py`: my helpers, imported in solutions with `from utils import ...` (tests in `tests/`, run with `uv run pytest`)
- `templates/`: what `aoc new` creates
- `days/dayNN/`: solution, `answers.toml`, examples (input is gitignored)

Examples come from the puzzle text: fine while this repo is private; gitignore `days/*/examples/` if it ever goes public.
