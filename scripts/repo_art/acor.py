"""README art for mahadevanil/acor.

    python scripts/repo_art/acor.py <path to the acor clone>

Writes docs/readme/*.svg in that repo and prints the <picture> blocks.
Every number comes from the repo's PROGRESS.md and results/ files, which
the first-evaluation presentation also uses. The pilot is preliminary
(20 bugs, one greedy attempt per context) and every chart says so.
"""

import math
import sys
from pathlib import Path

from art import (Canvas, Image, Theme, arrow, chips, measure, motion, node, num,
                 picture, tiles, wrap_text, write)
from profilekit.layout import WIDTHS

BASE = "docs/readme"
PILOT_NOTE = "Preliminary pilot: 20 BugsInPy bugs, one greedy patch per context."

# Tier cost, experiment 3 (results/tier_cost_summary.json): median lexical tokens, 5,023 functions.
TIER_COST = [("C0", 66), ("C1", 80), ("C2", 135), ("Whole file", 10469)]
# Pilot (results/pilot_results.jsonl, pilot_review.jsonl): per context, of 20 bugs.
PILOT = [("C0", 5, 3, 3515), ("C1", 5, 3, 3755), ("C2", 7, 3, 5935), ("Whole file", 6, 4, 27211)]
# Tokens to reach the same 7 plausible fixes (PROGRESS.md, 2026-11-01).
SAVINGS = [("Cheapest working tier per bug", 11152), ("C0, then C2", 25762),
           ("C0, then C1, then C2", 35307), ("C0, C1, C2, then whole file", 114394)]


# --- hero: the router picks a start tier; the tests decide ---------------------

HERO_ALT = ("ACOR: Adaptive Context Optimization for LLM-based multi-language code defect "
            "repair. M.Tech thesis at CUSAT, for Python and Java. Animation: four nested "
            "context tiers, from C0 (the buggy function and its error) to C3 (code from other "
            "files). Starting from C0, each patch that fails its tests makes ACOR add the next "
            "tier: C0, C1 and C2 fail, and the C3 patch passes.")

TIERS = [("C0", "buggy function + error"), ("C1", "+ signatures of what it calls"),
         ("C2", "+ their bodies + failing test"), ("C3", "+ code from other files")]
START, PASS = 0, 3   # tiers tried: C0, C1 and C2 fail, C3 passes
STEPS = PASS - START + 1
SLOT = 100 / STEPS   # % of the loop per attempt
LOOP = 3 * STEPS     # seconds


