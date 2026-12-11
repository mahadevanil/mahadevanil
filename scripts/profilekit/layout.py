"""Pure layout helpers: the README column, image sizes, text wrapping, chip flow.

GitHub's README column on a profile page does not grow steadily with the
window. It narrows twice, when the profile sidebar appears beside it (at
768px) and when the sidebar widens (at 1012px), and on desktops the page
scrollbar takes about 17px of the window. `column` models that, and every
image picks its file from the column it will actually get, so a picture
is always shown close to the size it was drawn at.
"""

import math
from typing import Callable

SIZES = ("wide", "mid", "narrow")
WIDTHS = {"wide": 840, "mid": 500, "narrow": 340}

# Weeks of the contribution calendar shown at each size.
CALENDAR_WEEKS = {"wide": 53, "mid": 30, "narrow": 20}

# Link tiles, three to a row at every width. Each tile but the last in a row
# carries a gap on its right of a twelfth of a tile, so one pair of README
# widths fits all three designs: 13/38 of the column for a tile with its gap,
# 12/38 for the last in a row. Placed side by side with no space between.
LINK_TILE = {"wide": 264, "mid": 168, "narrow": 108}
LINK_GAP = 1 / 12
LINK_WIDTHS = ("34.2%", "34.2%", "31.5%")   # rounded down, so a row never overflows

# Project cards sit two to a row wherever the column has room for a pair of
# at least the smallest width, else one to a row. A card's width includes
# its half of the gutter between the two.
PAIR_WIDTHS = (420, 414, 396, 372, 348, 324, 300)   # 414: a 1280px window
SOLO = {"solo": 460, "solo-narrow": 340}       # one to a row
CARD_SIZES = tuple(f"pair-{w}" for w in PAIR_WIDTHS) + tuple(SOLO)

SCROLLBAR = 17   # a desktop browser's page scrollbar


def column(viewport: int) -> float:
    """Width of the README text column on a GitHub profile page."""
    if viewport < 768:                 # phones: no sidebar, overlay scrollbars
        return viewport - 72
    layout = viewport - SCROLLBAR
    if viewport < 1012:                # sidebar beside the README
        return layout - 380
    return min(layout, 1280) - 434     # wider sidebar; the page stops growing at 1280


def full_size(col: float) -> str:
    """The full-width size drawn nearest the column, by ratio."""
    return min(SIZES, key=lambda s: abs(math.log(col / WIDTHS[s])))


def card_size(col: float) -> str:
    """The card size for a column: the widest pair that fits, else one card a row."""
    for w in PAIR_WIDTHS:
        if 2 * w <= col:
            return f"pair-{w}"
    return "solo" if col >= 400 else "solo-narrow"


def card_width(size: str) -> int:
    return SOLO[size] if size in SOLO else int(size.removeprefix("pair-"))


def solo_shown(size: str) -> float:
    """Widest column a one-a-row card is shown in, so it fills the column."""
    cols = [column(v) for v in range(320, 1600) if card_size(column(v)) == size]
    return math.floor(max(cols)) if cols else card_width(size)


def ranges(pick: Callable[[float], str], lo: int = 320, hi: int = 1600) -> list[tuple[int | None, str]]:
    """Viewport ranges over which `pick(column)` gives one answer.

    [(widest viewport in the range, answer), ...] in order; the last range
    is open-ended (None). A <picture> lists them as (max-width) sources, so
    the first one that matches is the range the window is in.
    """
    out: list[tuple[int | None, str]] = []
    prev = pick(column(lo))
    for v in range(lo + 1, hi + 1):
        now = pick(column(v))
        if now != prev:
            out.append((v - 1, prev))
            prev = now
    out.append((None, prev))
    return out


Measure = Callable[[str], float]


def wrap_text(text: str, max_width: float, measure: Measure) -> list[str]:
    """Greedy word wrap. A single word wider than max_width gets its own line."""
    lines: list[str] = []
    current = ""
    for word in text.split():
        trial = f"{current} {word}" if current else word
        if current and measure(trial) > max_width:
            lines.append(current)
            current = word
        else:
            current = trial
    if current:
        lines.append(current)
    return lines


def fit_text(text: str, max_width: float, measure: Measure) -> str:
    """Return text unchanged if it fits, else cut it and end with an ellipsis."""
    if measure(text) <= max_width:
        return text
    for end in range(len(text) - 1, 0, -1):
        cut = text[:end].rstrip() + "…"
        if measure(cut) <= max_width:
            return cut
    return "…"


def flow(widths: list[float], max_width: float, gap: float,
         row_height: float, row_gap: float) -> list[tuple[float, float]]:
    """Place boxes left to right, wrapping to a new row when one would overflow.

    Returns the top-left (x, y) of each box.
    """
    positions = []
    x = y = 0.0
    for w in widths:
        if x > 0 and x + w > max_width:
            x = 0.0
            y += row_height + row_gap
        positions.append((x, y))
        x += w + gap
    return positions


def grid_columns(count: int, max_columns: int) -> list[list[int]]:
    """Split item indexes into rows of at most max_columns, balancing rows.

    5 items over 4 columns gives [[0, 1, 2], [3, 4]] rather than 4 + 1.
    """
    if count <= 0:
        return []
    rows = -(-count // max_columns)
    per_row = -(-count // rows)
    return [list(range(i, min(i + per_row, count))) for i in range(0, count, per_row)]
