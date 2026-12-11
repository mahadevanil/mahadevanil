"""Find me: one clickable tile per link, three to a row at every width.

Each tile is its own image, so each is its own link. Tiles sit side by side
with nothing between them; every tile but the last in a row carries the
gap to the next on its right (see layout.LINK_TILE), so the README can give
them percentage widths that always add up to one row.
"""

from .. import icons
from ..glyphs import measure
from ..layout import LINK_GAP, LINK_TILE, LINK_WIDTHS, fit_text, full_size
from ..svg import Canvas, num
from ..theme import Theme
from . import Context, Image

PER_ROW = 3
ROW_GAP = 10   # below each tile, so the rows breathe


def split_handle(handle: str, max_width: float, px: float) -> list[str]:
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
                  (lambda i, link: lambda size, theme: draw(i, link, links, size, theme))(i, link),
                  href=link["url"], width=LINK_WIDTHS[i % PER_ROW], pick=full_size)
            for i, link in enumerate(links)]


# per size: (icon box, label px, handle px or 0, layout)
STYLE = {"wide": (38, 15.5, 12, "row"), "mid": (30, 13.5, 10.5, "stack"), "narrow": (26, 12, 0, "stack")}
LABEL_MIN = 10


def _handle_lines(link: dict, size: str) -> list[str]:
    box, _, hpx, layout = STYLE[size]
    if not hpx:
        return []
    W = LINK_TILE[size]
    room = W - (box + 30 + 26) if layout == "row" else W - 24
    return split_handle(link["handle"], room, hpx)


def draw(index: int, link: dict, all_links: list[dict], size: str, t: Theme) -> str:
    W = LINK_TILE[size]
    gap = 0 if index % PER_ROW == PER_ROW - 1 else round(W * LINK_GAP)
    box, lpx, hpx, layout = STYLE[size]
    # every tile at one size is as tall as the tallest, so rows line up
    lines = max(len(_handle_lines(lk, size)) for lk in all_links)
    if layout == "row":
        H = 74 + (lines - 1) * 14
    else:
        H = box + 12 + 30 + (lines * 14 if lines else 0) + 4
    c = Canvas(W + gap, H + ROW_GAP)
    dark = t.name == "dark"
    c.rect(0, 0, W, H, t.tint(t.primary, 0.11 if dark else 0.07), r=14)

    icon_fill = t.tint(t.primary, 0.24 if dark else 0.15)
    ix, iy = (14, (H - box) / 2) if layout == "row" else (12, 12)
    c.rect(ix, iy, box, box, icon_fill, r=box * 0.26)
    s = box * 0.56 / 20
    c.add(icons.place(icons.ICONS[link["icon"]](t.primary, icon_fill),
                      ix + (box - 20 * s) / 2, iy + (box - 20 * s) / 2, s))

    handle = _handle_lines(link, size)
    if layout == "row":
        tx = ix + box + 14
        room = W - tx - 26
        block = lpx + 6 + len(handle) * 14
        y = (H - block) / 2 + lpx * 0.8
    else:
        tx, room = 12, W - 12 - 8   # the arrow sits above, so text may run close to the edge
        y = iy + box + 12 + lpx * 0.8
    while measure(link["label"], lpx, "display") > room and lpx > LABEL_MIN:
        lpx -= 0.5   # a long name gets a little smaller before it gets cut
    label = fit_text(link["label"], room, lambda s: measure(s, lpx, "display"))
    c.text(tx, y, label, lpx, t.ink, "display")
    for k, line in enumerate(handle):
        y += 15 if k == 0 else 14
        c.text(tx, y, line, hpx, t.muted)

    a = 0.7 if size != "narrow" else 0.6
    c.add(f'<g class="go">{icons.place(icons.arrow(t.signal), W - 8 - 20 * a, 8, a)}</g>')
    delay = 0.3 + index * 0.08
    c.style(f".go{{animation:go .7s cubic-bezier(.2,.8,.2,1) {delay:.2f}s backwards}}"
            "@keyframes go{from{opacity:0;transform:translate(-5px,5px)}}"
            "@media (prefers-reduced-motion:reduce){.go{animation:none}}")
    return c.render(f"{link['label']}: {link['handle']}")
