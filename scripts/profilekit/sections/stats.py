"""Stats: repos, stars, followers and a language-share bar."""

from .. import metrics
from ..glyphs import measure
from ..layout import WIDTHS, flow
from ..svg import Canvas, num
from ..theme import Theme
from . import Context, Image, plural


def images(ctx: Context) -> list[Image]:
    return [Image("stats", alt(ctx), lambda size, theme: draw(ctx, size, theme))]


def shares(ctx: Context) -> list[tuple[str, float]]:
    exclude = set(ctx.profile.get("exclude_languages", []))
    skip = set(ctx.profile.get("exclude_repos", []))
    repos = [r for r in ctx.data["repos"] if r["name"] not in skip]
    return metrics.language_share(repos, ctx.data["notebooks"], exclude)


def numbers(ctx: Context) -> list[tuple[str, str]]:
    d = ctx.data
    stars = sum(r["stars"] for r in d["repos"] if not r["private"])
    if d.get("total_repos") and d["total_repos"] > d["public_repos"]:
        repos = (f"{d['total_repos']:,}", f"repositories · {d['public_repos']:,} public")
    else:
        repos = (f"{d['public_repos']:,}", "public repositories")
    return [repos, (f"{stars:,}", "stars" if stars != 1 else "star"),
            (f"{d['followers']:,}", "followers" if d["followers"] != 1 else "follower")]


def alt(ctx: Context) -> str:
    d = ctx.data
    stars = sum(r["stars"] for r in d["repos"] if not r["private"])
    if d.get("total_repos") and d["total_repos"] > d["public_repos"]:
        repos = f"{d['total_repos']:,} repositories, {d['public_repos']:,} of them public"
    else:
        repos = f"{d['public_repos']:,} public repositories"
    share = shares(ctx)
    langs = ", ".join(f"{name} {p}%" for (name, _), p in zip(share, metrics.percentages(share)))
    return (f"Stats: {repos}; {plural(stars, 'star')}; {plural(d['followers'], 'follower')}. "
            f"Languages by code size: {langs}.")


def colours(t: Theme, n: int) -> list[str]:
    """Alternate the two accents, then lighter tints; 'Other' is grey."""
    base = [t.iris, t.turmeric, t.tint(t.iris, 0.55), t.tint(t.turmeric, 0.55),
            t.tint(t.iris, 0.3)]
    return [base[i % len(base)] for i in range(n)]


def draw(ctx: Context, size: str, t: Theme) -> str:
    W = WIDTHS[size]
    c = Canvas(W)
    nums = numbers(ctx)
    big = {"wide": 40, "mid": 34, "narrow": 28}[size]
    col_w = W / len(nums)
    for i, (value, label) in enumerate(nums):
        x = i * col_w + (0 if i == 0 else 16)
        if i:
            c.line(i * col_w + .5, 4, i * col_w + .5, big + 22, t.rule)
        c.text(x, big, value, big, t.ink, "display", tracking=-0.02)
        lw = col_w - (16 if i else 0) - 8
        c.text(x, big + 22, label if measure(label, 12) <= lw else label.split(" · ")[0], 12, t.muted)

    share = shares(ctx)
    y = big + 62
    c.text(0, y, "Languages by code size", 12, t.muted)
    y += 12
    pcts = metrics.percentages(share)
    cols = colours(t, len(share))
    if share and share[-1][0] == "Other":
        cols[-1] = t.muted
    gap, x = 3, 0.0
    usable = W - gap * (len(share) - 1)
    for (name, s), colour in zip(share, cols):
        w = max(usable * s, 3)
        c.rect(x, y, w, 12, colour, r=3)
        x += w + gap

    y += 32
    labels = [(name, f"{p}%") for (name, _), p in zip(share, pcts)]
    widths = [15 + measure(name, 12.5) + 4 + measure(pct, 12.5, "mono") for name, pct in labels]
    spots = flow(widths, W, 18, 14, 10)
    for (name, pct), colour, (lx, ly) in zip(labels, cols, spots):
        c.add(f'<circle cx="{num(lx + 4.5)}" cy="{num(y + ly - 4.5)}" r="4.5" fill="{colour}"/>')
        w = c.text(lx + 15, y + ly, name, 12.5, t.ink)
        c.text(lx + 15 + w + 4, y + ly, pct, 12.5, t.muted, "mono")
    c.height = y + (spots[-1][1] if spots else 0) + 6
    return c.render(alt(ctx))
