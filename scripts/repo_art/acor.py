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
from profilekit.glyphs import face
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


# --- hero: one bug, step by step: start small, test, add context only on failure ---

HERO_ALT = ("ACOR: Adaptive Context Optimization for LLM-based code defect repair. M.Tech "
            "thesis at CUSAT; Python now, Java next. Animation, an illustration of the method "
            "on one bug, through all four tiers: the router starts at the smallest context tier, "
            "C0 (the buggy function and its error). The patch fails the bug's failing test, so "
            "ACOR adds C1. The C1 patch passes the failing test but breaks another test in the "
            "same file, so it is rejected and ACOR adds C2. The C2 patch still breaks the test "
            "file, so ACOR adds C3, code from other files. The C3 patch passes the failing test "
            "and the whole test file, so it is accepted and ACOR stops. A meter shows prompt "
            "tokens sent so far (148, then 306, then 654) against 1,720 for the whole file; "
            "these sizes are the pilot's median prompt sizes. C3 is planned, and its size is "
            "not measured yet.")

# (tier, what it adds, median prompt tokens in the pilot: results/pilot_contexts.jsonl,
# model tokenizer; C0 148, C2 348 and whole file 1,720 are also in PROGRESS.md 2026-11-01)
HERO_TIERS = [("C0", "the buggy function + its error", 148),
              ("C1", "+ signatures of the functions it uses", 158),
              ("C2", "+ their bodies + the failing test", 348),
              ("C3", "+ code from other files", None)]
WHOLE_FILE = 1720
# What the tests say at each step: (bug's failing test, whole test file); None = not run.
HERO_STEPS = [(False, None), (True, False), (True, False), (True, True)]
HERO_CAPTIONS = [
    "Start small. The router picks C0 before any LLM call. The patch still fails "
    "the bug's test, so ACOR adds C1.",
    "With C1 the bug's test passes, but another test in the same file breaks. "
    "Rejected, so ACOR adds C2.",
    "With C2 the bug's test passes, but the test file still breaks. Rejected, so "
    "ACOR adds C3: code from other files.",
    "With C3 the bug's test and the whole test file pass. The patch is accepted, "
    "and ACOR stops.",
]
HERO_NOTE = ("Illustration of the method on one bug. C0 to C2 token sizes are median prompt "
             "sizes from the pilot (20 BugsInPy bugs); C3 is planned and not measured yet.")
STEP_S, HOLD_S = 4.5, 3.5
LOOP = len(HERO_STEPS) * STEP_S + HOLD_S       # seconds per loop
S = 100 * STEP_S / LOOP                         # % of the loop per step
END = 99.0                                      # last moment before the loop resets


def _show(cls: str, windows, fade: float = .6) -> str:
    """CSS that makes .cls visible (opacity 1) only inside the given % windows."""
    frames = ["0%{opacity:0}"]
    for a, b in windows:
        frames += [f"{a:.2f}%{{opacity:0}}", f"{a + fade:.2f}%{{opacity:1}}",
                   f"{b:.2f}%{{opacity:1}}", f"{min(b + fade, 100):.2f}%{{opacity:0}}"]
    frames.append("100%{opacity:0}")
    return f".{cls}{{animation:{cls} {LOOP}s linear infinite}}@keyframes {cls}{{{''.join(frames)}}}"


def _travel(cls: str, dx: float, dy: float, a: float, b: float) -> str:
    """CSS that fades .cls in at a%, moves it by (dx, dy) until b%, then fades it out."""
    end = f"transform:translate({num(dx)}px,{num(dy)}px)"
    return (f".{cls}{{animation:{cls} {LOOP}s ease-in-out infinite}}@keyframes {cls}{{"
            f"0%,{a:.2f}%{{opacity:0;transform:translate(0,0)}}{a + .6:.2f}%{{opacity:1}}"
            f"{b:.2f}%{{opacity:1;{end}}}{b + .6:.2f}%,100%{{opacity:0;{end}}}}}")


def _mark(c: Canvas, cx: float, cy: float, kind, t: Theme, cls: str = "") -> None:
    """A result badge: tick (pass, cobalt), cross (fail, gold) or dash (not run)."""
    col = {True: t.primary, False: t.signal, None: t.muted}[kind]
    if kind is True:
        glyph = f'<path d="M{num(cx - 4.5)} {num(cy + .2)}l3.2 3.3l6 -6.6" fill="none"'
    elif kind is False:
        glyph = f'<path d="M{num(cx - 3.6)} {num(cy - 3.6)}l7.2 7.2m0 -7.2l-7.2 7.2" fill="none"'
    else:
        glyph = f'<path d="M{num(cx - 3.8)} {num(cy)}h7.6" fill="none"'
    attr = f' class="{cls}"' if cls else ""
    c.add(f'<g{attr}><circle cx="{num(cx)}" cy="{num(cy)}" r="9" fill="{t.tint(col, .16)}"/>'
          f'{glyph} stroke="{col}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></g>')


