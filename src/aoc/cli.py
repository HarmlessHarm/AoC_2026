"""Command line entry point.

    aoc new [DAY]          scaffold days/dayNN and fetch the input
    aoc fetch [DAY]        (re)download the input
    aoc run [DAY]          examples first, then the real input  (shortcut: `aoc 7`, or `aoc` for today)
    aoc test [DAY]         examples + known answers, exit code 1 on failure (all days without DAY)
    aoc all                every day on its real input, with a timing table

DAY defaults to today's puzzle during the event.
"""

from __future__ import annotations

import argparse
import os
import sys

from aoc import config, fetch, runner, template

# --- output -------------------------------------------------------------

_COLOR = sys.stdout.isatty() and not os.environ.get("NO_COLOR")


def _c(text: str, code: str) -> str:
    return f"\033[{code}m{text}\033[0m" if _COLOR else text


def green(t: str) -> str:
    return _c(t, "32")


def red(t: str) -> str:
    return _c(t, "31")


def dim(t: str) -> str:
    return _c(t, "2")


def bold(t: str) -> str:
    return _c(t, "1")


def fmt_time(seconds: float) -> str:
    if seconds < 1e-3:
        return f"{seconds * 1e6:7.0f} µs"
    if seconds < 1:
        return f"{seconds * 1e3:7.1f} ms"
    return f"{seconds:7.2f} s "


def print_result(res: runner.Result, label: str | None = None) -> None:
    label = f"  {label or res.case.name:<14}"
    if res.error:
        print(f"{label}{red('ERR ')}")
        print(dim(res.error.rstrip()))
        return
    if res.answer is None:
        print(f"{label}{dim('todo')}")
        return
    answer = str(res.answer)
    if res.passed is True:
        status = green("PASS")
    elif res.passed is False:
        status = red("FAIL")
        answer = f"{answer}  (want {res.case.expected})"
    else:
        status = "    "
    print(f"{label}{status}  {answer:<24}{dim(fmt_time(res.seconds))}")


# --- commands -----------------------------------------------------------

def resolve_day(cfg: config.Config, day: int | None) -> int:
    if day is not None:
        return day
    today = config.default_day(cfg.year)
    if today is None:
        raise SystemExit("No day given and it is not an event day. Pass one, e.g. `aoc run 3`.")
    return today


def cmd_new(cfg: config.Config, args: argparse.Namespace) -> int:
    day = resolve_day(cfg, args.day)
    day_dir = cfg.day_dir(day)
    (day_dir / "examples").mkdir(parents=True, exist_ok=True)

    created = []
    files = {
        day_dir / "solution.py": template.SOLUTION.format(year=cfg.year, day=day),
        day_dir / "answers.toml": template.ANSWERS.format(),
        day_dir / "examples" / "1.txt": "",
    }
    for path, content in files.items():
        if not path.exists():
            path.write_text(content, encoding="utf-8")
            created.append(path.relative_to(cfg.root))
    for path in created:
        print(f"  created {path}")
    if not created:
        print(f"  day {day} already exists, nothing overwritten")

    try:
        path = fetch.fetch_input(cfg, day)
        print(f"  input   {path.relative_to(cfg.root)}")
    except fetch.FetchError as exc:
        print(f"  {red('input not fetched')}: {exc}")
    return 0


def cmd_fetch(cfg: config.Config, args: argparse.Namespace) -> int:
    day = resolve_day(cfg, args.day)
    try:
        path = fetch.fetch_input(cfg, day, force=args.force)
    except fetch.FetchError as exc:
        print(red(str(exc)))
        return 1
    print(f"  input {path.relative_to(cfg.root)} ({path.stat().st_size} bytes)")
    return 0


def _ensure_input(cfg: config.Config, day: int) -> bool:
    try:
        fetch.fetch_input(cfg, day)
        return True
    except fetch.FetchError as exc:
        print(f"  {red('no input')}: {exc}")
        return False


