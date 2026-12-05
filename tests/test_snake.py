import re

from profilekit.sections import snake


def test_route_is_a_serpentine():
    lead = 3
    assert snake.step_index(0, 0, lead) == 3        # first square, after the lead-in
    assert snake.step_index(0, 6, lead) == 9        # down the first week
    assert snake.step_index(1, 6, lead) == 10       # step right, then up
    assert snake.step_index(1, 0, lead) == 16


def test_every_square_has_its_own_step():
    seen = {snake.step_index(c, r, 0) for c in range(53) for r in range(7)}
    assert seen == set(range(53 * 7))


def test_route_path_has_equal_steps():
    path, steps = snake.route(cols=3, pitch=10, top=0, lead=2, tail=2)
    assert steps == 2 + 3 * 7 - 1 + 2
    # Path length in pitches equals the step count, so constant speed is
    # one square per step.
    nums = [float(n) for n in re.findall(r"-?[\d.]+", path)]
    x, y = nums[0], nums[1]
    length = 0.0
    for cmd, val in re.findall(r"([HV])(-?[\d.]+)", path):
        val = float(val)
        if cmd == "H":
            length += abs(val - x); x = val
        else:
            length += abs(val - y); y = val
    assert length == steps * 10


def test_squares_are_eaten_in_order_and_regrow_after():
    tl = snake.timeline(cols=53, size="wide")
    order = sorted(((c, r) for c in range(53) for r in range(7)),
                   key=lambda cr: snake.step_index(*cr, tl["lead"]))
    times = [snake.eat_time(c, r, tl) for c, r in order]
    assert times == sorted(times) and times[0] > 0
    assert times[-1] < tl["regrow"] < tl["loop"]
    assert tl["regrow"] + snake.WAVE * 53 < tl["loop"]
