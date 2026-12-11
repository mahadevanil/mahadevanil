"""Find me: one small clickable card per link."""

from .. import icons
from ..glyphs import measure
from ..layout import LINK_CARD, fit_text
from ..svg import Canvas
from ..theme import Theme
from . import Context, Image

LABEL_PX, HANDLE_PX, PAD = 14, 11.5, 14


def split_handle(handle: str, max_width: float, px: float = HANDLE_PX) -> list[str]:
    """One line if it fits; else break an email before '@'; else cut with '…'."""
    def m(s): return measure(s, px)
    if m(handle) <= max_width:
        return [handle]
    if "@" in handle[1:]:
        user, _, domain = handle.partition("@")
        if m(user) <= max_width and m("@" + domain) <= max_width:
            return [user, "@" + domain]
    return [fit_text(handle, max_width, m)]


def images(ctx: Context) -> list[Image]:
    links = ctx.profile["links"]
    return [Image(f"link-{link['icon']}", f"{link['label']}: {link['handle']}",
                  (lambda link: lambda size, theme: draw(link, links, size, theme))(link),
                  href=link["url"], full_width=False)
            for link in links]


def draw(link: dict, all_links: list[dict], size: str, t: Theme) -> str:
    full = LINK_CARD[size]
    W = full - 8               # 8px gutter right and below each tile
    text_x = PAD + 40
    inner = W - text_x - 26
    # Every tile at one size gets the height of the tallest, so rows line up.
    lines = max(len(split_handle(lk["handle"], inner)) for lk in all_links)
    H = 60 + (lines - 1) * 15
    c = Canvas(full, H + 8)
    c.rect(0, 0, W, H, t.tint(t.iris, 0.07), r=12)
    c.rect(PAD, H / 2 - 15, 30, 30, t.tint(t.iris, 0.16), r=8)
    c.add(icons.place(icons.ICONS[link["icon"]](t.iris, t.tint(t.iris, 0.16)), PAD + 6, H / 2 - 9, 0.9))
    c.text(text_x, H / 2 - 4 - (lines - 1) * 7.5,
           fit_text(link["label"], inner, lambda s: measure(s, LABEL_PX, "bold")),
           LABEL_PX, t.ink, "bold")
    y = H / 2 + 14 - (lines - 1) * 7.5
    for line in split_handle(link["handle"], inner):
        c.text(text_x, y, line, HANDLE_PX, t.muted)
        y += 15
    c.add(icons.place(icons.arrow(t.turmeric), W - 22, H / 2 - 6, 0.7))
    return c.render(f"{link['label']}: {link['handle']}")
