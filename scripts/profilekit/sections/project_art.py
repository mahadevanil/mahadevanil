"""Small looping illustrations for the top band of each project card.

Pick one per project with `art:` in projects.yml; projects without one get
"drops". Every drawing works without motion too: animations only override
positions and opacity, and the plain drawing is the most telling frame, so
readers who ask for reduced motion see the whole story in one still.
"""

import math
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


def _arrow(c: Canvas, x0, x1, y, t: Theme, cls: str = "") -> None:
    """A dashed connector with a head, marching towards x1."""
    c.add(f'<path class="flow{cls}" d="M{num(x0)} {num(y)}H{num(x1 - 6)}" stroke="{t.muted}" stroke-width="1.2" '
          f'stroke-dasharray="3 3"/><path d="M{num(x1)} {num(y)}l-6.5 -4v8z" fill="{t.muted}"/>')


FLOW = "@keyframes flow{to{stroke-dashoffset:-12}}.flow{animation:flow 1s linear infinite}"


def _opacity(on: list[tuple[float, float]], edge: float = 0.6) -> str:
    """Keyframe body for an opacity that is 1 inside the given percentage
    spans and 0 outside, with short fades. Spans may run past 100%: they
    wrap round to the start of the loop."""
    spans = []
    for a, b in on:
        a, b = a % 100, a % 100 + (b - a)
        spans += [(a, min(b, 100))] + ([(0, b - 100)] if b > 100 else [])
    spans.sort()
    inside = lambda p: any(a <= p <= b for a, b in spans)
    points = {0.0: inside(0), 100.0: inside(100)}
    for a, b in spans:
        for p, v in ((a - edge, 0), (a, 1), (b, 1), (b + edge, 0)):
            if 0 < p < 100 and not (v == 0 and inside(p)):
                points[round(p, 2)] = v
    return "".join(f"{p:g}%{{opacity:{int(v)}}}" for p, v in sorted(points.items()))


# --- CAN intrusion detection: a bus monitor --------------------------------------

LANES = [  # message ID, what it carries, frames every so many units, offset
    ("0x000", "", 0, 0), ("0x18F", "", 12, 3), ("0x2A0", "", 20, 11),
    ("0x316", "RPM", 18, 7), ("0x43F", "gear", 24, 15), ("0x545", "", 30, 5)]
BUS_LOOP = 360       # units of bus time in one loop; every lane's period divides it


