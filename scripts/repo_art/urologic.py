"""README art for mahadevanil/urologic-cytology-ai.

    python scripts/repo_art/urologic.py <path to the urologic-cytology-ai clone>

Writes docs/readme/*.svg in that repo and prints the <picture> blocks.
Every number is copied from the repo's own README tables.
"""

import sys
from pathlib import Path

from art import (Canvas, Image, Theme, arrow, chips, measure, motion, node, num,
                 picture, tiles, wrap_text, write)
from profilekit.layout import WIDTHS

BASE = "docs/readme"
LOOP = 7  # seconds for the hero strip: scan, model, report


# --- hero ------------------------------------------------------------------

def hero(size: str, t: Theme) -> str:
    W = WIDTHS[size]
    c = Canvas(W)
    title_px = {"wide": 38, "mid": 32, "narrow": 30}[size]
    sub_px = {"wide": 16, "mid": 15, "narrow": 14}[size]
    y = title_px
    c.text(0, y, "UroLogic", title_px, t.ink, "bold", tracking=-0.01)
    sub = "Mobile urine cytology reporting with knowledge-distilled vision-language models"
    for line in wrap_text(sub, W, lambda s: measure(s, sub_px)):
        y += sub_px + 9
        c.text(0, y, line, sub_px, t.muted)
    y = chips(c, y + 18, ["Fully offline", "Android · ONNX Runtime", "NIT Calicut · 2026"], t)

    vertical = size == "narrow"
    gap = 34 if not vertical else 30
    pw = W if vertical else (W - 2 * gap) / 3
    ph = 150 if not vertical else 132
    top = y + 26
    spots = [(0, top + i * (ph + gap)) if vertical else (i * (pw + gap), top) for i in range(3)]
    motion(c, _hero_css(pw))
    _cells(c, *spots[0], pw, ph, t)
    _model(c, *spots[1], pw, ph, t)
    _report(c, *spots[2], pw, ph, t)
    for (x1, y1), (x2, y2) in zip(spots, spots[1:]):
        if vertical:
            arrow(c, W / 2, y1 + ph + 4, W / 2, y2 - 4, t)
        else:
            mid = y1 + (ph - 34) / 2
            arrow(c, x1 + pw + 6, mid, x2 - 6, mid, t)
    c.height = spots[-1][1] + ph + 2
    return c.render(HERO_ALT)


HERO_ALT = ("UroLogic: mobile urine cytology reporting with knowledge-distilled "
            "vision-language models. Fully offline, Android with ONNX Runtime, NIT Calicut 2026. "
            "Animation: a cytology image is scanned, a 39.8 MB DeiT-tiny model runs on the phone, "
            "and the five fields of a Paris System report fill in.")


def _hero_css(pw: float) -> str:
    L = LOOP
    css = [
        f".scan{{animation:scan {L}s linear infinite}}"
        f"@keyframes scan{{0%{{transform:translateX(0);opacity:1}}"
        f"32%{{transform:translateX({num(pw - 26)}px);opacity:1}}"
        f"34%,100%{{transform:translateX({num(pw - 26)}px);opacity:0}}}}",
        f".pulse{{transform-box:fill-box;transform-origin:center;animation:pulse {L}s ease-out infinite}}"
        "@keyframes pulse{0%,32%{transform:scale(.8);opacity:0}38%{opacity:.9}"
        "55%,100%{transform:scale(1.3);opacity:0}}",
    ]
    for i in range(5):
        start = 50 + i * 7
        css.append(f".f{i}{{animation:f{i} {L}s ease-out infinite}}"
                   f"@keyframes f{i}{{0%,{start}%{{transform:scaleX(0)}}"
                   f"{start + 6}%,94%{{transform:scaleX(1)}}100%{{transform:scaleX(0)}}}}")
    return "".join(css)