def hero(size: str, t: Theme) -> str:
    W = WIDTHS[size]
    c = Canvas(W)
    wide = size == "wide"
    title_px = {"wide": 38, "mid": 32, "narrow": 30}[size]
    sub_px = {"wide": 16, "mid": 15, "narrow": 14}[size]
    y = title_px
    c.text(0, y, "ACOR", title_px, t.ink, "bold", tracking=-0.01)
    sub = "Adaptive context for LLM bug repair: give the model only as much code as the bug needs"
    for line in wrap_text(sub, W, lambda s: measure(s, sub_px)):
        y += sub_px + 9
        c.text(0, y, line, sub_px, t.muted)
    y = chips(c, y + 18, ["M.Tech thesis · CUSAT", "Python now, Java next", "Qwen2.5-Coder-7B on Kaggle"], t)

    css = []
    steps = len(HERO_STEPS)
    final = steps - 1

    def window(k, start=0.0, stop=1.0):
        """% window inside step k; the last step's window holds until the loop ends."""
        a = k * S + start * S
        b = END if (k == final and stop == 1.0) else k * S + stop * S - .6
        return a, b

    # -- the tiers, each with its name, what it adds, its size and a bar -------------------
    area = W * 0.53 if wide else W
    top = y + 44
    c.text(0, top - 16, "Context tiers: each one adds to the one before", 11, t.muted)
    row, bar_h, bx = 40, 12, 16
    max_bar = area - bx - 34
    sizes = [tok for _, _, tok in HERO_TIERS if tok]

    def bar_w(tok):
        return max_bar * math.sqrt(tok / WHOLE_FILE)   # area-like: sqrt keeps small tiers visible

    enters = []
    for k, (name, desc, tok) in enumerate(HERO_TIERS + [("WF", "Whole file: the usual baseline", WHOLE_FILE)]):
        ry = top + k * row + (8 if name == "WF" else 0)
        tried = k < steps
        planned = tok is None
        ink = t.ink if tried else t.muted
        if k == 0:
            c.add(f'<path d="M0 {num(ry + 2)}l8 5l-8 5z" fill="{t.signal}"/>')
        if name != "WF":
            c.text(bx, ry + 11, name, 12, t.signal if k == 0 else ink, "mono")
        c.text(bx + (0 if name == "WF" else 28), ry + 11, desc, 11.5, ink)
        c.text(area - 4, ry + 11, "planned" if planned else f"{tok:,} tokens", 10.5, t.muted,
               "text" if planned else "mono", anchor="end")
        by = ry + 18
        if planned:
            # size unknown: a dashed outline, lit in cobalt once the cascade reaches it
            w = max_bar * 0.62
            c.add(f'<rect x="{num(bx + .5)}" y="{num(by + .5)}" width="{num(w - 1)}" height="{bar_h - 1}" '
                  f'rx="3" fill="none" stroke="{t.rule}" stroke-dasharray="4 3"/>')
            if tried:
                c.add(f'<rect class="h{k}" x="{num(bx + .5)}" y="{num(by + .5)}" width="{num(w - 1)}" '
                      f'height="{bar_h - 1}" rx="3" fill="{t.tint(t.primary, .22)}" stroke="{t.primary}" '
                      f'stroke-width="1.4" stroke-dasharray="4 3"/>')
                css.append(_show(f"h{k}", [(k * S, END)]))
                _mark(c, bx + w + 15, by + bar_h / 2, all(HERO_STEPS[k]), t, f"m{k}")
                css.append(_show(f"m{k}", [(k * S + .62 * S, END)]))
                enters.append((bx + w, by + bar_h / 2))
            continue
        w = bar_w(tok)
        if name == "WF":
            c.rect(bx, by, w, bar_h, t.empty, r=3)
            c.add(f'<rect x="{num(bx + .5)}" y="{num(by + .5)}" width="{num(w - 1)}" height="{bar_h - 1}" '
                  f'rx="3" fill="none" stroke="{t.rule}" stroke-dasharray="4 3"/>')
            continue
        c.rect(bx, by, w, bar_h, t.tint(t.primary, 0.28), r=3)
        c.rect(bx, by, w, bar_h, t.primary, r=3, extra=f' class="h{k}"')
        css.append(_show(f"h{k}", [(k * S, END)]))   # stays lit: later prompts include it
        _code_lines(c, bx, by - 1, w, t)
        # the verdict stays next to the tier once its patch has been tested
        _mark(c, bx + w + 15, by + bar_h / 2, HERO_STEPS[k][1] if HERO_STEPS[k][0] else False, t, f"m{k}")
        css.append(_show(f"m{k}", [(k * S + .62 * S, END)]))
        enters.append((bx + w, by + bar_h / 2))
    tiers_bottom = top + (len(HERO_TIERS) + 1) * row + 8
    c.text(12, tiers_bottom + 4, "the router's start tier, chosen before the first LLM call", 10.5, t.muted)
    c.add(f'<path d="M0 {num(tiers_bottom - 4.5)}l7 4.5l-7 4.5z" fill="{t.signal}"/>')
    tiers_bottom += 10

    # -- the LLM and the tests: to the right on wide, below on mid and narrow ------------
    if wide:
        rx0 = area + 74
        rw = W - rx0
        lw, lh = 160, 46
        lx, ly = rx0 + (rw - lw) / 2, top - 6
        tw, th = rw, 92
        tx, ty = rx0, ly + lh + 52
    else:
        lw, lh = min(130, W * 0.3), 46
        tx = lw + 40
        tw, th = W - tx, 92
        ty = tiers_bottom + 26
        lx, ly = 0, ty + (th - lh) / 2
    node(c, lx, ly, lw, lh, "LLM", "Qwen2.5-Coder-7B", t, stroke=t.primary, sub_px=10.5)
    c.add(f'<rect x="{num(tx + .5)}" y="{num(ty + .5)}" width="{num(tw - 1)}" height="{th - 1}" rx="10" '
          f'fill="none" stroke="{t.rule}" stroke-width="1.3"/>')
    c.text(tx + 14, ty + 22, "Tests", 13, t.ink, "bold")
    c.text(tx + tw - 12, ty + 22, "accept only if both pass", 10.5, t.muted, anchor="end")
    checks = [("the bug's failing test", ty + 48), ("the whole test file", ty + 74)]
    for label, cy in checks:
        c.text(tx + 14, cy + 4, label, 11.5, t.ink)
    mx = tx + tw - 24
    for k, verdict in enumerate(HERO_STEPS):
        for j, (kind, (_, cy)) in enumerate(zip(verdict, checks)):
            cls = f"t{k}{j}" + ("" if k == final else " motion")
            _mark(c, mx, cy, kind, t, cls)
            if kind is None:
                c.text(mx - 15, cy + 3.5, "not run", 10, t.muted, anchor="end", extra=f' class="{cls}"')
            css.append(_show(f"t{k}{j}", [window(k, .58 + .06 * j)]))
    if wide:
        arrow(c, lx + lw / 2, ly + lh + 4, lx + lw / 2, ty - 5, t)
        llm_in, llm_out, tests_in = (lx - 10, ly + lh / 2), (lx + lw / 2, ly + lh + 8), (lx + lw / 2, ty - 16)
        # failures go back to the tiers
        fy = ty + th / 2
        c.add(f'<path class="flow" d="M{num(tx - 4)} {num(fy)}H{num(area + 8)}" fill="none" '
              f'stroke="{t.signal}" stroke-width="1.4" stroke-dasharray="4 4"/>'
              f'<path d="M{num(area + 2)} {num(fy)}l7 -4.5v9z" fill="{t.signal}"/>')
        c.text((tx + area) / 2, fy + 17, "fail:", 10.5, t.signal, anchor="middle")
        c.text((tx + area) / 2, fy + 31, "next tier", 10.5, t.signal, anchor="middle")
        scene_bottom = max(tiers_bottom, ty + th)
    else:
        arrow(c, lx + lw + 6, ly + lh / 2, tx - 6, ly + lh / 2, t)
        llm_in, llm_out, tests_in = (lx + lw / 2, ly - 10), (lx + lw + 8, ly + lh / 2), (tx - 18, ly + lh / 2)
        scene_bottom = ty + th

    # the LLM pulses when each prompt arrives
    c.add(f'<rect class="lp motion" x="{num(lx - 5)}" y="{num(ly - 5)}" width="{lw + 10}" height="{lh + 10}" '
          f'rx="14" fill="none" stroke="{t.primary}" stroke-width="2"/>')
    pulse = "".join(f"{k * S + .30 * S:.2f}%{{opacity:0;transform:scale(.94)}}"
                    f"{k * S + .33 * S:.2f}%{{opacity:1}}{k * S + .44 * S:.2f}%{{opacity:0;transform:scale(1.18)}}"
                    for k in range(steps))
    css.append(f".lp{{transform-box:fill-box;transform-origin:center;animation:lp {LOOP}s ease-out infinite}}"
               f"@keyframes lp{{0%{{opacity:0}}{pulse}100%{{opacity:0}}}}")
    # a prompt travels from the tier to the LLM, then a patch from the LLM to the tests
    for k, (ex, ey) in enumerate(enters):
        c.add(f'<g class="p{k} motion" opacity="0"><rect x="{num(ex + 4)}" y="{num(ey - 6)}" width="22" height="12" '
              f'rx="3" fill="{t.primary}"/><path d="M{num(ex + 8)} {num(ey - 2)}h10M{num(ex + 8)} {num(ey + 2)}h7" '
              f'stroke="{t.page}" stroke-width="1.3" stroke-linecap="round"/></g>')
        css.append(_travel(f"p{k}", llm_in[0] - (ex + 15), llm_in[1] - ey, k * S + .06 * S, k * S + .30 * S))
        px, py = llm_out
        c.add(f'<g class="q{k} motion" opacity="0"><rect x="{num(px - 6)}" y="{num(py - 8)}" width="12" height="16" '
              f'rx="2" fill="{t.page}" stroke="{t.primary}" stroke-width="1.3"/>'
              f'<path d="M{num(px - 3)} {num(py - 4)}h6M{num(px - 3)} {num(py)}h4M{num(px - 3)} {num(py + 4)}h5" '
              f'stroke="{t.primary}" stroke-width="1.2"/></g>')
        css.append(_travel(f"q{k}", tests_in[0] - px, tests_in[1] - py, k * S + .40 * S, k * S + .56 * S))

    # -- caption: what is happening at each step ----------------------------------------
    cap_y = scene_bottom + 34
    cap_px = 12.5
    lines = [wrap_text(text, W - 34, lambda s: measure(s, cap_px)) for text in HERO_CAPTIONS]
    for k, cap in enumerate(lines):
        cls = f"c{k}" + ("" if k == final else " motion")
        badge = t.primary if all(HERO_STEPS[k]) else t.signal
        c.add(f'<g class="{cls}"><circle cx="11" cy="{num(cap_y - 4.5)}" r="11" fill="{badge}"/>')
        c.text(11, cap_y, str(k + 1), 11.5, t.page, "bold", anchor="middle")
        for i, line in enumerate(cap):
            c.text(32, cap_y + i * 18, line, cap_px, t.ink)
        c.add("</g>")
        css.append(_show(f"c{k}", [window(k, .02)]))
    y = cap_y + max(len(cap) for cap in lines) * 18 + 16

    # -- meter: prompt tokens sent so far, against the whole file -----------------------
    c.text(0, y, "Prompt tokens sent so far", 11, t.muted)
    my = y + 9
    label_w = face("mono").width(f"whole file {WHOLE_FILE:,}", 10.5, 0) + 12
    mw = W - label_w
    c.rect(0, my, mw, 10, t.empty, r=5)
    cum = [sum(sizes[:k + 1]) for k in range(steps)]   # C3 adds nothing measured
    fill = mw * cum[-1] / WHOLE_FILE
    c.rect(0, my, fill, 10, t.primary, r=5, extra=' class="cost"')
    keys = "".join(f"{k * S + .08 * S:.2f}%{{transform:scaleX({(cum[k - 1] if k else 0) / cum[-1]:.3f})}}"
                   f"{k * S + .22 * S:.2f}%{{transform:scaleX({cum[k] / cum[-1]:.3f})}}" for k in range(steps))
    css.append(f".cost{{transform-box:fill-box;transform-origin:left center;animation:cost {LOOP}s ease-in-out infinite}}"
               f"@keyframes cost{{0%{{transform:scaleX(0)}}{keys}{END}%{{transform:scaleX(1)}}100%{{transform:scaleX(0)}}}}")
    c.line(mw + .5, my - 4, mw + .5, my + 14, t.muted, 1.2)
    c.text(mw + 6, my + 9, f"whole file {WHOLE_FILE:,}", 10.5, t.muted, "mono")
    for k, total in enumerate(cum):
        cls = f"v{k}" + ("" if k == final else " motion")
        label = f"{total:,}" if HERO_TIERS[k][2] else f"{total:,} + C3"
        c.text(mw * total / WHOLE_FILE + 6, my + 9, label, 11, t.ink, "mono", extra=f' class="{cls}"')
        css.append(_show(f"v{k}", [window(k, .22)]))
    y = my + 10
    for line in wrap_text(HERO_NOTE, W, lambda s: measure(s, 10.5)):
        y += 16
        c.text(0, y, line, 10.5, t.muted)

    motion(c, "".join(css))
    c.height = y + 6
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
              "BugsInPy bugs reproduced; 80 repair attempts in the pilot (20 bugs, 4 contexts "
              "each); and on the 4 bugs the pilot fixed correctly, the cheapest correct context "
              "used 58% fewer tokens than the whole file (8,259 against 19,593; best case, "
              "chosen after the fact).")


