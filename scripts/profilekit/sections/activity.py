"""Activity: contributions per month, streaks, commits and merged PRs."""

from ..glyphs import measure
from ..layout import WIDTHS
from ..svg import Canvas, num
from ..theme import Theme
from . import MONTH_NAMES, MONTHS, Context, Image, plural


def images(ctx: Context) -> list[Image]:
    return [Image("activity", alt(ctx), lambda size, theme: draw(ctx, size, theme))]


def tiles(ctx: Context) -> list[tuple[str, str, str, str, bool]]:
    """(number, unit, label, short label, highlight) for each stat tile."""
    longest, current = ctx.streaks
    d = ctx.data
    return [
        (f"{longest:,}", "day" if longest == 1 else "days", "longest streak", "longest", True),
        (f"{current:,}", "day" if current == 1 else "days", "current streak", "current", True),
        (f"{d['commits_all_time']:,}", "", "commits, all time", "commits", False),
        (f"{d['merged_prs']:,}", "", "merged pull requests", "merged PRs", False),
    ]


def alt(ctx: Context) -> str:
    months = ", ".join(f"{MONTH_NAMES[int(k[5:]) - 1]} {k[:4]} {n}" for k, n in ctx.months)
    longest, current = ctx.streaks
    d = ctx.data
    return (f"Contributions per month over the last 12 months: {months}. "
            f"Longest streak {plural(longest, 'day')}, current streak {plural(current, 'day')}. "
            f"{plural(d['commits_all_time'], 'commit')} in total, "
            f"{plural(d['merged_prs'], 'merged pull request')}.")


def draw(ctx: Context, size: str, t: Theme) -> str:
    W = WIDTHS[size]
    c = Canvas(W)
    months = ctx.months
    peak = max((n for _, n in months), default=0) or 1
    chart_h = {"wide": 120, "mid": 104, "narrow": 92}[size]
    top = 18                      # room for the value above the tallest bar
    base = top + chart_h
    slot = W / len(months)
    bar = slot * 0.6
    for i, (key, n) in enumerate(months):
        x = i * slot + (slot - bar) / 2
        h = max(chart_h * n / peak, 2 if n else 0)
        if h:
            c.add(f'<path d="M{num(x)} {num(base)}V{num(base - h + 3)}q0-3 3-3h{num(bar - 6)}'
                  f'q3 0 3 3V{num(base)}z" fill="{t.iris}"/>' if h > 3 else
                  f'<rect x="{num(x)}" y="{num(base - h)}" width="{num(bar)}" height="{num(h)}" '
                  f'fill="{t.iris}"/>')
        c.text(x + bar / 2, base - h - 6, f"{n:,}", 11, t.ink if n else t.muted, "mono",
               anchor="middle")
        c.text(x + bar / 2, base + 17, MONTHS[int(key[5:]) - 1], 11, t.muted, anchor="middle")
    c.line(0, base + .5, W, base + .5, t.rule)

    # Stat tiles: one row of four, or two rows of two on phones.
    per_row = 2 if size == "narrow" else 4
    tile_w = W / per_row
    y0 = base + 62
    row_h = 66
    for i, (value, unit, label, short, hot) in enumerate(tiles(ctx)):
        col, row = i % per_row, i // per_row
        x = col * tile_w + (0 if col == 0 else 16)
        room = (col + 1) * tile_w - x - 6
        label = label if measure(label, 12) <= room else short
        y = y0 + row * row_h
        if col:
            c.line(col * tile_w + .5, y - 26, col * tile_w + .5, y + 22, t.rule)
        big = 32 if size != "narrow" else 28
        w = c.text(x, y, value, big, t.turmeric if hot else t.ink, "display", tracking=-0.02)
        if unit:
            c.text(x + w + 5, y, unit, 13, t.muted)
        c.text(x, y + 20, label, 12, t.muted)
    rows = -(-4 // per_row)
    c.height = y0 + (rows - 1) * row_h + 26
    return c.render(alt(ctx))