def cmd_run(cfg: config.Config, args: argparse.Namespace) -> int:
    day = resolve_day(cfg, args.day)
    module = runner.load_solution(cfg, day)
    parts = (args.part,) if args.part else (1, 2)
    failed = False

    for part in parts:
        print(bold(f"day {day:02d} · part {part}"))
        cases = runner.collect_cases(cfg, day, (part,))
        examples = [c for c in cases if c.is_example]
        real = [c for c in cases if not c.is_example]

        examples_ok = True
        if not args.input_only:
            if not examples:
                print(dim("  no examples with an expected answer"))
            for case in examples:
                res = runner.run_case(module, case)
                print_result(res)
                if res.passed is False:
                    examples_ok = False
                    failed = True

        if args.examples_only:
            continue
        if not examples_ok and not args.force:
            print(f"  {'input':<14}{dim('skip  examples failing (--force to run anyway)')}")
            continue
        if not _ensure_input(cfg, day):
            failed = True
            continue
        for case in real:
            res = runner.run_case(module, case)
            print_result(res)
            failed |= res.passed is False
    return 1 if failed else 0


def cmd_test(cfg: config.Config, args: argparse.Namespace) -> int:
    days = [args.day] if args.day else runner.all_days(cfg)
    failures = passes = 0
    for day in days:
        module = runner.load_solution(cfg, day)
        cases = [c for c in runner.collect_cases(cfg, day) if c.expected is not None]
        cases = [c for c in cases if c.is_example or c.path.is_file()]
        if not cases:
            continue
        print(bold(f"day {day:02d}"))
        for case in cases:
            res = runner.run_case(module, case)
            print_result(res, label=f"{case.name} p{case.part}")
            if res.passed:
                passes += 1
            else:
                failures += 1
    summary = f"{passes} passed, {failures} failed"
    print(red(summary) if failures else green(summary))
    return 1 if failures else 0


def cmd_all(cfg: config.Config, args: argparse.Namespace) -> int:
    total = 0.0
    failed = False
    print(bold(f"{'day':<6}{'part':<6}{'answer':<24}{'time':>10}"))
    if not runner.all_days(cfg):
        print(dim("no days yet, start with `aoc new`"))
    for day in runner.all_days(cfg):
        module = runner.load_solution(cfg, day)
        if not fetch.input_path(cfg, day).is_file():
            print(f"{day:<6}{dim('no input')}")
            continue
        for case in runner.collect_cases(cfg, day):
            if case.is_example:
                continue
            res = runner.run_case(module, case)
            total += res.seconds
            if res.error:
                answer = red(f"{'ERR':<24}")
                failed = True
            elif res.answer is None:
                answer = dim(f"{'todo':<24}")
            elif res.passed is False:
                answer = red(f"{f'{res.answer} (want {case.expected})':<24}")
                failed = True
            else:
                answer = f"{res.answer!s:<24}"
            print(f"{day:<6}{case.part:<6}{answer}{dim(fmt_time(res.seconds))}")
    print(bold(f"{'total':<36}{fmt_time(total)}"))
    return 1 if failed else 0


# --- argument parsing ---------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="aoc", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("new", help="scaffold a day and fetch its input")
    p.add_argument("day", type=int, nargs="?")
    p.set_defaults(func=cmd_new)

    p = sub.add_parser("fetch", help="download a day's input")
    p.add_argument("day", type=int, nargs="?")
    p.add_argument("--force", action="store_true", help="download again even if cached")
    p.set_defaults(func=cmd_fetch)

    p = sub.add_parser("run", help="run examples, then the real input")
    p.add_argument("day", type=int, nargs="?")
    p.add_argument("-p", "--part", type=int, choices=(1, 2))
    group = p.add_mutually_exclusive_group()
    group.add_argument("-e", "--examples-only", action="store_true")
    group.add_argument("-i", "--input-only", action="store_true")
    p.add_argument("--force", action="store_true", help="run the input even when examples fail")
    p.set_defaults(func=cmd_run)

    p = sub.add_parser("test", help="check examples and known answers (all days unless DAY)")
    p.add_argument("day", type=int, nargs="?")
    p.set_defaults(func=cmd_test)

    p = sub.add_parser("all", help="every day on its real input, with timings")
    p.set_defaults(func=cmd_all)
    return parser


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0].isdigit() or argv[0].startswith("-"):
        argv.insert(0, "run")  # `aoc 7` and bare `aoc` mean run
    args = build_parser().parse_args(argv)
    return args.func(config.load(), args)


if __name__ == "__main__":
    sys.exit(main())