def glance(size: str, t: Theme) -> str:
    c = Canvas(WIDTHS[size])
    # 58%: 8,259 tokens (cheapest correct context, the 4 correctly fixed bugs) against
    # 19,593 (whole file on the same 4 bugs); results/pilot_results.jsonl + pilot_review.jsonl.
    items = [("89.4", "%", "of in-file dependencies found by MSCE", False),
             ("52", "", "real BugsInPy bugs reproduced", False),
             ("80", "", "repair attempts in the pilot: 20 bugs x 4 contexts", False),
             ("58", "%", "fewer tokens than the whole file (best case)", True)]
    c.height = tiles(c, 0, items, {"wide": 4, "mid": 2, "narrow": 2}[size], t)
    return c.render(GLANCE_ALT)


# --- architecture ---------------------------------------------------------------

ARCH_ALT = ("Architecture. Input: a buggy program and a failing test. MSCE builds nested context "
            "tiers with Tree-sitter: C0 to C2 now, C3 planned. DCRR, the router, picks the "
            "cheapest starting tier from failure signals, with no LLM call. TBP (planned) packs "
            "the tier into a token budget. The LLM writes a patch. PVF runs the bug's failing "
            "test and the whole test file: a patch that passes both is accepted, otherwise the "
            "next tier goes back through TBP.")