def can_bus(c: Canvas, x, y, w, h, t: Theme) -> str:
    """CAN traffic as a bus monitor: a lane per message ID, scrolling left
    with the newest frames at the right, where the IDS reads them. Normal
    IDs repeat on fixed schedules. A DoS flood on 0x000 takes the bus, and
    spoofed frames crowd the RPM ID; the anomaly score under the lanes
    crosses its threshold each time and the IDS lamp turns seal red. At rest:
    a flood in view, flagged."""
    loop, P = 9.0, BUS_LOOP
    lab, side = 40, 56
    x0, x1 = x + lab, x + w - side
    win = x1 - x0
    lanes_h = h - 34
    pitch = lanes_h / len(LANES)
    sq = min(5.4, pitch * 0.6)
    dos = (0.42 * win, 0.42 * win + 42)
    s0 = (dos[0] + P / 2) % P
    spoof = (s0, s0 + 48)
    within = lambda u, span: (u - span[0]) % P <= span[1] - span[0]
    lane_y = lambda i: y + pitch * i + pitch / 2
    dark = t.name == "dark"

    # lane labels and guides
    for i, (ident, what, _, _) in enumerate(LANES):
        ly = lane_y(i)
        c.text(x, ly + 2.4, ident, 6.8, t.muted, "mono")
        if what:
            c.text(x + 22.5, ly + 2.4, what, 5.6, t.primary_text, "mono")
        c.line(x0, ly, x1, ly, t.rule, 0.6)

    # the score strip: anomaly score, threshold
    top, base = y + lanes_h + 9, y + h - 1.5
    tall = base - top
    th = 0.56
    c.text(x, base - tall * 0.3, "score", 6.8, t.muted, "mono")
    c.line(x0, base + .3, x1, base + .3, t.rule, 0.6)

    k1, k2 = 2 * math.pi * 13 / P, 2 * math.pi * 29 / P
    def bump(u, span, peak):
        mid, half = (span[0] + span[1]) / 2, (span[1] - span[0]) / 2
        d = (u - mid + P / 2) % P - P / 2
        return peak * math.exp(-(d / (half * 0.95)) ** 2)
    def score(u):
        return (0.13 + 0.05 * math.sin(k1 * u) + 0.04 * math.sin(k2 * u + 1.3)
                + bump(u, dos, 0.76) + bump(u, spoof, 0.66))

    # everything that scrolls, twice over, so the loop has no seam
    c.add(f'<clipPath id="win"><rect x="{num(x0)}" y="{num(y)}" width="{num(win)}" height="{num(h)}"/></clipPath>'
          f'<g clip-path="url(#win)"><g class="scr">')
    normal, flagged = t.tint(t.primary, 0.72 if dark else 0.62), t.signal
    marks = []
    for i, (_, _, every, phase) in enumerate(LANES):
        if not every:
            continue
        for u in range(phase, 2 * P, every):
            if not within(u, dos):   # the flood holds the bus: others wait
                marks.append((u, i, normal))
    for copy in (0, P):
        marks += [(dos[0] + 2 + 4 * k + copy, 0, flagged) for k in range(int((dos[1] - dos[0]) / 4))]
        marks += [((s0 + 3 + 6 * k) % P + copy, 3, flagged) for k in range(8)]
    for u, i, colour in marks:
        c.rect(x0 + u - sq / 2, lane_y(i) - sq / 2, sq, sq, colour, r=1.3)
    pts = [(u, score(u)) for u in range(0, 2 * P + 1, 3)]
    line = "".join(f"{'M' if k == 0 else 'L'}{num(x0 + u)} {num(base - v * tall)}" for k, (u, v) in enumerate(pts))
    c.add(f'<path d="{line}V{num(base)}H{num(x0)}z" fill="{t.primary}" opacity="{.16 if dark else .1}"/>'
          f'<path d="{line}" fill="none" stroke="{t.primary}" stroke-width="1.1" stroke-linejoin="round"/>')
    hot, run = [], []
    for u, v in pts:
        if v >= th - 0.1:
            run.append((u, v))
        elif run:
            hot.append(run)
            run = []
    if run:
        hot.append(run)
    for r in hot:
        d = "".join(f"{'M' if k == 0 else 'L'}{num(x0 + u)} {num(base - v * tall)}" for k, (u, v) in enumerate(r))
        c.add(f'<path d="{d}" fill="none" stroke="{t.signal}" stroke-width="1.6" stroke-linejoin="round" '
              f'stroke-linecap="round"/>')
    c.add("</g></g>")
    c.add(f'<path d="M{num(x0)} {num(base - th * tall)}H{num(x1)}" stroke="{t.signal}" stroke-width=".8" '
          f'stroke-dasharray="2 2"/>')

    # where the IDS reads the bus: a soft glow at the newest edge
    c.add(f'<linearGradient id="now" x1="0" x2="1"><stop offset="0" stop-color="{t.primary}" stop-opacity="0"/>'
          f'<stop offset="1" stop-color="{t.primary}" stop-opacity="{.3 if dark else .2}"/></linearGradient>'
          f'<rect x="{num(x1 - 22)}" y="{num(y)}" width="22" height="{num(lanes_h)}" fill="url(#now)"/>')
    c.line(x1 - .5, y - 1, x1 - .5, base, t.primary, 1.1)

    # the IDS: a lamp and a verdict
    px, ly = x1 + side / 2 + 2, y + lanes_h / 2 - 1
    c.text(px, y + 7, "IDS", 8.5, t.ink, "mono", anchor="middle")
    glow = t.tint(t.signal, 0.35 if dark else 0.25)
    c.add(f'<circle cx="{num(px)}" cy="{num(ly)}" r="10" fill="none" stroke="{t.rule}"/>'
          f'<circle cx="{num(px)}" cy="{num(ly)}" r="6" fill="{t.primary}"/>'
          f'<g class="al"><circle cx="{num(px)}" cy="{num(ly)}" r="10" fill="{glow}"/>'
          f'<circle cx="{num(px)}" cy="{num(ly)}" r="6" fill="{t.signal}"/></g>'
          f'<circle class="ring motion" cx="{num(px)}" cy="{num(ly)}" r="10" fill="none" stroke="{t.signal}" '
          f'stroke-width="1.4" opacity="0"/>')
    say = [("normal", "s0", t.muted, 0), ("DoS", "s1", t.ink, 1), ("spoof", "s2", t.ink, 0)]
    for word, cls, colour, shown in say:
        c.text(px, ly + 21, word, 7.5, colour, "mono", anchor="middle",
               extra=f' class="{cls}"' + ("" if shown else ' opacity="0"'))
    c.text(px, ly + 31, "flagged", 6, t.muted, "mono", anchor="middle", extra=' class="s3"')

    def spans(span):                               # % of the loop the attack is at the newest edge
        a = (span[0] - win) % P
        return (100 * a / P, 100 * (a + span[1] - span[0] + 26) / P)
    on_dos, on_spoof = spans(dos), spans(spoof)
    off = sorted([on_dos, on_spoof])
    quiet = [(off[0][1], off[1][0]), (off[1][1], off[0][0] + 100)]
    # the two attacks are half a loop apart, so the ring runs on a half-loop clock
    ring = (2 * on_dos[0]) % 100
    return (f".scr{{animation:scr {num(loop)}s linear infinite}}"
            f"@keyframes scr{{to{{transform:translateX({num(-P)}px)}}}}"
            f".al{{animation:al {num(loop)}s linear infinite}}@keyframes al{{{_opacity([on_dos, on_spoof])}}}"
            f".s0{{animation:s0 {num(loop)}s linear infinite}}@keyframes s0{{{_opacity(quiet)}}}"
            f".s1{{animation:s1 {num(loop)}s linear infinite}}@keyframes s1{{{_opacity([on_dos])}}}"
            f".s2{{animation:s2 {num(loop)}s linear infinite}}@keyframes s2{{{_opacity([on_spoof])}}}"
            f".s3{{animation:s3 {num(loop)}s linear infinite}}@keyframes s3{{{_opacity([on_dos, on_spoof])}}}"
            f".ring{{transform-box:fill-box;transform-origin:center;animation:ring {num(loop / 2)}s ease-out infinite}}"
            f"@keyframes ring{{0%,{ring:.2f}%{{opacity:0;transform:none}}{ring + .4:.2f}%{{opacity:.9}}"
            f"{min(ring + 14, 100):.2f}%,100%{{opacity:0;transform:scale(1.9)}}}}")


# --- UroLogic: detect, run on the phone, write the report ------------------------

FIELDS = ["Cellularity", "Background", "Nuclear contour", "Hyperchromasia", "Diagnosis"]
CELLS = [(.26, .32, .15), (.62, .24, .11), (.78, .62, .13), (.38, .72, .12), (.6, .82, .07)]
FLAG = 0   # the cell the model flags


