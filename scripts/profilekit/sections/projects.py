"""Things I've built: a featured project across the column, then the rest as
cards two to a row (one to a row on narrow columns). Every card opens its
repository.

A card reads top to bottom: its number and language over a rule, a drawing
of what the project does, a one-line kind, the name, a short description
and where the card leads. Star counts show only once there are stars.
"""

from .. import icons
from ..glyphs import measure
from ..layout import (CARD_SIZES, WIDTHS, card_size, card_width, fit_text, full_size,
                      solo_shown, wrap_text)
from ..svg import Canvas, num
from ..theme import Theme
from . import Context, Image, plural
from .project_art import band

GUTTER = 16     # between two cards in a row; each card carries half of it
EASE = "cubic-bezier(.2,.8,.2,1)"


def is_featured(p: dict, projects: list[dict]) -> bool:
    return bool(p.get("featured")) and p is next(q for q in projects if q.get("featured"))


def language(p: dict, info: dict | None) -> str | None:
    return (info or {}).get("language") or p.get("language")


def alt(p: dict, info: dict | None) -> str:
    bits = [f"{p['name']}"]
    if p.get("kicker"):
        bits[0] += f", {p['kicker']}"
    text = f"{bits[0]}: {p['blurb']}"
    lang = language(p, info)
    if lang:
        text += f" Written in {lang}."
    if info and info.get("stars"):
        text += f" {plural(info['stars'], 'star')}."
    if p.get("status"):
        text += f" {p['status']}."
    if info is None:
        text += " The repository is private for now."
    return text


def images(ctx: Context) -> list[Image]:
    projects = ctx.config.projects
    out = []
    for p in projects:
        info = ctx.data["projects"].get(p["repo"])
        name = f"project-{p['repo'].replace('/', '-')}"
        href = info["url"] if info else None
        if is_featured(p, projects):
            out.append(Image(name, alt(p, info),
                             (lambda p, info: lambda size, theme: featured(p, info, projects, size, theme))(p, info),
                             href=href, pick=full_size))
        else:
            out.append(Image(name, alt(p, info),
                             (lambda p, info: lambda size, theme: card(p, info, projects, size, theme))(p, info),
                             href=href, width=None, sizes=CARD_SIZES, pick=card_size))
    return out


# --- parts every card shares ----------------------------------------------------

def _head(c: Canvas, x: float, w: float, index: int, p: dict, info: dict | None, t: Theme) -> None:
    """The rule, the number and language on the left, status or stars on the right."""
    c.rect(x, 1, w, 1, t.rule)
    c.rect(x, 0, 32, 3, t.iris, r=1.5)
    y = 22
    iw = c.text(x, y, f"{index:02d}", 12.5, t.ink, "mono", tracking=0.05)
    lang = language(p, info)
    if lang:
        c.text(x + iw + 12, y, lang.upper(), 11, t.muted, "mono", tracking=0.07)
    right = x + w
    if p.get("status"):
        label = p["status"].upper()
        lw = measure(label, 10.5, "mono", 0.07)
        pw = lw + 26
        c.add(f'<rect x="{num(right - pw + .6)}" y="{num(y - 14.4)}" width="{num(pw - 1.2)}" height="20" '
              f'rx="10" fill="none" stroke="{t.amber}" stroke-width="1.2"/>'
              f'<circle cx="{num(right - pw + 10.5)}" cy="{num(y - 4.4)}" r="3" fill="{t.amber}"/>')
        c.text(right - 9, y, label, 10.5, t.ink, "mono", anchor="end", tracking=0.07)
    elif info and info.get("stars"):
        stars = f"{info['stars']:,}"
        sw = c.text(right, y, stars, 12, t.muted, "mono", anchor="end", tabular=True)
        c.add(f'<path d="{icons.star_path(right - sw - 10, y - 4.5, 6)}" fill="{t.amber}"/>')


def _lead(c: Canvas, x: float, y: float, info: dict | None, px: float, t: Theme) -> None:
    """Where the card goes: the repository, or a note that it is private."""
    if info is None:
        c.add(f'<path d="M{num(x + 1)} {num(y - 6)}h8v7h-8z" fill="none" stroke="{t.muted}" '
              f'stroke-width="1.3" stroke-linejoin="round"/><path d="M{num(x + 2.8)} {num(y - 6)}v-2.2'
              f'a2.2 2.2 0 0 1 4.4 0v2.2" fill="none" stroke="{t.muted}" stroke-width="1.3"/>')
        c.text(x + 15, y, "Repository private for now", px, t.muted)
        return
    w = c.text(x, y, "Open the repository", px, t.ink, "bold")
    c.add(f'<g class="go">{icons.place(icons.arrow(t.amber), x + w + 2, y - px - 1, 0.8)}</g>')


