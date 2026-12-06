"""Small looping illustrations for the top band of each project card.

Pick one per project with `art:` in projects.yml; projects without one get
"drops". Every drawing works without motion too: animations only override
positions and opacity, so readers who ask for reduced motion see a sensible
still frame.
"""

from typing import Callable

from ..svg import Canvas, num
from ..theme import Theme

ART_H = 84
REDUCED = ("@media (prefers-reduced-motion:reduce){*{animation:none!important}"
           ".motion{display:none}}")

Art = Callable[[Canvas, float, float, float, float, Theme], str]


def _box(c: Canvas, x, y, w, h, label: str, stroke: str, t: Theme, extra: str = "") -> None:
    c.add(f'<rect x="{num(x + .5)}" y="{num(y + .5)}" width="{num(w - 1)}" height="{num(h - 1)}" '
          f'rx="5" fill="{t.page}" stroke="{stroke}" stroke-width="1.2"{extra}/>')
    c.text(x + w / 2, y + h / 2 + 3.3, label, 9, t.ink, "mono", anchor="middle")


def can_bus(c: Canvas, x, y, w, h, t: Theme) -> str:
    """ECUs on a bus, frames riding it; an injected frame gets flagged."""
    loop = 5
    bus = y + h * 0.55
    for dy in (-2.5, 2.5):
        c.line(x, bus + dy, x + w, bus + dy, t.muted, 1.2)
    bw, bh = 40, 17
    for i in range(3):
        bx = x + 12 + i * (w - 24 - bw) / 2
        c.line(bx + bw / 2, y + 8 + bh, bx + bw / 2, bus - 2.5, t.rule, 1.2)
        _box(c, bx, y + 8, bw, bh, "ECU", t.rule, t)
    ax, dx = x + w * 0.22, x + w * 0.70
    low = bus + 12
    for bx, label, col in ((ax, "OBD", t.turmeric), (dx, "IDS", t.iris)):
        c.line(bx + bw / 2, bus + 2.5, bx + bw / 2, low, col, 1.2)
        _box(c, bx, low, bw, bh, label, col, t)

    fw, fh, n = 22, 9, 5
    start, end = x - fw, x + w
    span = end - start
    fa = (ax + bw / 2 - fw / 2 - start) / span * 100
    fd = (dx + bw / 2 - fw / 2 - start) / span * 100
    c.add(f'<clipPath id="bus"><rect x="{num(x)}" y="{num(bus - 8)}" width="{num(w)}" height="16"/></clipPath>'
          f'<g clip-path="url(#bus)">')
    for k in range(n):
        injected = k == 0
        sx = x + w * (0.06 + 0.2 * k)
        delay = f' style="animation-delay:-{num(k * loop / n)}s"' if k else ""
        col = t.turmeric if injected else t.tint(t.iris, 0.7)
        c.add(f'<rect class="{"inj" if injected else "fr"}"{delay} transform="translate({num(sx)} 0)" '
              f'y="{num(bus - fh / 2)}" width="{fw}" height="{fh}" rx="2.5" fill="{col}"/>')
    c.add("</g>")
    c.add(f'<rect class="ring motion" x="{num(dx - 4)}" y="{num(low - 4)}" width="{bw + 8}" '
          f'height="{bh + 8}" rx="8" fill="none" stroke="{t.turmeric}" stroke-width="1.6"/>')
    return (f"@keyframes ride{{from{{transform:translateX({num(start)}px)}}"
            f"to{{transform:translateX({num(end)}px)}}}}"
            f".fr{{animation:ride {loop}s linear infinite}}"
            f".inj{{animation:ride {loop}s linear infinite,inj {loop}s linear infinite}}"
            f"@keyframes inj{{0%,{fa:.1f}%{{opacity:0}}{fa + 3:.1f}%,{fd + 4:.1f}%{{opacity:1}}"
            f"{fd + 9:.1f}%,100%{{opacity:0}}}}"
            f".ring{{transform-box:fill-box;transform-origin:center;animation:ring {loop}s ease-out infinite}}"
            f"@keyframes ring{{0%,{fd:.1f}%{{opacity:0;transform:scale(.9)}}{fd + 2:.1f}%{{opacity:1}}"
            f"{fd + 16:.1f}%,100%{{opacity:0;transform:scale(1.3)}}}}")


