"""Things I've built: a featured project, then the rest as a list, one
project to a row across the whole column. Every row opens its repository.

Each row reads the same way: its number and language over a rule, with the
status on the right; then a drawing of what the project does beside a
one-line kind, the name, a short description and where the row leads (on
narrow screens the drawing sits above the words). The featured project is
the same shape, drawn larger. Star counts show only once there are stars.
"""

from .. import icons
from ..glyphs import measure
from ..layout import WIDTHS, full_size, wrap_text
from ..svg import Canvas, num
from ..theme import Theme
from . import Context, Image, plural
from .project_art import band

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
        draw = featured if is_featured(p, projects) else row
        out.append(Image(name, alt(p, info),
                         (lambda p, info, draw: lambda size, theme: draw(p, info, projects, size, theme))(p, info, draw),
                         href=href, pick=full_size, inline=True))
    return out


# --- parts every row shares -------------------------------------------------------

def _head(c: Canvas, x: float, w: float, index: int, p: dict, info: dict | None, t: Theme) -> None:
    """The rule, the number and language on the left, status or stars on the right."""
    c.rect(x, 1, w, 1, t.rule)
    c.rect(x, 0, 32, 3, t.primary, r=1.5)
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
              f'rx="10" fill="none" stroke="{t.signal}" stroke-width="1.2"/>'
              f'<circle cx="{num(right - pw + 10.5)}" cy="{num(y - 4.4)}" r="3" fill="{t.signal}"/>')
        c.text(right - 9, y, label, 10.5, t.ink, "mono", anchor="end", tracking=0.07)
    elif info and info.get("stars"):
        stars = f"{info['stars']:,}"
        sw = c.text(right, y, stars, 12, t.muted, "mono", anchor="end", tabular=True)
        c.add(f'<path d="{icons.star_path(right - sw - 10, y - 4.5, 6)}" fill="{t.signal}"/>')


def _lead(c: Canvas, x: float, y: float, info: dict | None, px: float, t: Theme) -> None:
    """Where the row goes: the repository, or a note that it is private."""
    if info is None:
        c.add(f'<path d="M{num(x + 1)} {num(y - 6)}h8v7h-8z" fill="none" stroke="{t.muted}" '
              f'stroke-width="1.3" stroke-linejoin="round"/><path d="M{num(x + 2.8)} {num(y - 6)}v-2.2'
              f'a2.2 2.2 0 0 1 4.4 0v2.2" fill="none" stroke="{t.muted}" stroke-width="1.3"/>')
        c.text(x + 15, y, "Repository private for now", px, t.muted)
        return
    w = c.text(x, y, "Open the repository", px, t.ink, "bold")
    c.add(f'<g class="go">{icons.place(icons.arrow(t.signal), x + w + 2, y - px - 1, 0.8)}</g>')


def _motion(c: Canvas) -> None:
    c.style(f".go{{animation:go .8s {EASE} .9s backwards}}"
            "@keyframes go{from{opacity:0;transform:translate(-5px,5px)}}"
            "@media (prefers-reduced-motion:reduce){.go{animation:none}}")


def _index(p: dict, projects: list[dict]) -> int:
    return projects.index(p) + 1


# --- the drawing beside the words ------------------------------------------------

# Per size: drawing width on wide screens (beside the words; narrower screens
# stack it above them at full width), drawing height, drawing scale, name px,
# description px, description line height.
FEAT = {
    "wide": (500, 232, 1.6, 32, 15, 23),
    "mid": (None, 196, 1.45, 28, 14.5, 22),
    "narrow": (None, 150, 1.12, 23, 13.5, 20),
}
ROW = {   # the list: the same shape as the featured project, a step smaller
    "wide": (460, 190, 1.2, 27, 14.5, 22),
    "mid": (None, 172, 1.3, 25, 14, 21),
    "narrow": (None, 136, 1.02, 21, 13.5, 20),
}


def _spread(p: dict, info: dict | None, projects: list[dict], size: str, t: Theme,
            shape: tuple) -> str:
    W = WIDTHS[size]
    art_w, art_h, scale, name_px, bpx, line = shape
    c = Canvas(W)
    _head(c, 0, W, _index(p, projects), p, info, t)
    art_top = 38
    if art_w:            # drawing on the left, words on the right
        band(c, 0, art_top, art_w, p.get("art"), t, art_h, scale)
        x, room = art_w + 32, W - art_w - 32
        y = art_top + 14
    else:                # drawing above, words below
        band(c, 0, art_top, W, p.get("art"), t, art_h, scale)
        x, room = 0, W
        y = art_top + art_h + 20
    if p.get("kicker"):
        y += 12
        c.text(x, y, p["kicker"], 12, t.primary_text, "mono", tracking=0.02)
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
    bottom = max(art_top + art_h, y + 8) if art_w else y + 8
    c.height = bottom + 26
    _motion(c)
    return c.render(alt(p, info))


def featured(p: dict, info: dict | None, projects: list[dict], size: str, t: Theme) -> str:
    return _spread(p, info, projects, size, t, FEAT[size])


def row(p: dict, info: dict | None, projects: list[dict], size: str, t: Theme) -> str:
    return _spread(p, info, projects, size, t, ROW[size])