def hero(size: str, t: Theme) -> str:
    W = WIDTHS[size]
    c = Canvas(W)
    title_px = {"wide": 38, "mid": 32, "narrow": 30}[size]
    sub_px = {"wide": 16, "mid": 15, "narrow": 14}[size]
    y = title_px
    c.text(0, y, "ACOR", title_px, t.ink, "bold", tracking=-0.01)
    sub = "Adaptive context for LLM bug repair: give the model only as much code as the bug needs"
    for line in wrap_text(sub, W, lambda s: measure(s, sub_px)):
        y += sub_px + 9
        c.text(0, y, line, sub_px, t.muted)
    y = chips(c, y + 18, ["M.Tech thesis · CUSAT", "Python and Java", "Qwen2.5-Coder-7B on Kaggle"], t)

    wide = size == "wide"
    area = W * 0.6 if wide else W
    row, bar_h = 30, 14
    top = y + 34
    c.text(0, top - 12, "context tiers, each containing the one before", 11, t.muted)
    desc_w = max(measure(d, 11.5) for _, d in TIERS)
    tag_w = 46
    room = area - tag_w - desc_w - 14
    css, ends = [], []
    for k, (name, desc) in enumerate(TIERS):
        ry = top + k * row
        chosen = k == START
        if chosen:
            c.add(f'<path d="M0 {num(ry + 2)}l8 5l-8 5z" fill="{t.turmeric}"/>')
        c.text(14, ry + 11.5, name, 12, t.turmeric if chosen else t.ink, "mono")
        bw = room * (0.32 + 0.68 * k / (len(TIERS) - 1))
        bx = tag_w
        if START <= k <= PASS:
            i = k - START
            c.rect(bx, ry, bw, bar_h, t.tint(t.iris, 0.3), r=3)
            on = k == PASS
            c.rect(bx, ry, bw, bar_h, t.iris, r=3, extra=f' class="h{i}"' + ("" if on else ' opacity="0"'))
            a = i * SLOT
            hold = 99 if on else a + SLOT * .92
            css.append(f".h{i}{{animation:h{i} {LOOP}s linear infinite}}@keyframes h{i}{{0%,{a + .5:.1f}%{{opacity:0}}"
                       f"{a + 1.5:.1f}%,{hold:.1f}%{{opacity:1}}{hold + .8:.1f}%,100%{{opacity:0}}}}")
            ends.append((bx + bw, ry + bar_h / 2))
        else:
            c.add(f'<rect x="{num(bx + .5)}" y="{num(ry + .5)}" width="{num(bw - 1)}" height="{bar_h - 1}" '
                  f'rx="3" fill="none" stroke="{t.rule}" stroke-dasharray="4 3"/>')
        _code_lines(c, bx, ry, bw, t)
        c.text(bx + bw + 10, ry + 11, desc, 11.5, t.ink if START <= k <= PASS else t.muted)
    c.add(f'<path d="M0 {num(top + len(TIERS) * row - 3)}l7 4.5l-7 4.5z" fill="{t.turmeric}"/>')
    c.text(12, top + len(TIERS) * row + 5, "the router's pick, made before the first LLM call", 10.5, t.muted)
    tiers_bottom = top + len(TIERS) * row + 10

    # LLM and tests: to the right on wide, below on mid and narrow
    bw_, bh = 64, 34
    if wide:
        bx, by = W * 0.68, top + (len(TIERS) * row - bh) / 2 - 6
        rx = W - 60
    else:
        by = tiers_bottom + 26
        bx, rx = W * 0.22, W * 0.62
    node(c, bx, by, bw_, bh, "LLM", "", t, stroke=t.iris)
    if not wide:
        arrow(c, bx + bw_ / 2, tiers_bottom + 2, bx + bw_ / 2, by - 4, t)
    cy = by + bh / 2
    arrow(c, bx + bw_ + 6, cy, rx - 26, cy, t)
    r = 18
    cx = rx
    c.add(f'<circle cx="{num(cx)}" cy="{num(cy)}" r="{r}" fill="none" stroke="{t.rule}" stroke-width="1.5"/>')
    c.add(f'<path class="fail" opacity="0" d="M{num(cx - 7)} {num(cy - 7)}l14 14m0 -14l-14 14" stroke="{t.muted}" '
          f'stroke-width="2.6" stroke-linecap="round"/>')
    c.add(f'<path class="pass" d="M{num(cx - 8.5)} {num(cy)}l6 6l11 -12" fill="none" stroke="{t.turmeric}" '
          f'stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>')
    c.text(cx, cy + r + 16, "tests", 11, t.muted, anchor="middle")
    # the LLM pulses as each prompt arrives, and a patch travels to the tests
    pulse = "".join(f"{i * SLOT + SLOT * .38:.1f}%{{opacity:0;transform:scale(.9)}}"
                    f"{i * SLOT + SLOT * .41:.1f}%{{opacity:1}}{i * SLOT + SLOT * .5:.1f}%{{opacity:0;transform:scale(1.25)}}"
                    for i in range(STEPS))
    c.add(f'<rect class="lp motion" x="{num(bx - 5)}" y="{num(by - 5)}" width="{bw_ + 10}" height="{bh + 10}" '
          f'rx="14" fill="none" stroke="{t.iris}" stroke-width="2"/>')
    css.append(f".lp{{transform-box:fill-box;transform-origin:center;animation:lp {LOOP}s ease-out infinite}}"
               f"@keyframes lp{{0%{{opacity:0}}{pulse}100%{{opacity:0}}}}")
    run = (cx - r - 8) - (bx + bw_ + 6) - 10
    for i in range(STEPS):
        a = i * SLOT
        c.add(f'<g class="q{i} motion" opacity="0"><rect x="{num(bx + bw_ + 6)}" y="{num(cy - 5)}" width="10" height="10" '
              f'rx="2.5" fill="{t.turmeric}"/></g>')
        css.append(f".q{i}{{animation:q{i} {LOOP}s ease-in-out infinite}}@keyframes q{i}{{0%,{a + SLOT * .42:.1f}%"
                   f"{{opacity:0;transform:translateX(0)}}{a + SLOT * .44:.1f}%{{opacity:1}}{a + SLOT * .5:.1f}%"
                   f"{{opacity:1;transform:translateX({num(run)}px)}}{a + SLOT * .52:.1f}%,100%{{opacity:0;"
                   f"transform:translateX({num(run)}px)}}}}")
    # cost meter: tokens spent so far, growing with every attempt
    sizes = [0.32 + 0.68 * k / (len(TIERS) - 1) for k in range(START, PASS + 1)]
    cum = [sum(sizes[:i + 1]) / sum(sizes) for i in range(STEPS)]
    if wide:
        mx, mw, my = bx, W - bx, top + 4
        c.text(mx, top - 12, "tokens spent so far", 11, t.muted)
    else:
        mx, my = 96, cy + r + 34
        mw = W - mx
        c.text(0, my + 7.5, "tokens spent", 11, t.muted)
    c.rect(mx, my, mw, 8, t.empty, r=4)
    steps_css = "".join(f"{i * SLOT + SLOT * .4:.1f}%{{transform:scaleX({cum[i - 1] if i else 0:.3f})}}"
                        f"{i * SLOT + SLOT * .46:.1f}%{{transform:scaleX({cum[i]:.3f})}}" for i in range(STEPS))
    c.rect(mx, my, mw, 8, t.iris, r=4, extra=' class="cost"')
    css.append(f".cost{{transform-box:fill-box;transform-origin:left center;animation:cost {LOOP}s linear infinite}}"
               f"@keyframes cost{{0%{{transform:scaleX(0)}}{steps_css}99%{{transform:scaleX(1)}}100%{{transform:scaleX(0)}}}}")
    # the loop back: failing tests add the next tier
    if wide:
        # under the LLM and back left to the tiers
        ly = cy + r + 30
        lx1 = area + 2
        c.add(f'<path class="flow" d="M{num(cx)} {num(cy + r + 22)}V{num(ly)}H{num(lx1 + 6)}" fill="none" '
              f'stroke="{t.turmeric}" stroke-width="1.4" stroke-dasharray="4 4"/>'
              f'<path d="M{num(lx1)} {num(ly)}l7 -4.5v9z" fill="{t.turmeric}"/>')
        c.text((cx + lx1) / 2, ly - 6, "fail: add the next tier", 11, t.turmeric, anchor="middle")
        bottom = ly + 6
    else:
        # out to the right and up into the tier list
        ex = W - 6
        up = tiers_bottom - 14
        c.add(f'<path class="flow" d="M{num(cx + r + 3)} {num(cy)}H{num(ex)}V{num(up + 6)}" fill="none" '
              f'stroke="{t.turmeric}" stroke-width="1.4" stroke-dasharray="4 4"/>'
              f'<path d="M{num(ex)} {num(up)}l-4.5 7h9z" fill="{t.turmeric}"/>')
        c.text(ex - 8, cy - 6, "fail: next tier", 11, t.turmeric, anchor="end")
        bottom = my + 12

    for i, (ex, ey) in enumerate(ends):
        a = i * SLOT
        dx, dy = bx - 8 - (ex + 13), cy - ey
        c.add(f'<g class="p{i} motion" opacity="0"><rect x="{num(ex + 2)}" y="{num(ey - 7)}" width="11" height="14" '
              f'rx="2" fill="{t.page}" stroke="{t.iris}" stroke-width="1.3"/>'
              f'<path d="M{num(ex + 4.5)} {num(ey - 3)}h6M{num(ex + 4.5)} {num(ey)}h4M{num(ex + 4.5)} {num(ey + 3)}h5" '
              f'stroke="{t.iris}" stroke-width="1.2"/></g>')
        css.append(f".p{i}{{animation:p{i} {LOOP}s ease-in-out infinite}}@keyframes p{i}{{0%,{a + SLOT * .04:.1f}%"
                   f"{{opacity:0;transform:translate(0,0)}}{a + SLOT * .1:.1f}%{{opacity:1}}{a + SLOT * .4:.1f}%{{opacity:1;"
                   f"transform:translate({num(dx)}px,{num(dy)}px)}}{a + SLOT * .44:.1f}%,100%{{opacity:0;"
                   f"transform:translate({num(dx)}px,{num(dy)}px)}}}}")
    # the result shows in the second half of each attempt: a cross for every tier but the last
    fails = "".join(f"{i * SLOT + SLOT * .48:.1f}%{{opacity:0}}{i * SLOT + SLOT * .52:.1f}%,"
                    f"{i * SLOT + SLOT * .9:.1f}%{{opacity:1}}{i * SLOT + SLOT * .94:.1f}%{{opacity:0}}"
                    for i in range(STEPS - 1))
    last = (STEPS - 1) * SLOT
    css.append(f".fail{{animation:fail {LOOP}s linear infinite}}@keyframes fail{{0%{{opacity:0}}{fails}"
               f"100%{{opacity:0}}}}"
               f".pass{{animation:pass {LOOP}s linear infinite}}@keyframes pass{{0%,{last + SLOT * .48:.1f}%"
               f"{{opacity:0}}{last + SLOT * .52:.1f}%,99%{{opacity:1}}100%{{opacity:0}}}}")
    motion(c, "".join(css))
    c.height = max(bottom, tiers_bottom) + 4
    return c.render(HERO_ALT)


