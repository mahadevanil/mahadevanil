"""A small ship that shoots the contribution calendar clear, then reloads.

The ship flies a lane under the calendar, in ink, with a seal-red chop on
its back. It stops under each week with contributions and fires up the
column, lowest square first, so every shot meets the square it is aimed at
and passes no other. A struck square flashes seal red and crumbles, and a
score beside the legend counts the day's contributions up. With the grid
clear the ship sweeps back to the start, the squares grow back behind it,
the score resets and the loop begins again.

No script, and one clock: the ship, the shots, the squares and the score
are CSS keyframes of the same length. Shots and sparks share one keyframe
per row and start at their own delay. With prefers-reduced-motion nothing
moves: the full calendar shows, the ship is hidden and the score reads the
total.
"""

from ..glyphs import measure
from ..svg import Canvas, num
from ..theme import Theme

LANE = 1.9             # pitches under the grid for the ship
ENTRANCE = 1.4         # seconds before the first shot: the header's own entrance goes first
TRAVEL = 16.0          # weeks a second, between stops
MIN_MOVE = 0.12        # seconds, the shortest hop between weeks
SETTLE = 0.05          # seconds between arriving under a week and the first shot
SHOT = 0.15            # seconds between shots, at most
BUDGET = 13.0          # seconds of shooting, at most, however full the calendar
SHOT_SPEED = 42.0      # pitches a second
LEAVE = 0.08           # seconds after the last shot in a week before moving on
REGROW_DELAY, WAVE, POP, HOLD = 0.35, 0.025, 0.45, 1.2   # seconds
FLASH = 0.35           # seconds a spark lasts

Target = tuple[int, int, int]   # (week, row, contributions); row 0 is Sunday


def plan(targets: list[Target], cols: int, pitch: float, top: float) -> dict:
    """When the ship is where, and when each square is shot, hit and grows back.

    Returns a dict with: stops, the ship's (time, x) keyframes; shots, one
    (week, row, count, fired, hit) per target in firing order; regrow, when
    the first square grows back; loop, the loop length.
    """
    centre = lambda col: col * pitch + pitch / 2
    nose = top + 7 * pitch + LANE * pitch / 2 - pitch * 0.45
    by_week: dict[int, list[Target]] = {}
    for tg in targets:
        by_week.setdefault(tg[0], []).append(tg)
    every = min(SHOT, BUDGET / len(targets)) if targets else SHOT
    move = lambda a, b: max(MIN_MOVE, abs(a - b) / TRAVEL)

    home = 0
    first = min(by_week, default=home)
    now = max(ENTRANCE - SETTLE, move(home, first))
    stops = [(0.0, centre(home)), (now - move(home, first), centre(home)), (now, centre(first))]
    shots = []
    at = first
    for week in sorted(by_week):
        if week != at:
            now += move(at, week)
            stops.append((now, centre(week)))
            at = week
        fired = now + SETTLE
        # lowest square first, so a shot never passes a square still standing
        for _, row, count in sorted(by_week[week], key=lambda tg: -tg[1]):
            hit = fired + (nose - (top + row * pitch + pitch / 2)) / (SHOT_SPEED * pitch)
            shots.append((week, row, count, fired, hit))
            fired += every
        now = fired - every + LEAVE
        stops.append((now, centre(week)))

    # on to the last week, then back home with the squares growing in behind
    last = cols - 1
    if at != last:
        now += move(at, last)
        stops.append((now, centre(last)))
    last_hit = max((s[4] for s in shots), default=now)
    regrow = max(last_hit + REGROW_DELAY, now + 0.1)
    stops.append((regrow, centre(last)))
    back = regrow + WAVE * last
    stops.append((back, centre(home)))
    loop = round(back + POP + HOLD, 2)
    return {"stops": stops, "shots": shots, "regrow": regrow, "loop": loop, "nose": nose,
            "every": every}


def back_time(col: int, cols: int, p: dict) -> float:
    """When the square in week `col` grows back: right to left, behind the ship."""
    return p["regrow"] + WAVE * (cols - 1 - col)


def _pct(seconds: float, loop: float) -> str:
    return f"{100 * seconds / loop:.3f}".rstrip("0").rstrip(".") + "%"


