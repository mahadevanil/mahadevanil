"""The snake that eats the contribution calendar, drawn as a night drive: an
gold head with two headlamps throwing a beam of cobalt blue ahead of it,
and a body that tapers and fades behind it like a light trail.

Route. The snake turns only into weeks with contributions. It comes in from
the left, sweeps each such week down or up, and runs straight on through
empty weeks. Each sweep goes on far enough that the next week can be swept
the other way in a single pass, so the snake never doubles back, and every
turn is a quarter circle half a square across.

Timing. No script: the head and every bead of the body travel one path at
one speed with SMIL <animateMotion>, each bead a little behind the one
before. A square shrinks away (a CSS keyframe) as the head reaches it. Once
the snake has gone the squares pop back, week by week, and the loop begins
again. With prefers-reduced-motion the snake is hidden and nothing moves.
"""

import math

from ..svg import Canvas, num
from ..theme import Theme

Square = tuple[int, int]   # (week, row): row 0 is Sunday

SPEED = {"wide": 8.5, "mid": 7.5, "narrow": 7.0}   # squares a second
BEADS = 14            # body beads behind the head
GAP = 0.24            # between beads, in squares: close enough to read as one body
ENTRANCE = 1.4        # seconds before the head reaches the grid: the header's own entrance goes first
REGROW_DELAY, WAVE, POP, HOLD = 0.35, 0.025, 0.45, 1.0   # seconds


def _sign(v: int) -> int:
    return (v > 0) - (v < 0)


def waypoints(targets: set[Square], cols: int, lead: int, tail: int) -> list[Square]:
    """Corners of the route in grid squares, from `lead` squares left of the
    grid to `tail` squares past its last week. Consecutive points share a
    week or a row, the route only ever moves right between weeks, and no
    two legs in a row run opposite ways."""
    rows: dict[int, list[int]] = {}
    for c, r in targets:
        rows.setdefault(c, []).append(r)
    active = sorted(rows)
    if not active:
        return [(-lead, 3), (cols - 1 + tail, 3)]
    lo = {c: min(rs) for c, rs in rows.items()}
    hi = {c: max(rs) for c, rs in rows.items()}
    row, down = lo[active[0]], True
    pts = [(-lead, row)]
    for i, c in enumerate(active):
        nxt = active[i + 1] if i + 1 < len(active) else None
        # sweep this week, and on past the next week's far end, so that the
        # next week is all on one side and one pass back covers it
        if down:
            end = hi[c] if nxt is None else max(hi[c], hi[nxt])
        else:
            end = lo[c] if nxt is None else min(lo[c], lo[nxt])
        pts += [(c, row), (c, end)]
        row, down = end, not down
    pts.append((cols - 1 + tail, row))
    return _simplify(pts)


def _simplify(pts: list[Square]) -> list[Square]:
    """Drop repeated points and points the route passes straight through."""
    out: list[Square] = []
    for p in pts:
        if out and p == out[-1]:
            continue
        if len(out) >= 2 and (out[-2][0] == out[-1][0] == p[0] or out[-2][1] == out[-1][1] == p[1]):
            out[-1] = p
        else:
            out.append(p)
    return out


def build(pts: list[Square], pitch: float, top: float) -> tuple[str, float, dict[Square, float]]:
    """The route through square centres with rounded corners: SVG path data,
    its length, and for each square it passes, how far along the path the
    head is when it is over that square (at a corner: halfway round)."""
    centre = lambda p: (p[0] * pitch + pitch / 2, top + p[1] * pitch + pitch / 2)
    rad = pitch / 2
    arc = math.pi * rad / 2
    x, y = centre(pts[0])
    d = [f"M{num(x)} {num(y)}"]
    at: dict[Square, float] = {}
    dist = 0.0
    last = len(pts) - 1
    for i in range(1, len(pts)):
        (c0, r0), (c1, r1) = pts[i - 1], pts[i]
        dc, dr = _sign(c1 - c0), _sign(r1 - r0)
        n = abs(c1 - c0) + abs(r1 - r0)
        trim0 = rad if i > 1 else 0.0          # taken by the corner before
        trim1 = rad if i < last else 0.0       # taken by the corner after
        for k in range(1, n):
            at.setdefault((c0 + dc * k, r0 + dr * k), dist + k * pitch - trim0)
        straight = n * pitch - trim0 - trim1
        ex, ey = centre(pts[i])
        d.append(f"L{num(ex - dc * trim1)} {num(ey - dr * trim1)}")
        dist += straight
        if i < last:   # turn the corner
            (c2, r2) = pts[i + 1]
            wc, wr = _sign(c2 - c1), _sign(r2 - r1)
            sweep = 1 if dc * wr - dr * wc > 0 else 0
            d.append(f"A{num(rad)} {num(rad)} 0 0 {sweep} {num(ex + wc * rad)} {num(ey + wr * rad)}")
            at.setdefault(pts[i], dist + arc / 2)
            dist += arc
    return "".join(d), dist, at


