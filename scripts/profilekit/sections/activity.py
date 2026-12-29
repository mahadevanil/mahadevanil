"""Activity: the year's total, contributions per month, streaks with their dates,
and all-time commits and merged pull requests."""

from datetime import date

from ..glyphs import measure
from ..layout import WIDTHS, full_size
from ..svg import Canvas, num
from ..theme import Theme
from . import MONTH_NAMES, MONTHS, Context, Image, plural

EASE = "cubic-bezier(.3,.7,.2,1)"


def images(ctx: Context) -> list[Image]:
    return [Image("activity", alt(ctx), lambda size, theme: draw(ctx, size, theme), pick=full_size)]


def _day(d: str, year: bool = False) -> str:
    x = date.fromisoformat(d)
    return f"{x.day} {MONTHS[x.month - 1]}" + (f" {x.year}" if year else "")


def span(a: str | None, b: str | None) -> str:
    """'3–9 Feb', '26 Jan – 13 Feb' or '' for no streak."""
    if not a or not b:
        return ""
    if a == b:
        return _day(a)
    if a[:7] == b[:7]:
        return f"{int(a[8:])}–{_day(b)}"
    return f"{_day(a)} – {_day(b)}"


def busiest(ctx: Context) -> str | None:
    key, n = max(ctx.months, key=lambda m: m[1], default=(None, 0))
    return MONTH_NAMES[int(key[5:]) - 1] if key and n else None


def tiles(ctx: Context) -> list[tuple[str, str, str, str, str, str]]:
    """(number, unit, label, short label, detail, colour role) for each stat tile.

    The current streak is the one live figure, so it takes the signal colour;
    the longest streak takes the ink; the all-time counts stay in ink.
    """
    runs, d = ctx.runs, ctx.data
    longest, l_from, l_to = runs["longest"]
    current, c_from = runs["current"]
    days = lambda n: "day" if n == 1 else "days"
    return [
        (f"{longest:,}", days(longest), "longest streak", "longest", span(l_from, l_to),
         "primary" if longest else ""),
        (f"{current:,}", days(current), "current streak", "current",
         f"since {_day(c_from)}" if current else "none right now", "signal" if current else ""),
        (f"{d['commits_all_time']:,}", "", "commits", "commits", "all time", ""),
        (f"{d['merged_prs']:,}", "", "merged pull requests" if d["merged_prs"] != 1 else "merged pull request",
         "merged PRs", "all time", ""),
    ]


def alt(ctx: Context) -> str:
    months = ", ".join(f"{MONTH_NAMES[int(k[5:]) - 1]} {k[:4]} {n}" for k, n in ctx.months)
    runs, d = ctx.runs, ctx.data
    longest, l_from, l_to = runs["longest"]
    current, c_from = runs["current"]
    busy = busiest(ctx)
    return (f"{plural(d['last_year_total'], 'contribution')} in the last twelve months, "
            f"active on {plural(runs['active'], 'day')}" + (f", busiest in {busy}" if busy else "") + ". "
            f"Per month: {months}. "
            f"Longest streak {plural(longest, 'day')}" + (f", {span(l_from, l_to)}" if longest else "") + "; "
            f"current streak {plural(current, 'day')}" + (f", since {_day(c_from)}" if current else "") + ". "
            f"{plural(d['commits_all_time'], 'commit')} and "
            f"{plural(d['merged_prs'], 'merged pull request')} all time.")


def _bars(c: Canvas, x0: float, w: float, top: float, chart_h: float, ctx: Context, t: Theme) -> float:
    """Monthly columns, this month in seal red. Returns the baseline."""
    months = ctx.months
    peak = max((n for _, n in months), default=0) or 1
    base = top + 18 + chart_h       # room for the value over the tallest bar
    slot = w / len(months)
    bar = slot * 0.56
    css = []
    for i, (key, n) in enumerate(months):
        x = x0 + i * slot + (slot - bar) / 2
        now = i == len(months) - 1
        colour = t.signal if now else t.primary
        h = chart_h * n / peak
        if n:
            h = max(h, 4)
            r = min(4, bar / 2, h / 2)
            c.add(f'<path class="gb" style="animation-delay:{.15 + i * .05:.2f}s" '
                  f'd="M{num(x)} {num(base)}V{num(base - h + r)}q0-{num(r)} {num(r)}-{num(r)}'
                  f'h{num(bar - 2 * r)}q{num(r)} 0 {num(r)} {num(r)}V{num(base)}z" fill="{colour}"/>')
        else:
            c.rect(x, base - 2, bar, 2, t.rule)
        c.text(x + bar / 2, base - h - 7, f"{n:,}", 11, t.ink if n else t.muted, "mono",
               anchor="middle", tabular=True)
        c.text(x + bar / 2, base + 18, MONTHS[int(key[5:]) - 1], 11, t.ink if now else t.muted,
               "bold" if now else "text", anchor="middle")
    c.line(x0, base + .5, x0 + w, base + .5, t.rule)
    return base


