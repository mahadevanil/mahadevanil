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


SLICE = [(0.62, False), (0.80, True), (0.45, False), (0.70, True), (0.88, True),
         (0.38, False), (0.66, False), (0.52, True)]


def ast_slice(c: Canvas, x, y, w, h, t: Theme) -> str:
    """A source file whose irrelevant lines fade away, leaving the slice the LLM sees."""
    fw = w * 0.46
    top, step = y + 7, 6
    c.add(f'<rect x="{num(x + .5)}" y="{num(y + .5)}" width="{num(fw)}" height="{num(h - 17)}" rx="6" '
          f'fill="none" stroke="{t.rule}"/>')
    for i, (frac, keep) in enumerate(SLICE):
        ly = top + i * step
        indent = 10 + (8 if 0 < i < len(SLICE) - 1 and i % 3 else 0)
        col = t.iris if keep else t.tint(t.muted, 0.55)
        cls = "" if keep else ' class="cut"'
        c.rect(x + indent, ly, (fw - indent - 10) * frac, 3.4, col, r=1.7, extra=cls)
    c.add(f'<rect class="scan motion" x="{num(x + 3)}" y="{num(top - 1.8)}" width="{num(fw - 6)}" '
          f'height="7" rx="2" fill="{t.turmeric}" opacity=".18"/>')
    c.text(x + fw / 2, y + h - 2, "AST slice", 10, t.muted, anchor="middle")

    lx, lw, lh = x + fw + 46, 56, 26
    ly = y + (h - 17) / 2 - lh / 2
    c.add(f'<path class="flow" d="M{num(x + fw + 8)} {num(ly + lh / 2)}H{num(lx - 7)}" stroke="{t.muted}" '
          f'stroke-width="1.3" stroke-dasharray="3 3"/><path d="M{num(lx - 1)} {num(ly + lh / 2)}l-7 -4.5v9z" '
          f'fill="{t.muted}"/>')
    _box(c, lx, ly, lw, lh, "LLM", t.iris, t)
    fx = lx + lw + 36
    c.add(f'<path class="flow" d="M{num(lx + lw + 6)} {num(ly + lh / 2)}H{num(fx - 7)}" stroke="{t.muted}" '
          f'stroke-width="1.3" stroke-dasharray="3 3"/><path d="M{num(fx - 1)} {num(ly + lh / 2)}l-7 -4.5v9z" '
          f'fill="{t.muted}"/>')
    r = 13
    c.add(f'<g class="fix"><circle cx="{num(fx + r)}" cy="{num(ly + lh / 2)}" r="{r}" fill="none" '
          f'stroke="{t.turmeric}" stroke-width="1.6"/><path d="M{num(fx + r - 6)} {num(ly + lh / 2)}'
          f'l4.5 4.5l8 -9" fill="none" stroke="{t.turmeric}" stroke-width="2" stroke-linecap="round" '
          f'stroke-linejoin="round"/></g>')
    c.text(fx + r, y + h - 2, "fix", 10, t.muted, anchor="middle")
    travel = (len(SLICE) - 1) * step
    return (".cut{animation:cut 4s ease-in-out infinite}"
            "@keyframes cut{0%,25%{opacity:1}45%,85%{opacity:.12}100%{opacity:1}}"
            f".scan{{animation:scan 4s linear infinite}}@keyframes scan{{0%{{transform:translateY(0);opacity:.18}}"
            f"40%{{transform:translateY({num(travel)}px);opacity:.18}}45%,100%{{transform:translateY({num(travel)}px);opacity:0}}}}"
            "@keyframes flow{to{stroke-dashoffset:-12}}.flow{animation:flow 1s linear infinite}"
            ".fix{transform-box:fill-box;transform-origin:center;animation:fix 4s ease-out infinite}"
            "@keyframes fix{0%,55%{opacity:.25;transform:scale(.85)}65%,90%{opacity:1;transform:scale(1)}"
            "100%{opacity:.25;transform:scale(.85)}}")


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


ARTS: dict[str, Art] = {"can-bus": can_bus, "distill": distill, "ast-slice": ast_slice, "drops": drops}


def band(c: Canvas, x, y, w, kind: str | None, t: Theme) -> float:
    """Draw the illustration band and return its height."""
    c.add(f'<rect x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{ART_H}" rx="8" '
          f'fill="{t.tint(t.iris, 0.05)}"/>')
    css = ARTS[kind or "drops"](c, x + 8, y + 6, w - 16, ART_H - 12, t)
    c.style(css + REDUCED)
    return ART_H