def animate(c: Canvas, cells, cols: int, pitch: float, cell: float, top: float,
            size: str, t: Theme) -> tuple[dict[int, int], str, dict]:
    """Add the CSS for shot squares and build the ship and its shots.

    `cells` are (week, row, x, y, level, count). Returns ({cell index:
    animation number}, ship markup, plan). Only squares with contributions
    are shot; empty ones are left alone.
    """
    targets = [(col, row, count) for col, row, _, _, level, count in cells if level]
    p = plan(targets, cols, pitch, top)
    loop = p["loop"]
    pc = lambda s: _pct(s, loop)
    levels = t.levels()
    hit_at = {(w, r): (fired, hit) for w, r, _, fired, hit in p["shots"]}
    ease = "cubic-bezier(.45,0,.3,1)"

    css = [f".e{{animation:{num(loop)}s linear infinite;transform-box:fill-box;transform-origin:center}}"
           ".spark{transform-box:fill-box;transform-origin:center}"
           "@media (prefers-reduced-motion:reduce){.e,.sc{animation:none}.shooter{display:none}}"]
    eaten: dict[int, int] = {}
    for i, (col, row, _, _, level, _) in enumerate(cells):
        if not level:
            continue
        n = len(eaten)
        eaten[i] = n
        _, h = hit_at[(col, row)]
        b = back_time(col, cols, p)
        base = levels[level]
        css.append(f".e{n}{{animation-name:k{n}}}@keyframes k{n}{{"
                   f"0%,{pc(h)}{{opacity:1;fill:{base};transform:none}}"
                   f"{pc(h + 0.04)}{{opacity:1;fill:{t.signal};transform:scale(1.18)}}"
                   f"{pc(h + 0.26)},{pc(b)}{{opacity:0;fill:{t.signal};transform:scale(.2)}}"
                   f"{pc(b + POP * 0.6)}{{opacity:1;fill:{base};transform:scale(1.15)}}"
                   f"{pc(b + POP)},100%{{opacity:1;fill:{base};transform:none}}}}")

    # the ship: one keyframe a stop, easing in and out of each; the run home is even
    frames = []
    for k, (s, x) in enumerate(p["stops"]):
        timing = ";animation-timing-function:linear" if k == len(p["stops"]) - 2 else ""
        frames.append(f"{pc(s)}{{transform:translateX({num(x)}px){timing}}}")
    css.append(f".ship{{transform:translateX({num(pitch / 2)}px);"
               f"animation:ship {num(loop)}s {ease} infinite}}"
               f"@keyframes ship{{{''.join(frames)}100%{{transform:translateX({num(pitch / 2)}px)}}}}"
               ".flame{transform-box:fill-box;transform-origin:center top;"
               "animation:flame .18s ease-in-out infinite alternate}"
               "@keyframes flame{from{transform:scaleY(.55)}to{transform:scaleY(1.1)}}")

    # shots: one keyframe per row, each shot starting at its own delay
    rise = SHOT_SPEED * pitch
    for row in sorted({r for _, r, *_ in p["shots"]}):
        d = p["nose"] - (top + row * pitch + pitch / 2)
        fly = d / rise
        css.append(f"@keyframes s{row}{{0%{{opacity:1;transform:translateY(0)}}"
                   f"{pc(fly)}{{opacity:1;transform:translateY({num(-d)}px)}}"
                   f"{pc(fly + 0.001)},100%{{opacity:0;transform:translateY({num(-d)}px)}}}}")
    css.append(f"@keyframes hit{{0%{{opacity:.95;transform:scale(.9)}}"
               f"{pc(FLASH)},100%{{opacity:0;transform:scale(1.9)}}}}")
    c.style("".join(css))

    lane_y = top + 7 * pitch + LANE * pitch / 2
    bw, bh = max(2.0, cell * 0.16), pitch * 0.5
    parts = ['<g class="shooter">']
    for col, row, _, fired, hit in p["shots"]:
        x = col * pitch + pitch / 2
        parts.append(f'<rect x="{num(x - bw / 2)}" y="{num(p["nose"])}" width="{num(bw)}" '
                     f'height="{num(bh)}" rx="{num(bw / 2)}" fill="{t.signal}" opacity="0" '
                     f'style="animation:s{row} {num(loop)}s linear {fired:.3f}s infinite"/>')
        sx, sy = col * pitch + (pitch - cell) / 2, top + row * pitch + (pitch - cell) / 2
        parts.append(f'<rect class="spark" x="{num(sx)}" y="{num(sy)}" width="{num(cell)}" '
                     f'height="{num(cell)}" rx="{num(cell * 0.22)}" fill="none" stroke="{t.signal}" '
                     f'stroke-width="1.5" opacity="0" '
                     f'style="animation:hit {num(loop)}s ease-out {hit:.3f}s infinite"/>')
    parts.append(f'<g transform="translate(0 {num(lane_y)})"><g class="ship">{_ship(pitch, t)}</g></g></g>')
    return eaten, "".join(parts), p


