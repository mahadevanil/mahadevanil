"""By the numbers: repositories, stars, followers and years on GitHub, then
languages by code size as one split bar."""

from datetime import date

from .. import metrics
from ..glyphs import measure
from ..layout import WIDTHS, flow, full_size
from ..svg import Canvas, num
from ..theme import Theme
from . import MONTHS, Context, Image, plural

EASE = "cubic-bezier(.3,.7,.2,1)"
BAR_H = 14


def images(ctx: Context) -> list[Image]:
    return [Image("stats", alt(ctx), lambda size, theme: draw(ctx, size, theme), pick=full_size)]


def shares(ctx: Context) -> list[tuple[str, float]]:
    exclude = set(ctx.profile.get("exclude_languages", []))
    skip = set(ctx.profile.get("exclude_repos", []))
    repos = [r for r in ctx.data["repos"] if r["name"] not in skip]
    return metrics.language_share(repos, ctx.data["notebooks"], exclude)


def stars(ctx: Context) -> int:
    return sum(r["stars"] for r in ctx.data["repos"] if not r["private"])


def tenure(ctx: Context) -> tuple[int, date] | None:
    """Whole years on GitHub, counted to the calendar's last day, and the start."""
    made = ctx.data.get("created_at")
    if not made:
        return None
    since = date.fromisoformat(made[:10])
    cal = ctx.data.get("calendar")
    today = date.fromisoformat(cal[-1][0]) if cal else date.today()
    years = today.year - since.year - ((today.month, today.day) < (since.month, since.day))
    return years, since


def figures(ctx: Context) -> list[tuple[str, str, str]]:
    """(number, label, detail) for each big figure."""
    d = ctx.data
    out = []
    if d.get("total_repos") and d["total_repos"] > d["public_repos"]:
        out.append((f"{d['total_repos']:,}", "repositories", f"{d['public_repos']:,} of them public"))
    else:
        out.append((f"{d['public_repos']:,}", "public repositories", ""))
    n = stars(ctx)
    out.append((f"{n:,}", "star" if n == 1 else "stars", "on public repositories"))
    out.append((f"{d['followers']:,}", "follower" if d["followers"] == 1 else "followers", ""))
    held = tenure(ctx)
    if held:
        years, since = held
        out.append((f"{years}" if years else "<1", "year on GitHub" if years == 1 else "years on GitHub",
                    f"since {MONTHS[since.month - 1]} {since.year}"))
    return out


def alt(ctx: Context) -> str:
    d = ctx.data
    if d.get("total_repos") and d["total_repos"] > d["public_repos"]:
        repos = f"{d['total_repos']:,} repositories, {d['public_repos']:,} of them public"
    else:
        repos = f"{d['public_repos']:,} public repositories"
    held = tenure(ctx)
    years = ""
    if held:
        n, since = held
        years = f"; on GitHub since {MONTHS[since.month - 1]} {since.year}"
    share = shares(ctx)
    langs = ", ".join(f"{name} {p}%" for (name, _), p in zip(share, metrics.percentages(share)))
    return (f"By the numbers: {repos}; {plural(stars(ctx), 'star')}; "
            f"{plural(d['followers'], 'follower')}{years}. Languages by code size: {langs}.")


def colours(t: Theme, share: list[tuple[str, float]]) -> list[str]:
    """The two accents in fixed order, then lighter tints; 'Other' is grey."""
    base = [t.primary, t.signal, t.tint(t.primary, 0.55), t.tint(t.signal, 0.55), t.tint(t.primary, 0.3)]
    out = [base[i % len(base)] for i in range(len(share))]
    if share and share[-1][0] == "Other":
        out[-1] = t.mark
    return out


