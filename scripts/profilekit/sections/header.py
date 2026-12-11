"""Header: name, title, location and the contribution calendar with a snake."""

from ..layout import CALENDAR_WEEKS, WIDTHS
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
    facts = "".join(f"{f}. " for f in p.get("facts", []))
    return (f"{p['name']}. {spoken(p['title'])}. {facts}{p['location']}. Contribution calendar: "
            f"{plural(ctx.data['last_year_total'], 'contribution')} in the last year{busiest}.")


def draw(ctx: Context, size: str, t: Theme) -> str:
    p = ctx.profile
    W = WIDTHS[size]
    c = Canvas(W)

    # Kicker: the title in small tracked capitals above the name.
    kick_px = 13 if size != "narrow" else 12
    kicker = p["title"]
    if measure(kicker, kick_px, "mono", 0.02) > W:
        kicker = kicker.split(" · ")[0]
    c.text(0, 14, kicker, kick_px, t.iris, "mono", tracking=0.02)

    # Name: as large as fits, up to a cap per size.
    name_px = {"wide": 66, "mid": 52, "narrow": 40}[size]
    while measure(p["name"], name_px, "display", -0.03) > W and name_px > 20:
        name_px -= 1
    y = 26 + name_px * 0.8
    c.text(-name_px * 0.04, y, p["name"], name_px, t.ink, "display", tracking=-0.03)

    # Facts in one row with dots between them, wrapping when needed.
    y = _facts(c, y + 34, list(p.get("facts", [])), p["location"],
               14 if size != "narrow" else 13, W, t)

    # Calendar caption between two rules' worth of space.
    y += 22
    c.rect(0, y, W, 1, t.rule)
    y += 26
    cap_px = 12.5 if size != "narrow" else 12
    caption = "One square per day, the last twelve months"
    if size == "narrow":
        caption = "One square per day"
    c.text(0, y, caption, cap_px, t.muted)
    total = f"{ctx.data['last_year_total']:,}"
    rest = " contributions"
    rw = c.text(W, y, rest, cap_px, t.muted, anchor="end")
    c.text(W - rw, y, total, cap_px, t.ink, "bold", anchor="end")

    # Calendar
    weeks = ctx.weeks[-CALENDAR_WEEKS[size]:]
    pitch = W / len(weeks)
    gap = max(2.5, round(pitch * 0.18, 1))
    cell = pitch - gap
    month_y = y + 28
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

    fy = top + 7 * pitch + 22
    foot_px = 13 if size != "narrow" else 12.5
    _legend(c, W - _legend_width(foot_px), fy, foot_px, levels, t)
    c.height = fy + 6
    return c.render(alt(ctx))


def _facts(c: Canvas, y, facts, location, px, W, t: Theme) -> float:
    """Lay out facts then the location (with a pin), dots between; returns last baseline."""
    items = [(f, 0) for f in facts] + [(location, 14)]
    dot = 18  # space a separator dot takes
    x = 0.0
    for i, (text, icon) in enumerate(items):
        w = icon + measure(text, px)
        if x > 0 and x + dot + w > W:
            x, y = 0.0, y + px + 12
        elif x > 0:
            c.add(f'<circle cx="{num(x + dot / 2)}" cy="{num(y - px * 0.33)}" r="2.5" '
                  f'fill="{t.turmeric}"/>')
            x += dot
        if icon:
            _location(c, x, y, text, px, t, anchor="start")
        else:
            c.text(x, y, text, px, t.ink if i == 0 else t.muted)
        x += w
    return y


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