def _panel(c: Canvas, x, y, w, h, title: str, sub: str, t: Theme) -> float:
    """Panel frame with a two-line caption at the bottom. Returns the art height."""
    c.add(f'<rect x="{num(x + .5)}" y="{num(y + .5)}" width="{num(w - 1)}" height="{num(h - 1)}" '
          f'rx="12" fill="none" stroke="{t.rule}"/>')
    c.text(x + w / 2, y + h - 24, title, 12.5, t.ink, "bold", anchor="middle")
    c.text(x + w / 2, y + h - 9, sub, 11, t.muted, anchor="middle")
    return h - 44


def _cells(c: Canvas, x, y, w, h, t: Theme) -> None:
    art = _panel(c, x, y, w, h, "Cytology image", "448 × 448 photo", t)
    s = min(w, art)
    ox, oy = x + (w - s) / 2, y + 6
    membrane, edge = t.tint(t.primary, 0.18), t.tint(t.primary, 0.6)
    nucleus = t.tint(t.signal, 0.85)
    for fx, fy, fr in ((.24, .34, .15), (.58, .26, .11), (.8, .6, .13), (.38, .72, .12), (.64, .78, .08)):
        cx, cy, r = ox + fx * s, oy + fy * s, fr * s
        c.add(f'<circle cx="{num(cx)}" cy="{num(cy)}" r="{num(r)}" fill="{membrane}" stroke="{edge}"/>'
              f'<circle cx="{num(cx + r * .15)}" cy="{num(cy - r * .1)}" r="{num(r * .42)}" fill="{nucleus}"/>')
    c.add(f'<g class="scan motion"><rect x="{num(x + 10)}" y="{num(y + 8)}" width="14" '
          f'height="{num(art - 8)}" fill="{t.signal}" opacity=".14"/>'
          f'<rect x="{num(x + 22)}" y="{num(y + 8)}" width="2" height="{num(art - 8)}" '
          f'fill="{t.signal}"/></g>')


def _model(c: Canvas, x, y, w, h, t: Theme) -> None:
    art = _panel(c, x, y, w, h, "DeiT-tiny on the phone", "39.8 MB ONNX, no internet", t)
    s = min(art * 0.62, w * 0.42)
    cx, cy = x + w / 2, y + 6 + art / 2
    pins = []
    for k in (-1, 0, 1):
        o = k * s * 0.26
        pins += [f"M{num(cx + o)} {num(cy - s / 2)}v-6", f"M{num(cx + o)} {num(cy + s / 2)}v6",
                 f"M{num(cx - s / 2)} {num(cy + o)}h-6", f"M{num(cx + s / 2)} {num(cy + o)}h6"]
    c.add(f'<path d="{"".join(pins)}" stroke="{t.primary}" stroke-width="2" stroke-linecap="round"/>'
          f'<rect x="{num(cx - s / 2)}" y="{num(cy - s / 2)}" width="{num(s)}" height="{num(s)}" '
          f'rx="8" fill="none" stroke="{t.primary}" stroke-width="2"/>'
          f'<rect class="pulse motion" x="{num(cx - s * .75)}" y="{num(cy - s * .75)}" '
          f'width="{num(s * 1.5)}" height="{num(s * 1.5)}" rx="14" fill="none" '
          f'stroke="{t.signal}" stroke-width="2"/>')
    c.text(cx, cy - 1, "5.5M", 13, t.ink, "mono", anchor="middle")
    c.text(cx, cy + 13, "params", 10, t.muted, anchor="middle")


FIELDS = ["Cellularity", "Background", "Nuclear contour", "Hyperchromasia", "Diagnosis"]


def _report(c: Canvas, x, y, w, h, t: Theme) -> None:
    art = _panel(c, x, y, w, h, "Paris System report", "five structured fields", t)
    pad = 12
    label_w = max(measure(f, 11) for f in FIELDS) + 10
    step = (art - 10) / len(FIELDS)
    for i, field in enumerate(FIELDS):
        by = y + 12 + i * step + step / 2
        c.text(x + pad, by + 4, field, 11, t.muted)
        bx, bw = x + pad + label_w, w - 2 * pad - label_w
        c.rect(bx, by - 3, bw, 6, t.empty, r=3)
        colour = t.signal if field == "Diagnosis" else t.primary
        c.rect(bx, by - 3, bw, 6, colour, r=3, extra=f' class="grow f{i}"')


