"""README art for mahadevanil/can-intrusion-detection.

    python scripts/repo_art/can_ids.py <path to the can-intrusion-detection clone>

Writes docs/readme/*.svg in that repo and prints the <picture> blocks.
Facts about the attacks come from the HCRL Car-Hacking dataset page; no
result numbers appear until the project has measured them.
"""

import random
import sys
from pathlib import Path

from art import (Canvas, Image, Theme, arrow, chips, measure, motion, node, num,
                 picture, tiles, wrap_text, write)
from profilekit.layout import WIDTHS

BASE = "docs/readme"
MU = "μ"   # the font has Greek mu, not the micro sign
LOOP = 6        # seconds for one frame to cross the hero bus


# --- hero: frames on a bus, one injected, the detector flags it -------------

HERO_ALT = ("CAN bus intrusion detection: detects injected frames on a car's CAN bus, "
            "small and fast enough to run in the vehicle. Animation: frames from the "
            "engine, gearbox, ABS and dashboard ECUs travel along the bus; an attacker "
            "on the OBD-II port injects a frame with ID 000, and the detector flags it.")

NODES = [("Engine", "316"), ("Gearbox", "43F"), ("ABS", "18F"), ("Dashboard", "260")]


def hero(size: str, t: Theme) -> str:
    W = WIDTHS[size]
    c = Canvas(W)
    title_px = {"wide": 38, "mid": 32, "narrow": 28}[size]
    sub_px = {"wide": 16, "mid": 15, "narrow": 14}[size]
    y = 0.0
    for i, line in enumerate(wrap_text("CAN bus intrusion detection", W,
                                       lambda s: measure(s, title_px, "bold"))):
        y += title_px if i == 0 else title_px + 6
        c.text(0, y, line, title_px, t.ink, "bold", tracking=-0.01)
    sub = "Finding injected frames on a car's network, fast enough to run in the car"
    for line in wrap_text(sub, W, lambda s: measure(s, sub_px)):
        y += sub_px + 9
        c.text(0, y, line, sub_px, t.muted)
    y = chips(c, y + 18, ["HCRL Car-Hacking data", "Learned from normal driving",
                          f"Per-frame budget 250 {MU}s"], t)

    nodes = NODES if size != "narrow" else NODES[:3]
    nw, nh = (112, 40) if size == "wide" else (96, 38)
    top = y + 28
    bus = top + nh + 34
    span = W - nw          # ECUs spread across the width
    xs = [i * span / (len(nodes) - 1) for i in range(len(nodes))]
    for (name, cid), x in zip(nodes, xs):
        node(c, x, top, nw, nh, name, f"ID {cid}", t, title_px=12, sub_px=10.5)
        c.line(x + nw / 2, top + nh, x + nw / 2, bus - 4, t.rule, 1.3)

    # the bus: two wires, CAN-H and CAN-L
    for dy in (-4, 4):
        c.line(0, bus + dy, W, bus + dy, t.muted, 1.4)
    c.text(0, bus - 10, "CAN-H", 9.5, t.muted, "mono")
    c.text(0, bus + 20, "CAN-L", 9.5, t.muted, "mono")

    low = bus + 34
    ax, dx = W * 0.16, W - nw - W * 0.06
    node(c, ax, low, nw, nh, "OBD-II port", "attacker", t, stroke=t.turmeric, title_px=12, sub_px=10.5)
    node(c, dx, low, nw, nh, "Detector", "this project", t, stroke=t.iris, title_px=12, sub_px=10.5)
    for x, col in ((ax, t.turmeric), (dx, t.iris)):
        c.line(x + nw / 2, bus + 4, x + nw / 2, low, col, 1.3)

    # frames riding the bus; frame 0 is the injected one
    fw, fh, n = 34, 16, 6
    start, end = -fw, W
    fa = (ax + nw / 2 - start) / (end - start)       # where the injected frame appears
    fd = (dx + nw / 2 - fw / 2 - start) / (end - start)  # where the detector sees it
    css = [f"@keyframes ride{{from{{transform:translateX({num(start)}px)}}"
           f"to{{transform:translateX({num(end)}px)}}}}",
           f".fr{{animation:ride {LOOP}s linear infinite}}",
           f".inj{{animation:ride {LOOP}s linear infinite,inj {LOOP}s linear infinite}}"
           f"@keyframes inj{{0%,{fa * 100:.1f}%{{opacity:0}}{fa * 100 + 2:.1f}%{{opacity:1}}"
           f"{fd * 100 + 4:.1f}%{{opacity:1}}{fd * 100 + 9:.1f}%,100%{{opacity:0}}}}",
           f".ring{{transform-box:fill-box;transform-origin:center;"
           f"animation:ring {LOOP}s ease-out infinite}}"
           f"@keyframes ring{{0%,{fd * 100:.1f}%{{opacity:0;transform:scale(.9)}}"
           f"{fd * 100 + 2:.1f}%{{opacity:1}}{fd * 100 + 14:.1f}%,100%{{opacity:0;transform:scale(1.25)}}}}"]
    ids = ["000", *[cid for _, cid in nodes], "316", "43F"][:n]
    for k in range(n):
        injected = k == 0
        static_x = W * (0.07 + 0.155 * k)   # where frames sit when motion is off
        col = t.turmeric if injected else t.tint(t.iris, 0.75)
        cls = "inj" if injected else "fr"
        delay = f' style="animation-delay:-{num(k * LOOP / n)}s"' if k else ""
        c.add(f'<g transform="translate({num(static_x)} 0)" class="{cls}"{delay}>'
              f'<rect x="0" y="{num(bus - fh / 2)}" width="{fw}" height="{fh}" rx="4" fill="{col}"/>')
        c.text(fw / 2, bus + 3.6, ids[k], 9.5, "#ffffff" if injected else t.page, "mono", anchor="middle")
        c.add("</g>")
    c.add(f'<rect class="ring motion" x="{num(dx - 6)}" y="{num(low - 6)}" width="{num(nw + 12)}" '
          f'height="{num(nh + 12)}" rx="14" fill="none" stroke="{t.turmeric}" stroke-width="2"/>')
    c.add(f'<g class="ring motion">')
    c.text(dx + nw + 6 if size == "wide" else dx + nw / 2, low + nh + 20, "flagged", 11.5,
           t.turmeric, "bold", anchor="start" if size == "wide" else "middle")
    c.add("</g>")
    motion(c, "".join(css))
    c.height = low + nh + 26
    return c.render(HERO_ALT)


