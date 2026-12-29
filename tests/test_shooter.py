import random

from profilekit.sections import shooter
from profilekit.svg import Canvas
from profilekit.theme import THEMES

PITCH, CELL, TOP = 16, 13, 0


def random_targets(seed: int, cols: int = 53, share: float = 0.15) -> list:
    rnd = random.Random(seed)
    return [(c, r, rnd.randint(1, 9)) for c in range(cols) for r in range(7) if rnd.random() < share]


def ship_x(stops, when):
    """The ship's x at a time: the stops hold or move between keyframes."""
    for (t0, x0), (t1, x1) in zip(stops, stops[1:]):
        if t0 <= when <= t1:
            return x0 if x0 == x1 else None
    return None


def test_every_square_is_shot_once_lowest_first_from_under_its_week():
    for seed in range(30):
        share = random.Random(seed).choice([0.05, 0.15, 0.4, 0.9])
        targets = random_targets(seed, share=share)
        p = shooter.plan(targets, 53, PITCH, TOP)
        assert sorted((w, r) for w, r, *_ in p["shots"]) == sorted((w, r) for w, r, _ in targets)
        times = [s[3] for s in p["shots"]]
        assert times == sorted(times)
        for week, row, _, fired, hit in p["shots"]:
            assert ship_x(p["stops"], fired) == week * PITCH + PITCH / 2
            assert hit > fired
            # nothing still standing below the square being hit
            below = [s for s in p["shots"] if s[0] == week and s[1] > row]
            assert all(s[4] < hit for s in below)


def test_shooting_waits_for_the_entrance_and_everything_is_back_before_the_loop_ends():
    targets = random_targets(7)
    for cols in (53, 30, 20):
        sub = [tg for tg in targets if tg[0] < cols]
        p = shooter.plan(sub, cols, PITCH, TOP)
        assert p["shots"][0][3] >= shooter.ENTRANCE - 0.01
        assert max(s[4] for s in p["shots"]) < p["regrow"]
        assert shooter.back_time(0, cols, p) + shooter.POP < p["loop"]
        assert [s for s, _ in p["stops"]] == sorted(s for s, _ in p["stops"])
        assert p["stops"][-1][0] < p["loop"]


def test_a_full_calendar_keeps_to_the_budget():
    full = [(c, r, 1) for c in range(53) for r in range(7)]
    p = shooter.plan(full, 53, PITCH, TOP)
    assert p["shots"][-1][3] - p["shots"][0][3] < shooter.BUDGET + 53 * 0.5
    assert p["loop"] < 40


def test_an_empty_calendar_still_draws():
    cells = [(c, r, 0, 0, 0, 0) for c in range(20) for r in range(7)]
    canvas = Canvas(340)
    eaten, markup, p = shooter.animate(canvas, cells, 20, 17, 14, 0, "narrow", THEMES["light"])
    assert eaten == {} and p["shots"] == []
    shooter.draw_score(canvas, p, 0, 200, 12.5, THEMES["light"])
    assert 'class="ship"' in markup


def test_markup_respects_reduced_motion_and_the_score_rests_on_the_total():
    cells = [(c, r, 0, 0, 1 if (c + r) % 5 == 0 else 0, 2) for c in range(20) for r in range(7)]
    canvas = Canvas(340)
    eaten, markup, p = shooter.animate(canvas, cells, 20, 17, 14, 0, "narrow", THEMES["dark"])
    n = sum(1 for *_, level, _ in cells if level)
    assert len(eaten) == n == len(p["shots"])
    assert markup.count('class="spark"') == n
    before = len(canvas.parts)
    shooter.draw_score(canvas, p, 0, 200, 12.5, THEMES["dark"])
    drawn = canvas.parts[before:]
    assert len(drawn) == 1 + n + 1        # the label, then 0 and every running total
    assert drawn[-1].endswith('opacity="1"></g>') or 'opacity="1"' in drawn[-1]
    assert all('opacity="0"' in d for d in drawn[1:-1])
    css = "".join(canvas.css)
    assert "prefers-reduced-motion" in css and ".shooter{display:none}" in css
    assert ".sc{animation:none}" not in css or ".e,.sc{animation:none}" in css