def _total(c: Canvas, x: float, y: float, ctx: Context, size: str, t: Theme) -> float:
    """The year's total, big, with what it means beneath. Returns the bottom."""
    big = {"wide": 70, "mid": 56, "narrow": 50}[size]
    total = f"{ctx.data['last_year_total']:,}"
    y += big * 0.74
    c.text(x - big * 0.03, y, total, big, t.ink, "display", tracking=-0.02, tabular=True)
    lines = [("contributions in the last", t.ink), ("twelve months", t.ink)]
    if size != "wide":  # words beside the figure, so keep them to two lines
        fw = measure(total, big, "display", -0.02, True)
        tx = x + fw + 16
        busy = busiest(ctx)
        sub = f"active on {ctx.runs['active']} days" + (f", busiest in {busy}" if busy and size == "mid" else "")
        c.text(tx, y - 24, "contributions in the last twelve months" if size == "mid" else "contributions",
               14 if size == "mid" else 13, t.ink)
        c.text(tx, y - 4, sub if size == "mid" else "in the last year", 12.5, t.muted)
        return y + 6
    for i, (line, colour) in enumerate(lines):
        c.text(x, y + 28 + i * 19, line, 14.5, colour)
    busy = busiest(ctx)
    facts = [f"active on {ctx.runs['active']} days"] + ([f"busiest in {busy}"] if busy else [])
    for i, line in enumerate(facts):
        c.text(x, y + 28 + 2 * 19 + 14 + i * 18, line, 12.5, t.muted)
    return y + 28 + 2 * 19 + 14 + len(facts) * 18


def draw(ctx: Context, size: str, t: Theme) -> str:
    W = WIDTHS[size]
    c = Canvas(W)
    top = 6
    if size == "wide":   # the total on the left, the months to its right
        left = 230
        bottom = _total(c, 0, top, ctx, size, t)
        base = _bars(c, left + 20, W - left - 20, top, 150, ctx, t)
        y = max(bottom, base + 26) + 26
    else:
        bottom = _total(c, 0, top, ctx, size, t)
        base = _bars(c, 0, W, bottom + 16, 112 if size == "mid" else 96, ctx, t)
        y = base + 26 + 22

    # streaks and all-time counts, in a row (two rows of two on phones)
    c.rect(0, y, W, 1, t.rule)
    per_row = 2 if size == "narrow" else 4
    tile_w = W / per_row
    row_h = 84
    big = {"wide": 36, "mid": 30, "narrow": 30}[size]
    y0 = y + 22 + big * 0.74
    for i, (value, unit, label, short, detail, role) in enumerate(tiles(ctx)):
        col, row = i % per_row, i // per_row
        x = col * tile_w + (0 if col == 0 else 16)
        room = (col + 1) * tile_w - x - 6
        yy = y0 + row * row_h
        if col:
            c.line(col * tile_w + .5, yy - big * 0.74, col * tile_w + .5, yy + 40, t.rule)
        colour = {"primary": t.primary, "signal": t.signal}.get(role, t.ink)
        w = c.text(x - big * 0.02, yy, value, big, colour, "display",
                   tracking=-0.02, tabular=True)
        if unit:
            c.text(x + w + 5, yy, unit, 13, t.muted)
        c.text(x, yy + 22, label if measure(label, 12.5, "bold") <= room else short, 12.5, t.ink, "bold")
        if detail and measure(detail, 12) <= room:
            c.text(x, yy + 39, detail, 12, t.muted)
    rows = -(-4 // per_row)
    c.height = y0 + (rows - 1) * row_h + 48
    c.style(f".gb{{transform-box:fill-box;transform-origin:bottom;animation:gb .8s {EASE} backwards}}"
            "@keyframes gb{from{transform:scaleY(0)}}"
            "@media (prefers-reduced-motion:reduce){.gb{animation:none}}")
    return c.render(alt(ctx))
