"""Find me: one small clickable card per link."""

from .. import icons
from ..glyphs import measure
from ..layout import LINK_CARD, fit_text
from ..svg import Canvas
from ..theme import Theme
from . import Context, Image

LABEL_PX, HANDLE_PX, PAD = 13.5, 11.5, 13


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
    W = LINK_CARD[size]
    inner = W - 2 * PAD
    # Every card at one size gets the height of the tallest, so rows line up.
    lines = max(len(split_handle(lk["handle"], inner)) for lk in all_links)
    H = 58 + (lines - 1) * 15
    c = Canvas(W, H)
    c.add(f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="10" fill="none" '
          f'stroke="{t.rule}"/>')
    c.add(icons.place(icons.ICONS[link["icon"]](t.iris, t.page), PAD - 2, 9, 0.9))
    label_room = W - (PAD + 22) - 20
    c.text(PAD + 22, 24, fit_text(link["label"], label_room, lambda s: measure(s, LABEL_PX, "bold")),
           LABEL_PX, t.ink, "bold")
    c.add(icons.place(icons.arrow(t.muted), W - 17, 4, 0.6))
    y = 44
    for line in split_handle(link["handle"], inner):
        c.text(PAD, y, line, HANDLE_PX, t.muted)
        y += 15
    return c.render(f"{link['label']}: {link['handle']}")