def _code_lines(c: Canvas, x, y, w, t: Theme) -> None:
    """Faint code-line marks inside a tier bar, so each tier reads as code."""
    marks = []
    for row, segs in ((4.2, ((0, .22), (.27, .14), (.45, .26))), (8.6, ((.06, .18), (.3, .3), (.66, .2)))):
        for start, length in segs:
            sx, sw = x + 5 + start * (w - 10), length * (w - 10)
            if sx + sw <= x + w - 4:
                marks.append(f"M{num(sx)} {num(y + row)}h{num(sw)}")
    c.add(f'<path d="{"".join(marks)}" stroke="{t.page}" stroke-width="1.6" stroke-linecap="round" opacity=".45"/>')


# --- at a glance --------------------------------------------------------------

GLANCE_ALT = ("At a glance: context extraction finds 89.4% of in-file dependencies; 52 real "
              "BugsInPy bugs reproduced; 80 pilot patches generated and tested; and starting "
              "each bug at its cheapest working tier used about 90% fewer tokens in the pilot.")


def glance(size: str, t: Theme) -> str:
    c = Canvas(WIDTHS[size])
    items = [("89.4", "%", "of in-file dependencies found by MSCE", False),
             ("52", "", "real BugsInPy bugs reproduced", False),
             ("80", "", "pilot patches generated and tested", False),
             ("~90", "%", "fewer tokens at the cheapest working tier (pilot)", True)]
    c.height = tiles(c, 0, items, {"wide": 4, "mid": 2, "narrow": 2}[size], t)
    return c.render(GLANCE_ALT)


