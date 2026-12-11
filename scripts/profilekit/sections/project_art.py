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


FIELDS = ["Cellularity", "Background", "Nuclear contour", "Hyperchromasia", "Diagnosis"]
CELLS = [(.26, .32, .15), (.62, .24, .11), (.78, .62, .13), (.38, .72, .12), (.6, .82, .07)]


def _flow(c: Canvas, x0, x1, y, t: Theme) -> None:
    c.add(f'<path class="flow" d="M{num(x0)} {num(y)}H{num(x1 - 6)}" stroke="{t.muted}" stroke-width="1.3" '
          f'stroke-dasharray="3 3"/><path d="M{num(x1)} {num(y)}l-7 -4.5v9z" fill="{t.muted}"/>')


def cytology(c: Canvas, x, y, w, h, t: Theme) -> str:
    """UroLogic: a urine cytology image is scanned, the model runs on the
    phone with no internet, and a Paris System report fills in."""
    loop = 6
    s = h - 13                    # the slide is square
    pw, gap = 30, 24
    rw = min(w - s - pw - 2 * gap, 190)
    x += (w - (s + pw + 2 * gap + rw)) / 2   # centre the strip
    mid = y + s / 2

    # slide with cells: pale membrane, darker nucleus
    c.add(f'<rect x="{num(x + .5)}" y="{num(y + .5)}" width="{num(s - 1)}" height="{num(s - 1)}" rx="6" '
          f'fill="none" stroke="{t.rule}"/>')
    for fx, fy, fr in CELLS:
        cx, cy, r = x + fx * s, y + fy * s, fr * s
        c.add(f'<circle cx="{num(cx)}" cy="{num(cy)}" r="{num(r)}" fill="{t.tint(t.iris, 0.18)}" '
              f'stroke="{t.tint(t.iris, 0.6)}"/><circle cx="{num(cx + r * .15)}" cy="{num(cy - r * .1)}" '
              f'r="{num(r * .42)}" fill="{t.tint(t.turmeric, 0.85)}"/>')
    c.add(f'<g class="scan motion"><rect x="{num(x + 3)}" y="{num(y + 3)}" width="7" height="{num(s - 6)}" '
          f'fill="{t.turmeric}" opacity=".16"/><rect x="{num(x + 9)}" y="{num(y + 3)}" width="1.6" '
          f'height="{num(s - 6)}" fill="{t.turmeric}"/></g>')
    c.text(x + s / 2, y + h - 1, "cytology", 9.5, t.muted, anchor="middle")

    # phone running the model offline
    px = x + s + gap
    _flow(c, x + s + 4, px - 3, mid, t)
    c.add(f'<rect x="{num(px + .5)}" y="{num(y + .5)}" width="{pw - 1}" height="{num(s - 1)}" rx="6" '
          f'fill="none" stroke="{t.iris}" stroke-width="1.4"/>'
          f'<rect x="{num(px + pw / 2 - 4)}" y="{num(y + 4)}" width="8" height="2" rx="1" fill="{t.iris}"/>')
    chip = 14
    c.add(f'<rect x="{num(px + (pw - chip) / 2)}" y="{num(mid - chip / 2)}" width="{chip}" height="{chip}" '
          f'rx="3" fill="{t.iris}"/>'
          f'<rect class="pulse motion" x="{num(px + (pw - chip) / 2 - 4)}" y="{num(mid - chip / 2 - 4)}" '
          f'width="{chip + 8}" height="{chip + 8}" rx="5" fill="none" stroke="{t.turmeric}" stroke-width="1.5"/>')
    c.text(px + pw / 2, y + h - 1, "on phone", 9.5, t.muted, anchor="middle")

    # Paris System report: five fields fill in, diagnosis last
    rx = px + pw + gap
    _flow(c, px + pw + 4, rx - 3, mid, t)
    c.add(f'<rect x="{num(rx + .5)}" y="{num(y + .5)}" width="{num(rw - 1)}" height="{num(s - 1)}" rx="6" '
          f'fill="none" stroke="{t.rule}"/>')
    step = (s - 8) / len(FIELDS)
    label_w = 64 if rw > 150 else 0
    css = []
    for i, field in enumerate(FIELDS):
        fy = y + 4 + i * step + step / 2
        last = i == len(FIELDS) - 1
        if label_w:
            c.text(rx + 7, fy + 2.8, field if len(field) < 13 else field[:11] + ".", 7.5,
                   t.ink if last else t.muted)
        bx = rx + 7 + label_w
        bw = rw - 14 - label_w
        c.rect(bx, fy - 2, bw, 4, t.empty, r=2)
        c.rect(bx, fy - 2, bw * (0.55 + 0.09 * ((i * 3) % 5)), 4, t.turmeric if last else t.iris, r=2,
               extra=f' class="f{i}"')
        a = 52 + i * 6
        css.append(f".f{i}{{transform-box:fill-box;transform-origin:left center;"
                   f"animation:f{i} {loop}s ease-out infinite}}"
                   f"@keyframes f{i}{{0%,{a}%{{transform:scaleX(0)}}{a + 7}%,95%{{transform:scaleX(1)}}"
                   f"100%{{transform:scaleX(0)}}}}")
    c.text(rx + rw / 2, y + h - 1, "Paris System report", 9.5, t.muted, anchor="middle")

    css.append(f".scan{{animation:scan {loop}s linear infinite}}"
               f"@keyframes scan{{0%{{transform:translateX(0);opacity:1}}30%{{transform:translateX({num(s - 14)}px);"
               f"opacity:1}}33%,100%{{transform:translateX({num(s - 14)}px);opacity:0}}}}"
               f".pulse{{transform-box:fill-box;transform-origin:center;animation:pulse {loop}s ease-out infinite}}"
               f"@keyframes pulse{{0%,32%{{opacity:0;transform:scale(.8)}}38%{{opacity:1}}"
               f"52%,100%{{opacity:0;transform:scale(1.35)}}}}"
               "@keyframes flow{to{stroke-dashoffset:-12}}.flow{animation:flow 1s linear infinite}")
    return "".join(css)