# --- at a glance --------------------------------------------------------------

GLANCE_ALT = ("At a glance: 5 captures, 4 with attacks and 1 of normal driving; 300 injections "
              "per attack, each 3 to 5 seconds; DoS injects a frame every 0.3 ms; and the "
              "per-frame budget is about 250 microseconds at full load on a 500 kbit/s bus.")


def glance(size: str, t: Theme) -> str:
    c = Canvas(WIDTHS[size])
    items = [("5", "", "captures: 4 attacks + normal driving", False),
             ("300", "", "injections per attack, 3 to 5 s each", False),
             ("0.3", "ms", "between DoS frames during an attack", False),
             ("250", f"{MU}s", "per-frame budget at full bus load", True)]
    c.height = tiles(c, 0, items, {"wide": 4, "mid": 2, "narrow": 2}[size], t)
    return c.render(GLANCE_ALT)


# --- the four attacks as CAN ID over time --------------------------------------

ATTACKS_ALT = ("The four attacks, plotted as CAN ID against time. Normal traffic is a set of "
               "IDs repeating on fixed schedules. DoS floods the bus with ID 000, the highest "
               "priority. Fuzzy injects random IDs with random data. Gear and RPM spoofing "
               "inject frames with a real ID, much faster than that ID is normally sent.")

