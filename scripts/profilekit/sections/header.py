"""Header: name, title, location and the contribution calendar with a snake."""

from ..layout import CALENDAR_WEEKS, WIDTHS, wrap_text
from ..glyphs import measure
from ..svg import Canvas, num
from ..theme import Theme
from . import MONTH_NAMES, MONTHS, Context, Image, plural, spoken
from .snake import animate

PIN = "M0 0C-1.6-3.3-5-5.7-5-9a5 5 0 0 1 10 0c0 3.3-3.4 5.7-5 9z"


def images(ctx: Context) -> list[Image]:
    return [Image("header", alt(ctx), lambda size, theme: draw(ctx, size, theme))]


def alt(ctx: Context) -> str:
    p = ctx.profile
    best = max(ctx.months, key=lambda m: m[1], default=None)
    busiest = ""
    if best and best[1]:
        y, m = best[0].split("-")
        busiest = f", busiest month {MONTH_NAMES[int(m) - 1]} {y} with {best[1]:,}"
    return (f"{p['name']}. {spoken(p['title'])}. {p['location']}. Contribution calendar: "
            f"{plural(ctx.data['last_year_total'], 'contribution')} in the last year{busiest}.")


def draw(ctx: Context, size: str, t: Theme) -> str:
    p = ctx.profile
    W = WIDTHS[size]
    c = Canvas(W)
    name_px = {"wide": 32, "mid": 28, "narrow": 25}[size]
    y = name_px
    c.text(0, y, p["name"], name_px, t.ink, "bold", tracking=-0.01)

    loc_px = 14 if size != "narrow" else 13
    title_px = {"wide": 16, "mid": 15, "narrow": 14}[size]
    if size == "narrow":
        for line in wrap_text(p["title"], W, lambda s: measure(s, title_px)):
            y += title_px + 10
            c.text(0, y, line, title_px, t.muted)
        y += loc_px + 10
        _location(c, 0, y, p["location"], loc_px, t, anchor="start")
    else:
        _location(c, W, name_px - 2, p["location"], loc_px, t, anchor="end")
        y += title_px + 12
        c.text(0, y, p["title"], title_px, t.muted)

    # Calendar
    weeks = ctx.weeks[-CALENDAR_WEEKS[size]:]
    pitch = W / len(weeks)
    gap = max(2.5, round(pitch * 0.18, 1))
    cell = pitch - gap
    month_y = y + 34
    top = month_y + 9
    _month_labels(c, weeks, pitch, gap, month_y, t)

    cells = []  # (col, row, x, y, level)
    for col, week in enumerate(weeks):
        for row, _, _, level in week:
            x, yy = col * pitch + gap / 2, top + row * pitch + gap / 2
            cells.append((col, row, x, yy, level))
    levels = t.levels()
    eaten, snake = animate(c, cells, len(weeks), pitch, cell, top, size, t)
    radius = cell * 0.2
    for i, (_, _, x, yy, level) in enumerate(cells):
        if i in eaten:  # empty cell underneath, coloured cell fades out on top
            c.rect(x, yy, cell, cell, levels[0], r=radius)
            c.rect(x, yy, cell, cell, levels[level], r=radius, extra=f' class="e e{eaten[i]}"')
        else:
            c.rect(x, yy, cell, cell, levels[level], r=radius)
    c.add(snake)

    # Footer: total on the left, legend on the right (or below if it won't fit)
    bottom = top + 7 * pitch
    fy = bottom + 22
    foot_px = 13 if size != "narrow" else 12.5
    total = f"{ctx.data['last_year_total']:,}"
    w1 = c.text(0, fy, total, foot_px, t.ink, "bold")
    rest = " contributions in the last year"
    c.text(w1, fy, rest, foot_px, t.muted)
    left_w = w1 + measure(rest, foot_px)
    legend_w = _legend_width(foot_px)
    if left_w + legend_w + 16 <= W:
        _legend(c, W - legend_w, fy, foot_px, levels, t)
    else:
        fy += foot_px + 12
        _legend(c, 0, fy, foot_px, levels, t)
    c.height = fy + 6
    return c.render(alt(ctx))


def _location(c: Canvas, x, y, text, px, t: Theme, anchor) -> None:
    w = measure(text, px)
    icon_w = 14
    left = x - w - icon_w if anchor == "end" else x
    c.add(f'<g transform="translate({num(left + 5)} {num(y + 1)})">'
          f'<path d="{PIN}" fill="{t.turmeric}"/><circle cx="0" cy="-9" r="2" fill="{t.page}"/></g>')
    c.text(left + icon_w, y, text, px, t.muted)


def _month_labels(c: Canvas, weeks, pitch, gap, y, t: Theme) -> None:
    last_end = -1e9
    for col, week in enumerate(weeks):
        firsts = [d for _, d, _, _ in week if d.endswith("-01")]
        if not firsts:
            continue
        label = MONTHS[int(firsts[0][5:7]) - 1]
        x = col * pitch + gap / 2
        w = measure(label, 11)
        if x < last_end + 6 or x + w > c.width:
            continue
        c.text(x, y, label, 11, t.muted)
        last_end = x + w


def _legend_width(px) -> float:
    return measure("Less", px - 1.5) + measure("More", px - 1.5) + 5 * 13 + 14


def _legend(c: Canvas, x, y, px, levels, t: Theme) -> None:
    small = px - 1.5
    x += c.text(x, y, "Less", small, t.muted) + 7
    for colour in levels:
        c.rect(x, y - 9.5, 10, 10, colour, r=2)
        x += 13
    c.text(x + 4, y, "More", small, t.muted)