def _motion(c: Canvas) -> None:
    c.style(f".go{{animation:go .8s {EASE} .9s backwards}}"
            "@keyframes go{from{opacity:0;transform:translate(-5px,5px)}}"
            "@media (prefers-reduced-motion:reduce){.go{animation:none}}")


def _index(p: dict, projects: list[dict]) -> int:
    return projects.index(p) + 1


# --- the featured project -----------------------------------------------------

FEAT = {  # art height, art scale, name px, blurb px, blurb line
    "wide": (232, 1.6, 32, 15, 23),
    "mid": (196, 1.45, 28, 14.5, 22),
    "narrow": (150, 1.12, 23, 13.5, 20),
}


def featured(p: dict, info: dict | None, projects: list[dict], size: str, t: Theme) -> str:
    W = WIDTHS[size]
    art_h, scale, name_px, bpx, line = FEAT[size]
    c = Canvas(W)
    _head(c, 0, W, _index(p, projects), p, info, t)
    art_top = 38
    if size == "wide":   # drawing on the left, words on the right
        art_w = 500
        band(c, 0, art_top, art_w, p.get("art"), t, art_h, scale)
        x, room = art_w + 32, W - art_w - 32
        y = art_top + 14
    else:                # drawing above, words below
        band(c, 0, art_top, W, p.get("art"), t, art_h, scale)
        x, room = 0, W
        y = art_top + art_h + 20
    if p.get("kicker"):
        y += 12
        c.text(x, y, p["kicker"], 12, t.iris_text, "mono", tracking=0.02)
        y += 14
    for k, ln in enumerate(wrap_text(p["name"], room, lambda s: measure(s, name_px, "display", -0.015))[:2]):
        y += name_px * (0.98 if k == 0 else 1.08)
        c.text(x - 1, y, ln, name_px, t.ink, "display", tracking=-0.015)
    y += 10
    for ln in wrap_text(p["blurb"], room, lambda s: measure(s, bpx)):
        y += line
        c.text(x, y, ln, bpx, t.muted)
    y += line + 14
    _lead(c, x, y, info, 13.5, t)
    bottom = max(art_top + art_h, y + 8) if size == "wide" else y + 8
    c.height = bottom + 26
    _motion(c)
    return c.render(alt(p, info))


# --- cards two to a row ---------------------------------------------------------

def _card_shape(inner: float) -> tuple[float, float, float, float]:
    """(art height, art scale, name px, blurb px) for a card's inner width."""
    if inner >= 380:
        return 140, 1.06, 22, 14
    if inner >= 330:
        return 128, 1.0, 21, 13.5
    return 116, 0.92, 19.5, 13


def _blurb(text: str, width: float, px: float) -> list[str]:
    return wrap_text(text, width, lambda s: measure(s, px))[:3]


def card(p: dict, info: dict | None, projects: list[dict], size: str, t: Theme) -> str:
    W = card_width(size)
    pair = size.startswith("pair-")
    rest = [q for q in projects if not is_featured(q, projects)]
    side = rest.index(p) % 2 if pair else 0     # 0 left, 1 right
    inner = W - GUTTER / 2 if pair else W
    x0 = GUTTER / 2 if pair and side == 1 else 0
    art_h, scale, name_px, bpx = _card_shape(inner)
    line = bpx + 6.5
    # side by side, cards share one height; one to a row, each keeps its own
    most = (max(len(_blurb(q["blurb"], inner, bpx)) for q in rest) if pair
            else len(_blurb(p["blurb"], inner, bpx)))
    kick = any(q.get("kicker") for q in rest)

    art_top = 36
    y = art_top + art_h + 18
    if kick:
        y += 12
    name_y = y + name_px * 0.98 + (6 if kick else 0)
    blurb_y = name_y + 8
    lead_y = blurb_y + most * line + 26
    c = Canvas(W, lead_y + 22)
    if size in ("solo", "solo-narrow"):
        c.shown = solo_shown(size)

    _head(c, x0, inner, _index(p, projects), p, info, t)
    band(c, x0, art_top, inner, p.get("art"), t, art_h, scale)
    if p.get("kicker"):
        c.text(x0, y, fit_text(p["kicker"], inner, lambda s: measure(s, 11.5, "mono", 0.02)),
               11.5, t.iris_text, "mono", tracking=0.02)
    name = fit_text(p["name"], inner, lambda s: measure(s, name_px, "display", -0.015))
    c.text(x0 - 1, name_y, name, name_px, t.ink, "display", tracking=-0.015)
    by = blurb_y
    for ln in _blurb(p["blurb"], inner, bpx):
        by += line
        c.text(x0, by, ln, bpx, t.muted)
    _lead(c, x0, lead_y, info, 12.5, t)
    _motion(c)
    return c.render(alt(p, info))

