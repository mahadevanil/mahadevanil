"""The snake that eats the contribution calendar. No script: the snake moves
with SMIL <animateMotion> along a route, and each square it passes is hidden
by a CSS keyframe timed to the moment the head arrives. After the snake
leaves, the squares grow back left to right and the loop starts again.
With prefers-reduced-motion the snake is hidden and nothing moves.

The route visits every square in a serpentine: down the first week, up the
second, and so on. Every step is the same length, so at constant speed each
step takes the same time and eat times are exact.
"""

from ..svg import Canvas, num
from ..theme import Theme

LENGTH = 5                                       # segments, head included
STEP = {"wide": 0.085, "mid": 0.1, "narrow": 0.11}  # seconds per square
REGROW_DELAY, WAVE, HOLD = 0.25, 0.02, 1.2       # seconds


def step_index(col: int, row: int, lead: int) -> int:
    """Position of a square along the route (squares before it + lead-in)."""
    return lead + 7 * col + (row if col % 2 == 0 else 6 - row)


def route(cols: int, pitch: float, top: float, lead: int, tail: int) -> tuple[str, int]:
    """SVG path through square centres, plus its length in steps.

    It enters from the left `lead` steps before the first square and leaves
    `tail` steps past the last one, both outside the image.
    """
    def cx(c): return c * pitch + pitch / 2
    def cy(r): return top + r * pitch + pitch / 2
    d = [f"M{num(cx(0) - lead * pitch)} {num(cy(0))}H{num(cx(0))}"]
    for col in range(cols):
        d.append(f"V{num(cy(6 if col % 2 == 0 else 0))}")
        if col < cols - 1:
            d.append(f"H{num(cx(col + 1))}")
    d.append(f"H{num(cx(cols - 1) + tail * pitch)}")
    return "".join(d), lead + 7 * cols - 1 + tail


def timeline(cols: int, size: str) -> dict:
    """Timing for a grid of `cols` weeks: step time, loop length, regrow start."""
    dt = STEP[size]
    lead = tail = LENGTH + 1
    steps = lead + 7 * cols - 1 + tail
    regrow = (lead + 7 * cols) * dt + REGROW_DELAY   # tail has left the grid
    loop = round(max(steps * dt, regrow + WAVE * cols) + HOLD, 2)
    return {"dt": dt, "lead": lead, "tail": tail, "steps": steps,
            "regrow": regrow, "loop": loop}


def eat_time(col: int, row: int, tl: dict) -> float:
    """When the head reaches a square. At t=0 the head is LENGTH-1 steps in."""
    return (step_index(col, row, tl["lead"]) - (LENGTH - 1)) * tl["dt"]


def _pct(seconds: float, loop: float) -> str:
    return f"{100 * seconds / loop:.3f}".rstrip("0").rstrip(".") + "%"


def animate(c: Canvas, cells, cols: int, pitch: float, cell: float, top: float,
            size: str, t: Theme) -> tuple[dict[int, int], str]:
    """Add the CSS for eaten squares and build the snake.

    Returns ({cell index: animation number}, snake markup). Only squares with
    contributions are animated; empty ones have nothing to eat.
    """
    tl = timeline(cols, size)
    loop = tl["loop"]
    c.style(f".e{{animation:{num(loop)}s step-end infinite}}"
            "@media (prefers-reduced-motion:reduce){.e{animation:none}.snake{display:none}}")
    eaten: dict[int, int] = {}
    for i, (col, row, _, _, level) in enumerate(cells):
        if not level:
            continue
        n = len(eaten)
        eaten[i] = n
        gone = _pct(eat_time(col, row, tl), loop)
        back = _pct(tl["regrow"] + WAVE * col, loop)
        c.style(f".e{n}{{animation-name:k{n}}}"
                f"@keyframes k{n}{{0%{{opacity:1}}{gone}{{opacity:0}}{back}{{opacity:1}}}}")

    path, steps = route(cols, pitch, top, tl["lead"], tl["tail"])
    move = _pct(steps * tl["dt"], loop).rstrip("%")
    key_times = f"0;{float(move) / 100:.5f};1"
    parts = [f'<g class="snake"><path id="route" d="{path}" fill="none"/>']
    for k in reversed(range(LENGTH)):  # tail first so the head draws on top
        s = cell if k == 0 else cell * 0.84
        colour = t.turmeric if k == 0 else t.tint(t.turmeric, 0.9 - 0.12 * k)
        begin = -(LENGTH - 1 - k) * tl["dt"]
        parts.append(
            f'<rect x="{num(-s / 2)}" y="{num(-s / 2)}" width="{num(s)}" height="{num(s)}" '
            f'rx="{num(s * 0.32)}" fill="{colour}"><animateMotion dur="{num(loop)}s" '
            f'begin="{num(begin)}s" repeatCount="indefinite" calcMode="linear" '
            f'keyPoints="0;1;1" keyTimes="{key_times}"><mpath href="#route"/></animateMotion></rect>')
    parts.append("</g>")
    return eaten, "".join(parts)
