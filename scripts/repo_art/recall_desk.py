"""README art for mahadevanil/recall-desk.

    python scripts/repo_art/recall_desk.py <path to the recall-desk clone>

Writes docs/readme/*.svg in that repo and prints the <picture> blocks.
Every number is copied from the project's own README; the README keeps them
all as text too, so the images add a picture and never hold the only copy.
"""

import sys
from pathlib import Path

from art import (Canvas, Image, Theme, arrow, chips, measure, motion, node, num,
                 picture, tiles, wrap_text, write)
from profilekit.layout import WIDTHS

BASE = "docs/readme"

# From the README. Live load: one vehicle, the 2020 Honda Civic.
RECALLS = 5
FETCHED, STORED, QUARANTINED = 242, 239, 3
TESTS = 45
RRF_K, COVERAGE = 60, 0.34
# Quality gate thresholds (evals/thresholds.json) and the bundled test-split result.
GATE = [  # label, threshold text, threshold %, result label, result %, dev %
    ("Right recall", "top 3 ≥ 95%", 95, "ranked first", 100, None),
    ("Correct cited answer", "≥ 65%", 65, "test", 70, 83),
    ("Correctly said \u201cno match\u201d", "≥ 95%", 95, "test", 100, None),
    ("Wrong answer given", "≤ 5%", 5, "test", 0, None),
    ("Citations that are valid", "100%", 100, None, None, None),
]
TRADE = (83, 96, 9)   # dev: correct now, correct with a looser threshold, wrong with it


def _heading(c: Canvas, W: float, size: str, title: str, sub: str) -> float:
    title_px = {"wide": 38, "mid": 32, "narrow": 28}[size]
    sub_px = {"wide": 16, "mid": 15, "narrow": 14}[size]
    y = title_px
    c.text(0, y, title, title_px, t_ink(c), "bold", tracking=-0.01)
    for line in wrap_text(sub, W, lambda s: measure(s, sub_px)):
        y += sub_px + 9
        c.text(0, y, line, sub_px, c._t.muted)
    return y


def t_ink(c: Canvas) -> str:
    return c._t.ink


def _check(c: Canvas, cx: float, cy: float, colour: str, r: float = 8) -> None:
    c.add(f'<circle cx="{num(cx)}" cy="{num(cy)}" r="{num(r)}" fill="{colour}"/>'
          f'<path d="M{num(cx - r * .45)} {num(cy)}l{num(r * .32)} {num(r * .32)}l{num(r * .6)} {num(-r * .62)}" '
          f'fill="none" stroke="#ffffff" stroke-width="{num(r * .24)}" stroke-linecap="round" '
          f'stroke-linejoin="round"/>')


def _box(c: Canvas, x, y, w, h, t: Theme, stroke: str, fill: str | None = None, r: float = 10) -> None:
    c.add(f'<rect x="{num(x + .5)}" y="{num(y + .5)}" width="{num(w - 1)}" height="{num(h - 1)}" rx="{r}" '
          f'fill="{fill or "none"}" stroke="{stroke}" stroke-width="1.3"/>')


def _pulses(n: int, loop: float, prefix: str, colours: list[str]) -> str:
    """CSS: element i lights up in turn, each for an equal slot of the loop."""
    slot = 100 / (n + 1)
    css = []
    for i in range(n):
        a, b = i * slot, (i + 1.6) * slot
        css.append(f".{prefix}{i}{{animation:{prefix}{i} {loop}s ease-in-out infinite}}"
                   f"@keyframes {prefix}{i}{{0%,{a:.1f}%{{opacity:0}}{a + 3:.1f}%,{b:.1f}%{{opacity:1}}"
                   f"{b + 4:.1f}%,100%{{opacity:0}}}}")
    return "".join(css)


# --- hero: one question through the system ------------------------------------

HERO_ALT = ("Recall Desk: a recall assistant for car service agents. Animation: the customer's "
            "words go through a vehicle filter (make, model and year, applied before ranking), "
            "are ranked with BM25 and character trigrams, become an answer that cites a recall "
            "behind every sentence or says no matching recall, and reach a second reviewer, who "
            "must approve before the action runs once.")

HERO_STEPS = [("Customer words", "what the agent types"),
              ("Vehicle filter", "make + model + year, before ranking"),
              ("Rank", "BM25 + character trigrams"),
              ("Cited answer", "a recall behind every sentence, or \u201cno match\u201d"),
              ("Second reviewer", "approves; the action runs once")]
HERO_LOOP = 7


