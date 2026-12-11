"""Section titles: an index tab, the title, a caption, over a ruled line.

Each title is its own full-width image, so the README reads top to bottom
as 01 Find me, 02 Things I've built, and so on. The cobalt tab with its
number and the cobalt underline beneath the title are this profile's section
mark; the underline draws in when the page loads.
"""

from ..glyphs import measure
from ..layout import WIDTHS, full_size
from ..svg import Canvas, num
from ..theme import Theme
from . import Context, Image

# Template placeholder -> (title, caption). Order sets the index numbers.
TITLES = {
    "title_links": ("Find me", "Where I write, compete and share"),
    "title_projects": ("Things I've built", "Selected work"),
    "title_activity": ("Activity", "The last twelve months on GitHub"),
    "title_stack": ("Stack", "What I reach for first"),
    "title_stats": ("By the numbers", "Redrawn from GitHub every day"),
}

TITLE_PX = {"wide": 30, "mid": 27, "narrow": 24}
CAPTION_PX = {"wide": 13.5, "mid": 13, "narrow": 12.5}
TOP = {"wide": 50, "mid": 42, "narrow": 36}   # air above every section: one rhythm down the page


def images(ctx: Context) -> dict[str, list[Image]]:
    out = {}
    for i, (key, (title, caption)) in enumerate(TITLES.items(), start=1):
        name = "section-" + key.removeprefix("title_")
        out[key] = [Image(name, title,
                          (lambda i, title, caption: lambda size, theme:
                           draw(i, title, caption, size, theme))(i, title, caption),
                          pick=full_size)]
    return out


def draw(index: int, title: str, caption: str, size: str, t: Theme) -> str:
    W = WIDTHS[size]
    c = Canvas(W)
    px = TITLE_PX[size]
    cap_px = CAPTION_PX[size]
    base = TOP[size] + px * 0.74     # cap height sits just under the top air

    # index tab: cobalt, with the number cut out in the page colour
    label = f"{index:02d}"
    tab_h = round(px * 0.8)
    tab_w = measure(label, 12.5, "mono", 0.04) + 14
    ty = base - tab_h + 1
    c.rect(0, ty, tab_w, tab_h, t.primary, r=5)
    c.text(tab_w / 2, ty + tab_h / 2 + 4.4, label, 12.5, t.page, "mono", anchor="middle", tracking=0.04)

    tx = tab_w + 12
    tw = c.text(tx, base, title, px, t.ink, "display", tracking=-0.012)

    # caption beside the title when it fits, else on its own line below it
    if tx + tw + 28 + measure(caption, cap_px) <= W:
        c.text(W, base, caption, cap_px, t.muted, anchor="end")
        rule = base + 16
    else:
        c.text(0, base + 24, caption, cap_px, t.muted)
        rule = base + 38
    c.rect(0, rule, W, 1, t.rule)
    c.add(f'<rect class="ul" x="0" y="{num(rule - 1)}" width="{num(tx + tw)}" height="3" '
          f'rx="1.5" fill="{t.primary}"/>')
    c.style(".ul{transform-box:fill-box;transform-origin:left center;"
            "animation:ul .9s cubic-bezier(.2,.8,.2,1) .15s backwards}"
            "@keyframes ul{from{transform:scaleX(0)}}"
            "@media (prefers-reduced-motion:reduce){.ul{animation:none}}")
    c.height = rule + 18
    return c.render(title)
