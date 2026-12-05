from profilekit import layout


def chars(s):  # a fake font: every character is 1px wide
    return len(s)


def test_widths_shrink_from_wide_to_narrow():
    w = layout.WIDTHS
    assert w["wide"] > w["mid"] > w["narrow"]
    assert set(w) == set(layout.SIZES)


def test_narrow_query_is_tighter_than_mid():
    narrow = float(layout.MEDIA["narrow"].split(":")[1].strip(" px)"))
    mid = float(layout.MEDIA["mid"].split(":")[1].strip(" px)"))
    assert narrow < mid
    assert layout.MEDIA["wide"] is None


def test_cards_fit_their_columns():
    # Four link cards per row on desktop, two per row on tablets and phones.
    assert 4 * layout.LINK_CARD["wide"] + 3 * 4 <= layout.WIDTHS["wide"]
    assert 2 * layout.LINK_CARD["mid"] + 4 <= layout.WIDTHS["mid"]
    assert 2 * layout.LINK_CARD["narrow"] + 4 <= layout.WIDTHS["narrow"]
    for size in layout.SIZES:
        assert layout.PROJECT_CARD[size] <= layout.WIDTHS[size]


def test_calendar_weeks_fit_a_year():
    assert layout.CALENDAR_WEEKS["wide"] == 53
    assert all(0 < n <= 53 for n in layout.CALENDAR_WEEKS.values())


def test_wrap_text_breaks_between_words():
    assert layout.wrap_text("aa bb cc dd", 5, chars) == ["aa bb", "cc dd"]
    assert layout.wrap_text("aa bb cc", 100, chars) == ["aa bb cc"]


def test_wrap_text_keeps_a_long_word_whole():
    assert layout.wrap_text("a verylongword b", 5, chars) == ["a", "verylongword", "b"]


def test_wrap_text_empty():
    assert layout.wrap_text("", 10, chars) == []


def test_fit_text():
    assert layout.fit_text("short", 10, chars) == "short"
    cut = layout.fit_text("Stack Overflow", 8, chars)
    assert cut.endswith("…") and len(cut) <= 8


def test_flow_wraps_to_new_rows():
    spots = layout.flow([40, 40, 40], max_width=100, gap=10, row_height=20, row_gap=5)
    assert spots == [(0, 0), (50, 0), (0, 25)]


def test_flow_keeps_an_oversized_box_on_its_own_row():
    spots = layout.flow([150, 10], max_width=100, gap=0, row_height=10, row_gap=0)
    assert spots == [(0, 0), (0, 10)]


def test_grid_columns_balances_rows():
    assert layout.grid_columns(5, 4) == [[0, 1, 2], [3, 4]]
    assert layout.grid_columns(4, 4) == [[0, 1, 2, 3]]
    assert layout.grid_columns(0, 3) == []