def hero(size: str, t: Theme) -> str:
    W = WIDTHS[size]
    c = Canvas(W)
    c._t = t
    y = _heading(c, W, size, "Recall Desk",
                 "Safety recalls for the exact vehicle, cited sentence by sentence, "
                 "and approved by a second person")
    y = chips(c, y + 18, ["Real NHTSA data", "Cite or stay silent", "Two-person approval"], t)
    top = y + 30
    n = len(HERO_STEPS)
    last = n - 1
    if size == "wide":
        gap, nh = 26, 74
        nw = (W - gap * (n - 1)) / n
        boxes = [(i * (nw + gap), top, nw, nh) for i in range(n)]
        for i in range(1, n):
            x = boxes[i][0]
            arrow(c, x - gap + 4, top + nh / 2, x - 4, top + nh / 2, t)
        bottom = top + nh
    else:
        gap, nh = 20, 52
        boxes = [(0, top + i * (nh + gap), W, nh) for i in range(n)]
        for i in range(1, n):
            yy = boxes[i][1]
            arrow(c, W / 2, yy - gap + 3, W / 2, yy - 3, t)
        bottom = boxes[-1][1] + nh
    for i, ((title, sub), (x, yy, w, h)) in enumerate(zip(HERO_STEPS, boxes)):
        col = t.signal if i == last else t.primary
        c.add(f'<rect class="h{i} motion" x="{num(x)}" y="{num(yy)}" width="{num(w)}" height="{num(h)}" '
              f'rx="10" fill="{t.tint(col, 0.14)}" opacity="0"/>')
        node(c, x, yy, w, h, title, sub, t, stroke=col if i in (1, last) else t.rule,
             title_px=13, sub_px=11)
    lx, ly = boxes[last][0] + boxes[last][2] - 12, boxes[last][1] + 12
    c.add(f'<g class="h{last}">')
    _check(c, lx, ly, t.signal, 7)
    c.add("</g>")
    note = ("A language model will make mistakes, so the system is built so those "
            "mistakes cannot reach the customer.")
    y = bottom + 30
    for line in wrap_text(note, W, lambda s: measure(s, 13)):
        c.text(0, y, line, 13, t.muted)
        y += 19
    motion(c, _pulses(n, HERO_LOOP, "h", []))
    c.height = y - 6
    return c.render(HERO_ALT)


# --- at a glance -----------------------------------------------------------------

GLANCE_ALT = (f"At a glance, from a live load of one vehicle, the 2020 Honda Civic: {RECALLS} "
              f"recalls; {FETCHED} complaints fetched, {STORED} stored and {QUARANTINED} quarantined "
              f"and still under review; and {TESTS} tests, run on SQLite and Postgres 16.")


def glance(size: str, t: Theme) -> str:
    c = Canvas(WIDTHS[size])
    items = [(str(RECALLS), "", "recalls for the 2020 Honda Civic, loaded live", False),
             (str(STORED), f"of {FETCHED}", "owner complaints stored", False),
             (str(QUARANTINED), "", "complaints quarantined, still under review", True),
             (str(TESTS), "", "tests, on SQLite and Postgres 16", False)]
    c.height = tiles(c, 0, items, {"wide": 4, "mid": 2, "narrow": 2}[size], t)
    return c.render(GLANCE_ALT)


# --- how it works: three lanes ---------------------------------------------------

FLOW_ALT = ("How it works, in three stages. Ingest: the NHTSA API gives recalls and complaints; "
            "a data contract sends valid records to SQLite or Postgres and broken ones to "
            "quarantine. Answer: filter to one vehicle, rank with BM25 and trigrams, and check "
            "that the cited draft passes validate; if it does, a cited answer, and with no match, "
            "the answer says no matching recall. Act: a rule-based proposal goes to a second "
            "reviewer; approved, the action is recorded once under an idempotency key; rejected, "
            "the case is closed.")

LANES = [
    ("Ingest", [("NHTSA API", "recalls + complaints"), ("Data contract", "")],
     [("valid", "SQLite or Postgres", "stored"), ("broken", "Quarantine", "")]),
    ("Answer", [("Filter to one vehicle", ""), ("Rank", "BM25 + trigrams"),
                ("Validate", "does the cited draft pass?")],
     [("yes", "Cited answer", ""), ("no match", "No match", "says \u201cno matching recall\u201d")]),
    ("Act", [("Rule-based proposal", ""), ("Second reviewer", "")],
     [("approve", "Recorded once", "idempotency key"), ("reject", "Case closed", "")]),
]