ATTACKS = [("DoS", "ID 000 every 0.3 ms", "dos"),
           ("Fuzzy", "random ID and data every 0.5 ms", "fuzzy"),
           ("Gear spoofing", "gear ID every 1 ms", "gear"),
           ("RPM spoofing", "RPM ID every 1 ms", "rpm")]
NORMAL_IDS = [(0.18, 9), (0.3, 5), (0.42, 9), (0.55, 13), (0.68, 7), (0.8, 18), (0.9, 25)]
BURST = (0.42, 0.72)


def _strip(c: Canvas, x, y, w, h, kind: str, t: Theme, seed: int) -> None:
    rng = random.Random(seed)
    c.add(f'<rect x="{num(x + .5)}" y="{num(y + .5)}" width="{num(w - 1)}" height="{num(h - 1)}" '
          f'rx="8" fill="none" stroke="{t.rule}"/>')
    c.add(f'<rect x="{num(x + w * BURST[0])}" y="{num(y + 1)}" width="{num(w * (BURST[1] - BURST[0]))}" '
          f'height="{num(h - 2)}" fill="{t.tint(t.turmeric, 0.08)}"/>')
    pad = 11
    ypos = lambda f: y + pad + f * (h - 2 * pad)   # noqa: E731  f = 0 is ID 000, at the top
    dots = []
    for f, every in NORMAL_IDS:     # normal: each ID on its own schedule
        phase = rng.random() * every
        k = phase
        while k < 100:
            dots.append(f'<circle cx="{num(x + pad + k / 100 * (w - 2 * pad))}" cy="{num(ypos(f))}" '
                        f'r="1.7" fill="{t.muted}"/>')
            k += every
    a, b = (x + w * BURST[0], x + w * BURST[1])
    step = {"dos": 2.2, "fuzzy": 3.0, "gear": 3.6, "rpm": 3.6}[kind]
    px = a + 2
    while px < b - 2:
        f = {"dos": 0.0, "fuzzy": rng.random(), "gear": 0.55, "rpm": 0.3}[kind]
        dots.append(f'<circle cx="{num(px)}" cy="{num(ypos(f))}" r="2" fill="{t.turmeric}"/>')
        px += step
    c.add("".join(dots))
    c.add(f'<path class="sweep motion" d="M{num(x + pad)} {num(y + 3)}V{num(y + h - 3)}" '
          f'stroke="{t.iris}" stroke-width="1.5"/>')


def attacks(size: str, t: Theme) -> str:
    W = WIDTHS[size]
    c = Canvas(W)
    stacked = size != "wide"
    lw = 0 if stacked else 196
    sw, sh = W - lw, 54
    y = 0.0
    c.text(lw, 11, "CAN ID (000 = highest priority) against time", 11, t.muted)
    legend_y = 11
    if not stacked:
        lx = W - measure("injected", 11) - 12
        c.add(f'<circle cx="{num(lx)}" cy="{legend_y - 4}" r="3" fill="{t.turmeric}"/>')
        c.text(lx + 7, legend_y, "injected", 11, t.muted)
        lx -= measure("normal", 11) + 24
        c.add(f'<circle cx="{num(lx)}" cy="{legend_y - 4}" r="3" fill="{t.muted}"/>')
        c.text(lx + 7, legend_y, "normal", 11, t.muted)
    y = 24
    for i, (name, what, kind) in enumerate(ATTACKS):
        if stacked:
            c.text(0, y + 12, name, 12.5, t.ink, "bold")
            c.text(W, y + 12, what, 11, t.muted, anchor="end")
            _strip(c, 0, y + 20, sw, sh, kind, t, seed=i)
            y += sh + 34
        else:
            c.text(0, y + sh / 2 - 2, name, 13, t.ink, "bold")
            c.text(0, y + sh / 2 + 15, what, 11, t.muted)
            _strip(c, lw, y, sw, sh, kind, t, seed=i)
            y += sh + 14
    if stacked:
        c.add(f'<circle cx="4" cy="{num(y + 2)}" r="3" fill="{t.muted}"/>')
        c.text(11, y + 6, "normal", 11, t.muted)
        c.add(f'<circle cx="68" cy="{num(y + 2)}" r="3" fill="{t.turmeric}"/>')
        c.text(75, y + 6, "injected (shaded: attack window)", 11, t.muted)
        y += 12
    sweep = sw - 16
    motion(c, f".sweep{{animation:sweep 5s linear infinite}}"
              f"@keyframes sweep{{from{{transform:translateX(0)}}to{{transform:translateX({num(sweep)}px)}}}}")
    c.height = y
    return c.render(ATTACKS_ALT)


