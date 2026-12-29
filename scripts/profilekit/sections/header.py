"""Header: name, title, location and the contribution calendar with a ship that shoots it."""

from ..layout import CALENDAR_WEEKS, WIDTHS, full_size
from ..glyphs import measure
from ..svg import Canvas, num
from ..theme import Theme
from . import MONTH_NAMES, MONTHS, Context, Image, plural, spoken
from .shooter import LANE, animate, draw_score

PIN = "M0 0C-1.6-3.3-5-5.7-5-9a5 5 0 0 1 10 0c0 3.3-3.4 5.7-5 9z"


def images(ctx: Context) -> list[Image]:
    return [Image("header", alt(ctx), lambda size, theme: draw(ctx, size, theme), pick=full_size)]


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


NAME_PX = {"wide": 92, "mid": 66, "narrow": 46}
EASE = "cubic-bezier(.2,.8,.2,1)"


def draw(ctx: Context, size: str, t: Theme) -> str:
    p = ctx.profile
    W = WIDTHS[size]
    c = Canvas(W)
    css = []

    # Kicker: the title, small and set in mono, above the name.
    kick_px = 13 if size != "narrow" else 12
    kicker = p["title"]
    if measure(kicker, kick_px, "mono", 0.02) > W:
        kicker = kicker.split(" · ")[0]
    c.text(0, 15, kicker, kick_px, t.primary_text, "mono", tracking=0.02, extra=' class="fd"')

    # Name: as large as fits. On load it is wiped in left to right behind an
    # seal-red caret, like a display booting; at rest it is simply there.
    name_px = NAME_PX[size]
    while measure(p["name"], name_px, "display", -0.025) > W and name_px > 20:
        name_px -= 1
    cap = name_px * 0.72
    y = 30 + cap + name_px * 0.06
    nx = -name_px * 0.045
    nw = measure(p["name"], name_px, "display", -0.025)
    top = y - cap - 6
    c.add(f'<clipPath id="nm"><rect class="nw" x="-10" y="{num(top - 8)}" width="{num(nw + 30)}" '
          f'height="{num(name_px * 1.1)}"/></clipPath><g clip-path="url(#nm)">')
    c.text(nx, y, p["name"], name_px, t.ink, "display", tracking=-0.025)
    c.add("</g>")
    c.add(f'<rect class="caret motion" x="-10" y="{num(top + 2)}" width="{num(max(4, name_px * 0.06))}" '
          f'height="{num(cap + 8)}" rx="1.5" fill="{t.signal}" opacity="0"/>')
    css.append(f".nw{{transform-box:fill-box;transform-origin:left center;"
               f"animation:nw 1s cubic-bezier(.65,0,.25,1) .2s backwards}}"
               f"@keyframes nw{{from{{transform:scaleX(0)}}}}"
               f".caret{{animation:caret 1s cubic-bezier(.65,0,.25,1) .2s backwards}}"
               f"@keyframes caret{{from{{opacity:1;transform:translateX(0)}}"
               f"88%{{opacity:1}}to{{opacity:0;transform:translateX({num(nw + 30)}px)}}}}")

    # Facts in one row with seal-red dots between them, wrapping when needed.
    c.add('<g class="up">')
    y = _facts(c, y + (36 if size == "wide" else 30), list(p.get("facts", [])), p["location"],
               15 if size == "wide" else 14 if size == "mid" else 13, W, t)
    c.add("</g>")

    # A rule that draws in, then the calendar's caption and total.
    y += 24
    c.add(f'<rect class="wp" x="0" y="{num(y)}" width="{W}" height="1.5" fill="{t.ink}"/>')
    y += 30
    cap_px = 13.5 if size == "wide" else 13 if size == "mid" else 12
    caption = ("One square per day, the last twelve months" if size == "wide" else
               "One square per day, recent months" if size == "mid" else "One square per day")
    c.text(0, y, caption, cap_px, t.muted)
    total = f"{ctx.data['last_year_total']:,}"
    rest = " contributions in a year" if size != "narrow" else " in a year"
    rw = c.text(W, y, rest, cap_px, t.muted, anchor="end")
    c.text(W - rw, y, total, cap_px, t.ink, "bold", anchor="end", tabular=True)

    # Calendar
    weeks = ctx.weeks[-CALENDAR_WEEKS[size]:]
    pitch = W / len(weeks)
    gap = max(2.5, round(pitch * 0.18, 1))
    cell = pitch - gap
    month_y = y + 30
    top = month_y + 9
    _month_labels(c, weeks, pitch, gap, month_y, t)

    cells = []  # (col, row, x, y, level, count)
    for col, week in enumerate(weeks):
        for row, _, count, level in week:
            x, yy = col * pitch + gap / 2, top + row * pitch + gap / 2
            cells.append((col, row, x, yy, level, count))
    levels = t.levels()
    eaten, ship, run = animate(c, cells, len(weeks), pitch, cell, top, size, t)
    radius = cell * 0.22
    for i, (_, _, x, yy, level, _) in enumerate(cells):
        if i in eaten:  # empty cell underneath, coloured cell fades out on top
            c.rect(x, yy, cell, cell, levels[0], r=radius)
            c.rect(x, yy, cell, cell, levels[level], r=radius, extra=f' class="e e{eaten[i]}"')
        else:
            c.rect(x, yy, cell, cell, levels[level], r=radius)
    c.add(ship)

    fy = top + (7 + LANE) * pitch + 18
    foot_px = 13 if size != "narrow" else 12.5
    draw_score(c, run, 0, fy, foot_px, t)
    _legend(c, W - _legend_width(foot_px), fy, foot_px, levels, t)
    c.height = fy + 22

    css.append(f".fd{{animation:fd .8s ease-out .1s backwards}}@keyframes fd{{from{{opacity:0}}}}"
               f".up{{animation:up .8s {EASE} .75s backwards}}"
               f"@keyframes up{{from{{opacity:0;transform:translateY(8px)}}}}"
               f".wp{{transform-box:fill-box;transform-origin:left center;animation:wp 1.1s {EASE} .6s backwards}}"
               f"@keyframes wp{{from{{transform:scaleX(0)}}}}"
               "@media (prefers-reduced-motion:reduce){.nw,.caret,.fd,.up,.wp{animation:none}"
               ".motion{display:none}}")
    c.style("".join(css))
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
            c.add(f'<circle cx="{num(x + dot / 2)}" cy="{num(y - px * 0.33)}" r="2.6" '
                  f'fill="{t.signal}"/>')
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
          f'<path d="{PIN}" fill="{t.signal}"/><circle cx="0" cy="-9" r="2" fill="{t.page}"/></g>')
    c.text(left + icon_w, y, text, px, t.muted)


def _month_labels(c: Canvas, weeks, pitch, gap, y, t: Theme) -> None:
    last_end = -1e9
    for col, week in enumerate(weeks):
        firsts = [d for _, d, _, _ in week if d.endswith("-01")]
        if not firsts:
            continue
        month = int(firsts[0][5:7])
        label = MONTHS[month - 1]
        if month == 1 and c.width >= 800:   # the year turns here: say which
            label += " " + firsts[0][:4]
        x = col * pitch + gap / 2
        w = measure(label, 11)
        if x < last_end + 8 or x + w > c.width:
            continue
        c.text(x, y, label, 11, t.ink if month == 1 else t.muted)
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