def _ship(pitch: float, t: Theme) -> str:
    """The ship, nose up, centred on (0, 0) and one pitch wide: a swept hull
    with a notch at the tail, a seal-red chop on its back and a flame."""
    w, h = pitch * 0.96, pitch * 0.9
    hw, hh = w / 2, h / 2
    hull = (f"M0 {num(-hh)}"
            f"C{num(hw * 0.28)} {num(-hh * 0.55)} {num(hw * 0.38)} {num(-hh * 0.1)} {num(hw * 0.42)} {num(hh * 0.18)}"
            f"L{num(hw)} {num(hh * 0.7)}L{num(hw * 0.9)} {num(hh)}L{num(hw * 0.26)} {num(hh * 0.74)}"
            f"L0 {num(hh * 0.9)}L{num(-hw * 0.26)} {num(hh * 0.74)}L{num(-hw * 0.9)} {num(hh)}"
            f"L{num(-hw)} {num(hh * 0.7)}L{num(-hw * 0.42)} {num(hh * 0.18)}"
            f"C{num(-hw * 0.38)} {num(-hh * 0.1)} {num(-hw * 0.28)} {num(-hh * 0.55)} 0 {num(-hh)}z")
    chop = pitch * 0.2
    return (f'<rect class="flame" x="{num(-pitch * 0.09)}" y="{num(hh * 0.7)}" width="{num(pitch * 0.18)}" '
            f'height="{num(pitch * 0.42)}" rx="{num(pitch * 0.09)}" fill="{t.tint(t.signal, 0.75)}"/>'
            f'<path d="{hull}" fill="{t.primary}"/>'
            f'<rect x="{num(-chop / 2)}" y="{num(-chop * 0.2)}" width="{num(chop)}" height="{num(chop)}" '
            f'rx="{num(chop * 0.2)}" fill="{t.signal}"/>')


def score_width(digits: int, px: float) -> float:
    return measure("SCORE", px - 1.5, "mono", 0.08) + 8 + measure("0" * digits, px, "mono")


def draw_score(c: Canvas, p: dict, x: float, y: float, px: float, t: Theme) -> None:
    """The running score at (x, y): the day's contributions, added as each
    square is hit, back to zero as the squares grow back. At rest it reads
    the total."""
    values = [0]
    for *_, count, _, _ in p["shots"]:
        values.append(values[-1] + count)
    digits = max(4, len(str(values[-1])))
    x += c.text(x, y, "SCORE", px - 1.5, t.muted, "mono", tracking=0.08) + 8
    loop, hits = p["loop"], [s[4] for s in p["shots"]]
    pc = lambda s: _pct(s, loop)
    css = [f".sc{{animation:{num(loop)}s step-end infinite}}"]
    last = len(values) - 1
    for k, v in enumerate(values):
        if last == 0:
            frames = None
        elif k == 0:
            frames = f"0%{{opacity:1}}{pc(hits[0])}{{opacity:0}}{pc(p['regrow'])}{{opacity:1}}"
        else:
            end = hits[k] if k < last else p["regrow"]
            frames = f"0%{{opacity:0}}{pc(hits[k - 1])}{{opacity:1}}{pc(end)}{{opacity:0}}"
        cls = f' class="sc sc{k}"' if frames else ""
        rest = "1" if k == last else "0"
        c.text(x, y, f"{v:0{digits}d}", px, t.ink, "mono", tabular=True,
               extra=f'{cls} opacity="{rest}"')
        if frames:
            css.append(f".sc{k}{{animation-name:q{k}}}@keyframes q{k}{{{frames}}}")
    c.style("".join(css))