TIERS = [("C0", 0.22), ("C1", 0.30), ("C2", 0.48), ("C3", 1.0)]
START, PASS = 0, 3   # the cascade starts at C0; C0, C1 and C2 fail, C3 passes
PLANNED = {3}        # C3 (code from other files) is planned: drawn dashed


def cascade(c: Canvas, x, y, w, h, t: Theme) -> str:
    """ACOR: start with the smallest context, run the tests, and add the next
    tier only when the patch fails. Here C0, C1 and C2 fail and C3 passes;
    each tier stays lit once sent, since the next one contains it. C3 is
    planned, so it is dashed. A still frame shows all four sent and a pass."""
    loop = 8
    tried = list(range(START, PASS + 1))
    steps = len(tried)
    S = 100 / steps
    lw = w * 0.5
    label_w, row, bar_h = 34, 15, 8
    top = y + (h - len(TIERS) * row) / 2 + 2
    room = lw - label_w
    css = []
    ends = []
    for k, (name, frac) in enumerate(TIERS):
        ry = top + k * row
        if k == START:   # where the cascade begins
            c.add(f'<path d="M{num(x)} {num(ry)}l6 4l-6 4z" fill="{t.amber}"/>')
        c.text(x + 10, ry + bar_h - 0.5, name, 9, t.amber if k == START else t.muted, "mono")
        bw = room * frac
        bx = x + label_w
        planned = k in PLANNED
        if planned or k not in tried:
            c.add(f'<rect x="{num(bx + .5)}" y="{num(ry + .5)}" width="{num(bw - 1)}" '
                  f'height="{bar_h - 1}" rx="2" fill="none" stroke="{t.rule}" stroke-dasharray="3 2"/>')
        else:
            c.rect(bx, ry, bw, bar_h, t.tint(t.iris, 0.3), r=2)
        if k not in tried:
            continue
        i = k - START
        if planned:
            c.add(f'<rect class="h{i}" x="{num(bx + .5)}" y="{num(ry + .5)}" width="{num(bw - 1)}" '
                  f'height="{bar_h - 1}" rx="2" fill="{t.tint(t.iris, 0.25)}" stroke="{t.iris}" '
                  f'stroke-width="1.2" stroke-dasharray="3 2"/>')
        else:
            c.rect(bx, ry, bw, bar_h, t.iris, r=2, extra=f' class="h{i}"')
        ends.append((bx + bw, ry + bar_h / 2))
        a = i * S
        css.append(f".h{i}{{animation:h{i} {loop}s linear infinite}}"
                   f"@keyframes h{i}{{0%,{a + .02 * S:.1f}%{{opacity:0}}{a + .06 * S:.1f}%,99%{{opacity:1}}"
                   f"100%{{opacity:0}}}}")

    bx, bw_, bh = x + lw + 30, 44, 24
    by = y + (h - bh) / 2
    _box(c, bx, by, bw_, bh, "LLM", t.iris, t)
    cy = by + bh / 2
    for k, (ex, ey) in enumerate(ends):
        a = k * S
        dx, dy = bx - 5 - (ex + 4), cy - ey
        c.add(f'<circle class="p{k} motion" cx="{num(ex + 4)}" cy="{num(ey)}" r="3" fill="{t.iris}" opacity="0"/>')
        css.append(f".p{k}{{animation:p{k} {loop}s ease-in-out infinite}}"
                   f"@keyframes p{k}{{0%,{a + .06 * S:.1f}%{{opacity:0;transform:translate(0,0)}}"
                   f"{a + .1 * S:.1f}%{{opacity:1}}{a + .42 * S:.1f}%{{opacity:1;transform:translate({num(dx)}px,{num(dy)}px)}}"
                   f"{a + .46 * S:.1f}%,100%{{opacity:0;transform:translate({num(dx)}px,{num(dy)}px)}}}}")

    rx = bx + bw_ + 30
    c.add(f'<path d="M{num(bx + bw_ + 5)} {num(cy)}H{num(rx - 13 - 6)}" stroke="{t.muted}" stroke-width="1.3" '
          f'stroke-dasharray="3 3"/><path d="M{num(rx - 13)} {num(cy)}l-7 -4.5v9z" fill="{t.muted}"/>')
    r = 11
    c.add(f'<circle cx="{num(rx + r)}" cy="{num(cy)}" r="{r}" fill="none" stroke="{t.rule}" stroke-width="1.4"/>')
    ox = rx + r
    c.add(f'<path class="fail" opacity="0" d="M{num(ox - 4.5)} {num(cy - 4.5)}l9 9m0 -9l-9 9" stroke="{t.amber}" '
          f'stroke-width="2" stroke-linecap="round"/>')
    c.add(f'<path class="pass" d="M{num(ox - 5.5)} {num(cy)}l4 4l7.5 -8" fill="none" stroke="{t.iris}" '
          f'stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>')
    c.text(ox, y + h - 2, "tests", 10, t.muted, anchor="middle")
    fail = "".join(f"{k * S + .5 * S:.1f}%{{opacity:0}}{k * S + .54 * S:.1f}%,"
                   f"{k * S + .9 * S:.1f}%{{opacity:1}}{k * S + .94 * S:.1f}%{{opacity:0}}"
                   for k in range(steps - 1))
    a = (steps - 1) * S
    css.append(f".fail{{animation:fail {loop}s linear infinite}}@keyframes fail{{0%{{opacity:0}}{fail}100%{{opacity:0}}}}"
               f".pass{{animation:pass {loop}s linear infinite}}"
               f"@keyframes pass{{0%,{a + .5 * S:.1f}%{{opacity:0}}{a + .54 * S:.1f}%,99%{{opacity:1}}100%{{opacity:0}}}}")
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


ARTS: dict[str, Art] = {"can-bus": can_bus, "cytology": cytology, "cascade": cascade, "drops": drops}


def band(c: Canvas, x, y, w, kind: str | None, t: Theme, h: float = ART_H,
         scale: float = 1.0) -> float:
    """Draw the illustration panel and return its height. The drawing is laid
    out in a box `scale` times smaller and scaled up, so a featured card gets
    the same picture, larger, rather than the same marks spread thinner."""
    fill = t.tint(t.iris, 0.10 if t.name == "dark" else 0.06)
    c.add(f'<rect x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{num(h)}" rx="12" fill="{fill}"/>')
    px, py = 14 * scale, 12 * scale
    c.add(f'<g transform="translate({num(x + px)} {num(y + py)}) scale({num(scale)})">')
    css = ARTS[kind or "drops"](c, 0, 0, (w - 2 * px) / scale, (h - 2 * py) / scale, t)
    c.add("</g>")
    c.style(css + REDUCED)
    return h
