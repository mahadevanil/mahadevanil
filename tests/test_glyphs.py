from profilekit.glyphs import face, measure


def test_kerning_tightens_known_pairs():
    f = face("display")
    assert f.kern(f.cmap[ord("A")], f.cmap[ord("V")]) < 0
    assert measure("AV", 40, "display") < measure("A", 40, "display") + measure("V", 40, "display")


def test_tabular_figures_share_one_width():
    widths = {round(measure(d, 20, "display", tabular=True), 3) for d in "0123456789"}
    assert len(widths) == 1
    assert measure("1111", 20, "display", tabular=True) > measure("1111", 20, "display")


def test_tracking_adds_space_between_letters():
    assert measure("abc", 20, "text", tracking=0.1) > measure("abc", 20, "text")