def _lane(c: Canvas, x, y, w, lane, steps_room: int, t: Theme) -> float:
    title, steps, outs = lane
    pad, nh, gap = 12, 44, 18
    c.text(x + pad, y + 22, title, 14, t.ink, "bold")
    c.rect(x + pad, y + 30, 26, 3, t.primary, r=1.5)
    yy = y + 46
    for i, (name, sub) in enumerate(steps):
        if i:
            arrow(c, x + w / 2, yy - gap + 3, x + w / 2, yy - 3, t)
        node(c, x + pad, yy, w - 2 * pad, nh, name, sub, t, title_px=12.5, sub_px=10.5)
        yy += nh + gap
    split = y + 46 + steps_room * (nh + gap)   # outcomes line up across lanes
    if split > yy:
        c.line(x + w / 2, yy - gap, x + w / 2, split - gap, t.muted, 1.5)
    ow = (w - 2 * pad - 10) / 2
    oy = split + 14
    for k, (branch, name, sub) in enumerate(outs):
        ox = x + pad + k * (ow + 10)
        col = t.primary if k == 0 else t.signal
        c.add(f'<path class="flow" d="M{num(x + w / 2)} {num(split - gap)}V{num(split - 4)}'
              f'H{num(ox + ow / 2)}V{num(oy - 4)}" stroke="{t.muted}" stroke-width="1.5" fill="none"/>')
        c.add(f'<path d="M{num(ox + ow / 2)} {num(oy)}l-4.5 -7h9z" fill="{t.muted}"/>')
        c.text(ox + ow / 2 + 6, split + 8, branch, 10, col, "mono")
        node(c, ox, oy + 6, ow, 50, name, sub, t, stroke=col, title_px=12, sub_px=10)
    return oy + 56


def flow(size: str, t: Theme) -> str:
    W = WIDTHS[size]
    c = Canvas(W)
    room = max(len(l[1]) for l in LANES)
    if size == "wide":
        gap = 22
        lw = (W - 2 * gap) / 3
        bottom = 0
        for i, lane in enumerate(LANES):
            x = i * (lw + gap)
            bottom = max(bottom, _lane(c, x, 0, lw, lane, room, t))
        for i in range(3):
            x = i * (lw + gap)
            _box(c, x, 0, lw, bottom + 12, t, t.rule, r=14)
            if i:
                arrow(c, x - gap + 3, 68, x - 3, 68, t, t.primary)
        c.height = bottom + 13
    else:
        y = 0
        for i, lane in enumerate(LANES):
            if i:
                arrow(c, W / 2, y + 2, W / 2, y + 20, t, t.primary)
                y += 24
            bottom = _lane(c, 0, y, W, lane, len(lane[1]), t)
            _box(c, 0, y, W, bottom - y + 12, t, t.rule, r=14)
            y = bottom + 12
        c.height = y + 1
    motion(c)
    return c.render(FLOW_ALT)


# --- 1. ingest: every record lands in exactly one bucket ---------------------------

INGEST_ALT = ("Ingest. Records are fetched for one vehicle, with retries and backoff, and "
              "checked against a Pydantic contract. A record that fails becomes a quarantine row, "
              "keyed by a hash of the raw record, with personal data redacted. A record that "
              "passes is inserted if its key is new, unchanged if the key exists with the same "
              "content hash, and updated if the content hash is new. Then a reconciliation check: "
              "inserted plus updated plus unchanged plus quarantined must equal fetched. If not, "
              "the whole load rolls back; if so, it commits and the run is logged. On the live "
              "2020 Honda Civic load the second run inserted 0, with 239 complaints unchanged.")

BUCKETS = [("quarantined", "contract failed: hash of raw record, PII redacted", "signal"),
           ("inserted", "new key", "primary"),
           ("unchanged", "same key, same content hash", "primary"),
           ("updated", "same key, new content hash", "primary")]


