import shutil
from xml.etree import ElementTree

import pytest

from profilekit import config
from profilekit.layout import CARD_SIZES, SIZES
from profilekit.sections import projects
from profilekit.sections.project_art import ARTS
from profilekit.theme import THEMES

INFO = {"url": "https://github.com/x/y", "language": "Python", "stars": 3}


@pytest.mark.parametrize("art", [*ARTS, None])
def test_every_art_renders_valid_svg_in_every_size_and_theme(art):
    p = {"repo": "y", "name": "Y", "blurb": "Does a thing.", "art": art, "kicker": "A kind"}
    hero = dict(p, featured=True, status="In progress")
    for theme in THEMES.values():
        drawn = [projects.card(p, INFO, [p], size, theme) for size in CARD_SIZES]
        drawn += [projects.featured(hero, INFO, [hero], size, theme) for size in SIZES]
        for svg in drawn:
            root = ElementTree.fromstring(svg)
            assert "prefers-reduced-motion" in svg
            assert float(root.get("height")) > 0


def test_cards_share_one_height_whatever_the_art():
    ps = [{"repo": k, "name": k, "blurb": "Short.", "art": k} for k in ARTS]
    for size in CARD_SIZES:
        heights = {ElementTree.fromstring(projects.card(p, INFO, ps, size, THEMES["light"])).get("height")
                   for p in ps}
        assert len(heights) == 1


def test_zero_stars_are_not_shown():
    p = {"repo": "y", "name": "Y", "blurb": "Does a thing.", "art": None}
    none = projects.card(p, dict(INFO, stars=0), [p], "pair-420", THEMES["light"])
    some = projects.card(p, INFO, [p], "pair-420", THEMES["light"])
    assert "3 stars" in some and "star" not in none.split("</title>")[0]
    assert some.count("<path") > none.count("<path")   # the star outline


def test_unknown_art_is_rejected(tmp_path):
    for name in ("profile.yml", "stack.yml"):
        shutil.copy(config.ROOT / name, tmp_path / name)
    (tmp_path / "projects.yml").write_text("- repo: a\n  blurb: b\n  art: lasers\n")
    with pytest.raises(ValueError, match="art must be one of"):
        config.load(tmp_path)