def distill(c: Canvas, x, y, w, h, t: Theme) -> str:
    """A large teacher grid pours knowledge into a small student."""
    cell, gap = 9, 3
    cols, rows = 7, 5
    tw = cols * cell + (cols - 1) * gap
    th = rows * cell + (rows - 1) * gap
    tx, ty = x + 14, y + (h - th) / 2 - 6
    for r in range(rows):
        for q in range(cols):
            delay = (q + r) * 0.08
            c.add(f'<rect class="tw" style="animation-delay:{delay:.2f}s" x="{num(tx + q * (cell + gap))}" '
                  f'y="{num(ty + r * (cell + gap))}" width="{cell}" height="{cell}" rx="2" '
                  f'fill="{t.tint(t.iris, 0.55)}"/>')
    c.text(tx + tw / 2, ty + th + 16, "teacher", 10, t.muted, anchor="middle")

    sc = 2 * cell + gap
    sx, sy = x + w - 14 - sc - 30, y + (h - sc) / 2 - 6
    for r in range(2):
        for q in range(2):
            c.add(f'<rect x="{num(sx + 15 + q * (cell + gap))}" y="{num(sy + r * (cell + gap))}" '
                  f'width="{cell}" height="{cell}" rx="2" fill="{t.turmeric}"/>')
    c.add(f'<rect class="pulse motion" x="{num(sx + 9)}" y="{num(sy - 6)}" width="{num(sc + 12)}" '
          f'height="{num(sc + 12)}" rx="7" fill="none" stroke="{t.turmeric}" stroke-width="1.5"/>')
    c.text(sx + 15 + sc / 2, ty + th + 16, "student", 10, t.muted, anchor="middle")

    ax0, ax1 = tx + tw + 14, sx + 4
    ay = sy + sc / 2
    c.add(f'<path d="M{num(ax0)} {num(ay)}H{num(ax1 - 6)}" stroke="{t.rule}" stroke-width="1.3" '
          f'stroke-dasharray="3 3"/><path d="M{num(ax1)} {num(ay)}l-7 -4.5v9z" fill="{t.rule}"/>')
    run = ax1 - 8 - ax0
    for k in range(3):
        c.add(f'<circle class="dot motion" style="animation-delay:{k * 0.6:.1f}s" cx="{num(ax0)}" '
              f'cy="{num(ay)}" r="3" fill="{t.iris}"/>')
    return (f".tw{{animation:tw 2.4s ease-in-out infinite}}@keyframes tw{{50%{{opacity:.45}}}}"
            f".dot{{animation:dot 1.8s ease-in infinite;opacity:0}}"
            f"@keyframes dot{{0%{{transform:translateX(0);opacity:0}}15%{{opacity:1}}"
            f"85%{{opacity:1}}100%{{transform:translateX({num(run)}px);opacity:0}}}}"
            f".pulse{{transform-box:fill-box;transform-origin:center;animation:pulse 1.8s ease-out infinite}}"
            f"@keyframes pulse{{0%,70%{{opacity:0;transform:scale(.85)}}80%{{opacity:1}}"
            f"100%{{opacity:0;transform:scale(1.25)}}}}")


TIERS = [("C0", 0.22), ("C1", 0.30), ("C2", 0.48), ("C3", 1.0)]
START, PASS = 1, 2   # the router starts at C1; C1 fails, C2 passes