# --- at a glance -------------------------------------------------------------

GLANCE = [("39.8", "MB", "deployed model, runs fully offline", True),
          ("0.640", "", "ROUGE-L, Phase 2 VSA", False),
          ("0.928", "", "BERTScore, Phase 2 VSA", False),
          ("0.952", "", "cosine similarity to CytoFM", False)]
GLANCE_ALT = ("At a glance: 39.8 MB deployed model that runs fully offline; ROUGE-L 0.640 and "
              "BERTScore 0.928 for Phase 2 VSA; cosine similarity 0.952 to the CytoFM teacher.")


def glance(size: str, t: Theme) -> str:
    c = Canvas(WIDTHS[size])
    c.height = tiles(c, 0, GLANCE, 4 if size == "wide" else 2, t,
                     big=28 if size != "narrow" else 24)
    return c.render(GLANCE_ALT)


# --- distillation ------------------------------------------------------------

PHASES = [("Phase 1", "CytoFM", 85.8, "visual cytology knowledge", 0.952),
          ("Phase 2", "MedSigLIP", 428.6, "language-aligned medical embeddings", 0.867)]
STUDENT = 5.5
DISTILL_ALT = ("Knowledge distillation, drawn to scale. Phase 1: CytoFM, 85.8 million parameters, "
               "distilled into DeiT-tiny, 5.5 million, 15.6 times smaller, cosine similarity 0.952. "
               "Phase 2: MedSigLIP, 428.6 million parameters, distilled into DeiT-tiny, "
               "77.9 times smaller, cosine similarity 0.867.")


def distill(size: str, t: Theme) -> str:
    W = WIDTHS[size]
    c = Canvas(W)
    lw = 96 if size == "wide" else 84
    bar_max = W - lw - 64
    biggest = max(p for _, _, p, _, _ in PHASES)
    css = []
    y = 0.0
    for i, (phase, teacher, params, what, cos) in enumerate(PHASES):
        y += 14
        c.text(0, y, phase, 13, t.ink, "bold")
        w = c.text(measure(phase, 13, "bold") + 10, y, what, 12, t.muted) if size != "narrow" else 0
        c.text(W, y, f"cosine {cos:.3f}", 12.5, t.signal, "mono", anchor="end")
        if size == "narrow":
            y += 18
            c.text(0, y, what, 11.5, t.muted)
        # teacher bar
        y += 14
        tl = bar_max * params / biggest
        c.text(0, y + 11, teacher, 12, t.ink)
        c.rect(lw, y, tl, 14, t.tint(t.primary, 0.55))
        c.text(lw + tl + 8, y + 11, f"{params:g}M", 12, t.muted, "mono")
        # student bar, which shrinks from the teacher's length on a loop
        y += 24
        sl = max(bar_max * STUDENT / biggest, 5)
        ratio = tl / sl
        c.text(0, y + 11, "DeiT-tiny", 12, t.ink)
        c.rect(lw, y, sl, 14, t.signal, extra=f' class="grow s{i}"')  # square: scales cleanly
        note = f"{STUDENT:g}M · {params / STUDENT:.1f}× smaller"
        c.text(lw + sl + 8, y + 11, note, 12, t.ink, "mono", extra=f' class="n{i}"')
        # The bar shrinks from the teacher's length; its label appears after.
        css.append(f".s{i}{{animation:s{i} 6s ease-in-out infinite}}"
                   f"@keyframes s{i}{{0%,12%{{transform:scaleX({ratio:.2f})}}"
                   f"45%,100%{{transform:scaleX(1)}}}}"
                   f".n{i}{{animation:n 6s linear infinite}}")
        y += 14 + (26 if i < len(PHASES) - 1 else 0)
        if i < len(PHASES) - 1:
            c.line(0, y - 12.5, W, y - 12.5, t.rule)
    motion(c, "@keyframes n{0%,44%{opacity:0}50%,100%{opacity:1}}" + "".join(css))
    c.height = y + 2
    return c.render(DISTILL_ALT)


