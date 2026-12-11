import math
import random

from profilekit.sections import snake
from profilekit.svg import Canvas
from profilekit.theme import THEMES


def random_targets(seed: int, cols: int = 53, share: float = 0.15) -> set:
    rnd = random.Random(seed)
    return {(c, r) for c in range(cols) for r in range(7) if rnd.random() < share}


def legs(pts):
    for (c0, r0), (c1, r1) in zip(pts, pts[1:]):
        yield (c0, r0), (c1, r1), (snake._sign(c1 - c0), snake._sign(r1 - r0))


def on_route(pts):
    seen = set()
    for (c0, r0), (c1, r1), (dc, dr) in legs(pts):
        n = abs(c1 - c0) + abs(r1 - r0)
        seen |= {(c0 + dc * k, r0 + dr * k) for k in range(n + 1)}
    return seen


def test_route_covers_every_target_without_doubling_back():
    for seed in range(40):
        targets = random_targets(seed, share=random.Random(seed).choice([0.05, 0.15, 0.4, 0.9]))
        pts = snake.waypoints(targets, 53, lead=6, tail=2)
        assert pts[0][0] == -6 and pts[-1][0] == 52 + 2
        assert targets <= on_route(pts)
        heads = [h for _, _, h in legs(pts)]
        for (c0, r0), (c1, r1), (dc, dr) in legs(pts):
            assert (c0 == c1) != (r0 == r1)          # straight, and not empty
            assert dc >= 0                           # only ever right between weeks
            assert 0 <= r1 <= 6
        for h1, h2 in zip(heads, heads[1:]):
            assert h1 != h2 and h1 != (-h2[0], -h2[1])   # a real turn, never back on itself


def test_route_with_nothing_to_eat_runs_straight_across():
    assert snake.waypoints(set(), 20, lead=4, tail=2) == [(-4, 3), (21, 3)]


def test_path_length_counts_rounded_corners():
    pts = [(-2, 0), (1, 0), (1, 4), (3, 4)]
    path, length, at = snake.build(pts, pitch=10, top=0)
    polyline = 3 + 4 + 2
    corners = 2
    assert math.isclose(length, polyline * 10 - corners * (10 - math.pi * 5 / 2))
    assert path.count("A") == corners
    # squares along a leg are a pitch apart; a corner is passed halfway round it
    assert math.isclose(at[(0, 0)], 20)
    assert math.isclose(at[(1, 0)], 25 + math.pi * 5 / 4)
    assert at[(1, 1)] < at[(1, 2)] < at[(1, 3)] < at[(1, 4)] < at[(2, 4)]


def test_squares_are_eaten_after_the_entrance_and_regrow_before_the_loop_ends():
    targets = random_targets(7)
    for size, cols in (("wide", 53), ("mid", 30), ("narrow", 20)):
        sub = {(c, r) for c, r in targets if c < cols}
        tl = snake.timeline(sub, cols, pitch=16, cell=13, top=0, size=size)
        times = sorted(tl["eat"].values())
        assert set(tl["eat"]) == sub
        assert times[0] >= snake.ENTRANCE - 0.05
        assert times[-1] < tl["regrow"]
        assert snake.back_time(cols - 1, tl) + snake.POP < tl["loop"]
        assert tl["length"] / tl["v"] < tl["loop"]


def test_snake_markup_has_a_head_and_body_and_respects_reduced_motion():
    cells = [(c, r, 0, 0, 1 if (c + r) % 5 == 0 else 0) for c in range(20) for r in range(7)]
    canvas = Canvas(340)
    eaten, markup = snake.animate(canvas, cells, 20, 17, 14, 0, "narrow", THEMES["dark"])
    assert len(eaten) == sum(1 for *_, level in cells if level)
    assert markup.count("<animateMotion") == snake.BEADS + 1
    assert 'rotate="auto"' in markup
    css = "".join(canvas.css)
    assert "prefers-reduced-motion" in css and ".snake{display:none}" in css
