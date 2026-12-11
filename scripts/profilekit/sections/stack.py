"""Stack: what I reach for first, grouped as in stack.yml."""

from ..glyphs import measure
from ..layout import WIDTHS, flow, full_size
from ..svg import Canvas, num
from ..theme import Theme
from . import Context, Image

EASE = "cubic-bezier(.3,.7,.2,1)"
# size: chip text px, chip height, side padding, gap, group label px, label column width
STYLE = {"wide": (13, 32, 12, 8, 17, 212),
         "mid": (12.5, 30, 11, 7, 15.5, 0),
         "narrow": (12, 28, 10, 6, 15, 0)}
LED = 5          # the dot before each tool, like a lamp on a dashboard
ROW_GAP = 30     # between groups, with a rule halfway


def images(ctx: Context) -> list[Image]:
    stack = ctx.config.stack
    return [Image("stack", alt(stack), lambda size, theme: draw(stack, size, theme), pick=full_size)]


def alt(stack: list[dict]) -> str:
    return "Tools I work with. " + " ".join(
        f"{g['group']}: {', '.join(g['tools'])}." for g in stack)


def count(tools: list[str]) -> str:
    return f"{len(tools)} TOOL{'' if len(tools) == 1 else 'S'}"


def draw(stack: list[dict], size: str, t: Theme) -> str:
    W = WIDTHS[size]
    c = Canvas(W)
    px, ch, pad, gap, lpx, col = STYLE[size]
    fill = t.tint(t.primary, 0.11 if t.name == "dark" else 0.065)
    y, k = 0.0, 0
    for gi, group in enumerate(stack):
        tools = group["tools"]
        if gi:
            c.rect(0, y - ROW_GAP / 2, W, 1, t.rule)
        if col:   # label to the left, level with the first row of chips
            base = y + ch / 2 + lpx * 0.36
            c.text(0, base, group["group"], lpx, t.ink, "display", tracking=-0.01)
            c.text(0, base + 21, count(tools), 10.5, t.muted, "mono", tracking=0.06)
            top, room, label_h = y, W - col, 21 + 12 + ch / 2 - lpx * 0.36
        else:     # label above, count at the far end
            c.text(0, y + lpx * 0.74, group["group"], lpx, t.ink, "display", tracking=-0.01)
            c.text(W, y + lpx * 0.74, count(tools), 10.5, t.muted, "mono", anchor="end", tracking=0.06)
            top, room, label_h = y + lpx + 12, W, 0
        widths = [pad + LED + 7 + measure(tool, px) + pad for tool in tools]
        spots = flow(widths, room, gap, ch, gap)
        for tool, w, (cx, cy) in zip(tools, widths, spots):
            x, yy = col + cx, top + cy
            c.add(f'<g class="ch" style="animation-delay:{.1 + k * .035:.3f}s">')
            c.rect(x, yy, w, ch, fill, r=8)
            c.add(f'<circle cx="{num(x + pad + LED / 2)}" cy="{num(yy + ch / 2)}" r="{num(LED / 2)}" '
                  f'fill="{t.primary}"/>')
            c.text(x + pad + LED + 7, yy + ch / 2 + px * 0.35, tool, px, t.ink)
            c.add("</g>")
            k += 1
        chips_h = (spots[-1][1] if spots else 0) + ch
        y = max(top + chips_h, y + label_h) + ROW_GAP
    c.height = y - ROW_GAP + 1
    c.style(f".ch{{animation:ch .6s {EASE} backwards}}"
            "@keyframes ch{from{opacity:0;transform:translateY(6px)}}"
            "@media (prefers-reduced-motion:reduce){.ch{animation:none}}")
    return c.render(alt(stack))
