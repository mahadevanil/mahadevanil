"""Section titles: a numbered heading with a caption, over a ruled line.

Each title is its own image so the README reads top to bottom as
01 Find me, 02 Things I've built, and so on. The mono index and the
iris underline under the title text are this profile's section marker.
"""

from ..glyphs import measure
from ..layout import WIDTHS
from ..svg import Canvas
from ..theme import Theme
from . import Context, Image

# Template placeholder -> (title, caption). Order sets the index numbers.
TITLES = {
    "title_links": ("Find me", "Where I write, compete and share"),
    "title_projects": ("Things I've built", "Automotive, LLMs and medical AI"),
    "title_activity": ("Activity", "Contributions per month, from GitHub"),
    "title_stack": ("Stack", "What I reach for first"),
    "title_stats": ("By the numbers", "Redrawn every day"),
}

TITLE_PX = {"wide": 28, "mid": 25, "narrow": 22}
INDEX_PX, CAPTION_PX = 13, 12.5


def images(ctx: Context) -> dict[str, list[Image]]:
    out = {}
    for i, (key, (title, caption)) in enumerate(TITLES.items(), start=1):
        name = "section-" + key.removeprefix("title_")
        out[key] = [Image(name, title,
                          (lambda i, title, caption: lambda size, theme:
                           draw(i, title, caption, size, theme))(i, title, caption))]
    return out


def draw(index: int, title: str, caption: str, size: str, t: Theme) -> str:
    W = WIDTHS[size]
    c = Canvas(W)
    px = TITLE_PX[size]
    base = 18 + px
    num = f"{index:02d}"
    iw = c.text(0, base, num, INDEX_PX, t.turmeric, "mono", tracking=0.04)
    tx = iw + 12
    tw = c.text(tx, base, title, px, t.ink, "display", tracking=-0.015)

    # Caption beside the title when it fits, else on its own line below it.
    cw = measure(caption, CAPTION_PX)
    if tx + tw + 24 + cw <= W:
        c.text(W, base, caption, CAPTION_PX, t.muted, anchor="end")
        rule = base + 14
    else:
        c.text(tx, base + 20, caption, CAPTION_PX, t.muted)
        rule = base + 32
    c.rect(0, rule, W, 1, t.rule)
    c.rect(tx, rule - 1, tw, 3, t.iris, r=1.5)
    c.height = rule + 6
    return c.render(title)