# --- pipelines ---------------------------------------------------------------

LANES = [
    ("VSA path · deployed", ["ROUGE-L 0.640", "BERTScore 0.928"], [
        ("Image", "448 × 448"), ("DeiT-tiny", "frozen, CytoFM-distilled"),
        ("Cross-attention", "35 atom queries"), ("VSA reasoning", "4 stages, no parameters"),
        ("Paris report", "structured fields")]),
    ("Q-Former path", ["ROUGE-L 0.483", "METEOR 0.570"], [
        ("Image", "448 × 448"), ("DeiT-tiny", "frozen, MedSigLIP-distilled"),
        ("Q-Former", "32 queries, 6 layers"), ("SmolLM2", "134.6M decoder"),
        ("Report text", "generated")]),
]
PIPELINE_ALT = ("Two report pipelines. VSA path, the deployed one: 448 by 448 image, frozen "
                "CytoFM-distilled DeiT-tiny, cross-attention decoder with 35 atom queries, "
                "4-stage parameter-free VSA reasoning, structured Paris System report; ROUGE-L 0.640, "
                "BERTScore 0.928. Q-Former path: image, frozen MedSigLIP-distilled DeiT-tiny, "
                "Q-Former with 32 queries and 6 layers, 134.6M SmolLM2 decoder, generated report "
                "text; ROUGE-L 0.483, METEOR 0.570.")
STEP = 0.7  # seconds each stage stays lit


def pipelines(size: str, t: Theme) -> str:
    W = WIDTHS[size]
    c = Canvas(W)
    n = len(LANES[0][2])
    cycle = STEP * (n + 1)
    motion(c, f".lit{{opacity:0;animation:lit {cycle:.1f}s linear infinite}}"
              f"@keyframes lit{{0%{{opacity:1}}{100 / (n + 1):.1f}%{{opacity:1}}"
              f"{100 / (n + 1) + 4:.1f}%,100%{{opacity:0}}}}")

    def glow(x, y, w, h, k):
        c.add(f'<rect class="lit motion" style="animation-delay:{k * STEP:.1f}s" '
              f'x="{num(x + .5)}" y="{num(y + .5)}" width="{num(w - 1)}" height="{num(h - 1)}" '
              f'rx="10" fill="{t.signal}" fill-opacity=".1" stroke="{t.signal}" stroke-width="2"/>')

    if size == "wide":
        gap, h = 24, 66
        w = (W - (n - 1) * gap) / n
        y = 0.0
        for title, results, stages in LANES:
            y += 14
            c.text(0, y, title, 13, t.ink, "bold")
            c.text(W, y, " · ".join(results), 12, t.signal, "mono", anchor="end")
            y += 12
            for k, (name, sub) in enumerate(stages):
                x = k * (w + gap)
                node(c, x, y, w, h, name, sub, t,
                     stroke=t.primary if k in (1, n - 1) else None)
                glow(x, y, w, h, k)
                if k:
                    arrow(c, x - gap + 4, y + h / 2, x - 4, y + h / 2, t)
            y += h + 26
        c.height = y - 24
    else:
        gap, h, colgap = 22, 58, 16
        w = (W - colgap) / 2
        bottom = 0.0
        for j, (title, results, stages) in enumerate(LANES):
            x = j * (w + colgap)
            c.text(x, 14, title.split(" · ")[0], 12.5, t.ink, "bold")
            y = 26
            for k, (name, sub) in enumerate(stages):
                node(c, x, y, w, h, name, sub, t, title_px=12.5, sub_px=10.5,
                     stroke=t.primary if k in (1, n - 1) else None)
                glow(x, y, w, h, k)
                if k:
                    arrow(c, x + w / 2, y - gap + 4, x + w / 2, y - 4, t)
                y += h + gap
            y -= gap - 18
            for line in results:
                c.text(x + w / 2, y, line, 11.5, t.signal, "mono", anchor="middle")
                y += 16
            bottom = max(bottom, y)
        c.height = bottom - 8
    return c.render(PIPELINE_ALT)