def timeline(targets: set[Square], cols: int, pitch: float, cell: float, top: float, size: str) -> dict:
    """Route and timing for one size: speed, the head's lead, when each square
    is eaten and when it grows back, and the loop length."""
    v = SPEED[size] * pitch                      # px a second
    gap = GAP * pitch
    body = BEADS * gap
    lag = gap / v                                # seconds between beads
    ahead = BEADS * lag                          # the head's start on the last bead
    lead = math.ceil((body + ENTRANCE * v + cell) / pitch) + 1
    tail = 2
    pts = waypoints(targets, cols, lead, tail)
    path, length, at = build(pts, pitch, top)
    eat = {sq: at[sq] / v - ahead for sq in targets}
    end_x = (cols - 1 + tail) * pitch + pitch / 2
    gone = (length - (end_x - (cols * pitch + cell))) / v     # the last bead is off the grid
    regrow = gone + REGROW_DELAY
    loop = round(max(regrow + WAVE * (cols - 1) + POP, length / v) + HOLD, 2)
    return {"v": v, "lag": lag, "ahead": ahead, "lead": lead, "path": path, "length": length,
            "eat": eat, "regrow": regrow, "loop": loop, "points": pts}


def back_time(col: int, tl: dict) -> float:
    return tl["regrow"] + WAVE * col


def _pct(seconds: float, loop: float) -> str:
    return f"{100 * seconds / loop:.3f}".rstrip("0").rstrip(".") + "%"


def animate(c: Canvas, cells, cols: int, pitch: float, cell: float, top: float,
            size: str, t: Theme) -> tuple[dict[int, int], str]:
    """Add the CSS for eaten squares and build the snake.

    Returns ({cell index: animation number}, snake markup). Only squares with
    contributions are animated; empty ones have nothing to eat.
    """
    targets = {(col, row) for col, row, _, _, level in cells if level}
    tl = timeline(targets, cols, pitch, cell, top, size)
    loop, v = tl["loop"], tl["v"]
    pre = 0.3 * cell / v          # start to shrink just as the mouth arrives
    c.style(f".e{{animation:{num(loop)}s linear infinite;transform-box:fill-box;transform-origin:center}}"
            "@media (prefers-reduced-motion:reduce){.e{animation:none}.snake{display:none}}")
    eaten: dict[int, int] = {}
    for i, (col, row, _, _, level) in enumerate(cells):
        if not level:
            continue
        n = len(eaten)
        eaten[i] = n
        e = tl["eat"][(col, row)]
        b = back_time(col, tl)
        p = lambda s: _pct(s, loop)
        c.style(f".e{n}{{animation-name:k{n}}}@keyframes k{n}{{"
                f"0%,{p(e - pre)}{{opacity:1;transform:none}}"
                f"{p(e + 0.08)},{p(b)}{{opacity:0;transform:scale(.2)}}"
                f"{p(b + POP * 0.6)}{{opacity:1;transform:scale(1.18)}}"
                f"{p(b + POP)},100%{{opacity:1;transform:none}}}}")

    f = tl["length"] / v / loop
    motion = (f'dur="{num(loop)}s" repeatCount="indefinite" calcMode="linear" '
              f'keyPoints="0;1;1" keyTimes="0;{f:.5f};1"')
    dark = t.name == "dark"
    nose, reach, spread = cell * 0.3, pitch * 3.2, pitch * 1.05
    parts = [
        '<g class="snake"><defs>'
        f'<path id="route" d="{tl["path"]}"/>'
        f'<linearGradient id="beam" gradientUnits="userSpaceOnUse" x1="{num(nose)}" y1="0" x2="{num(reach)}" y2="0">'
        f'<stop offset="0" stop-color="{t.primary}" stop-opacity="{.5 if dark else .38}"/>'
        f'<stop offset="1" stop-color="{t.primary}" stop-opacity="0"/></linearGradient>'
        f'<radialGradient id="glow"><stop offset="0" stop-color="{t.signal}" stop-opacity="{.55 if dark else .4}"/>'
        f'<stop offset="1" stop-color="{t.signal}" stop-opacity="0"/></radialGradient></defs>'
    ]
    # the body, tail first so each bead overlaps the one behind it
    for k in range(BEADS, 0, -1):
        share = k / BEADS
        r = cell * (0.42 - 0.24 * share)
        colour = t.tint(t.signal, 1 - 0.6 * share ** 1.5)
        parts.append(f'<circle r="{num(r)}" fill="{colour}"><animateMotion begin="{-(BEADS - k) * tl["lag"]:.3f}s" '
                     f'{motion}><mpath href="#route"/></animateMotion></circle>')
    # the head: a beam ahead, a glow around, two lamps; it turns with the road
    lamp_y = cell * 0.21
    parts.append(
        f'<g><animateMotion begin="{-tl["ahead"]:.3f}s" rotate="auto" {motion}><mpath href="#route"/></animateMotion>'
        f'<path d="M{num(nose)} {num(-lamp_y)}L{num(reach)} {num(-spread)}V{num(spread)}L{num(nose)} {num(lamp_y)}z" '
        f'fill="url(#beam)"/>'
        f'<circle r="{num(cell * 1.3)}" fill="url(#glow)"/>'
        f'<rect x="{num(-cell * 0.55)}" y="{num(-cell * 0.44)}" width="{num(cell * 1.02)}" '
        f'height="{num(cell * 0.88)}" rx="{num(cell * 0.4)}" fill="{t.signal}"/>'
        + "".join(f'<circle cx="{num(cell * 0.24)}" cy="{num(s * lamp_y)}" r="{num(cell * 0.1)}" fill="#fff"/>'
                  for s in (-1, 1))
        + "</g></g>")
    return eaten, "".join(parts)