def _figures(c: Canvas, x0: float, y0: float, w: float, per_row: int, ctx: Context,
             size: str, t: Theme) -> float:
    """Big figures in a grid. Returns the bottom."""
    big = {"wide": 44, "mid": 34, "narrow": 34}[size]
    items = figures(ctx)
    cell = w / per_row
    row_h = big * 0.74 + 58
    for i, (value, label, detail) in enumerate(items):
        col, row = i % per_row, i // per_row
        x = x0 + col * cell + (0 if col == 0 else 18)
        room = cell - (0 if col == 0 else 18) - 6
        top = y0 + row * row_h
        if col:
            c.line(x0 + col * cell + .5, top + 2, x0 + col * cell + .5, top + row_h - 18, t.rule)
        base = top + big * 0.74
        c.text(x - big * 0.03, base, value, big, t.ink, "display", tracking=-0.02, tabular=True)
        if measure(label, 12.5, "bold") > room:
            label = label.split(" on ")[0]
        c.text(x, base + 22, label, 12.5, t.ink, "bold")
        if detail and measure(detail, 12) <= room:
            c.text(x, base + 39, detail, 12, t.muted)
    rows = -(-len(items) // per_row)
    return y0 + rows * row_h - 18


def _languages(c: Canvas, x0: float, y0: float, w: float, ctx: Context, t: Theme) -> float:
    """Heading, one split bar, names over their segments. Returns the bottom."""
    share = shares(ctx)
    pcts = metrics.percentages(share)
    cols = colours(t, share)
    c.text(x0, y0 + 13, "Languages by code size", 13, t.ink, "bold")
    note = "notebooks count their code cells only"
    if measure(note, 12) <= w:
        c.text(x0, y0 + 31, note, 12, t.muted)
    y = y0 + 31 + 64

    gap = 2
    usable = w - gap * max(len(share) - 1, 0)
    spans, x = [], x0
    for _, s in share:
        seg = max(usable * s, 4)
        spans.append((x, seg))
        x += seg + gap
    # names and figures over the segments wide enough to hold them
    legend = []
    for i, ((name, _), p, colour, (sx, sw)) in enumerate(zip(share, pcts, cols, spans)):
        fig = f"{p}%"
        need = max(measure(fig, 26, "display", -0.02, True), measure(name, 12.5, "bold")) + 10
        if sw >= need:
            c.text(sx, y - 26, fig, 26, t.ink, "display", tracking=-0.02, tabular=True)
            c.text(sx, y - 8, name, 12.5, t.muted)
        else:
            legend.append((name, fig, colour))
    for i, ((sx, sw), colour) in enumerate(zip(spans, cols)):
        first, last = i == 0, i == len(spans) - 1
        r = min(4, sw / 2)
        rl, rr = (r if first else 1), (r if last else 1)
        c.add(f'<path class="lb" style="animation-delay:{.2 + i * .12:.2f}s" fill="{colour}" '
              f'd="M{num(sx + rl)} {num(y)}H{num(sx + sw - rr)}q{num(rr)} 0 {num(rr)} {num(rr)}'
              f'V{num(y + BAR_H - rr)}q0 {num(rr)}-{num(rr)} {num(rr)}H{num(sx + rl)}'
              f'q-{num(rl)} 0-{num(rl)}-{num(rl)}V{num(y + rl)}q0-{num(rl)} {num(rl)}-{num(rl)}z"/>')
    y += BAR_H
    # a key ties every colour to its name, also for the ones labelled above
    y += 24
    keys = [(name, f"{p}%", colour) for (name, _), p, colour in zip(share, pcts, cols)]
    widths = [15 + measure(name, 12.5) + 5 + measure(fig, 12.5, "mono", tabular=True) for name, fig, _ in keys]
    spots = flow(widths, w, 18, 14, 10)
    for (name, fig, colour), (lx, ly) in zip(keys, spots):
        c.add(f'<rect x="{num(x0 + lx)}" y="{num(y + ly - 9)}" width="9" height="9" rx="2" fill="{colour}"/>')
        tw = c.text(x0 + lx + 15, y + ly, name, 12.5, t.ink)
        c.text(x0 + lx + 15 + tw + 5, y + ly, fig, 12.5, t.muted, "mono", tabular=True)
    return y + (spots[-1][1] if spots else 0) + 4


def draw(ctx: Context, size: str, t: Theme) -> str:
    W = WIDTHS[size]
    c = Canvas(W)
    if size == "wide":   # figures on the left, languages on the right
        split = 452
        bottom = _figures(c, 0, 4, split - 28, 2, ctx, size, t)
        c.line(split + .5, 4, split + .5, bottom, t.rule)
        lang = _languages(c, split + 32, 4, W - split - 32, ctx, t)
        c.height = max(bottom, lang) + 6
    else:
        per_row = 4 if size == "mid" and len(figures(ctx)) == 4 else 2
        if size == "mid" and len(figures(ctx)) == 3:
            per_row = 3
        bottom = _figures(c, 0, 4, W, per_row, ctx, size, t)
        c.rect(0, bottom + 20, W, 1, t.rule)
        c.height = _languages(c, 0, bottom + 44, W, ctx, t) + 6
    c.style(f".lb{{transform-box:fill-box;transform-origin:left;animation:lb .9s {EASE} backwards}}"
            "@keyframes lb{from{transform:scaleX(0)}}"
            "@media (prefers-reduced-motion:reduce){.lb{animation:none}}")
    return c.render(alt(ctx))