# --- results -----------------------------------------------------------------

RESULTS = [("MedSigLIP baseline", 0.604, 0.913), ("V1 Simple", 0.578, 0.909),
           ("V2 Cross-Attn", 0.616, 0.909), ("Phase 2 VSA", 0.640, 0.928),
           ("SmolVLM MLP", 0.168, 0.821), ("Q-Former Greedy", 0.426, 0.882),
           ("Q-Former V2", 0.483, 0.890)]
RESULTS_ALT = ("ROUGE-L on 639 validation reports, higher is better. " + "; ".join(
    f"{m} {r:.3f} (BERTScore {b:.3f})" for m, r, b in RESULTS) +
    ". Phase 2 VSA scores highest.")


def results(size: str, t: Theme) -> str:
    W = WIDTHS[size]
    c = Canvas(W)
    stacked = size == "narrow"
    lw = 0 if stacked else (150 if size == "wide" else 122)
    rw = 0 if stacked else 92
    bar_w = W - lw - rw - 48
    css = []
    y = 12.0
    c.text(lw, y, "ROUGE-L (0 to 1, higher is better)", 11, t.muted)
    if rw:
        c.text(W, y, "BERTScore", 11, t.muted, anchor="end")
    y += 16
    for tick in (0.25, 0.5, 0.75, 1.0):
        tx = lw + bar_w * tick
        c.text(tx, y, f"{tick:g}", 10, t.muted, "mono", anchor="middle")
    y += 10
    top = y
    grid_at = len(c.parts)  # gridlines go behind the bars
    row_h = 30 if stacked else 26
    for i, (model, rouge, bert) in enumerate(RESULTS):
        best = model == "Phase 2 VSA"
        if stacked:
            c.text(0, y + 12, model, 12, t.ink, "bold" if best else "text")
            c.text(W, y + 12, f"BERTScore {bert:.3f}", 10.5, t.muted, "mono", anchor="end")
            by = y + 18
        else:
            c.text(0, y + 16, model, 12.5, t.ink, "bold" if best else "text")
            c.text(W, y + 16, f"{bert:.3f}", 12, t.muted, "mono", anchor="end")
            by = y + 6
        colour = t.signal if best else (t.primary if model == "Q-Former V2" else t.tint(t.primary, 0.45))
        bl = bar_w * rouge
        c.rect(lw, by, bl, 12, colour, r=3, extra=f' class="grow g{i}"')
        c.text(lw + bl + 6, by + 10.5, f"{rouge:.3f}", 11.5, t.ink, "mono")
        css.append(f".g{i}{{animation:g 1s {i * 0.08:.2f}s ease-out both}}")
        y += row_h + (14 if stacked else 0)
    for tick in (0.25, 0.5, 0.75, 1.0):
        tx = lw + bar_w * tick
        c.parts.insert(grid_at, f'<path d="M{num(tx)} {num(top)}V{num(y)}" '
                                f'stroke="{t.rule}" stroke-dasharray="2 3"/>')
    motion(c, "@keyframes g{from{transform:scaleX(0)}}" + "".join(css))
    c.height = y + 2
    return c.render(RESULTS_ALT)


IMAGES = [
    Image("hero", HERO_ALT, hero),
    Image("glance", GLANCE_ALT, glance),
    Image("distillation", DISTILL_ALT, distill),
    Image("pipelines", PIPELINE_ALT, pipelines),
    Image("results", RESULTS_ALT, results),
]


def main() -> None:
    repo = Path(sys.argv[1]).resolve()
    changed = write(repo / BASE, IMAGES)
    print(f"{len(IMAGES) * 6} images in {repo / BASE}, {changed} changed")
    for img in IMAGES:
        print(f"\n<!-- {img.name} -->\n{picture(img, BASE)}")


if __name__ == "__main__":
    main()