def cascade(c: Canvas, x, y, w, h, t: Theme) -> str:
    """ACOR: a router picks the starting context tier before the first LLM
    call; the tests decide, and a failing patch moves up one tier. Here the
    router picks C1, C1 fails and C2 passes; C0 and C3 are never sent.
    A still frame shows the C2 pass."""
    loop = 6
    tried = list(range(START, PASS + 1))
    steps = len(tried)
    lw = w * 0.5
    label_w, row, bar_h = 34, 15, 8
    top = y + (h - len(TIERS) * row) / 2 + 2
    room = lw - label_w
    css = []
    ends = []
    for k, (name, frac) in enumerate(TIERS):
        ry = top + k * row
        chosen = k == START
        if chosen:   # the router's pick
            c.add(f'<path d="M{num(x)} {num(ry)}l6 4l-6 4z" fill="{t.turmeric}"/>')
        c.text(x + 10, ry + bar_h - 0.5, name, 9, t.turmeric if chosen else t.muted, "mono")
        bw = room * frac
        if k not in tried:
            c.add(f'<rect x="{num(x + label_w + .5)}" y="{num(ry + .5)}" width="{num(bw - 1)}" '
                  f'height="{bar_h - 1}" rx="2" fill="none" stroke="{t.rule}" stroke-dasharray="3 2"/>')
            continue
        i = k - START
        c.rect(x + label_w, ry, bw, bar_h, t.tint(t.iris, 0.3), r=2)
        on = k == PASS  # the still frame highlights the tier that passed
        c.rect(x + label_w, ry, bw, bar_h, t.iris, r=2,
               extra=f' class="h{i}"' + ("" if on else ' opacity="0"'))
        ends.append((x + label_w + bw, ry + bar_h / 2))
        a = i * 100 / steps
        hold = 99 if k == PASS else a + 46
        css.append(f".h{i}{{animation:h{i} {loop}s linear infinite}}"
                   f"@keyframes h{i}{{0%,{a + 1:.1f}%{{opacity:0}}{a + 3:.1f}%,{hold:.1f}%{{opacity:1}}"
                   f"{hold + 1:.1f}%,100%{{opacity:0}}}}")

    bx, bw_, bh = x + lw + 30, 44, 24
    by = y + (h - bh) / 2
    _box(c, bx, by, bw_, bh, "LLM", t.iris, t)
    cy = by + bh / 2
    for k, (ex, ey) in enumerate(ends):
        a = k * 100 / steps
        dx, dy = bx - 5 - (ex + 4), cy - ey
        c.add(f'<circle class="p{k} motion" cx="{num(ex + 4)}" cy="{num(ey)}" r="3" fill="{t.iris}" opacity="0"/>')
        css.append(f".p{k}{{animation:p{k} {loop}s ease-in-out infinite}}"
                   f"@keyframes p{k}{{0%,{a + 3:.1f}%{{opacity:0;transform:translate(0,0)}}"
                   f"{a + 5:.1f}%{{opacity:1}}{a + 22:.1f}%{{opacity:1;transform:translate({num(dx)}px,{num(dy)}px)}}"
                   f"{a + 24:.1f}%,100%{{opacity:0;transform:translate({num(dx)}px,{num(dy)}px)}}}}")

    rx = bx + bw_ + 30
    c.add(f'<path d="M{num(bx + bw_ + 5)} {num(cy)}H{num(rx - 13 - 6)}" stroke="{t.muted}" stroke-width="1.3" '
          f'stroke-dasharray="3 3"/><path d="M{num(rx - 13)} {num(cy)}l-7 -4.5v9z" fill="{t.muted}"/>')
    r = 11
    c.add(f'<circle cx="{num(rx + r - 13 + 13)}" cy="{num(cy)}" r="{r}" fill="none" stroke="{t.rule}" stroke-width="1.4"/>')
    ox = rx + r
    c.add(f'<path class="fail" opacity="0" d="M{num(ox - 4.5)} {num(cy - 4.5)}l9 9m0 -9l-9 9" stroke="{t.muted}" '
          f'stroke-width="2" stroke-linecap="round"/>')
    c.add(f'<path class="pass" d="M{num(ox - 5.5)} {num(cy)}l4 4l7.5 -8" fill="none" stroke="{t.turmeric}" '
          f'stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>')
    c.text(ox, y + h - 2, "tests", 10, t.muted, anchor="middle")
    fail = "".join(f"{k * 100 / steps + 25:.1f}%{{opacity:0}}{k * 100 / steps + 27:.1f}%,"
                   f"{k * 100 / steps + 45:.1f}%{{opacity:1}}{k * 100 / steps + 47:.1f}%{{opacity:0}}"
                   for k in range(steps - 1))
    a = (steps - 1) * 100 / steps
    css.append(f".fail{{animation:fail {loop}s linear infinite}}@keyframes fail{{0%{{opacity:0}}{fail}100%{{opacity:0}}}}"
               f".pass{{animation:pass {loop}s linear infinite}}"
               f"@keyframes pass{{0%,{a + 25:.1f}%{{opacity:0}}{a + 27:.1f}%,99%{{opacity:1}}100%{{opacity:0}}}}")
    return "".join(css)


def drops(c: Canvas, x, y, w, h, t: Theme) -> str:
    """Self-contained project folders dropping in one after another."""
    n = max(4, min(7, int(w // 54)))
    fw, fh = 38, 28
    gap = (w - n * fw) / (n + 1)
    fy = y + (h - fh) / 2 + 4
    css = []
    for i in range(n):
        fx = x + gap + i * (fw + gap)
        col = t.iris if i % 2 == 0 else t.turmeric
        start = i * 9
        c.add(f'<g class="d{i}"><path d="M{num(fx)} {num(fy + 4)}v{num(fh - 4)}h{fw}v{num(-(fh - 8))}'
              f'h{num(-(fw - 16))}l-4 -4z" fill="{t.tint(col, 0.22)}" stroke="{col}" stroke-width="1.3" '
              f'stroke-linejoin="round"/>'
              f'<rect x="{num(fx + 8)}" y="{num(fy + 13)}" width="{num(fw - 16)}" height="3" rx="1.5" fill="{col}"/>'
              f'<rect x="{num(fx + 8)}" y="{num(fy + 19)}" width="{num(fw - 22)}" height="3" rx="1.5" fill="{col}"/></g>')
        css.append(f".d{i}{{animation:d{i} 6s ease-out infinite}}"
                   f"@keyframes d{i}{{0%,{start}%{{transform:translateY(-26px);opacity:0}}"
                   f"{start + 8}%,88%{{transform:translateY(0);opacity:1}}100%{{transform:translateY(0);opacity:0}}}}")
    c.line(x + gap / 2, fy + fh + 1.5, x + w - gap / 2, fy + fh + 1.5, t.rule, 1.2)
    return "".join(css)


ARTS: dict[str, Art] = {"can-bus": can_bus, "distill": distill, "cascade": cascade, "drops": drops}


def band(c: Canvas, x, y, w, kind: str | None, t: Theme) -> float:
    """Draw the illustration band and return its height."""
    c.add(f'<rect x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{ART_H}" rx="8" '
          f'fill="{t.tint(t.iris, 0.05)}"/>')
    css = ARTS[kind or "drops"](c, x + 8, y + 6, w - 16, ART_H - 12, t)
    c.style(css + REDUCED)
    return ART_H