# --- architecture ---------------------------------------------------------------

ARCH_ALT = ("Architecture. Input: a buggy program and a failing test. MSCE builds nested context "
            "tiers C0 to C3 with Tree-sitter. DCRR, the router, picks the cheapest starting tier "
            "from failure signals, with no LLM call. TBP packs the tier into a token budget. "
            "The LLM writes a patch. PVF runs the tests: a pass stops, a failure goes back to "
            "TBP with the next tier.")

STAGES = [("MSCE", "build context tiers C0–C3"), ("DCRR", "router picks the start tier"),
          ("TBP", "pack into a token budget"), ("LLM", "write a patch"),
          ("PVF", "run the tests")]
ARCH_LOOP = 8   # seconds


def arch(size: str, t: Theme) -> str:
    W = WIDTHS[size]
    c = Canvas(W)
    n = len(STAGES)
    # visit order: MSCE DCRR TBP LLM PVF(fail) TBP LLM PVF(pass)
    order = [0, 1, 2, 3, 4, 2, 3, 4]
    slot = 100 / len(order)
    css = []
    boxes = []
    c.text(0, 12, "in: buggy program + failing test", 11, t.muted)
    c.text(W, 12, "out: plausible patch", 11, t.muted, anchor="end")
    if size == "wide":
        gap, nh = 26, 64
        nw = (W - gap * (n - 1)) / n
        top = 26
        for i in range(n):
            boxes.append((i * (nw + gap), top, nw, nh))
    else:
        nh, gap = 50, 22
        nw = W - 46
        top = 26
        for i in range(n):
            boxes.append((0, top + i * (nh + gap), nw, nh))
    for i, ((x, y, w, h), (title, sub)) in enumerate(zip(boxes, STAGES)):
        visits = [j for j, s in enumerate(order) if s == i]
        frames = "".join(f"{j * slot:.1f}%{{opacity:0}}{j * slot + 1:.1f}%,{(j + 1) * slot - 1:.1f}%{{opacity:1}}"
                         f"{(j + 1) * slot:.1f}%{{opacity:0}}" for j in visits)
        c.add(f'<rect class="n{i} motion" x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{num(h)}" rx="10" '
              f'fill="{t.tint(t.iris, 0.14)}" opacity="0"/>')
        css.append(f".n{i}{{animation:n{i} {ARCH_LOOP}s linear infinite}}@keyframes n{i}{{0%{{opacity:0}}{frames}"
                   f"100%{{opacity:0}}}}")
        stroke = t.turmeric if title == "DCRR" else (t.iris if title == "PVF" else None)
        node(c, x, y, w, h, title, sub, t, stroke=stroke)
        c.add(f'<circle cx="{num(x + 15)}" cy="{num(y + 15)}" r="9" fill="{stroke or t.iris}"/>')
        c.text(x + 15, y + 18.6, str(i + 1), 10, "#ffffff", "bold", anchor="middle")
    for (x1, y1, w1, h1), (x2, y2, w2, h2) in zip(boxes, boxes[1:]):
        if size == "wide":
            arrow(c, x1 + w1 + 4, y1 + h1 / 2, x2 - 4, y2 + h2 / 2, t)
        else:
            arrow(c, x1 + w1 / 2, y1 + h1 + 3, x2 + w2 / 2, y2 - 3, t)
    # the escalation loop: PVF back to TBP
    px, py, pw, ph = boxes[4]
    tx, ty, tw, th = boxes[2]
    if size == "wide":
        ly = py + ph + 26
        c.add(f'<path class="flow" d="M{num(px + pw / 2)} {num(py + ph + 3)}V{num(ly)}H{num(tx + tw / 2)}'
              f'V{num(ty + th + 9)}" fill="none" stroke="{t.turmeric}" stroke-width="1.5" stroke-dasharray="4 4"/>'
              f'<path d="M{num(tx + tw / 2)} {num(ty + th + 3)}l-4.5 7h9z" fill="{t.turmeric}"/>')
        c.text((px + tx + tw) / 2 + pw / 4 - tw / 4, ly - 6, "fail: next tier", 11, t.turmeric, anchor="middle")
        c.height = ly + 4
    else:
        lx = W - 14
        c.add(f'<path class="flow" d="M{num(px + pw + 3)} {num(py + ph / 2)}H{num(lx)}V{num(ty + th / 2)}'
              f'H{num(tx + tw + 9)}" fill="none" stroke="{t.turmeric}" stroke-width="1.5" stroke-dasharray="4 4"/>'
              f'<path d="M{num(tx + tw + 3)} {num(ty + th / 2)}l7 -4.5v9z" fill="{t.turmeric}"/>')
        c.text(lx - 4, (py + ty + th) / 2 + 4, "fail", 11, t.turmeric, anchor="end")
        c.height = py + ph + 2
    motion(c, "".join(css))
    return c.render(ARCH_ALT)


