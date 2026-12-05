"""Pure layout helpers: image widths, breakpoints, text wrapping, chip flow.

Widths are picked for the README column GitHub gives a profile page:
about 650-850px on desktop, 430-690px on tablets, 300-480px on phones.
Breakpoints follow GitHub's own (Primer) breakpoints, 544px and 1012px.
"""

from typing import Callable

SIZES = ("wide", "mid", "narrow")
WIDTHS = {"wide": 840, "mid": 500, "narrow": 340}

# First matching <source> wins, so the narrowest query comes first.
MEDIA = {
    "narrow": "(max-width: 543.98px)",
    "mid": "(max-width: 1011.98px)",
    "wide": None,
}

# Weeks of the contribution calendar shown at each size.
CALENDAR_WEEKS = {"wide": 53, "mid": 30, "narrow": 17}

# Width of the small clickable cards (links) and project cards per size.
LINK_CARD = {"wide": 160, "mid": 200, "narrow": 162}
PROJECT_CARD = {"wide": 412, "mid": 480, "narrow": 340}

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