def cytology(c: Canvas, x, y, w, h, t: Theme) -> str:
    """UroLogic: a reticle finds each cell on the slide and boxes it, one
    flagged in seal red; the image goes to a phone that runs the model with
    no connection; a Paris System report fills in, field by field, with the
    diagnosis last. At rest: every cell boxed and the report complete."""
    loop = 8.0
    pc = lambda sec: f"{100 * sec / loop:.2f}%"
    s = h - 13                    # the slide is square
    pw, gap = 30, 24
    rw = min(w - s - pw - 2 * gap, 190)
    x += (w - (s + pw + 2 * gap + rw)) / 2   # centre the strip
    mid = y + s / 2
    dark = t.name == "dark"
    css = []

    # slide: cells with a pale membrane and a darker nucleus, each found and boxed.
    # Nuclei take the main colour; the flagged cell's is seal red and larger, as an
    # atypical cell's nucleus fills more of the cell.
    c.add(f'<rect x="{num(x + .5)}" y="{num(y + .5)}" width="{num(s - 1)}" height="{num(s - 1)}" rx="6" '
          f'fill="{t.page}" stroke="{t.rule}"/>')
    hop = 0.42
    for i, (fx, fy, fr) in enumerate(CELLS):
        cx, cy, r = x + fx * s, y + fy * s, fr * s
        nucleus, share = (t.signal, .52) if i == FLAG else (t.tint(t.primary, 0.8), .42)
        c.add(f'<circle cx="{num(cx)}" cy="{num(cy)}" r="{num(r)}" fill="{t.tint(t.primary, 0.18)}" '
              f'stroke="{t.tint(t.primary, 0.6)}"/><circle cx="{num(cx + r * .15)}" cy="{num(cy - r * .1)}" '
              f'r="{num(r * share)}" fill="{nucleus}"/>')
        b = r + 2.2
        colour = t.signal if i == FLAG else t.primary
        c.add(f'<rect class="bx{i}" x="{num(cx - b)}" y="{num(cy - b)}" width="{num(2 * b)}" height="{num(2 * b)}" '
              f'rx="2" fill="none" stroke="{colour}" stroke-width="{1.4 if i == FLAG else 1}"/>')
        at = 0.25 + i * hop + 0.3
        css.append(f".bx{i}{{transform-box:fill-box;transform-origin:center;animation:bx{i} {num(loop)}s ease-out infinite}}"
                   f"@keyframes bx{i}{{0%,{pc(at)}{{opacity:0;transform:scale(1.5)}}"
                   f"{pc(at + 0.18)},{pc(loop - 0.3)}{{opacity:1;transform:none}}100%{{opacity:0;transform:none}}}}")
    # the reticle, hopping from cell to cell
    first = CELLS[0]
    rx0, ry0 = x + first[0] * s, y + first[1] * s
    arm = 4.5
    c.add(f'<g class="ret motion" opacity="0"><circle cx="{num(rx0)}" cy="{num(ry0)}" r="3" fill="none" '
          f'stroke="{t.ink}" stroke-width="1"/>'
          + "".join(f'<path d="M{num(rx0 + dx * 4.5)} {num(ry0 + dy * 4.5)}l{num(dx * arm)} {num(dy * arm)}" '
                    f'stroke="{t.ink}" stroke-width="1"/>' for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
          + "</g>")
    frames = [f"0%,{pc(0.2)}{{opacity:0;transform:translate(0,0)}}{pc(0.3)}{{opacity:1;transform:translate(0,0)}}"]
    for i, (fx, fy, _) in enumerate(CELLS):
        dx, dy = x + fx * s - rx0, y + fy * s - ry0
        at = 0.25 + i * hop
        frames.append(f"{pc(at + 0.12)},{pc(at + 0.3)}{{opacity:1;transform:translate({num(dx)}px,{num(dy)}px)}}")
    end = 0.25 + len(CELLS) * hop
    frames.append(f"{pc(end)},100%{{opacity:0}}")
    css.append(f".ret{{animation:ret {num(loop)}s ease-in-out infinite}}@keyframes ret{{{''.join(frames)}}}")
    c.text(x + s / 2, y + h - 1, "cytology", 9.5, t.muted, anchor="middle")

    # the image travels to the phone, which runs the model offline
    px = x + s + gap
    _arrow(c, x + s + 4, px - 3, mid, t)
    travel = lambda cls, a, b, start: (
        f'<circle class="{cls} motion" cx="{num(a)}" cy="{num(mid)}" r="2.6" fill="{t.signal}" opacity="0"/>',
        f".{cls}{{animation:{cls} {num(loop)}s ease-in-out infinite}}"
        f"@keyframes {cls}{{0%,{pc(start)}{{opacity:0;transform:translateX(0)}}{pc(start + 0.08)}{{opacity:1}}"
        f"{pc(start + 0.55)}{{opacity:1;transform:translateX({num(b - a)}px)}}"
        f"{pc(start + 0.65)},100%{{opacity:0;transform:translateX({num(b - a)}px)}}}}")
    dot, rule = travel("t1", x + s + 6, px - 9, end + 0.05)
    c.add(dot)
    css.append(rule)
    c.add(f'<rect x="{num(px + .5)}" y="{num(y + .5)}" width="{pw - 1}" height="{num(s - 1)}" rx="6" '
          f'fill="{t.page}" stroke="{t.primary}" stroke-width="1.4"/>'
          f'<rect x="{num(px + pw / 2 - 4)}" y="{num(y + 4)}" width="8" height="2" rx="1" fill="{t.primary}"/>')
    # no connection: a crossed-out signal in the status bar
    sx, sy = px + pw / 2, y + 14
    c.add(f'<path d="M{num(sx - 4)} {num(sy)}a5.6 5.6 0 0 1 8 0M{num(sx - 2.2)} {num(sy + 2)}a3 3 0 0 1 4.4 0" '
          f'fill="none" stroke="{t.muted}" stroke-width="1" stroke-linecap="round"/>'
          f'<circle cx="{num(sx)}" cy="{num(sy + 3.8)}" r=".9" fill="{t.muted}"/>'
          f'<path d="M{num(sx - 4.5)} {num(sy - 3)}l9 8.5" stroke="{t.signal}" stroke-width="1.1" stroke-linecap="round"/>')
    chip = 14
    cx0 = px + (pw - chip) / 2
    c.add(f'<rect x="{num(cx0)}" y="{num(mid - chip / 2)}" width="{chip}" height="{chip}" rx="3" fill="{t.primary}"/>'
          f'<path d="M{num(cx0 + 4)} {num(mid)}h6M{num(cx0 + 7)} {num(mid - 3)}v6" stroke="{t.page}" '
          f'stroke-width="1.3" stroke-linecap="round"/>'
          f'<circle class="spin motion" cx="{num(px + pw / 2)}" cy="{num(mid)}" r="11" fill="none" '
          f'stroke="{t.signal}" stroke-width="1.6" stroke-linecap="round" stroke-dasharray="17 52" opacity="0"/>')
    think = end + 0.7
    css.append(f".spin{{transform-box:fill-box;transform-origin:center;"
               f"animation:spin .8s linear infinite,think {num(loop)}s linear infinite}}"
               f"@keyframes spin{{to{{transform:rotate(360deg)}}}}"
               f"@keyframes think{{0%,{pc(think)}{{opacity:0}}{pc(think + 0.1)},{pc(think + 1.0)}{{opacity:1}}"
               f"{pc(think + 1.1)},100%{{opacity:0}}}}")
    c.text(px + pw / 2, y + h - 1, "offline on phone", 9.5, t.muted, anchor="middle")

    # Paris System report: fields fill in and get a tick, diagnosis last
    rx = px + pw + gap
    _arrow(c, px + pw + 4, rx - 3, mid, t)
    dot, rule = travel("t2", px + pw + 6, rx - 9, think + 1.05)
    c.add(dot)
    css.append(rule)
    c.add(f'<rect x="{num(rx + .5)}" y="{num(y + .5)}" width="{num(rw - 1)}" height="{num(s - 1)}" rx="6" '
          f'fill="{t.page}" stroke="{t.rule}"/>')
    step = (s - 8) / len(FIELDS)
    label_w = 64 if rw > 150 else 0
    write = think + 1.6
    for i, field in enumerate(FIELDS):
        fy = y + 4 + i * step + step / 2
        last = i == len(FIELDS) - 1
        if label_w:
            c.text(rx + 7, fy + 2.8, field if len(field) < 13 else field[:11] + ".", 7.5,
                   t.ink if last else t.muted)
        bx = rx + 7 + label_w
        bw = rw - 24 - label_w
        c.rect(bx, fy - 2, bw, 4, t.empty, r=2)
        c.rect(bx, fy - 2, bw * (0.55 + 0.09 * ((i * 3) % 5)), 4, t.signal if last else t.primary, r=2,
               extra=f' class="f{i}"')
        tick = t.signal if last else t.primary
        c.add(f'<path class="k{i}" d="M{num(bx + bw + 4)} {num(fy)}l2 2l3.6 -4" fill="none" stroke="{tick}" '
              f'stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/>')
        a = write + i * 0.28
        css.append(f".f{i}{{transform-box:fill-box;transform-origin:left center;animation:f{i} {num(loop)}s ease-out infinite}}"
                   f"@keyframes f{i}{{0%,{pc(a)}{{transform:scaleX(0)}}{pc(a + 0.4)},{pc(loop - 0.3)}{{transform:scaleX(1)}}"
                   f"100%{{transform:scaleX(0)}}}}"
                   f".k{i}{{animation:k{i} {num(loop)}s linear infinite}}"
                   f"@keyframes k{i}{{0%,{pc(a + 0.35)}{{opacity:0}}{pc(a + 0.45)},{pc(loop - 0.3)}{{opacity:1}}"
                   f"100%{{opacity:0}}}}")
    c.text(rx + rw / 2, y + h - 1, "Paris System report", 9.5, t.muted, anchor="middle")
    css.append(FLOW)
    return "".join(css)


# --- ACOR: the context grows around the bug -------------------------------------

CODE = [  # (indent, length as a share of the line) per line of a small file; None is blank
    (0, .5), (1, .78), (1, .56), None, (0, .58), (1, .72), (1, .64), (1, .44), None, (0, .66), (1, .7)]
BUG = 6
TIERS = [  # name, the lines it adds (C3 adds other files instead), its share of the token meter
    ("C0", {4, 5, 6, 7}, .22), ("C1", {0}, .3), ("C2", {1, 2, 9, 10}, .48), ("C3", set(), 1.0)]
PLANNED = {3}   # C3, code from other files, is planned: drawn dashed


def cascade(c: Canvas, x, y, w, h, t: Theme) -> str:
    """ACOR: the context grows around the bug one tier at a time. C0 is the
    buggy function; C1 adds the signatures it calls; C2 adds their bodies
    and the failing test; C3 (planned, dashed) brings in other files. Each
    try sends a bigger packet to the LLM, the token meter fills, and the
    patch is tested: C0 to C2 fail, C3 passes. At rest: all four tiers in
    view and the pass."""
    loop = 10.0
    steps = len(TIERS)
    S = loop / steps
    pc = lambda sec: f"{100 * sec / loop:.2f}%"
    dark = t.name == "dark"
    css = []

    # the file: gutter, code lines, the bug
    cw = max(128.0, w * 0.44)
    top, bottom = y + 2, y + h - 2
    head = 11
    c.add(f'<rect x="{num(x + .5)}" y="{num(top + .5)}" width="{num(cw - 1)}" height="{num(bottom - top - 1)}" '
          f'rx="6" fill="{t.page}" stroke="{t.rule}"/>')
    c.line(x + 1, top + head, x + cw - 1, top + head, t.rule, 0.8)
    c.text(x + 7, top + 8, "context", 6.5, t.muted, "mono")
    pitch = (bottom - top - head - 4) / len(CODE)
    gutter = 13
    room = cw - gutter - 10
    hl = t.tint(t.primary, 0.3 if dark else 0.2)
    lit = {k: i for i, (_, lines, _) in enumerate(TIERS) for k in lines}
    for k, line in enumerate(CODE):
        ly = top + head + 3 + k * pitch
        if k in lit:   # in context: tinted, with a bar at the edge
            c.add(f'<g class="l{lit[k]}">')
            c.rect(x + 3, ly, cw - 6, pitch - .8, hl, r=1.5)
            c.rect(x + 3, ly, 1.6, pitch - .8, t.primary, r=.8)
            c.add("</g>")
        c.text(x + gutter - 3, ly + pitch / 2 + 2, str(k + 1), 5, t.mark, "mono", anchor="end")
        if line is None:
            continue
        indent, share = line
        bx = x + gutter + 2 + indent * 7
        bw = (room - indent * 7) * share
        colour = t.signal if k == BUG else t.tint(t.ink, 0.42) if indent == 0 else t.tint(t.ink, 0.24)
        c.rect(bx, ly + pitch / 2 - 1.4, bw, 2.8, colour, r=1.4)
        if k == BUG:
            wy = ly + pitch / 2 + 3.2
            zig = "".join(f"l2 {num(1.4 if j % 2 == 0 else -1.4)}" for j in range(int(bw / 2)))
            c.add(f'<path d="M{num(bx)} {num(wy)}{zig}" fill="none" stroke="{t.signal}" stroke-width=".8"/>'
                  f'<circle cx="{num(x + 4.5)}" cy="{num(ly + pitch / 2)}" r="1.6" fill="{t.signal}"/>')
    for i in range(steps - 1):
        a = i * S
        css.append(f".l{i}{{animation:l{i} {num(loop)}s ease-out infinite}}"
                   f"@keyframes l{i}{{0%,{pc(a + 0.05)}{{opacity:0}}{pc(a + 0.35)},{pc(loop - 0.25)}{{opacity:1}}"
                   f"100%{{opacity:0}}}}")

    # C3: other files, pulled in from beside the file
    fx = x + cw + 7
    for j in range(2):
        fy = top + 6 + j * 15
        c.add(f'<g class="c3"><path d="M{num(fx + j * 4)} {num(fy)}h8l4 4v8h-12z" fill="{hl}" stroke="{t.primary}" '
              f'stroke-width=".9" stroke-dasharray="2 1.5" stroke-linejoin="round"/></g>')
    a3 = 3 * S
    css.append(f".c3{{animation:c3 {num(loop)}s ease-out infinite}}"
               f"@keyframes c3{{0%,{pc(a3 + 0.05)}{{opacity:0;transform:translateX(6px)}}"
               f"{pc(a3 + 0.4)},{pc(loop - 0.25)}{{opacity:1;transform:none}}100%{{opacity:0}}}}")

    # the tier now in play, top right of the file
    pill_w = 18
    for i, (name, _, _) in enumerate(TIERS):
        planned = i in PLANNED
        c.add(f'<g class="n{i}"{"" if i == steps - 1 else " opacity=\"0\""}>'
              f'<rect x="{num(x + cw - pill_w - 4)}" y="{num(top + 2.5)}" width="{pill_w}" height="7" rx="3.5" '
              f'fill="{t.primary if not planned else t.page}" stroke="{t.primary}" stroke-width=".8"'
              f'{" stroke-dasharray=\"2 1.2\"" if planned else ""}/>')
        c.text(x + cw - 4 - pill_w / 2, top + 8.3, name, 5.8, t.page if not planned else t.primary_text, "mono",
               anchor="middle")
        c.add("</g>")
        a, b = i * S, (i + 1) * S
        if i == steps - 1:
            b = loop - 0.25
        css.append(f".n{i}{{animation:n{i} {num(loop)}s linear infinite}}"
                   f"@keyframes n{i}{{{_opacity([(100 * a / loop + .3, 100 * b / loop - .3)], edge=.5)}}}")

    # the LLM, the tests and the token meter, to the right
    lx = fx + 24
    lw, lh = 40, 20
    cy = top + (bottom - top) * 0.36
    tr = 10
    tx = x + w - tr - 2
    llm_x = lx + (tx - tr - lx - lw) * 0.38
    _box(c, llm_x, cy - lh / 2, lw, lh, "LLM", t.primary, t)
    c.add(f'<rect class="th motion" x="{num(llm_x - 3)}" y="{num(cy - lh / 2 - 3)}" width="{lw + 6}" '
          f'height="{lh + 6}" rx="8" fill="none" stroke="{t.primary}" stroke-width="1.2" opacity="0"/>')
    _arrow(c, x + cw + 3, llm_x - 3, cy, t)
    _arrow(c, llm_x + lw + 3, tx - tr - 4, cy, t)
    c.add(f'<circle cx="{num(tx)}" cy="{num(cy)}" r="{tr}" fill="{t.page}" stroke="{t.rule}" stroke-width="1.3"/>')
    c.add(f'<path class="no" opacity="0" d="M{num(tx - 4)} {num(cy - 4)}l8 8m0 -8l-8 8" stroke="{t.signal}" '
          f'stroke-width="2" stroke-linecap="round"/>')
    c.add(f'<path class="ok" d="M{num(tx - 5)} {num(cy)}l3.6 3.6l6.8 -7.2" fill="none" stroke="{t.primary}" '
          f'stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/>')
    c.text(tx, cy + tr + 9, "tests", 7.5, t.muted, anchor="middle")

    # packets: each try sends more code than the one before
    send = lambda i: i * S + 0.4
    for i, (_, _, share) in enumerate(TIERS):
        pw_ = 4 + 10 * min(share, .6)
        x_from, x_to = x + cw + 2, llm_x - pw_ - 4
        dashed = ' stroke-dasharray="2 1.2"' if i in PLANNED else ""
        c.add(f'<rect class="p{i} motion" x="{num(x_from)}" y="{num(cy - 3)}" width="{num(pw_)}" height="6" rx="2" '
              f'fill="{t.signal}" stroke="{t.signal}" stroke-width=".6"{dashed} opacity="0"/>')
        a = send(i)
        css.append(f".p{i}{{animation:p{i} {num(loop)}s ease-in-out infinite}}"
                   f"@keyframes p{i}{{0%,{pc(a)}{{opacity:0;transform:translateX(0)}}{pc(a + 0.1)}{{opacity:1}}"
                   f"{pc(a + 0.75)}{{opacity:1;transform:translateX({num(x_to - x_from)}px)}}"
                   f"{pc(a + 0.85)},100%{{opacity:0;transform:translateX({num(x_to - x_from)}px)}}}}")
    think = [f"{pc(send(i) + 0.8)}{{opacity:0}}{pc(send(i) + 0.9)}{{opacity:1}}{pc(send(i) + 1.25)}{{opacity:0}}"
             for i in range(steps)]
    css.append(f".th{{animation:th {num(loop)}s linear infinite}}@keyframes th{{0%{{opacity:0}}{''.join(think)}100%{{opacity:0}}}}")
    verdict = lambda i: send(i) + 1.3
    fails = [(100 * verdict(i) / loop, 100 * ((i + 1) * S - 0.1) / loop) for i in range(steps - 1)]
    css.append(f".no{{animation:no {num(loop)}s linear infinite}}@keyframes no{{{_opacity(fails, edge=.5)}}}"
               f".ok{{animation:ok {num(loop)}s linear infinite}}"
               f"@keyframes ok{{{_opacity([(100 * verdict(steps - 1) / loop, 100 * (loop - 0.25) / loop)], edge=.5)}}}")

    # the token meter: the cost of every try so far
    my = bottom - 7
    mx0, mx1 = llm_x, tx + tr
    c.text(mx0, my - 5, "tokens", 6.5, t.muted, "mono")
    c.rect(mx0, my, mx1 - mx0, 4, t.empty, r=2)
    prev = 0.0
    for i, (_, _, share) in enumerate(TIERS):
        a, b = mx0 + (mx1 - mx0) * prev, mx0 + (mx1 - mx0) * share
        if i in PLANNED:   # size not measured yet: an open, dashed run
            c.add(f'<path class="m{i}" d="M{num(a + 1)} {num(my + 2)}H{num(b - 1)}" stroke="{t.signal}" '
                  f'stroke-width="2.4" stroke-dasharray="2.5 2"/>')
        else:
            c.rect(a, my, b - a - (0.8 if i < steps - 1 else 0), 4, t.signal if i == 0 else t.tint(t.signal, 1 - .14 * i),
                   r=2, extra=f' class="m{i}"')
        prev = share
        s0 = send(i) + 0.75
        css.append(f".m{i}{{transform-box:fill-box;transform-origin:left center;"
                   f"animation:m{i} {num(loop)}s ease-out infinite}}"
                   f"@keyframes m{i}{{0%,{pc(s0)}{{transform:scaleX(0)}}{pc(s0 + 0.4)},{pc(loop - 0.25)}"
                   f"{{transform:scaleX(1)}}100%{{transform:scaleX(0)}}}}")
    css.append(FLOW)
    return "".join(css)


def recalls(c: Canvas, x, y, w, h, t: Theme) -> str:
    """Recall Desk: a scan line sweeps every recall on file and keeps only
    the customer's vehicle, whose recalls ping as they match; the answer is
    written line by line, a citation thread running from each sentence back
    to the recall behind it; then the proposed step travels to the agent,
    on to a second person, who signs it off, and it runs once. At rest: the
    vehicle's recalls lit, every thread drawn, the check and "runs once"."""
    loop = 9.0
    end = loop - .3
    pc = lambda sec: f"{100 * sec / loop:.2f}%"
    css = []
    dark = t.name == "dark"
    top = y + 12
    body = h - 14
    gap = max(22.0, w * 0.08)
    gw = w * 0.27
    aw = w * 0.34
    pw = w - gw - aw - 2 * gap
    ax = x + gw + gap
    px = ax + aw + gap
    for lx, label in ((x, "all recalls"), (ax, "cited answer"), (px, "2nd person")):
        c.text(lx, y + 6, label, 6.5, t.muted, "mono")

    # the recall grid, and the vehicle filter sweeping across it
    cols, rows = 6, 5
    cell = min(gw / cols, body / rows)
    r = cell * 0.26
    gx = x + (gw - cell * cols) / 2
    gy = top + (body - cell * rows) / 2
    hits = [(1, 1), (4, 1), (2, 2), (0, 3), (3, 4)]
    s0, s1 = .3, 1.7
    passed = lambda i: s0 + (i + .5) / cols * (s1 - s0)
    under = len(c.parts)   # citation threads go here, beneath the dots
    c.add(f'<rect class="beam motion" x="{num(gx - cell)}" y="{num(gy - 2)}" width="{num(cell)}" '
          f'height="{num(cell * rows + 4)}" rx="{num(cell / 2)}" fill="{t.tint(t.primary, .3 if dark else .22)}" opacity="0"/>')
    css.append(f".beam{{animation:beam {num(loop)}s linear infinite}}"
               f"@keyframes beam{{0%,{pc(s0 - .1)}{{opacity:0;transform:none}}{pc(s0)}{{opacity:1}}"
               f"{pc(s1)}{{opacity:1;transform:translateX({num(cell * (cols + 1))}px)}}"
               f"{pc(s1 + .1)},100%{{opacity:0;transform:translateX({num(cell * (cols + 1))}px)}}}}")
    centre = lambda i, j: (gx + (i + .5) * cell, gy + (j + .5) * cell)
    for j in range(rows):
        for i in range(cols):
            cx, cy = centre(i, j)
            if (i, j) in hits:
                c.add(f'<circle class="h{i}" cx="{num(cx)}" cy="{num(cy)}" r="{num(r)}" fill="{t.primary}"/>'
                      f'<circle class="p{i} motion" cx="{num(cx)}" cy="{num(cy)}" r="{num(r)}" fill="none" '
                      f'stroke="{t.primary}" stroke-width="1" opacity="0"/>')
            else:
                c.add(f'<circle class="m{i}" cx="{num(cx)}" cy="{num(cy)}" r="{num(r)}" fill="{t.mark}" opacity=".28"/>')
    for i in range(cols):
        a = passed(i)
        css.append(f".m{i}{{animation:m{i} {num(loop)}s ease-out infinite}}"
                   f"@keyframes m{i}{{0%,{pc(a)}{{opacity:1}}{pc(a + .3)},{pc(end)}{{opacity:.28}}100%{{opacity:1}}}}"
                   f".h{i}{{animation:h{i} {num(loop)}s ease-out infinite}}"
                   f"@keyframes h{i}{{0%,{pc(a)}{{fill:{t.mark}}}{pc(a + .15)},{pc(end)}{{fill:{t.primary}}}"
                   f"100%{{fill:{t.mark}}}}}"
                   f".p{i}{{transform-box:fill-box;transform-origin:center;animation:p{i} {num(loop)}s ease-out infinite}}"
                   f"@keyframes p{i}{{0%,{pc(a)}{{opacity:0;transform:scale(1)}}{pc(a + .05)}{{opacity:.9}}"
                   f"{pc(a + .8)},100%{{opacity:0;transform:scale(2.8)}}}}")

    # the answer: lines written one by one, each threaded back to its recall
    c.add(f'<rect x="{num(ax + .5)}" y="{num(top + .5)}" width="{num(aw - 1)}" height="{num(body - 1)}" rx="6" '
          f'fill="{t.page}" stroke="{t.rule}"/>')
    n = 3
    pitch = (body - 16) / n
    tag = 11
    cited = [hits[1], hits[2], hits[4]]
    thread = t.tint(t.primary, .55)
    for k in range(n):
        ly = top + 8 + k * pitch + pitch / 2
        lw = (aw - 22 - tag) * (1, .78, .9)[k]
        a = 2.2 + k * .7
        dx, dy = centre(*cited[k])
        x0, x1 = dx, ax + 4
        mx = (x0 + x1) / 2
        c.parts.insert(under, f'<path class="t{k}" d="M{num(x0)} {num(dy)}C{num(mx)} {num(dy)} {num(mx)} {num(ly)} '
                       f'{num(x1)} {num(ly)}" pathLength="1" stroke-dasharray="1" fill="none" stroke="{thread}" '
                       f'stroke-width=".9"/>')
        c.add(f'<circle class="g{k}" cx="{num(x1)}" cy="{num(ly)}" r="1.6" fill="{t.primary}"/>')
        c.rect(ax + 8, ly - 1.6, lw, 3.2, t.tint(t.ink, .42), r=1.6, extra=f' class="w{k}"')
        c.add(f'<g class="g{k}"><rect x="{num(ax + 11 + lw)}" y="{num(ly - 4)}" width="{tag}" height="8" rx="2" '
              f'fill="none" stroke="{t.primary}" stroke-width=".9"/>')
        c.text(ax + 11 + lw + tag / 2, ly + 2.2, str(k + 1), 6, t.primary_text, "mono", anchor="middle")
        c.add("</g>")
        css.append(f".t{k}{{animation:t{k} {num(loop)}s ease-in-out infinite}}"
                   f"@keyframes t{k}{{0%,{pc(a - .2)}{{stroke-dashoffset:1}}{pc(a + .25)},{pc(end)}"
                   f"{{stroke-dashoffset:0}}100%{{stroke-dashoffset:1}}}}"
                   f".w{k}{{transform-box:fill-box;transform-origin:left center;"
                   f"animation:w{k} {num(loop)}s ease-out infinite}}"
                   f"@keyframes w{k}{{0%,{pc(a + .2)}{{transform:scaleX(0)}}{pc(a + .6)},{pc(end)}"
                   f"{{transform:scaleX(1)}}100%{{transform:scaleX(0)}}}}"
                   f".g{k}{{animation:g{k} {num(loop)}s linear infinite}}"
                   f"@keyframes g{k}{{0%,{pc(a + .2)}{{opacity:0}}{pc(a + .3)},{pc(end)}{{opacity:1}}"
                   f"100%{{opacity:0}}}}")

    # the approval: the step goes to the agent, then to a second person
    mid = top + body / 2
    hr = min(6.5, pw * .1)
    ux, vx = px + pw * .24, px + pw * .72
    hy = mid - hr * 1.2
    for sx, stroke, cls in ((ux, t.muted, ""), (vx, t.primary, "rv")):
        c.add(f'<g class="{cls}"><circle cx="{num(sx)}" cy="{num(hy)}" r="{num(hr)}" fill="{t.page}" '
              f'stroke="{stroke}" stroke-width="1.3"/>'
              f'<path d="M{num(sx - hr * 1.6)} {num(mid + hr * 1.9)}a{num(hr * 1.6)} {num(hr * 1.6)} 0 0 1 '
              f'{num(hr * 3.2)} 0" fill="none" stroke="{stroke}" stroke-width="1.3" stroke-linecap="round"/></g>')
    _arrow(c, ax + aw + 3, ux - hr * 1.6 - 4, mid, t)
    c.add(f'<path class="flow" d="M{num(ux + hr * 1.3)} {num(hy)}H{num(vx - hr - 3)}" stroke="{t.muted}" '
          f'stroke-width="1" stroke-dasharray="2 2.5"/>')
    pk = 6
    legs = [(ax + aw + 2, ux - hr * 1.6 - 4 - pk, mid, 4.5), (ux + hr * 1.3, vx - hr - 3 - pk, hy, 5.2)]
    for k, (fx, tx_, ly, a) in enumerate(legs):
        c.add(f'<rect class="k{k} motion" x="{num(fx)}" y="{num(ly - 2.5)}" width="{pk}" height="5" rx="1.5" '
              f'fill="{t.signal}" opacity="0"/>')
        css.append(f".k{k}{{animation:k{k} {num(loop)}s ease-in-out infinite}}"
                   f"@keyframes k{k}{{0%,{pc(a)}{{opacity:0;transform:none}}{pc(a + .08)}{{opacity:1}}"
                   f"{pc(a + .55)}{{opacity:1;transform:translateX({num(tx_ - fx)}px)}}"
                   f"{pc(a + .65)},100%{{opacity:0;transform:translateX({num(tx_ - fx)}px)}}}}")
    a = 5.95
    css.append(f".rv{{transform-box:fill-box;transform-origin:center bottom;animation:rv {num(loop)}s ease-out infinite}}"
               f"@keyframes rv{{0%,{pc(a - .15)}{{transform:none}}{pc(a)}{{transform:scale(1.12)}}"
               f"{pc(a + .25)},100%{{transform:none}}}}")

    # the sign-off: a seal-red check with a burst, then the step runs once
    cx, cy = vx + hr * 1.5, mid - hr * 2.4
    rays = "".join(f'<path d="M{num(cx + 7 * math.cos(q))} {num(cy + 7 * math.sin(q))}'
                   f'L{num(cx + 10 * math.cos(q))} {num(cy + 10 * math.sin(q))}"/>'
                   for q in (math.pi * (k / 4 - .5) for k in range(8)))
    c.add(f'<g class="burst motion" stroke="{t.signal}" stroke-width="1.1" stroke-linecap="round" opacity="0">{rays}</g>'
          f'<g class="ok"><circle cx="{num(cx)}" cy="{num(cy)}" r="5" fill="{t.signal}"/>'
          f'<path d="M{num(cx - 2.4)} {num(cy)}l1.7 1.7l3.2 -3.4" fill="none" stroke="{t.page}" stroke-width="1.4" '
          f'stroke-linecap="round" stroke-linejoin="round"/></g>')
    css.append(f".ok{{transform-box:fill-box;transform-origin:center;animation:ok {num(loop)}s ease-out infinite}}"
               f"@keyframes ok{{0%,{pc(a)}{{opacity:0;transform:scale(.3)}}{pc(a + .2)}{{opacity:1;transform:scale(1.25)}}"
               f"{pc(a + .4)},{pc(end)}{{opacity:1;transform:none}}100%{{opacity:0}}}}"
               f".burst{{transform-box:fill-box;transform-origin:center;animation:burst {num(loop)}s ease-out infinite}}"
               f"@keyframes burst{{0%,{pc(a + .1)}{{opacity:0;transform:scale(.6)}}{pc(a + .2)}{{opacity:1}}"
               f"{pc(a + .7)},100%{{opacity:0;transform:scale(1.4)}}}}")
    run_y = mid + hr * 1.9 + 9
    run_w = 40
    c.add(f'<g class="run"><rect x="{num(vx - run_w / 2)}" y="{num(run_y)}" width="{run_w}" height="9" rx="4.5" '
          f'fill="{t.tint(t.signal, .2 if dark else .14)}" stroke="{t.signal}" stroke-width=".8"/>')
    c.text(vx, run_y + 6.4, "runs once", 5.8, t.ink, "mono", anchor="middle")
    c.add("</g>")
    b = a + .6
    css.append(f".run{{animation:run {num(loop)}s ease-out infinite}}"
               f"@keyframes run{{0%,{pc(b)}{{opacity:0;transform:translateY(3px)}}{pc(b + .3)},{pc(end)}"
               f"{{opacity:1;transform:none}}100%{{opacity:0}}}}")
    css.append(FLOW)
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
        col = t.primary if i % 2 == 0 else t.signal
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


ARTS: dict[str, Art] = {"can-bus": can_bus, "cytology": cytology, "cascade": cascade, "recalls": recalls,
                       "drops": drops}


def band(c: Canvas, x, y, w, kind: str | None, t: Theme, h: float = ART_H,
         scale: float = 1.0) -> float:
    """Draw the illustration panel and return its height. The drawing is laid
    out in a box `scale` times smaller and scaled up, so a featured card gets
    the same picture, larger, rather than the same marks spread thinner."""
    dark = t.name == "dark"
    fill = t.tint(t.primary, 0.10 if dark else 0.06)
    dot = t.tint(t.primary, 0.2 if dark else 0.16)
    c.add(f'<rect x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{num(h)}" rx="12" fill="{fill}"/>'
          f'<pattern id="dots" width="12" height="12" patternUnits="userSpaceOnUse" x="{num(x + 6)}" y="{num(y + 6)}">'
          f'<circle cx="0" cy="0" r=".9" fill="{dot}"/><circle cx="12" cy="0" r=".9" fill="{dot}"/>'
          f'<circle cx="0" cy="12" r=".9" fill="{dot}"/><circle cx="12" cy="12" r=".9" fill="{dot}"/></pattern>'
          f'<rect x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{num(h)}" rx="12" fill="url(#dots)"/>')
    px, py = 14 * scale, 12 * scale
    c.add(f'<g transform="translate({num(x + px)} {num(y + py)}) scale({num(scale)})">')
    css = ARTS[kind or "drops"](c, 0, 0, (w - 2 * px) / scale, (h - 2 * py) / scale, t)
    c.add("</g>")
    c.style(css + REDUCED)
    return h