# --- how the baseline rule decides --------------------------------------------

RULE_ALT = ("How the baseline rule decides, learning only from normal driving. First: a frame "
            "whose ID never appears in normal driving is flagged. Second: ID 316 normally "
            "arrives every 10 ms; a frame arriving 1 ms after the previous one is sooner "
            "than half the normal gap, so it is flagged.")


def _panel(c: Canvas, x, y, w, h, title: str, t: Theme) -> None:
    c.add(f'<rect x="{num(x + .5)}" y="{num(y + .5)}" width="{num(w - 1)}" height="{num(h - 1)}" '
          f'rx="12" fill="none" stroke="{t.rule}"/>')
    c.text(x + 14, y + 24, title, 13, t.ink, "bold")


def _unknown(c: Canvas, x, y, w, h, t: Theme) -> None:
    _panel(c, x, y, w, h, "1. Never-seen ID", t)
    c.text(x + 14, y + 42, "IDs learned from normal driving:", 11, t.muted)
    cx = x + 14
    for cid in ("18F", "260", "316", "43F", "..."):
        bw = measure(cid, 11, ) + 16
        c.add(f'<rect x="{num(cx)}" y="{num(y + 52)}" width="{num(bw)}" height="20" rx="5" '
              f'fill="none" stroke="{t.iris}"/>')
        c.text(cx + bw / 2, y + 66, cid, 11, t.ink, "mono", anchor="middle")
        cx += bw + 6
    c.text(x + 14, y + 98, "incoming frame:", 11, t.muted)
    fx = x + 14 + measure("incoming frame:", 11) + 10
    c.add(f'<g class="pop"><rect x="{num(fx)}" y="{num(y + 84)}" width="44" height="20" rx="5" '
          f'fill="{t.turmeric}"/>')
    c.text(fx + 22, y + 98, "000", 11, "#ffffff", "mono", anchor="middle")
    c.add("</g>")
    c.text(x + 14, y + h - 16, "not in the list, so flagged", 12, t.turmeric, "bold")


def _too_soon(c: Canvas, x, y, w, h, t: Theme) -> None:
    _panel(c, x, y, w, h, "2. Too soon for its ID", t)
    c.text(x + 14, y + 42, "ID 316 normally every 10 ms:", 11, t.muted)
    line_y = y + 86
    x0, x1 = x + 20, x + w - 20
    c.line(x0, line_y, x1, line_y, t.rule, 1.2)
    period = (x1 - x0 - 10) / 4
    ticks = [x0 + 5 + k * period for k in range(5)]
    for k, tx in enumerate(ticks):
        c.add(f'<rect x="{num(tx - 3)}" y="{num(line_y - 14)}" width="6" height="14" rx="1.5" fill="{t.iris}"/>')
    # gap label between the first two
    c.add(f'<path d="M{num(ticks[0])} {num(line_y + 8)}h{num(period)}" stroke="{t.muted}" '
          f'stroke-dasharray="2 2"/>')
    c.text(ticks[0] + period / 2, line_y + 22, "10 ms", 10.5, t.muted, "mono", anchor="middle")
    ix = ticks[2] + period * 0.1
    c.add(f'<g class="pop"><rect x="{num(ix - 3)}" y="{num(line_y - 14)}" width="6" height="14" '
          f'rx="1.5" fill="{t.turmeric}"/></g>')
    c.text(ix + 6, line_y - 20, "1 ms", 10.5, t.turmeric, "mono")
    c.text(x + 14, y + h - 16, "1 ms < 0.5 × 10 ms, so flagged", 12, t.turmeric, "bold")