# --- horizontal bar chart shared by tier cost and savings ----------------------

def hbars(c: Canvas, y: float, rows: list, t: Theme, log: bool, ticks: list,
          fmt=lambda v: f"{v:,}", colours=None) -> float:
    W = c.width
    stacked = W < 450
    lw = 0 if stacked else max(measure(r[0], 12) for r in rows) + 16
    vw = 64
    bar_w = W - lw - vw
    lo, hi = ticks[0], ticks[-1]

    def pos(v):
        if log:
            return bar_w * (math.log10(max(v, lo)) - math.log10(lo)) / (math.log10(hi) - math.log10(lo))
        return bar_w * v / hi

    for j, tk in enumerate(ticks):
        first = j == 0 and lw == 0
        c.text(lw + pos(tk), y, fmt(tk) if not log else _short(tk), 10, t.muted, "mono",
               anchor="start" if first else "middle")
    y += 10
    top = y
    grid_at = len(c.parts)
    row_h = 40 if stacked else 28
    for i, (label, v) in enumerate(rows):
        if stacked:
            c.text(0, y + 12, label, 12, t.ink)
            by = y + 18
        else:
            c.text(0, y + 15, label, 12, t.ink)
            by = y + 5
        bl = max(pos(v), 3)
        col = (colours or [t.iris] * len(rows))[i]
        c.rect(lw, by, bl, 13, col, r=3, extra=f' class="grow g{i}"')
        c.text(lw + bl + 6, by + 11, fmt(v), 11.5, t.ink, "mono")
        y += row_h
    for tk in ticks:
        x = lw + pos(tk)
        c.parts.insert(grid_at, f'<path d="M{num(x)} {num(top)}V{num(y)}" stroke="{t.rule}" stroke-dasharray="2 3"/>')
    motion(c, "@keyframes g{from{transform:scaleX(0)}}"
              + "".join(f".g{i}{{animation:g 1s {i * 0.1:.1f}s ease-out both}}" for i in range(len(rows))))
    return y