STAGES = [("MSCE", "build context tiers (C3 planned)"), ("DCRR", "router picks the start tier"),
          ("TBP", "pack into a token budget (planned)"), ("LLM", "write a patch"),
          ("PVF", "failing test + its test file")]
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
    c.text(W, 12, "out: accepted patch", 11, t.muted, anchor="end")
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
              f'fill="{t.tint(t.primary, 0.14)}" opacity="0"/>')
        css.append(f".n{i}{{animation:n{i} {ARCH_LOOP}s linear infinite}}@keyframes n{i}{{0%{{opacity:0}}{frames}"
                   f"100%{{opacity:0}}}}")
        stroke = t.signal if title == "DCRR" else (t.primary if title == "PVF" else None)
        node(c, x, y, w, h, title, sub, t, stroke=stroke)
        c.add(f'<circle cx="{num(x + 15)}" cy="{num(y + 15)}" r="9" fill="{stroke or t.primary}"/>')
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
              f'V{num(ty + th + 9)}" fill="none" stroke="{t.signal}" stroke-width="1.5" stroke-dasharray="4 4"/>'
              f'<path d="M{num(tx + tw / 2)} {num(ty + th + 3)}l-4.5 7h9z" fill="{t.signal}"/>')
        c.text((px + tx + tw) / 2 + pw / 4 - tw / 4, ly - 6, "fail: next tier", 11, t.signal, anchor="middle")
        c.height = ly + 4
    else:
        lx = W - 14
        c.add(f'<path class="flow" d="M{num(px + pw + 3)} {num(py + ph / 2)}H{num(lx)}V{num(ty + th / 2)}'
              f'H{num(tx + tw + 9)}" fill="none" stroke="{t.signal}" stroke-width="1.5" stroke-dasharray="4 4"/>'
              f'<path d="M{num(tx + tw + 3)} {num(ty + th / 2)}l7 -4.5v9z" fill="{t.signal}"/>')
        c.text(lx - 4, (py + ty + th) / 2 + 4, "fail", 11, t.signal, anchor="end")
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
        col = (colours or [t.primary] * len(rows))[i]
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
    colours = [t.primary] + [t.tint(t.primary, 0.45)] * 3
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
    for label, col in (("correct", t.primary), ("plausible", t.signal)):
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
        for j, (v, col) in enumerate(((plaus, t.signal), (corr, t.primary))):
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
        c.rect(cx - bw / 2, base - bh, bw, bh, t.primary, r=3, extra=f' class="vg" style="animation-delay:{i * .1:.1f}s"')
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
