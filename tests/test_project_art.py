import shutil
from xml.etree import ElementTree

import pytest

from profilekit import config
from profilekit.layout import SIZES
from profilekit.sections import projects
from profilekit.sections.project_art import ARTS
from profilekit.theme import THEMES

INFO = {"url": "https://github.com/x/y", "language": "Python", "stars": 3}


@pytest.mark.parametrize("art", [*ARTS, None])
def test_every_art_renders_valid_svg_in_every_size_and_theme(art):
    p = {"repo": "y", "name": "Y", "blurb": "Does a thing.", "art": art, "kicker": "A kind"}
    hero = dict(p, featured=True, status="In progress")
    for theme in THEMES.values():
        drawn = [projects.row(p, INFO, [p], size, theme) for size in SIZES]
        drawn += [projects.featured(hero, INFO, [hero], size, theme) for size in SIZES]
        for svg in drawn:
            root = ElementTree.fromstring(svg)
            assert "prefers-reduced-motion" in svg
            assert float(root.get("height")) > 0


def test_list_rows_are_full_width_and_one_step_smaller_than_the_featured_project():
    p = {"repo": "y", "name": "Y", "blurb": "Short.", "art": "cascade"}
    for size in SIZES:
        top = dict(p, featured=True)
        hero = ElementTree.fromstring(projects.featured(top, INFO, [top], size, THEMES["light"]))
        item = ElementTree.fromstring(projects.row(p, INFO, [p], size, THEMES["light"]))
        assert hero.get("width") == item.get("width")
        assert float(item.get("height")) < float(hero.get("height"))


def test_zero_stars_are_not_shown():
    p = {"repo": "y", "name": "Y", "blurb": "Does a thing.", "art": None}
    none = projects.row(p, dict(INFO, stars=0), [p], "wide", THEMES["light"])
    some = projects.row(p, INFO, [p], "wide", THEMES["light"])
    assert "3 stars" in some and "star" not in none.split("</title>")[0]
    assert some.count("<path") > none.count("<path")   # the star outline


def test_unknown_art_is_rejected(tmp_path):
    for name in ("profile.yml", "stack.yml"):
        shutil.copy(config.ROOT / name, tmp_path / name)
    (tmp_path / "projects.yml").write_text("- repo: a\n  blurb: b\n  art: lasers\n")
    with pytest.raises(ValueError, match="art must be one of"):
        config.load(tmp_path)
