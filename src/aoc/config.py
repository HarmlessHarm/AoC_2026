"""Project settings, read from [tool.aoc] in pyproject.toml."""

from __future__ import annotations

import os
import tomllib
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta, timezone
from functools import cache
from pathlib import Path

# Puzzles unlock at midnight US Eastern (UTC-5 in December).
UNLOCK_TZ = timezone(timedelta(hours=-5))
LAST_DAY = 12


@dataclass(frozen=True)
class Config:
    root: Path
    year: int
    user_agent: str

    @property
    def days_dir(self) -> Path:
        return self.root / "days"

    def day_dir(self, day: int) -> Path:
        return self.days_dir / f"day{day:02d}"

    @property
    def session_file(self) -> Path:
        return self.root / ".session"


def find_root(start: Path | None = None) -> Path:
    """Walk up from start (default: cwd) to the pyproject.toml with a [tool.aoc] table."""
    here = (start or Path.cwd()).resolve()
    for folder in (here, *here.parents):
        pyproject = folder / "pyproject.toml"
        if pyproject.is_file():
            data = tomllib.loads(pyproject.read_text(encoding="utf-8"))
            if "aoc" in data.get("tool", {}):
                return folder
    raise SystemExit("Not inside the AoC project: no pyproject.toml with [tool.aoc] found.")


@cache
def load(start: Path | None = None) -> Config:
    root = find_root(start)
    data = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))["tool"]["aoc"]
    return Config(root=root, year=int(data["year"]), user_agent=str(data["user_agent"]))


def session_token(cfg: Config) -> str | None:
    """AOC_SESSION env var wins, then a .session file in the project root."""
    token = os.environ.get("AOC_SESSION")
    if token:
        return token.strip()
    if cfg.session_file.is_file():
        return cfg.session_file.read_text(encoding="utf-8").strip() or None
    return None


def unlock_time(year: int, day: int) -> datetime:
    return datetime(year, 12, day, tzinfo=UNLOCK_TZ)


def is_unlocked(year: int, day: int, now: datetime | None = None) -> bool:
    return (now or datetime.now(UTC)) >= unlock_time(year, day)


def default_day(year: int, now: datetime | None = None) -> int | None:
    """Today's puzzle day during the event, else None."""
    now = (now or datetime.now(UTC)).astimezone(UNLOCK_TZ)
    if now.year == year and now.month == 12 and 1 <= now.day <= LAST_DAY:
        return now.day
    return None
