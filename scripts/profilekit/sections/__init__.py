"""Each section module exposes images(ctx) -> list[Image]."""

from dataclasses import dataclass, field
from datetime import date
from functools import cached_property
from typing import Callable

from .. import metrics
from ..config import Config
from ..layout import SIZES
from ..theme import Theme


@dataclass
class Image:
    name: str                              # file stem: assets/{name}-{size}-{theme}.svg
    alt: str                               # what the image says, for screen readers
    draw: Callable[[str, Theme], str]      # (size, theme) -> SVG text
    href: str | None = None                # makes the image a link
    width: str | None = "100%"             # <img width> in the README; None: the SVG's own
    sizes: tuple[str, ...] = SIZES         # sizes drawn, one file each per theme
    pick: Callable[[float], str] | None = None
    inline: bool = False                   # on one line: Markdown then wraps it in a paragraph,
                                           # as it does a linked image, so rows space evenly
    # pick: README column width -> size to show. None means GitHub's own
    # breakpoints (544px, 1012px), right for repository pages.


@dataclass
class Context:
    config: Config
    data: dict
    extra: dict = field(default_factory=dict)

    @property
    def profile(self) -> dict:
        return self.config.profile

    @cached_property
    def days(self) -> list[metrics.Day]:
        return [(d, n) for d, n, _ in self.data["calendar"]]

    @cached_property
    def weeks(self) -> list[list[tuple[int, str, int, int]]]:
        """Calendar columns, Sunday first: [(row, date, count, level), ...]."""
        cols: list[list] = []
        for d, n, level in self.data["calendar"]:
            row = (date.fromisoformat(d).weekday() + 1) % 7
            if not cols or row == 0:
                cols.append([])
            cols[-1].append((row, d, n, level))
        return cols

    @cached_property
    def streaks(self) -> tuple[int, int]:
        return metrics.streaks(self.days)

    @cached_property
    def months(self) -> list[tuple[str, int]]:
        return metrics.monthly_totals(self.days)

    @cached_property
    def runs(self) -> dict:
        return metrics.streak_spans(self.days)


MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
MONTH_NAMES = ["January", "February", "March", "April", "May", "June", "July", "August",
               "September", "October", "November", "December"]


def plural(n: int, word: str) -> str:
    return f"{n:,} {word}{'' if n == 1 else 's'}"


def spoken(text: str) -> str:
    """Alt text form of a display string: screen readers say '·' aloud."""
    return text.replace(" · ", ", ")
