"""Things I've built: one clickable card per project in projects.yml."""

from .. import icons
from ..glyphs import measure
from ..layout import PROJECT_CARD, fit_text, wrap_text
from ..svg import Canvas
from ..theme import Theme
from . import Context, Image, plural
from .project_art import ART_H, band

NAME_PX, BLURB_PX, LINE, META_PX, PAD = 16, 13.5, 20, 12, 18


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
    W = PROJECT_CARD[size]
    inner = W - 2 * PAD
    lines = max(len(_blurb(q["blurb"], inner)) for q in all_projects)
    top = PAD + ART_H + 14
    H = top + 18 + 12 + lines * LINE + 12 + 16 + PAD
    c = Canvas(W, H)
    c.add(f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="12" fill="none" '
          f'stroke="{t.rule}"/>')
    band(c, PAD, PAD, inner, p.get("art"), t)

    c.add(icons.place(icons.repo(t.iris), PAD - 3, top - 3, 0.95))
    name = fit_text(p["name"], inner - 26, lambda s: measure(s, NAME_PX, "bold"))
    c.text(PAD + 24, top + 13, name, NAME_PX, t.ink, "bold")

    y = top + 18 + 12 + BLURB_PX
    for line in _blurb(p["blurb"], inner):
        c.text(PAD, y, line, BLURB_PX, t.ink)
        y += LINE

    meta = H - PAD - 2
    if info is None:
        label = "coming soon"
        w = measure(label, META_PX, "bold") + 24
        c.add(f'<rect x="{PAD + .5}" y="{meta - 13.5}" width="{w}" height="19" rx="9.5" '
              f'fill="none" stroke="{t.turmeric}" stroke-width="1.2"/>')
        c.add(f'<circle cx="{PAD + 9.5}" cy="{meta - 4}" r="3" fill="{t.turmeric}"/>')
        c.text(PAD + 17, meta, label, META_PX, t.ink, "bold")
    else:
        if info.get("language"):
            c.add(f'<circle cx="{PAD + 5}" cy="{meta - 4}" r="5" fill="{t.iris}"/>')
            c.text(PAD + 16, meta, info["language"], META_PX, t.muted)
        stars = f"{info['stars']:,}"
        sw = c.text(W - PAD, meta, stars, META_PX, t.muted, "mono", anchor="end")
        c.add(f'<path d="{icons.star_path(W - PAD - sw - 10, meta - 4.5, 6)}" fill="{t.turmeric}"/>')
    return c.render(alt(p, info))