def ingest(size: str, t: Theme) -> str:
    W = WIDTHS[size]
    c = Canvas(W)
    nh, gap = 52, 34
    nw = (W - gap) / 2
    node(c, 0, 0, nw, nh, "Fetch one vehicle", "retries + backoff", t, title_px=13, sub_px=11)
    arrow(c, nw + 4, nh / 2, nw + gap - 4, nh / 2, t)
    node(c, nw + gap, 0, nw, nh, "Pydantic contract", "every record checked", t, stroke=t.primary,
         title_px=13, sub_px=11)
    cols = 4 if size == "wide" else 2
    bg = 10
    bw = (W - bg * (cols - 1)) / cols
    bh = 74
    top = nh + 40
    for i, (name, sub, role) in enumerate(BUCKETS):
        col = getattr(t, role)
        bx, by = (i % cols) * (bw + bg), top + (i // cols) * (bh + bg)
        _box(c, bx, by, bw, bh, t, col, fill=t.tint(col, 0.06))
        c.text(bx + 12, by + 22, name, 13, t.ink, "mono")
        for j, line in enumerate(wrap_text(sub, bw - 24, lambda s: measure(s, 11))[:2]):
            c.text(bx + 12, by + 42 + j * 15, line, 11, t.muted)
        # records dropping into the bucket
        c.add(f'<circle class="dr dr{i} motion" cx="{num(bx + bw - 18)}" cy="{num(by + 18)}" r="4" '
              f'fill="{col}" opacity="0"/>')
    c.add(f'<path class="flow" d="M{num(nw + gap + nw / 2)} {num(nh + 2)}V{num(top - 6)}" '
          f'stroke="{t.muted}" stroke-width="1.5" fill="none"/>')
    rows = -(-len(BUCKETS) // cols)
    y = top + rows * (bh + bg) + 14
    # the reconciliation check
    eq = "inserted + updated + unchanged + quarantined = fetched?"
    eq_px = 12.5 if size != "narrow" else 11
    lines = wrap_text(eq, W - 28, lambda s: measure(s, eq_px, "mono"))
    eh = 26 + 18 * len(lines)
    _box(c, 0, y, W, eh, t, t.ink)
    for j, line in enumerate(lines):
        c.text(W / 2, y + 22 + j * 18, line, eq_px, t.ink, "mono", anchor="middle")
    y += eh + 30
    ow = (W - 12) / 2
    for k, (branch, name, sub, col) in enumerate(
            [("yes", "Commit", "and log the run", t.primary),
             ("no", "Roll back", "the whole load", t.signal)]):
        ox = k * (ow + 12)
        c.add(f'<path class="flow" d="M{num(W / 2)} {num(y - 30)}V{num(y - 16)}H{num(ox + ow / 2)}V{num(y - 5)}" '
              f'stroke="{t.muted}" stroke-width="1.5" fill="none"/>'
              f'<path d="M{num(ox + ow / 2)} {num(y)}l-4.5 -7h9z" fill="{t.muted}"/>')
        c.text(ox + ow / 2 + 6, y - 20, branch, 10, col, "mono")
        node(c, ox, y + 4, ow, 48, name, sub, t, stroke=col, title_px=13, sub_px=11)
    y += 52 + 26
    live = f"Live 2020 Honda Civic load, second run: inserted 0, unchanged {STORED}."
    for line in wrap_text(live, W, lambda s: measure(s, 12)):
        c.text(0, y, line, 12, t.muted)
        y += 18
    css = []
    for i in range(len(BUCKETS)):
        d = i * 0.55
        css.append(f".dr{i}{{animation:dr 2.2s ease-in {d:.2f}s infinite}}")
    css.append("@keyframes dr{0%{opacity:0;transform:translateY(-22px)}30%{opacity:1}"
               "70%{opacity:1;transform:translateY(0)}100%{opacity:0;transform:translateY(0)}}")
    motion(c, "".join(css))
    c.height = y - 10
    return c.render(INGEST_ALT)


# --- 2. retrieval: the wrong car is never a candidate ------------------------------

RETRIEVAL_ALT = ("Retrieval. All recalls pass through a vehicle filter on make, model and year "
                 "before any ranking, so another car's recall is never a candidate. The customer's "
                 "words are tokenised and stemmed, then ranked two ways: BM25 for exact words and "
                 f"character trigrams for typos and word parts. Reciprocal rank fusion with k = {RRF_K} "
                 f"combines them. If coverage is at least {COVERAGE}, the top recalls are returned; "
                 "otherwise, no match.")


def _dots(c: Canvas, x, y, w, h, keep_only: bool, t: Theme, cls: str = "") -> None:
    """A grid of recalls: cobalt ones are this vehicle's, grey ones other cars'."""
    _box(c, x, y, w, h, t, t.rule, r=8)
    cols, rows = 6, 4
    mine = {3, 8, 14, 19, 22}
    sx, sy = (w - 20) / (cols - 1), (h - 20) / (rows - 1)
    for k in range(cols * rows):
        if keep_only and k not in mine:
            continue
        cx, cy = x + 10 + (k % cols) * sx, y + 10 + (k // cols) * sy
        col = t.primary if k in mine else t.mark
        extra = f' class="{cls}"' if cls and k not in mine else ""
        c.add(f'<circle cx="{num(cx)}" cy="{num(cy)}" r="3.6" fill="{col}"{extra}/>')


def retrieval(size: str, t: Theme) -> str:
    W = WIDTHS[size]
    c = Canvas(W)
    # row 1: the filter
    gw = 150 if size == "wide" else 86 if size == "mid" else 74
    gh = 74 if size != "narrow" else 64
    fw = W - 2 * gw - 2 * 34
    c.text(0, 11, "all recalls", 10.5, t.muted, "mono")
    c.text(W, 11, "this vehicle only" if size == "wide" else "this vehicle", 10.5, t.muted, "mono", anchor="end")
    _dots(c, 0, 20, gw, gh, False, t, cls="fade")
    arrow(c, gw + 4, 20 + gh / 2, gw + 30, 20 + gh / 2, t)
    node(c, gw + 34, 20, fw, gh, "Vehicle filter", "make + model + year", t, stroke=t.primary,
         title_px=13, sub_px=11)
    arrow(c, gw + 34 + fw + 4, 20 + gh / 2, W - gw - 4, 20 + gh / 2, t)
    _dots(c, W - gw, 20, gw, gh, True, t)
    y = 20 + gh + 22
    note = "Runs before ranking: another car's recall is never a candidate."
    for line in wrap_text(note, W, lambda s: measure(s, 12, "bold")):
        c.text(0, y, line, 12, t.ink, "bold")
        y += 18
    y += 18
    # row 2: ranking
    nh = 50
    c.text(0, y + 2, "customer words: tokenise + stem", 10.5, t.muted, "mono")
    y += 14
    if size == "wide":
        gap = 30
        rw = 150
        node(c, 0, y, rw, nh, "BM25", "exact words", t, title_px=13, sub_px=11)
        node(c, 0, y + nh + 12, rw, nh, "Trigrams", "typos, word parts", t, title_px=13, sub_px=11)
        mid_y = y + nh + 6
        fx = rw + gap
        for yy in (y + nh / 2, y + nh + 12 + nh / 2):
            c.add(f'<path class="flow" d="M{num(rw + 3)} {num(yy)}H{num(rw + gap / 2)}V{num(mid_y)}H{num(fx - 6)}" '
                  f'stroke="{t.muted}" stroke-width="1.5" fill="none"/>')
        c.add(f'<path d="M{num(fx)} {num(mid_y)}l-7 -4.5v9z" fill="{t.muted}"/>')
        node(c, fx, mid_y - nh / 2, 190, nh, "Rank fusion", f"reciprocal rank, k = {RRF_K}", t,
             stroke=t.primary, title_px=13, sub_px=11)
        tx = fx + 190 + gap
        arrow(c, fx + 193, mid_y, tx - 3, mid_y, t)
        node(c, tx, mid_y - nh / 2, 150, nh, f"coverage ≥ {COVERAGE}?", "", t, title_px=13)
        ox = tx + 150 + gap
        ow = W - ox
        for k, (branch, name, col) in enumerate([("yes", "Top recalls", t.primary),
                                                  ("no", "No match", t.signal)]):
            oy = y + k * (nh + 12)
            c.add(f'<path class="flow" d="M{num(tx + 153)} {num(mid_y)}H{num(tx + 150 + gap / 2)}'
                  f'V{num(oy + nh / 2)}H{num(ox - 6)}" stroke="{t.muted}" stroke-width="1.5" fill="none"/>'
                  f'<path d="M{num(ox)} {num(oy + nh / 2)}l-7 -4.5v9z" fill="{t.muted}"/>')
            node(c, ox, oy, ow, nh, name, branch, t, stroke=col, title_px=13, sub_px=10.5)
        y += 2 * nh + 12
    else:
        hw = (W - 12) / 2
        node(c, 0, y, hw, nh, "BM25", "exact words", t, title_px=13, sub_px=11)
        node(c, hw + 12, y, hw, nh, "Trigrams", "typos, word parts", t, title_px=13, sub_px=11)
        y += nh
        for x in (hw / 2, hw + 12 + hw / 2):
            c.add(f'<path class="flow" d="M{num(x)} {num(y + 3)}V{num(y + 14)}H{num(W / 2)}V{num(y + 22)}" '
                  f'stroke="{t.muted}" stroke-width="1.5" fill="none"/>')
        c.add(f'<path d="M{num(W / 2)} {num(y + 28)}l-4.5 -7h9z" fill="{t.muted}"/>')
        y += 28
        node(c, 0, y, W, nh, "Rank fusion", f"reciprocal rank, k = {RRF_K}", t, stroke=t.primary,
             title_px=13, sub_px=11)
        y += nh
        arrow(c, W / 2, y + 3, W / 2, y + 22, t)
        y += 26
        node(c, 0, y, W, 40, f"coverage ≥ {COVERAGE}?", "", t, title_px=13)
        y += 40
        for k, (branch, name, col) in enumerate([("yes", "Top recalls", t.primary),
                                                  ("no", "No match", t.signal)]):
            ox = k * (hw + 12)
            c.add(f'<path class="flow" d="M{num(W / 2)} {num(y + 3)}V{num(y + 12)}H{num(ox + hw / 2)}V{num(y + 22)}" '
                  f'stroke="{t.muted}" stroke-width="1.5" fill="none"/>'
                  f'<path d="M{num(ox + hw / 2)} {num(y + 28)}l-4.5 -7h9z" fill="{t.muted}"/>')
            node(c, ox, y + 30, hw, nh, name, branch, t, stroke=col, title_px=13, sub_px=10.5)
        y += 30 + nh
    motion(c, ".fade{animation:fade 4s ease-in-out infinite}"
              "@keyframes fade{0%,35%{opacity:1}55%,85%{opacity:.15}100%{opacity:1}}")
    c.height = y + 1
    return c.render(RETRIEVAL_ALT)


# --- 4. the case workflow -----------------------------------------------------------

CASE_ALT = ("The case workflow. The agent opens a case: researching. With an answer and a "
            "rule-based proposal it becomes pending. A different reviewer approves it, and the "
            "action is written to the outbox once: done. Or the reviewer rejects it. Pending is a "
            "LangGraph interrupt: the state is checkpointed, so a restart resumes there and loses "
            "nothing.")

STATES = ["researching", "pending", "approved", "done"]
EDGES = ["agent opens case", "answer + rule-based proposal", "a different reviewer approves",
         "action written to outbox once"]
NOTE = ["LangGraph interrupt.", "State is checkpointed, so a restart", "resumes here and loses nothing."]
CASE_LOOP = 8


def _state(c: Canvas, x, y, w, h, name: str, t: Theme, col: str, i: int | None = None) -> None:
    if i is not None:
        c.add(f'<rect class="s{i} motion" x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{num(h)}" '
              f'rx="{h / 2}" fill="{t.tint(col, 0.16)}" opacity="0"/>')
    c.add(f'<rect x="{num(x + .5)}" y="{num(y + .5)}" width="{num(w - 1)}" height="{num(h - 1)}" '
          f'rx="{h / 2 - .5}" fill="none" stroke="{col}" stroke-width="1.4"/>')
    c.text(x + w / 2, y + h / 2 + 4.5, name, 12.5, t.ink, "mono", anchor="middle")


def _ends(c: Canvas, cx, cy, t: Theme, start: bool) -> None:
    if start:
        c.add(f'<circle cx="{num(cx)}" cy="{num(cy)}" r="6" fill="{t.ink}"/>')
    else:
        c.add(f'<circle cx="{num(cx)}" cy="{num(cy)}" r="8" fill="none" stroke="{t.ink}" stroke-width="1.4"/>'
              f'<circle cx="{num(cx)}" cy="{num(cy)}" r="4.5" fill="{t.ink}"/>')


def _note(c: Canvas, x, y, w, t: Theme, lead: str = "") -> float:
    h = 18 + 17 * len(NOTE)
    _box(c, x, y, w, h, t, t.rule, fill=t.tint(t.primary, 0.06), r=8)
    for j, line in enumerate([lead + NOTE[0], *NOTE[1:]]):
        c.text(x + 12, y + 22 + j * 17, line, 11.5, t.ink if j == 0 else t.muted,
               "bold" if j == 0 else "text")
    return h


def case(size: str, t: Theme) -> str:
    W = WIDTHS[size]
    c = Canvas(W)
    sh = 34
    cols = [t.primary, t.signal, t.primary, t.primary]
    if size == "wide":
        sw, gap, lead = 116, 84, 64
        y = 46
        xs = [lead + i * (sw + gap) for i in range(4)]
        _ends(c, 6, y + sh / 2, t, True)
        for i, x in enumerate(xs):
            prev = 12 if i == 0 else xs[i - 1] + sw
            arrow(c, prev + 3, y + sh / 2, x - 3, y + sh / 2, t)
            mid = (prev + x) / 2
            room, lx, anchor = (lead + 20, 0, "start") if i == 0 else (112, mid, "middle")
            for j, line in enumerate(wrap_text(EDGES[i], room, lambda s: measure(s, 10.5))[::-1]):
                c.text(lx, y - 8 - j * 14, line, 10.5, t.muted, anchor=anchor)
            _state(c, x, y, sw, sh, STATES[i], t, cols[i], i)
        end = xs[-1] + sw + 40
        arrow(c, xs[-1] + sw + 3, y + sh / 2, end - 11, y + sh / 2, t)
        _ends(c, end, y + sh / 2, t, False)
        # rejected, below pending
        px = xs[1]
        ry = y + sh + 58
        arrow(c, px + sw / 2, y + sh + 3, px + sw / 2, ry - 3, t, t.signal)
        c.text(px + sw / 2 + 8, y + sh + 34, "reviewer rejects", 10.5, t.muted)
        _state(c, px, ry, sw, sh, "rejected", t, t.signal)
        arrow(c, px + sw + 3, ry + sh / 2, px + sw + 37, ry + sh / 2, t)
        _ends(c, px + sw + 48, ry + sh / 2, t, False)
        nx = xs[2] - 10
        nh = _note(c, nx, ry - 10, W - nx, t)
        c.add(f'<path d="M{num(xs[1] + sw * .75)} {num(y + sh)}L{num(nx)} {num(ry + 4)}" '
              f'stroke="{t.muted}" stroke-dasharray="2 3" fill="none"/>')
        c.height = max(ry + sh, ry - 10 + nh) + 2
    else:
        sw = 150 if size == "narrow" else 190
        gap = 50
        x = 0
        y = 0
        _ends(c, x + sw / 2, y + 6, t, True)
        y += 12
        ys = []
        for i in range(4):
            arrow(c, x + sw / 2, y + 3, x + sw / 2, y + gap - 3, t)
            for j, line in enumerate(wrap_text(EDGES[i], W - sw - 12 if i != 2 else sw - 12,
                                               lambda s: measure(s, 10.5))):
                lx = x + sw / 2 + 8
                c.text(lx, y + gap / 2 + 4 + j * 13 - 6, line, 10.5, t.muted)
            y += gap
            ys.append(y)
            _state(c, x, y, sw, sh, STATES[i], t, cols[i], i)
            y += sh
        arrow(c, x + sw / 2, y + 3, x + sw / 2, y + 27, t)
        _ends(c, x + sw / 2, y + 38, t, False)
        # rejected, right of pending
        rx = W - (sw if size == "mid" else 130)
        rw = W - rx
        py = ys[1]
        arrow(c, x + sw + 3, py + sh / 2, rx - 3, py + sh / 2, t, t.signal)
        c.text(x + sw + 8, py - 6, "reviewer rejects", 10.5, t.muted)
        _state(c, rx, py, rw, sh, "rejected", t, t.signal)
        arrow(c, rx + rw / 2, py + sh + 3, rx + rw / 2, py + sh + 27, t)
        _ends(c, rx + rw / 2, py + sh + 38, t, False)
        ny = y + 62
        nh = _note(c, 0, ny, W, t, lead="At pending: ")
        c.height = ny + nh + 1
    motion(c, _pulses(4, CASE_LOOP, "s", []))
    return c.render(CASE_ALT)


# --- quality gate ---------------------------------------------------------------------

GATE_ALT = ("Quality gate, on the bundled, invented test split with no language model. Right "
            "recall: the gate asks for the right recall in the top 3 at least 95% of the time; "
            "the reported result is ranked first 100%. Correct cited answer: 70% on test and 83% "
            "on dev, against a gate of at least 65%. Correctly said no match: 100%, gate at least "
            "95%. Wrong answer given: 0%, gate at most 5%. Citations that are valid: gate 100%, "
            "result not reported. On dev, a looser threshold raised correct answers from 83% to "
            "96% but gave wrong answers to 9% of questions. These invented, small data show the "
            "system and its gate work, and say nothing yet about accuracy on real recalls.")


def gate(size: str, t: Theme) -> str:
    W = WIDTHS[size]
    c = Canvas(W)
    stacked = size != "wide"
    lw = 0 if stacked else 212
    vw = 0 if stacked else 150
    bw = W - lw - vw
    bh = 14
    y = 4
    # legend
    lx = 0
    for name, col, kind in (("result", t.primary, "bar"), ("gate", t.ink, "tick"),
                            ("dev split", t.tint(t.primary, 0.45), "tick")):
        if kind == "bar":
            c.rect(lx, y, 18, 10, col, r=2)
        else:
            c.rect(lx + 8, y - 2, 2.5, 14, col, r=1)
        lx += 24 + c.text(lx + 24, y + 9.5, name, 11, t.muted) + 18
    y += 34
    for label, gtext, g, rlabel, r, dev in GATE:
        wrong = label.startswith("Wrong")
        if stacked:
            c.text(0, y, label, 12.5, t.ink, "bold")
            y += 10
            bx = 0
        else:
            c.text(0, y + bh - 2, label, 12.5, t.ink, "bold")
            bx = lw
        c.rect(bx, y, bw, bh, t.empty, r=3)
        if r is not None:
            if r:
                c.add(f'<rect class="grow gb" x="{num(bx)}" y="{num(y)}" width="{num(bw * r / 100)}" '
                      f'height="{bh}" rx="3" fill="{t.primary}"/>')
            value = f"{r}%" + ("" if rlabel == "test" else f" {rlabel}")
        else:
            c.add(f'<rect x="{num(bx + .5)}" y="{num(y + .5)}" width="{num(bw - 1)}" height="{bh - 1}" rx="3" '
                  f'fill="none" stroke="{t.mark}" stroke-dasharray="3 3"/>')
            value = "not reported"
        if dev is not None:
            c.rect(bx + bw * dev / 100 - 1.25, y - 4, 2.5, bh + 8, t.tint(t.primary, 0.45), r=1)
            c.text(bx + bw * dev / 100, y - 7, f"dev {dev}%", 10, t.muted, "mono", anchor="middle")
        gx = bx + bw * g / 100
        c.rect(gx - 1.25, y - 4, 2.5, bh + 8, t.ink, r=1)
        gate_label = f"gate {gtext}"
        anchor = "end" if g > 50 else "start"
        c.text(gx + (-6 if anchor == "end" else 6), y + bh + 15, gate_label, 10.5, t.muted, "mono",
               anchor=anchor)
        vcol = t.signal if (wrong and r is not None) else t.ink
        if stacked:
            c.text(W, y - 10, value, 12, vcol, "mono", anchor="end")
            y += bh + 34
        else:
            c.text(W, y + bh - 2, value, 12.5, vcol, "mono", anchor="end")
            y += bh + 44
    # the trade-off
    y += 4
    c.rect(0, y, W, 1, t.rule)
    y += 26
    c.text(0, y, "The trade-off, on dev", 13, t.ink, "bold")
    y += 18
    now, loose, loose_wrong = TRADE
    rows = [("current threshold", "correct", now, t.primary),
            ("looser threshold", "correct", loose, t.primary),
            ("looser threshold", "wrong", loose_wrong, t.signal)]
    tl = 0 if stacked else lw
    tw = W - tl - (0 if stacked else vw)
    for name, what, v, col in rows:
        if stacked:
            c.text(0, y + 10, f"{name}, {what}", 11.5, t.muted)
            y += 16
            bx = 0
        else:
            c.text(0, y + 10, f"{name}, {what}", 11.5, t.muted)
            bx = tl
        c.rect(bx, y, tw, 11, t.empty, r=3)
        c.add(f'<rect class="grow gb" x="{num(bx)}" y="{num(y)}" width="{num(tw * v / 100)}" height="11" '
              f'rx="3" fill="{col}"/>')
        if stacked:
            c.text(W, y - 6, f"{v}%", 11.5, t.ink, "mono", anchor="end")
        else:
            c.text(W, y + 10, f"{v}%", 11.5, t.ink, "mono", anchor="end")
        y += 26
    y += 6
    caveat = ("Bundled, invented test split, no language model: these show the system and its gate "
              "work. They say nothing yet about accuracy on real recalls.")
    for line in wrap_text(caveat, W, lambda s: measure(s, 11.5)):
        c.text(0, y, line, 11.5, t.muted)
        y += 17
    motion(c, ".gb{animation:gb 1.2s cubic-bezier(.2,.8,.2,1) both}"
              "@keyframes gb{from{transform:scaleX(0)}}")
    c.height = y - 8
    return c.render(GATE_ALT)


IMAGES = [
    Image("hero", HERO_ALT, hero),
    Image("glance", GLANCE_ALT, glance),
    Image("flow", FLOW_ALT, flow),
    Image("ingest", INGEST_ALT, ingest),
    Image("retrieval", RETRIEVAL_ALT, retrieval),
    Image("case", CASE_ALT, case),
    Image("gate", GATE_ALT, gate),
]


def main() -> None:
    repo = Path(sys.argv[1]).resolve()
    changed = write(repo / BASE, IMAGES)
    print(f"{len(IMAGES) * 6} images in {repo / BASE}, {changed} changed")
    for img in IMAGES:
        print(f"\n<!-- {img.name} -->\n{picture(img, BASE)}")


if __name__ == "__main__":
    main()