def rule(size: str, t: Theme) -> str:
    W = WIDTHS[size]
    c = Canvas(W)
    h = 148
    if size == "wide":
        pw = (W - 20) / 2
        _unknown(c, 0, 0, pw, h, t)
        _too_soon(c, pw + 20, 0, pw, h, t)
        c.height = h
    else:
        _unknown(c, 0, 0, W, h, t)
        _too_soon(c, 0, h + 16, W, h, t)
        c.height = 2 * h + 16
    motion(c, ".pop{transform-box:fill-box;transform-origin:center;animation:pop 3s ease-in-out infinite}"
              "@keyframes pop{0%,100%{transform:scale(1)}50%{transform:scale(1.25)}}")
    return c.render(RULE_ALT)


# --- the plan -----------------------------------------------------------------

PLAN_ALT = ("The pipeline and plan. Week 1: parse the captures. Week 1: timing and payload "
            "features that only look backwards. Weeks 1 and 2: detectors, from the rule baseline "
            "to a 1D-CNN or GRU and an autoencoder trained on normal traffic. Week 3: ONNX "
            "export and INT8 quantisation, measured against the 250 microsecond budget. "
            "Week 1 is in progress.")

STEPS = [("Captures", "5 CAN logs into one table", "week 1"),
         ("Features", "timing and payload, past frames only", "week 1"),
         ("Detectors", "rule, then CNN/GRU and autoencoder", "weeks 1 to 2"),
         ("Edge", f"ONNX, INT8, under 250 {MU}s a frame", "week 3")]
NOW = {0, 1, 2}   # steps being worked on
DONE: set[int] = set()


def plan(size: str, t: Theme) -> str:
    W = WIDTHS[size]
    c = Canvas(W)
    if size == "wide":
        gap, nh = 30, 78
        nw = (W - gap * 3) / 4
        for i, (title, sub, when) in enumerate(STEPS):
            x = i * (nw + gap)
            _step(c, x, 0, nw, nh, title, sub, when, i, t)
            if i:
                arrow(c, x - gap + 5, nh / 2, x - 5, nh / 2, t)
        c.height = nh + 22
    else:
        nh, gap = 58, 26
        for i, (title, sub, when) in enumerate(STEPS):
            y = i * (nh + gap)
            _step(c, 0, y, W, nh, title, sub, when, i, t)
            if i:
                arrow(c, W / 2, y - gap + 4, W / 2, y - 4, t)
        c.height = len(STEPS) * (nh + gap) - gap + 22
    motion(c)
    return c.render(PLAN_ALT)


def _step(c: Canvas, x, y, w, h, title, sub, when, i, t: Theme) -> None:
    done, now = i in DONE, i in NOW
    stroke = t.iris if (done or now) else t.rule
    if now:
        c.add(f'<rect x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{num(h)}" rx="10" '
              f'fill="{t.tint(t.iris, 0.1)}"/>')
    node(c, x, y, w, h, title, sub, t, stroke=stroke, title_px=13, sub_px=11)
    label = when + (" · done" if done else " · now" if now else "")
    c.text(x + w / 2 if w < 300 else x + 12, y + h + 16, label, 10.5,
           t.iris if (done or now) else t.muted, "mono", anchor="middle" if w < 300 else "start")


IMAGES = [
    Image("hero", HERO_ALT, hero),
    Image("glance", GLANCE_ALT, glance),
    Image("attacks", ATTACKS_ALT, attacks),
    Image("rule", RULE_ALT, rule),
    Image("plan", PLAN_ALT, plan),
]


def main() -> None:
    repo = Path(sys.argv[1]).resolve()
    changed = write(repo / BASE, IMAGES)
    print(f"{len(IMAGES) * 6} images in {repo / BASE}, {changed} changed")
    for img in IMAGES:
        print(f"\n<!-- {img.name} -->\n{picture(img, BASE)}")


if __name__ == "__main__":
    main()