def _short(v: int) -> str:
    return f"{v // 1000}k" if v >= 1000 else str(v)


TIERCOST_ALT = ("Phase 1: median prompt tokens per tier over 5,023 functions of the Python 3.13 "
                "standard library, on a log scale. C0 66, C1 80, C2 135, whole file 10,469. "
                "Always using C2 costs 4.2 times always using C0; the whole file costs 106 times.")


def tiercost(size: str, t: Theme) -> str:
    c = Canvas(WIDTHS[size])
    c.text(0, 12, "Median tokens per prompt, log scale (5,023 functions)", 11, t.muted)
    y = hbars(c, 30, TIER_COST, t, log=True, ticks=[10, 100, 1000, 10000, 100000])
    for line in wrap_text("Lexical token counts. 30% of functions call nothing else in their file, "
                          "so for them C0, C1 and C2 are the same.", c.width, lambda s: measure(s, 11)):
        y += 15
        c.text(0, y, line, 11, t.muted)
    c.height = y + 4
    return c.render(TIERCOST_ALT)


SAVINGS_ALT = ("Pilot: tokens needed to reach the same 7 plausible fixes. Starting each bug at its "
               "cheapest working tier: 11,152. C0 then C2: 25,762. C0, C1, C2 in turn: 35,307. "
               "C0, C1, C2 then the whole file: 114,394. " + PILOT_NOTE)


def savings(size: str, t: Theme) -> str:
    c = Canvas(WIDTHS[size])
    c.text(0, 12, "Tokens to reach the same 7 plausible fixes", 11, t.muted)
    colours = [t.iris] + [t.tint(t.iris, 0.45)] * 3
    y = hbars(c, 30, SAVINGS, t, log=False, ticks=[0, 40000, 80000, 120000],
              fmt=lambda v: f"{v:,}" if v < 40000 or v % 40000 else _short(v), colours=colours)
    for line in wrap_text("The top bar is what a perfect router would pay: the target for DCRR. " + PILOT_NOTE,
                          c.width, lambda s: measure(s, 11)):
        y += 15
        c.text(0, y, line, 11, t.muted)
    c.height = y + 4
    return c.render(SAVINGS_ALT)


# --- pilot: fixes per context, and tokens per correct fix -----------------------

PILOT_ALT = ("Pilot results per context, of 20 bugs. Plausible patches (the failing tests pass): "
             "C0 5, C1 5, C2 7, whole file 6. Correct patches (same as the developer fix and the "
             "whole test file passes): C0 3, C1 3, C2 3, whole file 4. Tokens per correct fix: "
             "C0 3,515, C1 3,755, C2 5,935, whole file 27,211. " + PILOT_NOTE)


