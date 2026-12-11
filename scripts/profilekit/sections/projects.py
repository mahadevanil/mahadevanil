"""Things I've built: one clickable card per project in projects.yml."""

from .. import icons
from ..glyphs import measure
from ..layout import PROJECT_CARD, fit_text, wrap_text
from ..svg import Canvas, num
from ..theme import Theme
from . import Context, Image, plural
from .project_art import ART_H, band

NAME_PX, BLURB_PX, LINE, META_PX = 21, 13.5, 20, 12
GUTTER = 14


def alt(p: dict, info: dict | None) -> str:
    if info is None:
        return f"{p['name']}, coming soon: {p['blurb']}"
    lang = f" Written in {info['language']}." if info.get("language") else ""
    return f"{p['name']}: {p['blurb']}{lang} {plural(info['stars'], 'star')}."


def images(ctx: Context) -> list[Image]:
    projects = ctx.config.projects
    out = []
    for p in projects:
        info = ctx.data["projects"].get(p["repo"])
        out.append(Image(
            f"project-{p['repo'].replace('/', '-')}", alt(p, info),
            (lambda p, info: lambda size, theme: draw(p, info, projects, size, theme))(p, info),
            href=info["url"] if info else None, full_width=False))
    return out


def _blurb(text: str, width: float) -> list[str]:
    return wrap_text(text, width, lambda s: measure(s, BLURB_PX))


def draw(p: dict, info: dict | None, all_projects: list[dict], size: str, t: Theme) -> str:
    full = PROJECT_CARD[size]
    W = full - GUTTER          # content width; the gutter separates cards side by side
    lines = max(len(_blurb(q["blurb"], W)) for q in all_projects)
    art_h = ART_H + (36 if size != "narrow" else 24)
    art_top = 34
    name_y = art_top + art_h + 22 + NAME_PX * 0.75
    H = name_y + 12 + lines * LINE + 34   # room below, so rows of cards breathe
    c = Canvas(full, H)

    # Kicker row on a hairline: index and language on the left, stars or status right.
    c.rect(0, 0, W, 1, t.rule)
    c.rect(0, 0, 28, 2, t.iris)
    kick = 18
    index = f"{all_projects.index(p) + 1:02d}"
    iw = c.text(0, kick, index, META_PX, t.ink, "mono", tracking=0.06)
    if info and info.get("language"):
        c.text(iw + 12, kick, info["language"].upper(), META_PX - 1, t.muted, "mono", tracking=0.08)
    if info is None:
        label = "IN PROGRESS"
        lw = c.text(W, kick, label, META_PX - 1, t.turmeric, "mono", anchor="end", tracking=0.08)
        c.add(f'<circle cx="{num(W - lw - 9)}" cy="{num(kick - 4)}" r="3" fill="{t.turmeric}"/>')
    else:
        stars = f"{info['stars']:,}"
        sw = c.text(W, kick, stars, META_PX, t.muted, "mono", anchor="end")
        c.add(f'<path d="{icons.star_path(W - sw - 10, kick - 4.5, 6)}" fill="{t.turmeric}"/>')

    band(c, 0, art_top, W, p.get("art"), t, art_h)

    name = fit_text(p["name"], W, lambda s: measure(s, NAME_PX, "display", -0.015))
    c.text(0, name_y, name, NAME_PX, t.ink, "display", tracking=-0.015)
    y = name_y + 12 + BLURB_PX
    for line in _blurb(p["blurb"], W):
        c.text(0, y, line, BLURB_PX, t.muted)
        y += LINE
    return c.render(alt(p, info))
