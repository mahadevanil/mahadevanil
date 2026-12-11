"""Stack: grouped tool chips from stack.yml."""

from ..glyphs import measure
from ..layout import WIDTHS, flow
from ..svg import Canvas, num
from ..theme import Theme
from . import Context, Image

CHIP_PX, CHIP_H, CHIP_PAD, GAP = 12.5, 26, 11, 8
LABEL_PX = 13


def images(ctx: Context) -> list[Image]:
    stack = ctx.config.stack
    return [Image("stack", alt(stack), lambda size, theme: draw(stack, size, theme))]


def alt(stack: list[dict]) -> str:
    return "Tools I work with. " + " ".join(
        f"{g['group']}: {', '.join(g['tools'])}." for g in stack)


def draw(stack: list[dict], size: str, t: Theme) -> str:
    W = WIDTHS[size]
    c = Canvas(W)
    side = size == "wide"           # label column on the left, chips to its right
    label_w = 132 if side else 0
    y = 0.0
    for gi, group in enumerate(stack):
        if gi:
            c.rect(0, y - 10, W, 1, t.rule)
        accent = t.iris if gi % 2 == 0 else t.turmeric
        chips_x = label_w
        if side:
            label_y = y + CHIP_H / 2 + 4.5
        else:
            label_y = y + LABEL_PX
            y += LABEL_PX + 10
        c.rect(0, label_y - 9, 9, 9, accent, r=2)
        c.text(16, label_y, group["group"], LABEL_PX, t.ink, "bold")

        widths = [measure(tool, CHIP_PX) + 2 * CHIP_PAD for tool in group["tools"]]
        spots = flow(widths, W - chips_x, GAP, CHIP_H, GAP)
        for tool, w, (cx, cy) in zip(group["tools"], widths, spots):
            x, yy = chips_x + cx, y + cy
            c.add(f'<rect x="{num(x + .5)}" y="{num(yy + .5)}" width="{num(w - 1)}" '
                  f'height="{CHIP_H - 1}" rx="{CHIP_H / 2 - .5}" fill="none" stroke="{t.rule}"/>')
            c.text(x + CHIP_PAD, yy + CHIP_H / 2 + 4.3, tool, CHIP_PX, t.ink)
        y += (spots[-1][1] if spots else 0) + CHIP_H + (21 if side else 24)
    c.height = y - (21 if side else 24) + 1
    return c.render(alt(stack))