def pilot(size: str, t: Theme) -> str:
    W = WIDTHS[size]
    c = Canvas(W)
    side = size == "wide"
    pw = (W - 40) / 2 if side else W
    ch = 150
    _fixes(c, 0, 0, pw, ch, t)
    ox, oy = (pw + 40, 0) if side else (0, ch + 34)
    _per_fix(c, ox, oy, pw, ch, t)
    y = (ch if side else oy + ch) + 6
    for line in wrap_text(PILOT_NOTE, W, lambda s: measure(s, 11)):
        y += 15
        c.text(0, y, line, 11, t.muted)
    c.height = y + 4
    motion(c, "@keyframes v{from{transform:scaleY(0)}}"
              ".vg{transform-box:fill-box;transform-origin:center bottom;animation:v 1s ease-out both}")
    return c.render(PILOT_ALT)


def _fixes(c: Canvas, x, y, w, h, t: Theme) -> None:
    c.text(x, y + 12, "Bugs fixed, of 20", 12, t.ink, "bold")
    lx = x + w
    for label, col in (("correct", t.iris), ("plausible", t.turmeric)):
        lx -= measure(label, 11) + 8
        c.text(lx, y + 12, label, 11, t.muted)
        lx -= 12
        c.add(f'<rect x="{num(lx)}" y="{num(y + 3)}" width="9" height="9" rx="2" fill="{col}"/>')
        lx -= 14
    base = y + h - 18
    plot_h = h - 48
    grp = w / len(PILOT)
    bw = min(18, grp / 4)
    scale = plot_h / 8
    for tick in (0, 4, 8):
        ty = base - tick * scale
        c.add(f'<path d="M{num(x + 18)} {num(ty)}H{num(x + w)}" stroke="{t.rule}" '
              f'stroke-dasharray="{"0" if tick == 0 else "2 3"}"/>')
        c.text(x, ty + 3.5, str(tick), 10, t.muted, "mono")
    for i, (name, plaus, corr, _) in enumerate(PILOT):
        gx = x + 18 + i * (grp - 18 / len(PILOT)) + grp / 2 - bw - 1
        for j, (v, col) in enumerate(((plaus, t.turmeric), (corr, t.iris))):
            bx = gx + j * (bw + 2)
            bh = v * scale
            c.rect(bx, base - bh, bw, bh, col, r=3, extra=f' class="vg" style="animation-delay:{(i * 2 + j) * .06:.2f}s"')
            c.text(bx + bw / 2, base - bh - 4, str(v), 10.5, t.ink, "mono", anchor="middle")
        c.text(gx + bw + 1, base + 14, name, 11, t.ink, anchor="middle")


def _per_fix(c: Canvas, x, y, w, h, t: Theme) -> None:
    c.text(x, y + 12, "Tokens per correct fix", 12, t.ink, "bold")
    base = y + h - 18
    plot_h = h - 48
    grp = (w - 18) / len(PILOT)
    bw = min(30, grp / 2)
    top = 30000
    scale = plot_h / top
    for tick in (0, 15000, 30000):
        ty = base - tick * scale
        c.add(f'<path d="M{num(x + 26)} {num(ty)}H{num(x + w)}" stroke="{t.rule}" '
              f'stroke-dasharray="{"0" if tick == 0 else "2 3"}"/>')
        c.text(x, ty + 3.5, _short(tick), 10, t.muted, "mono")
    for i, (name, _, _, per) in enumerate(PILOT):
        cx = x + 26 + i * grp + grp / 2
        bh = per * scale
        c.rect(cx - bw / 2, base - bh, bw, bh, t.iris, r=3, extra=f' class="vg" style="animation-delay:{i * .1:.1f}s"')
        c.text(cx, base - bh - 4, f"{per:,}", 10.5, t.ink, "mono", anchor="middle")
        c.text(cx, base + 14, name, 11, t.ink, anchor="middle")


IMAGES = [
    Image("hero", HERO_ALT, hero),
    Image("glance", GLANCE_ALT, glance),
    Image("architecture", ARCH_ALT, arch),
    Image("tier-cost", TIERCOST_ALT, tiercost),
    Image("pilot", PILOT_ALT, pilot),
    Image("savings", SAVINGS_ALT, savings),
]


def main() -> None:
    repo = Path(sys.argv[1]).resolve()
    changed = write(repo / BASE, IMAGES)
    print(f"{len(IMAGES) * 6} images in {repo / BASE}, {changed} changed")
    for img in IMAGES:
        print(f"\n<!-- {img.name} -->\n{picture(img, BASE)}")


if __name__ == "__main__":
    main()
