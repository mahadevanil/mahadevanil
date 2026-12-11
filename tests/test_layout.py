from profilekit import layout


def chars(s):  # a fake font: every character is 1px wide
    return len(s)


def test_widths_shrink_from_wide_to_narrow():
    w = layout.WIDTHS
    assert w["wide"] > w["mid"] > w["narrow"]
    assert set(w) == set(layout.SIZES)


def test_column_follows_the_profile_page():
    assert layout.column(420) == 348                      # phones: page padding only
    assert layout.column(767) == 695
    assert layout.column(768) == 768 - 17 - 380           # sidebar appears
    assert layout.column(1011) == 1011 - 17 - 380
    assert layout.column(1012) == 1012 - 17 - 434         # sidebar widens
    assert layout.column(2000) == 1280 - 434              # the page stops growing


def test_full_size_is_the_nearest_by_ratio():
    for size, w in layout.WIDTHS.items():
        assert layout.full_size(w) == size
    between = (layout.WIDTHS["mid"] * layout.WIDTHS["wide"]) ** 0.5
    assert layout.full_size(between - 1) == "mid"
    assert layout.full_size(between + 1) == "wide"


def test_cards_pair_up_when_two_fit():
    assert layout.card_size(846) == "pair-420"
    assert layout.card_size(839) == "pair-414"
    assert layout.card_size(827) == "pair-396"
    assert layout.card_size(600) == "pair-300"
    assert layout.card_size(599) == "solo"
    assert layout.card_size(399) == "solo-narrow"
    for size in layout.CARD_SIZES:
        if size.startswith("pair-"):
            assert 2 * layout.card_width(size) == min(c for c in range(200, 900)
                                                       if layout.card_size(c) == size)


def test_every_card_size_is_used_somewhere():
    used = {size for _, size in layout.ranges(layout.card_size)}
    assert used == set(layout.CARD_SIZES)


def test_solo_cards_fill_the_widest_column_they_get():
    assert layout.solo_shown("solo") == 599
    assert layout.solo_shown("solo-narrow") == 399


def test_ranges_match_the_pick_for_every_window():
    for pick in (layout.full_size, layout.card_size):
        r = layout.ranges(pick)
        assert r[-1][0] is None
        assert [w for w, _ in r[:-1]] == sorted(w for w, _ in r[:-1])
        for v in range(320, 1601, 7):
            first = next(size for widest, size in r if widest is None or v <= widest)
            assert first == pick(layout.column(v))


def test_link_tiles_fill_a_row_without_overflow():
    pcts = [float(w.rstrip("%")) for w in layout.LINK_WIDTHS]
    assert 99 < sum(pcts) <= 100
    assert abs(pcts[0] / pcts[2] - (1 + layout.LINK_GAP)) < 0.01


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
