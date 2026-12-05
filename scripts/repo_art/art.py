"""Shared pieces for project README art: nodes, arrows, tiles, motion.

Uses the profile's palette, font and light/dark x wide/mid/narrow scheme,
so project READMEs look like they belong to the same person.
"""

import sys
from pathlib import Path
from typing import Callable

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from profilekit.glyphs import measure  # noqa: E402
from profilekit.layout import SIZES, wrap_text  # noqa: E402
from profilekit.readme import picture  # noqa: E402
from profilekit.sections import Image  # noqa: E402
from profilekit.svg import Canvas, num  # noqa: E402
from profilekit.theme import THEMES, Theme  # noqa: E402

__all__ = ["Canvas", "Image", "Theme", "SIZES", "measure", "num", "wrap_text",
           "motion", "node", "arrow", "tiles", "chips", "write", "picture"]

_MOTION = ("@keyframes flow{to{stroke-dashoffset:-16}}"
           ".flow{stroke-dasharray:4 4;animation:flow 1s linear infinite}"
           ".grow{transform-box:fill-box;transform-origin:left center}"
           "@media (prefers-reduced-motion:reduce){*{animation:none!important}"
           ".motion{display:none}}")


def motion(c: Canvas, css: str = "") -> None:
    """Add the shared animation CSS (once) plus any image-specific rules.
    Everything stops for readers who ask for reduced motion."""
    if not getattr(c, "_motion", False):
        c.style(_MOTION)
        c._motion = True
    if css:
        c.style(css)


def node(c: Canvas, x: float, y: float, w: float, h: float, title: str, sub: str,
         t: Theme, stroke: str | None = None, title_px: float = 13, sub_px: float = 11) -> None:
    """A rounded box with a bold title and a muted, wrapped subtitle, centred."""
    c.add(f'<rect x="{num(x + .5)}" y="{num(y + .5)}" width="{num(w - 1)}" height="{num(h - 1)}" '
          f'rx="10" fill="none" stroke="{stroke or t.rule}" stroke-width="1.3"/>')
    lines = wrap_text(sub, w - 16, lambda s: measure(s, sub_px)) if sub else []
    block = title_px + len(lines) * (sub_px + 4)
    base = y + (h - block) / 2 + title_px * 0.8
    c.text(x + w / 2, base, title, title_px, t.ink, "bold", anchor="middle")
    for i, line in enumerate(lines):
        c.text(x + w / 2, base + (i + 1) * (sub_px + 4) + 1, line, sub_px, t.muted, anchor="middle")


def arrow(c: Canvas, x1: float, y1: float, x2: float, y2: float, t: Theme,
          colour: str | None = None) -> None:
    """Horizontal or vertical arrow whose dashed shaft flows toward the head."""
    col = colour or t.muted
    if y1 == y2:
        d = 1 if x2 > x1 else -1
        shaft, head = (x2 - 6 * d, y2), f"M{num(x2)} {num(y2)}l{num(-7 * d)} -4.5v9z"
    else:
        d = 1 if y2 > y1 else -1
        shaft, head = (x2, y2 - 6 * d), f"M{num(x2)} {num(y2)}l-4.5 {num(-7 * d)}h9z"
    c.add(f'<path class="flow" d="M{num(x1)} {num(y1)}L{num(shaft[0])} {num(shaft[1])}" '
          f'stroke="{col}" stroke-width="1.5" fill="none"/>')
    c.add(f'<path d="{head}" fill="{col}"/>')


def tiles(c: Canvas, y0: float, items: list[tuple[str, str, str, bool]], per_row: int,
          t: Theme, big: float = 26) -> float:
    """Number tiles in rows, divided by hairlines. Returns the bottom y."""
    tile_w = c.width / per_row

    def label_lines(i, label):
        col = i % per_row
        room = (col + 1) * tile_w - (0 if col == 0 else col * tile_w + 16) - 8
        return wrap_text(label, room, lambda s: measure(s, 12))[:2]

    most = max(len(label_lines(i, it[2])) for i, it in enumerate(items))
    row_h = big + 30 + 15 * most
    for i, (value, unit, label, hot) in enumerate(items):
        col, row = i % per_row, i // per_row
        x = col * tile_w + (0 if col == 0 else 16)
        y = y0 + row * row_h + big
        if col:
            c.line(col * tile_w + .5, y - big + 2, col * tile_w + .5, y + 22, t.rule)
        w = c.text(x, y, value, big, t.turmeric if hot else t.ink, "mono")
        if unit:
            c.text(x + w + 5, y, unit, 13, t.muted)
        for j, line in enumerate(label_lines(i, label)):
            c.text(x, y + 20 + j * 15, line, 12, t.muted)
    rows = -(-len(items) // per_row)
    return y0 + rows * row_h - 8


def chips(c: Canvas, y: float, labels: list[str], t: Theme) -> float:
    """Outlined chips with an accent dot, wrapping to the image width.
    Returns the bottom y."""
    x = 0.0
    h, gap = 26, 8
    for i, label in enumerate(labels):
        w = measure(label, 12) + 34
        if x and x + w > c.width:
            x, y = 0.0, y + h + gap
        dot = t.iris if i % 2 == 0 else t.turmeric
        c.add(f'<rect x="{num(x + .5)}" y="{num(y + .5)}" width="{num(w - 1)}" height="{h - 1}" '
              f'rx="{h / 2 - .5}" fill="none" stroke="{t.rule}"/>'
              f'<circle cx="{num(x + 14)}" cy="{num(y + h / 2)}" r="4" fill="{dot}"/>')
        c.text(x + 24, y + h / 2 + 4.3, label, 12, t.ink)
        x += w + gap
    return y + h


def write(out_dir: Path, images: list[Image]) -> int:
    """Write every image in every size and theme; remove stale SVGs.
    Returns how many files changed."""
    out_dir.mkdir(parents=True, exist_ok=True)
    files = {f"{img.name}-{size}-{name}.svg": img.draw(size, theme)
             for img in images for size in SIZES for name, theme in THEMES.items()}
    changed = 0
    for stale in {p.name for p in out_dir.glob("*.svg")} - files.keys():
        (out_dir / stale).unlink()
        changed += 1
    for name, svg in files.items():
        path = out_dir / name
        if not path.exists() or path.read_text(encoding="utf-8") != svg:
            path.write_text(svg, encoding="utf-8", newline="\n")
            changed += 1
    return changed


Draw = Callable[[str, Theme], str]
