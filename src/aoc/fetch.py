"""Download puzzle inputs once and cache them on disk (gitignored)."""

from __future__ import annotations

import urllib.error
import urllib.request
from pathlib import Path

from aoc import config


class FetchError(RuntimeError):
    pass


def input_path(cfg: config.Config, day: int) -> Path:
    return cfg.day_dir(day) / "input.txt"


def fetch_input(cfg: config.Config, day: int, *, force: bool = False) -> Path:
    """Return the path to the day's input, downloading it if it is not cached yet."""
    path = input_path(cfg, day)
    if path.is_file() and path.stat().st_size and not force:
        return path

    if not config.is_unlocked(cfg.year, day):
        when = config.unlock_time(cfg.year, day).astimezone()
        raise FetchError(f"Day {day} unlocks at {when:%Y-%m-%d %H:%M %Z}. Not asking AoC before then.")

    token = config.session_token(cfg)
    if not token:
        raise FetchError(
            "No session cookie. Put it in .session in the project root or set AOC_SESSION "
            "(browser devtools > Application > Cookies > session)."
        )

    url = f"https://adventofcode.com/{cfg.year}/day/{day}/input"
    request = urllib.request.Request(
        url, headers={"Cookie": f"session={token}", "User-Agent": cfg.user_agent}
    )
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            body = response.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        hint = {
            400: "the session cookie is probably expired or wrong",
            404: "the puzzle is not available (yet)",
            500: "the session cookie is probably expired or wrong",
        }.get(exc.code, "unexpected response")
        raise FetchError(f"AoC answered {exc.code} for {url}: {hint}.") from exc
    except urllib.error.URLError as exc:
        raise FetchError(f"Could not reach AoC: {exc.reason}") from exc

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8")
    return path
